# Snipstop Snippets in Obsidian: Critique, Architecture, and UX Design

**Target task:** `[[bob#^snipstop-snippets-obsidian]]` (*"Add support for snipstop snippets to Obsidian! — These should work just like they do in the capture panel or in sase's TUI, for example."*)
**Date:** 2026-12-19
**Status:** Design research & recommendation

---

## Executive Summary

**Verdict: Build this as a dedicated, desktop-only Obsidian plugin (`bob-snippets`) inside `bob-plugins`, backed by a warm in-memory UTF-16 JSON snapshot from `snipstop export --scope obsidian --format json --offsets utf16`.**

This feature is genuinely high value: Bryan already types his own Snipstop triggers by hand in Obsidian task notes and prose (`hard`, `fe`, `gtu`, `cb`, `beau`, `dorr`), and `snipstop` was just extracted into a single shared catalog (`~/.config/snipstop/snippets.yml`) for SASE, Neovim, and Bob Mac Capture. However, porting Capture's or SASE TUI's behavior *verbatim* into Obsidian would create frustrating misfires and fragile plugin races. Four empirical findings from the live codebase shape the entire design:

1. **`bob-ledger-tools` already owns `Prec.highest` `Tab` in Obsidian.** Its existing dynamic snippet engine (`plugins/bob-ledger-tools/src/020-time-and-pomodoro.js`, `030-snippets.js`, `170-plugin-lifecycle.js`) expands `se<X>`, `ta`, `d/D/t/dt[-]<N>`, and isolated `-` → `— ` (with trailing space). Running a second `Prec.highest` `Tab` keymap would race on async plugin load order. Placing `bob-snippets` at `Prec.high` creates a deterministic precedence ladder with zero hard coupling.
2. **`snipstop export --scope obsidian --format json --offsets utf16` already works today with zero `snipstop` code changes.** Benchmarked live against Bryan's 162-line `snippets.yml`, it completes in **7.14 ms**, outputs **69.8 KB** (`schema_version: 1`, 225 trigger spellings across 113 canonical entries), **includes multiline `cb`/`cbb` code blocks** (unlike `--profile capture`, which omits multiline templates), automatically excludes all 17 `scopes.sase` triggers, marks single-letter `h` and `x` as `direct_tab: false`, and leaves zero unresolved `#{...}` variables.
3. **Obsidian is a multi-purpose Vim Markdown editor, not a dedicated prompt box.** Bryan's vault runs `vimMode: true` (`~/bob/.obsidian/app.json`), `obsidian-vimrc-support` (`~/bob/obsidian_vimrc.md`), `bob-emoji`, `block-id-prompt`, and Markdown lists/tables. His global catalog contains **12 common English words** (`as`, `can`, `fix`, `git`, `hard`, `help`, `hi`, `im`, `key`, `keys`, `pan`, `tab`) and **41 SASE/agent-jargon triggers**. Without an Obsidian-specific Prose Guard, Vim-Insert-only gating, Markdown table protection, and single-keystroke Undo, direct `Tab` would hijack list indentation, table navigation, and Normal-mode Vim.
4. **A subtle trap with `cb` / `cbb` tabstops:** Once `cb<Tab>` expands to a fenced code block (` ```$1\n$2\n``` `), both `$1` and `$2` sit *inside* Markdown code syntax. The Prose Guard must gate **new trigger expansion only** and **never block active tabstop navigation**, or the user gets trapped inside `cb`.

---

## 1. Critique of the Plan & Justified Requirement Adjustments

### Is this a good idea?

**Yes — with clear boundaries.** Unifying `snipstop` across SASE TUI, Neovim, Bob Mac Capture, and Obsidian completes the four-surface writing loop Bryan designed in `dev#^snippy`. In practice, Bryan already drafts task requirements, research prompts, and technical notes inside Obsidian (for example, `~/bob/bob.md` lines 70, 92, and 97 literally contain the phrases behind `hard`, `fe`, and `gtu`). Adding `cb`/`cbb` fenced blocks and future `scopes.obsidian` templates (callouts, reading-note scaffolds, Bob copy fences) makes Obsidian arguably the *second* highest-leverage surface after SASE TUI.

### Where "just like Capture or SASE TUI" breaks down

A naive port of either surface fails in predictable ways:

- **Unlike Bob Mac Capture:** Capture is a short, mostly single-line modal where `Tab` only handles completions, snippets, and continuation-bullet indents, and `--profile capture` strips multiline snippets. Obsidian needs multiline `cb`/`cbb` with continuation indentation, Vim Insert vs. Normal mode awareness, Markdown table navigation (`Tab` moves cells), YAML frontmatter/math/comment/Dataview guards, and coordination with `bob-ledger-tools`'s existing `Tab` handler.
- **Unlike SASE TUI:** SASE TUI is a dedicated agent-prompt composer where every word is prompt prose and where SASE owns a full snippet authoring studio (`gt`, `gT`, `gX`, diff review, chezmoi apply, git commit/push). Rebuilding a YAML/chezmoi/git authoring studio inside Obsidian would duplicate `snipstop-core`'s atomic editor (`yaml_edit.rs`) and SASE's `gT` flow in JavaScript for an editor whose job is note-taking, not dotfiles management.
- **English-word & list-indent friction:** In Obsidian, pressing `Tab` anywhere on a bullet line (`- Finish the fix`) indents that bullet. With `fix`, `as`, `can`, `help`, `tab`, `key`, `keys`, `pan`, `git`, `hard`, `hi`, and `im` all defined as global triggers, an accidental `Tab` at the end of a bullet will occasionally expand a phrase instead of indenting. That friction is manageable — *only* if (a) expansion is a single history-isolated Undo step (`u` / `Cmd+Z`), (b) expansion triggers only in Vim Insert mode on a clean word boundary, and (c) Obsidian exposes a local opt-out mode / per-trigger direct-`Tab` denylist without breaking Capture's `settings.capture`.

### Proposed Requirement Adjustments

Every deviation from or refinement of the brief task note is called out explicitly below:

| # | Implied / Original Requirement | Adjusted Requirement | Justification |
|---|---|---|---|
| **A1** | *"Work just like Capture or SASE TUI"* on `Tab` | Enforce a **5-layer Obsidian `Tab` ladder** (open `EditorSuggest` → Vim Insert gate → `bob-ledger-tools` `Prec.highest` → Prose-safe Snipstop expansion → Active tabstop advance → Native Obsidian `Tab`) | Prevents races with `bob-ledger-tools`, keeps `[[`/`#`/`:`/`((` popups and Vim Normal mode intact, and preserves table navigation. |
| **A2** | Consume Capture profile or full SASE catalog | Consume **`snipstop export --scope obsidian --format json --offsets utf16`** | Unlocks multiline `cb`/`cbb` and future `scopes.obsidian` overlays while excluding all 17 `scopes.sase` triggers (`n`, `q`, `r`, `s`, `w`, `bd`, `epic`, `rs`, `rsa`, `work`), with **zero `snipstop` repo changes required in v1**. |
| **A3** | SASE TUI parity (including `gt`/`gT` authoring) | **Read-only catalog consumption + searchable Picker modal + quick "Open `snippets.yml`" action + live `fs.watch` hot-reload** (matching Capture's model) | Avoids duplicating `snipstop-core`'s SHA-256 atomic YAML writer and chezmoi/git flows inside Electron; edits made via `snipstop add/edit`, SASE `gt`, or Neovim appear in Obsidian within ~300 ms. |
| **A4** | Where the code lives | **New standalone plugin `bob-snippets` (`isDesktopOnly: true`)** in `bob-plugins`, not inside `bob-ledger-tools` | `bob-ledger-tools` is already **11.54 MB** (`scripts/plugin-bundle-budgets.json`); snippets are orthogonal to the ledger domain, and `bob-command-mode`/`bob-mail` already establish `isDesktopOnly: true` for local CLI plugins. |
| **A5** | Em-dash coexistence (`-` vs `--`) | **Coexist in v1** (`bob-ledger-tools` keeps isolated `-` → `— `; `bob-snippets` provides suffix `--` → `—`), and explicitly decide later whether to retire `-` | Zero trigger collision today (`parseEmDashTrigger` already ignores `--`/`---`), preserving Bryan's existing muscle memory on day 1. |
| **A6** | Local trigger safety escape hatch | Provide an **Obsidian-only `Direct Tab mode` setting + optional local `directTabDenylist`** in plugin settings | Lets Bryan tame English-word collisions (e.g., `as`, `can`, `tab`) in Obsidian immediately without changing `settings.capture` or waiting on a `snipstop` schema change. |
| **A7** | Bob modal prose fields (`S1`–`S18` via `proseField`) | **Defer wiring modal `<input>`/`<textarea>` prose fields to Phase 2**, but ship a versioned **`api.snippets` v1** surface in v1 | Keeps v1 tightly scoped to CodeMirror 6 without touching `bob-navigation-hotkeys`, while enabling a clean ~40-line Phase 2 integration (matching `bob-emoji`'s `api` v1 pattern). |

---

## 2. Implementation Options Compared

Four viable architectures were evaluated against `bob-plugins`'s constraints (plain CommonJS source fragments, zero bundler, strict bundle ceilings in `scripts/plugin-bundle-budgets.json`, strict editor CPU gates in `docs/develop/editor-performance.md`, and `bob plugins sync`'s 3-file deploy model of `manifest.json`, `main.js`, `styles.css`):

| Dimension | Option A: Third-party plugin + VS Code export | Option B: `snipstop-core` compiled to WASM | Option C: Fold into `bob-ledger-tools` | **Option D: Standalone `bob-snippets` over warm UTF-16 JSON (Recommended)** |
|---|---|---|---|---|
| **Keystroke latency** | Low, plugin-dependent | < 10 µs | < 10 µs | **< 10 µs** (warm in-memory map; 7.14 ms async background refresh) |
| **Snipstop session parity** | Poor (no nested depth-8, no suffix prose guard, no `${1:default}` exit coalescing) | 100% | 100% | **100%** (pinned directly to vendored `snipstop/fixtures/golden_vectors.json`) |
| **`bob-ledger-tools` coexistence** | Fragile / uncoordinated | Needs `Prec.high` | Single file, but entangled | **Deterministic `Prec.high` below `bob-ledger-tools`'s `Prec.highest`** |
| **Bundle & toolchain impact** | External dep outside `bob-plugins` | Heavy (Rust→WASM build, `.wasm` unsupported by `bob plugins sync`) | Bloats an **11.54 MB** monolith + touches perf coverage harness | **~30–40 KB** plain CommonJS fragments; zero new build tools |
| **Mobile support** | Partial | Blocked anyway (`~/.config/snipstop` isn't on mobile) | `bob-ledger-tools` stays cross-platform, snippets still desktop-only | Honest `isDesktopOnly: true` (matches `bob-command-mode`, `bob-mail`) |
| **UX & aesthetic ceiling** | Generic third-party UI | Full custom UI | Full custom UI | **Full Bob-native UI** (amber tabstop highlights, status capsule, Capture-grade Picker) |
| **Changes needed in `snipstop`** | None | New WASM crate target | None | **None for v1** (`--scope obsidian --offsets utf16` already ships) |

### Why Option D wins decisively

Option D follows the exact thin-client / warm-snapshot principle codified in `decisions:mac-capture-is-a-thin-client` and `snipstop/docs/integrations.md`: `snipstop` remains the sole authority for YAML 1.2 parsing, `#[call]` composition, capitalization aliases, and UTF-16 tabstop planning, while `bob-snippets` owns Obsidian-native presentation, CodeMirror 6 session mechanics, Vim harmony, and zero-I/O keystroke performance.

```mermaid
---
title: "How does bob-snippets stay fast and decoupled?"
accTitle: "bob-snippets warm snapshot architecture"
accDescr: "Snipstop exports UTF-16 JSON in the background into an in-memory snapshot store that serves sub-millisecond CodeMirror 6 expansion, the picker modal, and an optional cross-plugin API."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 185
---
flowchart TB
  subgraph DISK["User config and CLI (out-of-process)"]
    direction LR
    YML["`**snippets.yml**<br/>global + obsidian`"]
    CLI["`**snipstop export**<br/>--scope obsidian`"]
    YML -->|reads| CLI
  end

  subgraph STORE["bob-snippets background"]
    direction LR
    WATCH["`**fs.watch**<br/>parent dir`"]
    SNAP["`**Warm Snapshot**<br/>Maps + fallback`"]
  end

  subgraph EDITOR["Obsidian UI and CodeMirror 6"]
    direction TB
    PICKER["`**Snippet Picker**<br/>Ctrl+G S search`"]
    CM6["`**CM6 StateField**<br/>Guard + tabstops`"]
    API["`**api.snippets v1**<br/>Phase 2 modals`"]
    PICKER -->|inserts| CM6
  end

  WATCH -->|refreshes| CLI
  CLI -->|"7 ms JSON"| SNAP
  SNAP ==>|"sync < 10 µs"| CM6
  SNAP -->|"ranks rows"| PICKER
  SNAP -.->|"optional API"| API

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class YML,CLI muted
  class WATCH,SNAP focus
  class CM6,PICKER outcome
  class API muted
  class API proposed
  style DISK fill:none,stroke:#6B7280
  style STORE fill:none,stroke:#3B78C2
  style EDITOR fill:none,stroke:#2E7D4F
```

*Figure 1. Background `snipstop export --scope obsidian` refreshes an immutable in-memory snapshot in ~7 ms on startup and parent-directory changes; CodeMirror 6 `Tab` lookup reads only warm maps synchronously (< 10 µs), while dashed `api.snippets v1` prepares a clean Phase 2 hook for modal prose fields. (Mermaid CLI 12.0.0, PDF-mirroring config; 771.3 × 754.3 px, fit 84.6%.)*

---

## 3. Detailed Technical Architecture

### 3.1 Catalog Store, Executable Resolution & Live Hot-Reload

The store directly mirrors the hardened patterns in `bob-mac-capture` (`SnipstopCatalogStore.swift`) and `bob-command-mode` (`src/030-bob-env.js`):

- **Non-blocking startup:** `onload()` registers the CM6 extension immediately against a built-in fallback snapshot (`--` → `—`, `match: suffix`) and schedules the first async `snipstop export` after `workspace.onLayoutReady()` so Obsidian startup time is untouched.
- **Executable resolution (macOS GUI `PATH` safe):** Electron apps launched from macOS Finder/Spotlight inherit a minimal `/usr/bin:/bin` `PATH`. Resolution checks, in order:
  1. Explicit plugin setting override (absolute path after `~` expansion; relative paths refused with a clear settings diagnostic).
  2. Known install candidates: `~/.cargo/bin/snipstop`, `~/.local/bin/snipstop`, `~/bin/snipstop`, `/opt/homebrew/bin/snipstop`, `/usr/local/bin/snipstop`.
  3. `snipstop` on `PATH` (with candidate directories prepended to child `PATH`).
- **Config path resolution:** Matches `snipstop-core/src/config.rs` (`--config` override → `$SNIPSTOP_CONFIG` → `${XDG_CONFIG_HOME:-~/.config}/snipstop/snippets.yml`).
- **Export invocation:** `execFile(exe, ["export", "--scope", "obsidian", "--format", "json", "--offsets", "utf16", ...(configOverride ? ["--config", configOverride] : [])], { timeout: 5000, maxBuffer: 4 * 1024 * 1024 })`.
- **Wire validation & indexing:** Reject any `schema_version !== 1`. Validate every entry's `stops_utf16` and `exit_utf16` bounds (`0 <= loc`, `loc + len <= text.length`, `0 <= exit <= text.length`). Build immutable lookup tables:
  - `wordMap: Map<string, Entry>` (`O(1)` exact lookup)
  - `suffixEntries: Entry[]` (sorted longest-trigger-first)
  - `maxTriggerLen: number` (caps the caret lookbehind slice to the longest trigger, ~8 UTF-16 units)
  - `canonicalRows: CanonicalRow[]` (pre-grouped canonical + capitalized sibling pairs for instant Picker opens)
- **Resilience & failure modes:**
  - Missing binary or missing `snippets.yml` → stay quietly on built-in `--` → `—` fallback; status reads `Built-in fallback · -- → —`. Never pop error toasts during normal typing.
  - Broken YAML during an edit or timeout → **retain last-good snapshot**; status reads `Stale · export failed` (metadata only — never logs or displays trigger names or snippet bodies).
  - Monotonic `generation` counter drops out-of-order responses and coalesces burst saves.
- **Atomic-rename-safe watching (0% idle CPU):** Both `snipstop` and `chezmoi apply` write via temp-file + `rename`, which breaks direct file watches on `inotify` and macOS. Watch the **parent directory** (`~/.config/snipstop/`, or deepest existing ancestor if missing) with `fs.watch`, debounce `250 ms`, and coalesce with a `window` focus dirty check if the directory wasn't watchable. Zero polling timers exist when idle, satisfying `scripts/test-plugin-background-cpu-performance.cjs`. Close watcher and cancel in-flight processes cleanly in `onunload()`.

### 3.2 Deterministic `Tab` / `Shift-Tab` Routing & Vim Mode Harmony

The single highest-risk seam in Obsidian is `Tab` precedence. Every branch must be unambiguous:

```mermaid
---
title: "What happens when you press Tab in Obsidian?"
accTitle: "Obsidian Tab routing precedence"
accDescr: "Four ordered checks route Tab to suggestion popups or native Obsidian editing, Bob Ledger Tools dynamic triggers, Snipstop expansion, or active tabstop navigation."
config:
  flowchart:
    rankSpacing: 10
    nodeSpacing: 12
    wrappingWidth: 220
---
flowchart TD
  Q1{{"`**Popup or non-insert?**`"}}
  Q2{{"`**Ledger trigger?**`"}}
  Q3{{"`**Prose-safe Snipstop?**`"}}
  Q4{{"`**Active tabstop?**`"}}
  LEDGER["`**Bob Ledger Tools**<br/>se, ta, dates, or -`"]
  EXPAND["`**Expand Snipstop**<br/>Nest if in session`"]
  ADVANCE["`**Advance tabstop**<br/>Next stop or exit`"]
  NATIVE["`**Obsidian native Tab**<br/>Popup, indent, or table`"]

  Q1 -->|Yes| NATIVE
  Q1 -->|No| Q2
  Q2 -->|"Yes<br/>Prec.highest"| LEDGER
  Q2 -->|No| Q3
  Q3 -->|"Yes<br/>Prec.high"| EXPAND
  Q3 -->|No| Q4
  Q4 -->|"Yes<br/>even in code"| ADVANCE
  Q4 -->|No| NATIVE

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class Q1,Q2,Q3,Q4 decision
  class LEDGER,EXPAND,ADVANCE outcome
  class NATIVE muted
```

*Figure 2. `Tab` passes through four ordered checks before reaching native Obsidian behavior; converging arrows into Obsidian native Tab mean **either** branch yields to native popups, indentation, or table navigation. (Mermaid CLI 12.0.0, PDF-mirroring config; 770.3 × 1006 px, fit 84.7%.)*

Key behavioral rules on `Tab`, `Shift-Tab`, `Esc`, and Undo:

1. **Suggestion popups & IME always win:** If `.suggestion-container`, `.cm-tooltip-autocomplete`, or `app.workspace.editorSuggest?.currentSuggest` is open, or `view.composing === true`, `bob-snippets` immediately returns `false`. `[[`, `#`, `^`, `bob-emoji` `:`, and `block-id-prompt` `((` are never interfered with.
2. **Vim mode gate:** When `cm.state.vim` is present (Obsidian Vim mode enabled), `bob-snippets` acts on `Tab` / `Shift-Tab` **only in Insert mode** (`vim.insertMode === true && !vim.visualMode && !vim.replaceMode`). Normal, Visual, and Replace modes stay 100% native. When Vim mode is off, normal editing is always active.
3. **Why `bob-ledger-tools` (`Prec.highest`) before `bob-snippets` (`Prec.high`):**
   - Zero overlap exists today between `bob-ledger-tools`'s regex (`ta`, `se*`, `d/D/t/dt[-]<N>`, isolated `-`) and Bryan's 225 Snipstop triggers.
   - Ordering `bob-ledger-tools` first means typing `d0<Tab>` *inside* a Snipstop tabstop (e.g., `ctx` → `see d0| for context`) expands `d0` to `2026-12-19` while CM6's `ChangeSet` smoothly remaps the enclosing Snipstop session so the next `Tab` still exits past `for context`!
   - If `bob-ledger-tools` is disabled, `bob-snippets` at `Prec.high` still runs above Obsidian's default list-indent / tab-insert keymaps.
4. **Nested expansion beats tabstop advancement (matching SASE TUI & Capture):** Inside an active session, `Tab` checks for a prose-safe trigger at a collapsed caret first; only when none matches does it advance to the next stop.
5. **Empty-selection asymmetry (critical edge case):** New trigger expansion requires a single collapsed caret (`ranges.length === 1 && main.empty`), whereas **tabstop advance (`Tab`) and retreat (`Shift-Tab`) MUST allow a non-empty single selection** because `${1:default}` stops intentionally select their default placeholder text!
6. **`Shift-Tab` at stop 1 consumes without outdenting:** Matches Capture (`docs/keyboard.md`): while a session is active, `Shift-Tab` retreats to the previous stop; at `index === 0`, it stays put and returns `true` so pressing `Shift-Tab` once too many doesn't unexpectedly outdent the Markdown list item.
7. **Vim-ergonomic `Esc` / `Ctrl+[` lifecycle:**
   - **In Vim Insert mode:** Pressing `Esc` or `Ctrl+[` drops to Vim Normal mode **without killing the active snippet session** — letting Bryan use Normal-mode edits (`ciw`, `b`, `p`, `dw`) inside `$1`, re-enter Insert mode (`i`/`a`), and hit `Tab` to jump to `$2`.
   - **In Vim Normal mode:** Pressing `Esc` or `Ctrl+[` (with no modal, pending operator, count, or key buffer) cleanly **exits the active snippet session** and clears its decorations. (Never claim `q` in the editor — `q` is Vim macro recording; `decisions:q-and-ctrl-bracket-mirror-esc` governs panels/modals like the Picker.)
   - **Auto-clear on leaving span:** Moving the caret outside the outermost active expansion span `[outer.start, outer.end]` (via click, `jj`, `Ctrl+J`, or tab switch) silently clears the session so a forgotten session never hijacks `Tab` elsewhere in the note.
8. **Ranged `${1:default}` selection in `codemirror-vim` (must verify in real Obsidian E2E):** When dispatching a non-empty placeholder selection in Vim Insert mode, explicitly verify in headless Obsidian (`xvfb-run`) that `codemirror-vim` keeps `vim.insertMode === true` and `vim.visualMode === false` so typing the first character replaces the placeholder text instead of invoking a Visual-mode command.
9. **Single-step Undo (`isolateHistory` + session checkpoints):** Dispatch every expansion as one atomic CM6 transaction annotated with `isolateHistory.of("full")` (the exact pattern in `plugins/task-status-cycler/src/199a-req-typing.js`), so one `u` or `Cmd+Z` restores the raw typed trigger (`fe`, `as`) without erasing surrounding prose. Maintain a bounded 16-entry session checkpoint ring in the `StateField` (mirroring Capture's `snippetUndoCheckpoints`) so undoing a nested expansion restores the enclosing session cleanly.

### 3.3 Obsidian Prose-Safe Guard

Adapted directly from `CaptureSnippetProseGuard.swift` and `bob-emoji`'s `@codemirror/language` `syntaxTree` inspection (`plugins/bob-emoji/src/030-emoji-model.js:682`), specialized for Obsidian Markdown:

- **Boundaries:**
  - `match: "word"`: Left character must be line-start, whitespace, `(`, `"`, `'`, `—`, `–`, or single `[` (never `[[`). Right character must be line-end, whitespace, or non-`[A-Za-z0-9_]`.
  - `match: "suffix"` (`--`): Left character must not be `-` (protects `---` horizontal rules and YAML frontmatter) and must not be `<!` (`<!--`); right character must not be `-` or ASCII digit; line must not be standalone `--` or `--<digits>` (protects CLI flags / shift lines).
- **Syntax exclusions (direct-`Tab` trigger expansion ONLY — never active tabstop navigation):**
  1. `@codemirror/language` `syntaxTree(state).resolveInner(triggerStart, -1)` ancestor names containing `frontmatter`, `code`, `math`, `comment`, `url`, `link`, `tag`, `table`, or `formatting-code` (covers YAML frontmatter, fenced & inline code, `$$`/`$` math, HTML & `%%` comments, Markdown link URLs, tags, and Live Preview tables when table-skip is enabled).
  2. Lightweight line-local lexical checks (fast fallback if syntax tree is partial or off-viewport): odd unescaped backticks before caret; inside `[[...]]`, `((...))`, `[key:: val]`, `(key:: val)`, or `<!-- ... -->`; token starting with `@`, `#`, `%`, `/`, `^`, `~`, `&`, `*`, `=` or containing `/` or `://`.
  3. **Bank month row guard:** Never direct-`Tab` expand on a bank transaction row under bank month notes (same defensive invariant as `bob-ledger-tools`'s `bankExpansionGuardTripped`).
- **Explicit Picker bypass:** Inserting a snippet through the **Snippet Picker (`Ctrl+G S`)** deliberately bypasses the `direct_tab` flag (so single-letter `h`, `x`, and any locally denylisted trigger remain insertable) and allows insertion inside Markdown tables or non-prose spots where the user explicitly asked for it.

### 3.4 UTF-16 Session Engine, Multiline Indentation & Performance

JavaScript strings and CodeMirror 6 document offsets are natively UTF-16 code units — an exact 1-to-1 match with `snipstop export --offsets utf16` (`stops_utf16`, `exit_utf16`).

- **Pure JS session module (`030-session.js`):** Implements the exact flat-stop nested session state machine from `snipstop-core/src/session.rs` and `CaptureSnippetSession.swift`:
  - `expandRich(state, rangeStart, rangeEnd, plannedStops)` with containment nesting up to `MAX_SESSION_DEPTH = 8`
  - `advanceForEditor(state)` (coalescing trailing `index === 0` exit so one final `Tab` exits without a dead stop)
  - `retreat(state)`
  - `applyEdit(state, editStart, editEnd, insertedLen)` (zero-length stops sticky-right; ranged stops and session spans sticky-left start / sticky-right end)
  - **Direct CM6 `ChangeSet` integration:** Instead of diffing whole strings, `StateField.update(session, tr)` feeds each `tr.changes.iterChanges((fromA, toA, fromB, toB) => ...)` directly into `applyEdit`, paying **O(stops)** work (typically 1–4 stops) per edit and **O(1) `return null`** whenever no session is active!
- **Continuation-line indentation (`cb`, `cbb`, future `scopes.obsidian`):** Before dispatching a multiline entry whose `text` contains `\n`, extract the trigger line's leading whitespace (`indent = /^[ \t]*/.exec(line.text)[0]`), insert `indent` after each `\n`, and shift every `stop.location`, `stop.length` (if spanning a newline), and `exit_utf16` by `newlinesBefore * indent.length` — matching `snipstop-core`'s `plan_rich_snippet_expansion` byte-for-byte.
- **Zero-cost idle budget (`docs/develop/editor-performance.md`):**
  - When `session === null`: `StateField.update` returns `null` immediately with zero document reads, zero `doc.toString()`, and `Decoration.none` reused by reference.
  - When `session !== null`: only 1–4 tiny marks/widgets inside the active expansion span are emitted.
- **Golden vector parity test:** Copy `snipstop/fixtures/golden_vectors.json` into `bob-plugins/scripts/fixtures/snipstop-golden-vectors.json` and run every UTF-16 `expansion` and `session_traces` vector (including `🧭` surrogate pairs, `👩‍💻`/`👨‍👩‍👧‍👦` ZWJ sequences, `$2 / $1` out-of-order exit coalescing, and nested push/edit/retreat/advance) in `scripts/test-snippets-golden-vectors.cjs`.

### 3.5 Cross-Plugin `api.snippets` v1 Seam (Phase 2 Readiness)

Following `bob-emoji` (`docs/develop/plugin-apis.md`), `bob-snippets` exposes a small frozen `this.api`:

```js
app.plugins.plugins["bob-snippets"]?.api?.snippets // { version: 1, ... }
```

Methods: `snapshot()`, `status()`, `resolveAt(text, caretUtf16, opts)`, `rankPicker(query)`, `openPicker(opts)`, `reload()`, and `onChange(listener)`. In Phase 2, `bob-navigation-hotkeys`'s `proseField` controller (`S1`–`S18` modal `<input>`/`<textarea>` surfaces) can feature-detect `api.snippets` v1 and gain single-line Snipstop expansion in ~40 lines with zero duplicated catalog or watching code.

---

## 4. Visual & Interaction Design: Intuitive, Reliable, Beautiful

Every surface uses Obsidian's theme variables (`--background-primary`, `--background-modifier-border`, `--background-modifier-hover`, `--text-normal`, `--text-muted`, `--text-faint`, `--font-monospace`, `--color-orange`, `--shadow-l`), adapts seamlessly to Light/Dark/High-Contrast themes, and honors `@media (prefers-reduced-motion: reduce)`. The warm-amber tabstop accent (`--color-orange`) echoes `snipstop`'s own editorial palette (`snipstop/docs/integrations.md`).

### 4.1 In-Editor Tabstop Choreography (Zero Layout Shift)

When a snippet expands, visual feedback makes every active and upcoming stop immediately legible without inserting fake characters or shifting text width by a single pixel:

- **Active stop with text (default `${1:default}` or user-typed input inside `$1`):** Soft 16% warm-amber wash (`color-mix(in srgb, var(--color-orange, #d89a36) 16%, transparent)`) with a crisp `1.5px solid var(--color-orange)` bottom rule and `3px` corner radius. As you type into an empty `$1`, its range grows cleanly inside the subtle wash so you always see the live field boundary.
- **Upcoming stops (`$2`, `$3`, …):**
  - Ranged stops: quiet `1px dotted var(--text-faint)` underline.
  - Empty stops: a zero-width inline notch widget (`bob-snip-stop-tick` — a `0px`-advance `::after` hairline tick tinted warm amber at 45% opacity) marking exact landing points with zero horizontal text jitter.
- **Distinct exit stop (`$0`):** An even quieter faint `·` / 25%-opacity hairline tick after closing punctuation (e.g., past `?` in `Can you |?` or past `` ` `` in ``the `|` command``) so you visually *feel* that one final `Tab` escapes cleanly outside the delimiter.
- **Brief expansion shimmer (180 ms, toggleable & reduced-motion safe):** Inspired by `bob-vim-yank-flash`, a soft 180 ms fade over the newly inserted range gives unmistakable confirmation when a short trigger like `dorr` or `beau` expands into a full paragraph.
- **Instant cleanup:** The moment the session exits, cancels (`Esc` in Normal mode), or the caret leaves the outer span, every decoration disappears.

### 4.2 Quiet Status-Bar Session Capsule

- **Hidden when idle** — zero permanent status-bar clutter (matching `bob-command-mode`'s status chip).
- **Visible only while a numbered tabstop session is active:**
  - Normal active session: `⇥ 1/3 · keys` (amber `⇥` glyph, `tabular-nums`, muted trigger name).
  - Nested session: `⇥ 1/1 · cmd › 1/2 · keys` (shows nesting depth at a glance).
  - Paused in Vim Normal mode: dimmed capsule `⇥ 1/3 · Esc clear` so the paused state is never mysterious.
  - Clicking the capsule exits the session; hover tooltip lists `Tab next · Shift+Tab prev · Esc (Normal) clear`.

### 4.3 Searchable Snippet Picker (`Ctrl+G S`) & Leader Ergonomics

- **Activation:**
  - **`Ctrl+G` → `S` (or `Ctrl+G Ctrl+S`)** in both Insert and Normal mode — **100% identical muscle memory to Bob Mac Capture** (`Ctrl+G` is completely unbound in Bryan's `hotkeys.json`, `obsidian_vimrc.md`, and all 12 `bob-plugins`). If paused > 250 ms after `Ctrl+G`, a calm whisper pill appears (`⌃G · S insert snippet · R reload catalog`), matching `bob-navigation-hotkeys`'s `Ctrl+W` two-tier hint style.
  - **First-class Obsidian commands** (remappable in Settings → Hotkeys, callable from Command Palette or `obsidian_vimrc.md`):
    - `bob-snippets:insert-snippet` — *Bob Snippets: Insert snippet…*
    - `bob-snippets:expand-at-cursor` — *Bob Snippets: Expand trigger at cursor*
    - `bob-snippets:reload-catalog` — *Bob Snippets: Reload catalog*
    - `bob-snippets:open-config` — *Bob Snippets: Open snippets.yml*
- **Picker Layout & Ranking (Zero Resize Jitter):**

```text
┌──────────────────────────────────────────────────────────────────────────┐
│  🔍  Insert snippet…                            113 · global  [a1b2c3d4] │
├──────────────────────────────────────────────────────────────────────────┤
│ ▸ cb      Cb   Code fence                                    ↵   ⇥ 2     │
│   ```[$1] ↵ [$2] ↵ ```                                                   │
│   cmd     Cmd                                                    ⇥ 1     │
│   the `[$1]` command                                                     │
│   keys    Keys                                                   ⇥ 3     │
│   the `[$1]` and `[$2]` keymaps [$3]                                     │
│   --      Em dash  [suffix]                                              │
│   —                                                                      │
│   h       H  [picker only]                                               │
│   http://                                                                │
├──────────────────────────────────────────────────────────────────────────┤
│ PREVIEW · cb (global · 2 tabstops)                                       │
│   ```[$1]                                                                │
│   [$2]                                                                   │
│   ```[$0]                                                                │
├──────────────────────────────────────────────────────────────────────────┤
│ ↵/⇥ insert · ⇧↵ capitalized · ↑↓/^N^P move · ^E edit file · esc / ^[     │
└──────────────────────────────────────────────────────────────────────────┘
```

- **Ranking:** Exact 3-tier deterministic ranking from `CaptureSnippetPickerRanker.swift` (exact trigger → prefix trigger → body/description substring, alphabetical tie-break), grouping canonical + capitalized alias onto one row.
- **Case-smart preview & insert:** Typing an uppercase query (`Fe`, `Can`) automatically flips rows to their capitalized alias (`Fe` → `For example`); `Shift+Enter` inserts the capitalized variant even from a lowercase query!
- **Full multiline preview well:** Unlike Capture's 1-line truncated rows, Obsidian's spacious modal includes a calm 3–6 line monospace preview well showing the complete expanded body for long triggers (`dorr`, `rctxp`, `logp`) and multiline fences (`cb`, `cbb`), with warm-amber pill tokens for `$1`, `${1:default}`, and faint `$0`.
- **Close-key compliance (`decisions:q-and-ctrl-bracket-mirror-esc`):** `Esc` and `Ctrl+[` always close; `q` types inside the filter `<input>` and closes when focus is outside text controls; `q` is never claimed as a hotkey or badge.
- **Direct edit escape hatch:** `Ctrl+E` opens `~/.config/snipstop/snippets.yml` in the OS default editor (or reveals it); the `fs.watch` parent-dir watcher hot-reloads the catalog automatically when saved.

### 4.4 Minimal Settings Tab (`Settings → Bob Snippets`)

- **Catalog status banner** (read-only metadata: count, short revision hash, resolved config path, `Reload now` and `Open snippets.yml` buttons — never leaks snippet bodies).
- **`snipstop` executable override** (blank = auto-resolve; validates absolute path).
- **Config path override** (blank = `$SNIPSTOP_CONFIG` → XDG default).
- **Direct `Tab` mode** (`Follow snipstop config` / `Suffix & allowlist only` / `Picker only`).
- **Local direct-`Tab` denylist** (comma-separated triggers, e.g., `as, can, tab`, suppressed from direct `Tab` in Obsidian while remaining in the Picker).
- **Toggles:** Show in-editor tabstop hints (default on), Brief expansion shimmer (default on; respects `prefers-reduced-motion`), Skip direct `Tab` in Markdown tables (default on).

---

## 5. Phased Implementation, Verification & Rollout Plan

### Module Layout (`plugins/bob-snippets/`)

Plain CommonJS source fragments (`src/fragments.json` → `npm run build` → `main.js`, matching `bob-emoji`, `bob-chips`, `bob-command-mode`, every fragment well under 1,000 lines, total bundle ~30–40 KB):

1. `010-load.js` — Defensive `obsidian` / `@codemirror/*` / Node `child_process` / `fs` / `os` / `path` requires + constants
2. `020-catalog-model.js` — Wire schema validation (`schema_version: 1`), UTF-16 bounds checks, `wordMap`/`suffixEntries` indexing, built-in `--` → `—` fallback, pure Picker ranker
3. `030-session.js` — Pure UTF-16 nested tabstop session engine (`expandRich`, `advanceForEditor`, `retreat`, `applyEdit`, continuation-line indent, 16-entry undo checkpoints)
4. `040-prose-guard.js` — Obsidian Markdown + `syntaxTree` + bank-row + table + suffix-boundary Prose Guard (pure & unit-testable)
5. `050-store.js` — Executable/config path resolver, async `execFile` export runner (5 s timeout, 4 MiB cap), monotonic generation state, parent-dir `fs.watch` (250 ms debounce)
6. `060-cm6-extension.js` — `StateField` (`snippetSessionField`), `Prec.high` `Tab` / `Shift-Tab` keymap, Vim Insert/Normal gate, Normal-mode `Esc`/`Ctrl+[` clear, zero-shift tabstop decorations & 180 ms settle shimmer
7. `070-status-pill.js` — Quiet idle-hidden status-bar capsule (`⇥ k/N · trigger`, nested breadcrumb, paused Normal hint)
8. `080-picker-modal.js` — Searchable Snippet Picker modal (`Ctrl+G S` leader + `Modal` with live multiline preview well and `decisions:q-and-ctrl-bracket-mirror-esc` close routing)
9. `090-settings.js` — Minimal `PluginSettingTab` (status metadata, overrides, local direct-`Tab` mode/denylist, UX toggles)
10. `100-plugin.js` & `110-exports.js` — `BobSnippetsPlugin` lifecycle, Obsidian commands, frozen `api.snippets` v1, test exports

### Phased Delivery

- **Phase 1 — Core engine & golden parity (pure JS, zero UI risk):** Implement `010`–`040` + vendor `snipstop/fixtures/golden_vectors.json` into `scripts/test-snippets-golden-vectors.cjs` + unit tests for Prose Guard (frontmatter, code, math, wikilinks, Dataview inline fields, tables, bank rows, `--` vs `---`, English word boundaries) and continuation-line indentation (`cb`/`cbb`).
- **Phase 2 — Background store & CM6 `Tab` integration:** Implement `050`–`070` (`execFile` export, macOS candidate PATH resolver, parent-dir `fs.watch`, `Prec.high` keymap, `StateField` decorations, `isolateHistory` Undo, status capsule) + Node CM6 unit tests verifying `bob-ledger-tools` coexistence (`Prec.highest` > `Prec.high`), nested `cb` tabstop advancement inside fenced blocks, and zero idle CPU.
- **Phase 3 — Picker modal, `Ctrl+G S` leader, Settings & visual polish:** Implement `080`–`100` + `styles.css` (amber palette, light/dark/high-contrast, `prefers-reduced-motion`, `q`/`Ctrl+[`/`Esc` compliance, Picker case-flip & `Shift+Enter`, `api.snippets` v1).
- **Phase 4 — Real Obsidian E2E, docs & vault rollout:**
  - Real headless Obsidian E2E (`scripts/obsidian-snippets-e2e.cjs` via `xvfb-run`) specifically verifying:
    1. Vim Insert mode `fe<Tab>`, `cb<Tab>` → type language → `Tab` → type code → `Tab` exit, `${1:default}` ranged selection typing without slipping into Vim Visual mode, Insert `Esc` preserving session vs. Normal `Esc` clearing it, and single `u` Undo.
    2. `bob-ledger-tools` coexistence (`se5<Tab>`, `d0<Tab>`, `-<Tab>` vs `word--<Tab>`) and `bob-emoji` `:` / `[[` `EditorSuggest` popup deferral.
    3. `Ctrl+G S` Picker open/filter/uppercase flip/insert and `Esc`/`Ctrl+[`/`q` dismissal.
  - Update `bob-plugins/scripts/plugin-bundle-budgets.json`, add `bob-plugins/docs/bob-snippets.md` and `docs/nav.yml`, run `npm run build && npm run docs:gen && npm run validate && npm test`.
  - Rollout config: add `bob-snippets` to `~/.config/bob/config.yml` (`plugins.sync`), add `.obsidian/plugins/bob-snippets/` to `~/bob/.gitignore` (avoiding the tracked-files warning currently seen on `bob-emoji`), run `bob plugins sync`, and enable `bob-snippets` in `~/bob/.obsidian/community-plugins.json`.

### Optional Future Follow-Ups (Explicitly Out of Scope for v1)

- **Phase 2 (`bob-navigation-hotkeys`):** Wire `api.snippets` v1 into Bob's `proseField` controller (`S1`–`S18` modal inputs) for single-line Snipstop triggers inside Task Card notes and Record Card editors.
- **Optional `snipstop` enhancement (only if needed):** Add `settings.obsidian` / `--profile obsidian` in `snipstop` if Bryan later wants shared cross-host Obsidian direct-`Tab` exclusions or `required_vars` checking for `scopes.obsidian` entries in `snippets.yml`.

---

## 6. Recommended Solution

Build **`bob-snippets`** as a dedicated, desktop-only plugin in `bob-plugins` (`~30–40 KB` plain CommonJS fragments) with three defining architectural pillars:

1. **Zero-latency, zero-duplication data pipeline:** Background `snipstop export --scope obsidian --format json --offsets utf16` (7 ms) + parent-directory `fs.watch` hot-reload + silent `--` → `—` fallback + last-good retention on broken YAML. Zero `snipstop` changes needed to ship v1, and full support for multiline `cb`/`cbb` plus any future `scopes.obsidian` snippets out of the box.
2. **Obsidian-native, Vim-safe editing engine:** A pure-JS UTF-16 CM6 `StateField` verified byte-for-byte against `snipstop/fixtures/golden_vectors.json`, running at `Prec.high` strictly below `bob-ledger-tools`'s `Prec.highest` and yielding to open `EditorSuggest` popups and non-Insert Vim modes. An AST-backed Prose Guard protects frontmatter, code, math, links, Dataview fields, bank rows, and Markdown tables on *expansion* while letting active sessions (like `cb`) tab smoothly through code blocks; `Esc` in Insert mode pauses for Vim edits while Normal-mode `Esc` or leaving the span clears cleanly; single `isolateHistory` Undo makes accidental English-word expansions painless to revert.
3. **Calm, editorial visual craft:** Warm-amber zero-layout-shift tabstop washes and hairline ticks in the editor, an idle-hidden `⇥ k/N · trigger` status-bar capsule, and a jitter-free **`Ctrl+G S` Snippet Picker modal** with Capture's exact 3-tier case-smart ranking, a full multiline amber-highlighted preview well, `Esc`/`Ctrl+[`/`q` compliance (`decisions:q-and-ctrl-bracket-mirror-esc`), and `api.snippets` v1 ready for future modal prose fields.
