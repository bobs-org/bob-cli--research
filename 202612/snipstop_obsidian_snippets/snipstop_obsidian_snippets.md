# Snipstop Snippets in Obsidian: Consolidated Critique, Architecture, and UX Design

> **Research query:** How should the `^snipstop-snippets-obsidian` task in `~/bob/bob.md` be designed and implemented so it is intuitive, reliable, and beautiful? Critique whether the plan is a good idea, consider whether a different approach is warranted, call out any justified adjustments to the requirements, and conclude with a recommended solution.

![Overview of the bob-snippets desktop plugin proposal for Obsidian, showing prose expansion of Fe plus Tab into For example, Ctrl+G then S for the searchable picker, Tab traversal through a cb code block from language to body to exit, editor protections and background catalog validation, and 113 global snippets, 225 trigger spellings, and 44 templates with fields.](snipstop_obsidian_snippets_infographic.png)

## Bottom line

**Verdict: BUILD.** Ship Snipstop in Obsidian as a dedicated, desktop-only plugin — **`bob-snippets`** (`isDesktopOnly: true`, ~30–40 KB of plain CommonJS fragments in `bob-plugins`) — backed by an asynchronous, strict-validated UTF-16 JSON snapshot from the installed `snipstop` CLI (`snipstop check --scope obsidian --strict --json` + `snipstop export --scope obsidian --format json --offsets utf16`).

Bringing Snipstop to Obsidian is a clear win: `dev#^snippy` already extracted a single YAML 1.2 catalog (`~/.config/snipstop/snippets.yml`, currently 113 canonical global entries / 225 trigger spellings including capitalized aliases, 44 templates with `$` placeholders, and 2 multiline fenced-code templates `cb` and `cbb`) shared across SASE's TUI, Neovim, and Bob Mac Capture. Obsidian is the remaining daily writing surface where Bryan already types the prose behind triggers like `fe`, `hard`, `gtu`, `dorr`, and `cb` by hand.

However, all three researchers independently confirmed that implementing the task note's one-line brief (*"work just like they do in the capture panel or in sase's TUI"*) literally would misfire in predictable ways:

1. **Capture and SASE TUI disagree on catalog, multiline, and authoring** — Capture's `--profile capture` strips multiline `cb` and `cbb` (two of the highest-value snippets in Markdown notes), while SASE's catalog includes `scopes.sase` agent macros, `#{project}` template variables, and an in-app chezmoi/git YAML authoring studio that does not belong inside a note editor.
2. **Obsidian already has a `Prec.highest` `Tab` owner (`bob-ledger-tools`) and `vimMode: true`** — `bob-ledger-tools` expands `se<X>`, `ta`, `d/D/t/dt[-]<N>`, and isolated `-` → `— ` on `Tab`, while Obsidian itself uses `Tab` for `[[` / `#` / `:` / `((` completion popups, Markdown list indentation, table cell traversal, and Vim Normal-mode jump lists. Moreover, 12 global triggers (`as`, `can`, `fix`, `git`, `hard`, `help`, `hi`, `im`, `key`, `keys`, `pan`, `tab`) are ordinary English words.
3. **Multiline code fences (`cb` / `cbb`) create a syntax-guard trap** — Once `cb<Tab>` expands into ```` ```$1\n$2\n``` ````, both `$1` and `$2` sit *inside* fenced-code AST nodes. Any naive "ignore `Tab` inside code" check strands the user inside `cb` immediately after expansion.

The recommended design combines Capture's [warm-snapshot architecture](#warm-snapshot-store-and-zero-io-boundary), [lexical/AST Prose Guard](#deterministic-tab-precedence-and-prose-guard), [5-row searchable Picker](#searchable-snippet-picker-modal), and [`Shift-Tab` boundary rules](#final-stop-tab-and-first-stop-shift-tab) with SASE TUI's [multiline continuation indentation and nested field selection](#utf-16-session-state-machine-and-vim-harmony) — adapted cleanly to CodeMirror 6, Obsidian Vim mode, and `bob-ledger-tools`.

## Critique of the brief and justified requirement adjustments

### Why the core idea works and where a naive port fails

Following `decisions:mac-capture-is-a-thin-client` and `decisions:capture-keystrokes-have-latency-budgets` as architectural precedents, Obsidian must never parse YAML 1.2, resolve `#[call]` graphs, or spawn `snipstop` or `bob` on a keystroke. `snipstop` already computes composed templates, capitalization aliases, `direct_tab` flags, and UTF-16 code-unit offsets (`stops_utf16`, `exit_utf16`) in ~7 ms out-of-process. Because both JavaScript strings and CodeMirror 6 document positions use UTF-16 code units natively, an in-memory snapshot gives **sub-10 µs synchronous keystroke lookup** with zero runtime parsing duplication.

### Requirement adjustments

At the same time, eight explicit adjustments to the one-line task note are justified:

| ID | Implied Brief | Adjusted Requirement | Justification |
|---|---|---|---|
| **A1** | *"Work just like Capture or SASE TUI"* on `Tab` | Use a **[5-step deterministic `Tab` precedence ladder](#deterministic-tab-precedence-and-prose-guard)**: (1) open popup / IME / non-Insert Vim → native, (2) `bob-ledger-tools` at `Prec.highest`, (3) prose-guarded Snipstop trigger at `Prec.high` (nesting up to depth 8), (4) active Snipstop tabstop advance (even inside code), (5) native Obsidian `Tab`. | Eliminates async plugin load-order races, preserves `se`/`ta`/`d0`/`-` and completion popups, keeps Vim Normal mode untouched, and prevents `cb` code fences from trapping the cursor. |
| **A2** | Reuse Capture profile or SASE catalog | Load **`--scope obsidian --offsets utf16`** validated by **`snipstop check --scope obsidian --strict --json`** and per-entry `#{...}` quarantine. | Preserves all 111 Capture triggers *plus* multiline `cb` and `cbb` and any future `scopes.obsidian` overlay, excludes `scopes.sase` and `scopes.capture`, catches broken `#[call]` cycles, and needs **zero `snipstop` repo changes for v1**. |
| **A3** | SASE TUI parity (including `gt`/`gT` authoring) | **Read-only catalog consumption** + searchable 5-row **Snippet Picker** + quick **Open `snippets.yml`** action + atomic-rename-safe parent-directory `fs.watch` hot-reload (~250 ms debounce). | Avoids duplicating `snipstop-core`'s atomic YAML/chezmoi writer inside Electron while reflecting edits from `snipstop add/edit`, SASE TUI, or Neovim automatically. |
| **A4** | Unspecified host plugin boundary | Ship a **dedicated `bob-snippets` plugin (`isDesktopOnly: true`)** in `bob-plugins`, not inside `bob-ledger-tools`. | `bob-ledger-tools` is already **11.54 MB** (`scripts/plugin-bundle-budgets.json`) with strictly audited editor-update hotspots (`docs/develop/editor-performance.md`); `bob-emoji`, `bob-chips`, `bob-command-mode`, and `bob-mail` establish small, focused sibling plugins. |
| **A5** | Em-dash behavior (`-` vs `--`) | **Coexist cleanly in v1**: `bob-ledger-tools` keeps isolated `-` → `— ` (with trailing space); `bob-snippets` handles attached prose suffix `word--` → `word—` (while vetoing bare `--`, `--3`, `---`, CLI flags, and YAML fences). | `bob-ledger-tools`'s `parseTrigger` already ignores `--` and `---`, so both gestures coexist with zero conflict and zero broken muscle memory. |
| **A6** | Escape key handling | **Two-stage Vim-aware `Esc` / `Ctrl+[` lifecycle**: in Vim Insert mode, `Esc` drops to Normal mode *without* destroying the session (with a [1-char left-boundary cursor-stepback grace](#figure-vim-left-boundary)); in Vim Normal mode (or non-Vim mode), `Esc` clears the active session. | Letting Insert-mode `Esc` kill the session prevents Normal-mode edits (`ciw`, `p`) inside `$1`; swallowing `Esc` breaks Vim mode transitions. |
| **A7** | English-word trigger safety (`as`, `can`, `fix`, `tab`, …) | Combine **single-step `isolateHistory.of("full")` Undo**, **Vim-Insert-only gating**, and an **Obsidian-local `Direct Tab mode` + `directTabDenylist`** setting. | Lets Bryan revert an unintended expansion in one `u` / `Cmd+Z` and locally suppress specific English words from direct `Tab` in Obsidian without altering `settings.capture` in `snippets.yml`. |
| **A8** | Surfaces covered in v1 | Target **desktop Markdown editors (Source mode & Live Preview)** in v1, and expose a frozen **[`api.snippets` v1](#cross-plugin-runtime-api)** runtime API for Phase 2 opt-in by `bob-navigation-hotkeys` modal `proseField` inputs. | Keeps v1 scoped to CodeMirror 6 without entangling modal completion/recall handlers (`S1`–`S18`), matching `bob-emoji`'s `api` v1 rollout pattern (`docs/develop/plugin-apis.md`). |

## Resolving disagreements across the research reports

The three predecessor reports converged on warm UTF-16 JSON snapshots, strict lexical/syntax guarding, native selections for `${N:default}`, and a 5-row searchable Picker, but disagreed on seven concrete design points. Direct codebase verification resolves each one.

### Plugin boundary and Tab precedence

**Standalone `bob-snippets` (`gem`, `grk`) vs. folding into `bob-ledger-tools` (`cdx`) — and `Prec.high` (`gem`) vs. mutual handoff (`grk`):**

*Resolution:* **Standalone `bob-snippets` registering `Tab` at `Prec.high` below `bob-ledger-tools`'s untouched `Prec.highest`, paired with an explicit Bank Row check in `bob-snippets`'s Prose Guard.**

*Evidence:* `cdx` worried about two failure modes if `bob-snippets` lived outside `bob-ledger-tools`: (a) `bob-ledger-tools` firing on a selected placeholder like `${1:ta}` or `${1:-}`, and (b) `bob-ledger-tools` returning `false` on a protected Bank Month Row (`241k-plugin-bank-actions.js:823`) and letting `Tab` fall through into Snipstop. Direct inspection of `300-plugin-vim-and-snippets.js:336–348` disproves (a): `bob-ledger-tools`'s `hasSingleCursor` checks `sameEditorPosition(selection.anchor, selection.head)` and returns `false` on *any* non-empty selection, so `Tab` on a selected `${1:default}` placeholder always falls through to `bob-snippets` (`Prec.high`). Meanwhile, typing `d0<Tab>` with a collapsed caret *inside* a Snipstop field expands `d0` to today's date via `bob-ledger-tools` while `bob-snippets`'s `StateField` remaps the outer tabstops automatically. Failure mode (b) is closed cleanly without coupling by having `bob-snippets` refuse bank transaction/stub/amount lines in `bank/YYYY-MM.md` (delegating to `app.plugins.plugins["bob-ledger-tools"]?.bankExpansionGuardTripped?.(editor, path)` when loaded, with a pure path+line fallback when unloaded). [The Tab-inside-a-field handoff diagram](#figure-tab-inside-a-field) contrasts both proposed paths: Bob Ledger Tools yielding on selected text, and a caret date expansion triggering outer-field updates in Bob Snippets.

<div id="figure-tab-inside-a-field">

```mermaid
---
title: "How would Tab work inside a Snipstop field?"
accTitle: "How would Tab work inside a Snipstop field?"
accDescr: "In the proposal Bob Ledger Tools yields on a selected default. After d0 at a caret it expands the date and Bob Snippets remaps the outer fields."
config:
  flowchart:
    rankSpacing: 28
    nodeSpacing: 40
    wrappingWidth: 250
---
flowchart TD
  KEY{{"`**What does Tab see?**`"}}
  SKIP["`**Bob Ledger Tools**<br/>Skips selected text`"]
  DATE["`**Bob Ledger Tools**<br/>Inserts today’s date`"]
  NEXT["`**Bob Snippets**<br/>Advances or exits`"]
  MAP["`**Bob Snippets**<br/>Updates outer field positions`"]
  KEY -.->|"Default ta selected"| SKIP
  KEY -.->|"Caret after d0"| DATE
  SKIP -.->|"Tab passes through"| NEXT
  DATE -.->|"Text changes"| MAP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class KEY decision
  class SKIP,DATE focus
  class NEXT,MAP outcome
  class KEY,SKIP,DATE,NEXT,MAP proposed
```

_In the proposal, Tab advances past selected `ta`, while `d0` at the caret expands to today’s date and remaps the outer fields._

</div>

### Catalog scope and strict validation

**Existing `--scope obsidian` (`cdx`, `gem`) vs. blocking on a new upstream `--profile obsidian` (`grk`):**

*Resolution:* **Use `--scope obsidian --format json --offsets utf16` today, gated by `snipstop check --scope obsidian --strict --json` (`cdx`) and retaining the last-good snapshot on reload errors (`gem`, `grk`).**

*Evidence:* Inspection of `snipstop-core/src/config.rs:883–1015` and `export.rs:94–138` confirms that `--scope obsidian` already includes all 113 global snippets (including `cb` and `cbb`) plus `scopes.obsidian`, excludes `scopes.sase` and `scopes.capture`, and computes `direct_tab` via `settings.capture` (`h` and `x` export `direct_tab: false`). However, `cdx` proved with synthetic fixtures that only `apply_capture_profile` filters cyclic/missing `#[call]`s and `required_vars` (`#{project}`): `snipstop export --scope obsidian` exits `0` on `#[missing]`, mutual cycles, and `#{project}`. Running `snipstop check --scope obsidian --strict --json` alongside `export` (~14 ms total asynchronously off the typing path, verifying unchanged file `(ino, size, mtimeMs)` across the pair) catches `#[missing]` and cycles, while a conservative `/#\{[A-Za-z_][A-Za-z0-9_]*\}|#\[[^\]]*\]/` post-filter quarantines any entry with unresolved variables. When a reload fails due to a half-saved YAML edit, **keep the last valid snapshot active** (marking Settings/Picker status `Stale · reload failed`) rather than disabling `Tab` mid-writing as `cdx` proposed.

### Final-stop Tab and first-stop Shift-Tab

**Final-stop `Tab` (`cdx`, `gem` vs. `grk`) and first-stop `Shift-Tab` (`cdx`, `gem` vs. `grk`):**

*Resolution:* **Advancing to `$0` moves the caret to `exit`, clears the session, and consumes `Tab` (`return true`); `Shift-Tab` on stop 1 stays put and consumes `Shift-Tab` (`return true`) without outdenting.**

*Evidence:* `grk` proposed having the final `Tab` return `false` so the same keypress also indents, and having `Shift-Tab` at stop 1 return `false` to outdent. Both contradict `bob-mac-capture` (`docs/keyboard.md:182`: *"When a snippet field is active, retreat and consume at field 1 without outdenting"*; `CaptureSnippetSession.swift:124–136, 417–444`). Worse, returning `false` on the final `Tab` of `Send $1 to $2.$0` or ```` ```$1\n$2\n```$0 ```` would indent the bullet or insert `\t` inside the code block instead of jumping past `.` or closing ```` ``` ````! Once `$0` is reached and the session clears, any *subsequent* `Tab` runs native Obsidian behavior.

### Deterministic Prose Guard versus fresh-typing state

**Hidden "fresh typing" gate (`cdx`) vs. deterministic Vim-Insert + Prose Guard (`grk`, `gem`):**

*Resolution:* **Do not require hidden "fresh typing" temporal state for direct `Tab`.**

*Why:* Clearing expansion eligibility whenever focus briefly leaves Obsidian (e.g., switching windows after typing `cb` to check a snippet, or entering Vim Insert mode via `a` at the end of `fe`) introduces invisible state that neither Capture nor SASE TUI has, making `Tab` feel flaky. In a `vimMode: true` vault, revisited bullets are indented in Normal mode (`>>` / `<<`), and accidental Insert-mode expansions of short English triggers are better handled by 1-step Undo and the local `directTabDenylist`.

### CodeMirror change remapping

**CodeMirror 6 `ChangeSet` remapping edge case (`cdx` + `gem`):**

*Resolution:* **Drive `session.applyEdit(fromA, toA, toB - fromB)` directly from `tr.changes.iterChanges(...)`, not `ChangeSet.mapPos(pos, +1)`.**

*Evidence:* `cdx` verified in CodeMirror `@codemirror/state` 6.7.6 that `mapPos(start, +1)` on a non-empty replacement `[start, end)` can remain at `start`, whereas `snipstop-core/src/session.rs` (`remap_sticky_right`) maps offsets inside `[editStart, editEnd]` to `editStart + insertedLen`. Feeding raw `iterChanges` tuples into a pure JS port of `applyEdit` guarantees 100% parity with `snipstop/fixtures/golden_vectors.json` in `O(stops)` time.

### Vim Escape cursor-stepback grace

**Vim `Esc` cursor-stepback trap (lead verification supplementing `gem`):**

*Resolution:* **Apply a 1-character line-local left grace margin (`Math.max(line.from, outer.start - 1)`) when checking whether a Vim Normal-mode cursor remains inside `[outer.start, outer.end]`.**

*Why:* When leaving Vim Insert mode on `Esc`, `@replit/codemirror-vim` steps the cursor 1 character left. Without a 1-char line-local left margin in Normal mode, pressing `Esc` inside a snippet whose `$1` starts at `outer.start` (offset 0 of the expansion) steps to `outer.start - 1` and would prematurely auto-clear the paused session. [The Vim left-boundary diagram](#figure-vim-left-boundary) contrasts the proposed one-character grace branch against early clearing when Vim steps left from the snippet start on the same line.

<div id="figure-vim-left-boundary">

```mermaid
---
title: "Why allow one character of grace in Vim?"
accTitle: "Why allow one character of grace in Vim?"
accDescr: "At the snippet start, Escape can move the cursor one character left on the same line. Without grace the session would clear. The proposal counts that position as inside and shows a dimmed status indicator."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 44
    wrappingWidth: 250
---
flowchart TD
  FIRST["`**Vim Insert mode**<br/>First field at snippet start`"]
  STEP["`**Vim Normal mode**<br/>One character before snippet`"]
  OUT["`**Outside the snippet**<br/>Session would clear early`"]
  IN["`**Still inside**<br/>Session pauses instead`"]
  HINT["`**Dimmed status**<br/>Esc clear`"]
  FIRST -->|"Esc steps left on this line"| STEP
  STEP -.->|"Without grace"| OUT
  STEP -.->|"Proposed one-character grace"| IN
  IN -.->|"Shows"| HINT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FIRST,STEP focus
  class OUT risk
  class IN,HINT outcome
  class IN,HINT proposed
```

_With one character of grace on the same line, Esc at the snippet start can enter Normal mode without losing the fields._

</div>

### Picker shortcut and missing-CLI fallback

**Picker shortcut (`Ctrl+G S` leader in `gem` vs. no default binding in `cdx`, `grk`) & missing-CLI fallback (`grk`, `gem` vs. `cdx`):**

*Resolution:* **Ship first-class Obsidian commands *plus* a setting-toggleable `Ctrl+G` → `S` two-key Scope leader (default: On, active only in Markdown Insert/Normal modes, never Visual mode or open modals), and include Capture's built-in `--` → `—` fallback whenever `Direct Tab mode` is enabled.**

*Evidence:* Verification across `~/bob/.obsidian/hotkeys.json`, `~/bob/obsidian_vimrc.md`, and all 12 plugins in `bob-plugins` confirms `Ctrl+G` is completely unbound, while Visual-mode exclusion preserves Vim's Visual↔Select `<C-g>` toggle. Making the leader a toggleable setting gives zero-config muscle-memory parity with Bob Mac Capture (`docs/keyboard.md:145`) and one-click reversibility.

## Recommended technical architecture

### Warm snapshot store and zero-IO boundary

```mermaid
---
title: "How does bob-snippets keep Tab zero-I/O and validated?"
accTitle: "bob-snippets background snapshot and synchronous editor boundary"
accDescr: "Parent-directory watches trigger strict snipstop check and UTF-16 JSON export off the typing path into an immutable snapshot store read synchronously by CodeMirror 6 and the Snippet Picker."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 180
---
flowchart TB
  subgraph DISK["CLI and config (async)"]
    direction LR
    YML["`**snippets.yml**<br/>Global + obsidian`"]
    CLI["`**snipstop CLI**<br/>Strict check + export`"]
    YML -->|reads| CLI
  end

  subgraph STORE["Background store"]
    direction LR
    WATCH["`**Directory watch**<br/>250 ms debounce`"]
    SNAP["`**Warm snapshot**<br/>UTF-16 maps + fallback`"]
  end

  subgraph UI["Obsidian UI (sync)"]
    direction TB
    PICKER["`**Snippet Picker**<br/>5-row search + preview`"]
    CM6["`**CodeMirror 6**<br/>Guard + tabstops`"]
    API["`**api.snippets v1**<br/>Optional Phase 2 hook`"]
    PICKER -->|inserts| CM6
  end

  WATCH -->|triggers| CLI
  CLI -->|"JSON (~14 ms)"| SNAP
  SNAP ==>|"sync (< 10 µs)"| CM6
  SNAP -->|ranks| PICKER
  SNAP -.->|proposed| API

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
  style UI fill:none,stroke:#2E7D4F
```

*Background directory watches run `snipstop check --strict` and `snipstop export --scope obsidian` off the typing path into an immutable UTF-16 snapshot, keeping CodeMirror 6 `Tab` lookup and Picker ranking synchronous and zero-I/O; the dashed `api.snippets v1` surface prepares Phase 2 modal prose-field support.*

- **Startup & executable resolution:** `onload()` immediately registers the CodeMirror 6 extension against an immutable built-in fallback snapshot (`--` → `—`, `match: "suffix"`) and schedules the initial async refresh inside `workspace.onLayoutReady()`. Executable lookup mirrors `SnipstopExecutableResolver.swift` and `bob-command-mode/src/030-bob-env.js` so macOS GUI Electron `PATH` works reliably:
  1. Validated absolute machine-local plugin setting override (after `~` expansion; never read from vault notes or project overlays; never pass `--project-dir`).
  2. Standard candidates: `~/.cargo/bin/snipstop`, `~/.local/bin/snipstop`, `~/bin/snipstop`, `/opt/homebrew/bin/snipstop`, `/usr/local/bin/snipstop`.
  3. `snipstop` on `PATH` (with candidate directories prepended).
- **Config path & atomic-save watching (0% idle CPU):** Resolve config order matching `snipstop-core` (`configOverride` → `$SNIPSTOP_CONFIG` → `${XDG_CONFIG_HOME:-~/.config}/snipstop/snippets.yml`). Watch the **parent directory** with `fs.watch` (250 ms debounce, no polling timers, satisfying `scripts/test-plugin-background-cpu-performance.cjs`) so `snipstop` and `chezmoi apply` temp-file + `rename` writes hot-reload reliably; coalesce a window-focus `stat` check when the directory was initially absent.
- **Two-step strict load & quarantine:** Run `execFile` (no shell, `timeout: 5000`, `maxBuffer: 4 * 1024 * 1024`) on:
  1. `snipstop check --scope obsidian --strict --json` (plus `--config <path>` when overridden)
  2. `snipstop export --scope obsidian --format json --offsets utf16`
  Verify file `(dev, ino, size, mtimeMs)` before and after the pair (retrying once on mid-save mismatch), enforce `schema_version === 1`, `profile === "obsidian"`, finite non-negative UTF-16 ranges that never split surrogate pairs, and CRLF normalization (`\r` rejection/normalization before offset application). Quarantine any entry whose exported `text` contains unresolved `#{...}` or `#[...]` tokens, recording only the skipped count.
- **Immutable indexes & failure resilience:** Build `wordMap: Map<string, Entry>`, longest-first `suffixEntries: Entry[]`, `maxTriggerLen`, and pre-grouped `canonicalRows` (canonical + capitalized alias pairs). Keep at most one refresh in flight plus one queued request via monotonic generation IDs. Missing binary/config falls back quietly to `--` → `—`; failed strict checks or malformed exports retain the last-good snapshot and mark status `Stale · reload failed` without popping editor `Notice` toasts during typing or logging snippet bodies.

[The catalog-failure branching diagram](#figure-catalog-failures) separates the proposed loader's three failure branches: a missing executable or catalog, a failed reload, and individual entries containing unresolved tokens.

<div id="figure-catalog-failures">

```mermaid
---
title: "What would stay available after a catalog reload?"
accTitle: "What would stay available after a catalog reload?"
accDescr: "The proposed plugin falls back to the em dash if Snipstop or its catalog is missing. Invalid reloads preserve the previous snapshot. In valid exports it skips only entries with unresolved variables or calls."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 14
    wrappingWidth: 250
---
flowchart TD
  FOUND{{"`**Snipstop and file found?**`"}}
  VALID{{"`**Check and export valid?**`"}}
  ENTRY{{"`**Unresolved tokens?**`"}}
  DASH["`**Em dash fallback**<br/>If direct Tab is on`"]
  STALE["`**Stale catalog**<br/>Keep last good copy`"]
  SKIP["`**Skip this entry**<br/>Record only the count`"]
  KEEP["`**Include this entry**<br/>Index for lookup`"]
  FOUND -.->|"No"| DASH
  FOUND -.->|"Yes, run strict check"| VALID
  VALID -.->|"Yes, per entry"| ENTRY
  VALID -.->|"No"| STALE
  ENTRY -.->|"Yes, variable or call"| SKIP
  ENTRY -.->|"No"| KEEP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FOUND,VALID,ENTRY decision
  class STALE,SKIP risk
  class DASH,KEEP outcome
  class FOUND,VALID,ENTRY,STALE,SKIP,DASH,KEEP proposed
```

_The proposal keeps the last valid catalog after a failed reload and skips individual unresolved entries in an otherwise valid export._

</div>

### Deterministic Tab precedence and Prose Guard

```mermaid
---
title: "Who owns Tab when editing an Obsidian note?"
accTitle: "Obsidian Tab routing precedence ladder"
accDescr: "Four ordered checks route Tab to native popups or Vim modes, Bob Ledger Tools triggers, prose-safe Snipstop expansion, active tabstop navigation, or native Obsidian indentation."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 14
    wrappingWidth: 210
---
flowchart TD
  Q1{{"`**Popup, IME, or non-Insert?**`"}}
  Q2{{"`**Ledger trigger match?**`"}}
  Q3{{"`**Prose-safe Snipstop?**`"}}
  Q4{{"`**Active tabstop session?**`"}}
  LEDGER["`**Bob Ledger Tools**<br/>se, ta, dates, or lone -`"]
  EXPAND["`**Expand Snipstop**<br/>Nest up to depth 8`"]
  ADVANCE["`**Advance tabstop**<br/>Select next or exit $0`"]
  NATIVE["`**Native Obsidian Tab**<br/>Popup, indent, or table`"]

  Q1 -->|Yes| NATIVE
  Q1 -->|No| Q2
  Q2 -->|"Yes (Prec.highest)"| LEDGER
  Q2 -->|No| Q3
  Q3 -->|"Yes (Prec.high)"| EXPAND
  Q3 -->|No| Q4
  Q4 -->|"Yes (even in code)"| ADVANCE
  Q4 -->|No| NATIVE

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class Q1,Q2,Q3,Q4 decision
  class LEDGER,NATIVE muted
  class EXPAND,ADVANCE outcome
```

*`Tab` passes through four ordered gates before falling back to native Obsidian behavior; converging arrows into Native Obsidian Tab mean **either** condition yields immediately to completion popups, list indentation, or table navigation.*

**Prose Guard rules (applied to *new direct-`Tab` expansion only*, never to active tabstop navigation):**

- **Editor state preconditions:** Writable Markdown editor in Source or Live Preview; no active IME composition (`view.composing`); no open completion/suggest popup (`.suggestion-container`, `.cm-tooltip-autocomplete`, or `app.workspace.editorSuggest?.currentSuggest`); Vim off or strictly in Insert mode (`vim.insertMode && !vim.visualMode && !vim.replaceMode`); single collapsed caret (`state.selection.ranges.length === 1 && main.empty`). *(Active tabstop `Tab` / `Shift-Tab` allows a single non-empty selection matching or contained within the active field so `${1:default}` placeholders advance cleanly.)*
- **Word & suffix boundaries (ported from `CaptureSnippetProseGuard.swift`):**
  - `match: "word"`: Exact case-sensitive ASCII word token; left neighbor must be line start, whitespace, or opening prose punctuation (`(`, `"`, `'`, `—`, `–`, single `[` not `[[`); right neighbor must be line end, whitespace, or non-word prose punctuation (Unicode-letter neighbors block mid-word splits). Must satisfy `entry.direct_tab === true`, global/local `tab_mode !== "off"`, and not appear in Obsidian's local `directTabDenylist`.
  - `match: "suffix"` (longest match first, no fallback to a shorter suffix if a longer suffix matched and was vetoed): For `--`, left neighbor must exist, be non-whitespace, and not be `-` or `<!` (protecting `---` breaks/frontmatter and `<!--`); right neighbor must not be `-` or an ASCII digit; line must not be standalone `--` or `--<digits>`.
  - **Multiline body guard (`cb`, `cbb`):** Direct `Tab` expansion of any entry whose `text` contains `\n` requires the trigger to be the only non-whitespace text on its line (`linePrefix` is purely leading `[ \t]*` and `lineSuffix` is empty), preventing malformed mid-sentence or mid-table code fences.
- **AST & line-lexical exclusions:**
  1. `@codemirror/language` `syntaxTree(state).resolveInner(pos, -1)` checked across both trigger start and caret (`plugins/bob-emoji/src/030-emoji-model.js:681` pattern): veto ancestor node names matching `frontmatter`, `code`, `formatting-code`, `math`, `comment`, `url`, `link`, `tag`, or (when `skipTables` is on) `table`.
  2. Line-local lexical fallback (protects unparsed off-viewport regions or incomplete tokens): odd unescaped backticks before `triggerStart`; unclosed `[[…]]`, `((…))`, `[key:: val]`, `(key:: val)`, or `<!-- … -->`; token prefixed by Bob/Markdown sigils (`@`, `#`, `%`, `/`, `^`, `~`, `&`, `*`, `=`) or containing `/` or `://`.
  3. **Bank Month Row guard:** Refuse bank transaction, stub, and amount lines in `bank/YYYY-MM.md` (delegating to `bob-ledger-tools`'s `bankExpansionGuardTripped` when loaded, plus a standalone regex fallback).

### UTF-16 session state machine and Vim harmony

| Gesture / Event | Behavior |
|---|---|
| **Expand trigger (`Tab` or Picker)** | Single CodeMirror 6 dispatch (`changes`, initial `selection` covering stop 1 or `exit`, `setSessionEffect`, `scrollIntoView: true`, `userEvent: "input.complete"`, `isolateHistory.of("full")`). For multiline `text`, prefix continuation lines after `\n` with the trigger line's leading `[ \t]*` and shift every `stop.location`, `stop.length` (if spanning `\n`), and `exit_utf16` by `newlinesBefore * indent.length` (matching `snipstop-core/src/session.rs` byte-for-byte). |
| **`Tab` inside active session** | If caret is collapsed and ends at a valid prose-safe child trigger contained within the innermost session span, splice the child stops at `index + 1` up to `MAX_SESSION_DEPTH = 8` (refusing deeper nesting without dropping outer stops, improving on Capture's silent outermost eviction). Otherwise call `advanceForEditor()`: select the next stop, or if landing on trailing `$0` (`stopIndex === 0`), place caret at `exit`, clear the session, and consume `Tab`. |
| **`Shift-Tab` inside active session** | Retreat to `index - 1`, reselecting its current mapped span (preserving any user-edited text inside that stop) and consuming the key. At `index === 0`, stay at stop 1 and consume (`return true`) without outdenting. Outside a session, return `false`. |
| **`Esc` / `Ctrl+[`** | **Vim Insert mode:** return `false` so Vim transitions to Normal mode while the session stays alive ([`paused` visual state](#idle-hidden-status-bar-session-capsule), [1-char line-local left boundary grace](#figure-vim-left-boundary)). **Vim Normal mode** (no modal/suggest/pending operator) or **Vim mode disabled**: clear the session and remove decorations. |
| **Undo / Redo (`u` / `Cmd+Z`)** | One Undo step reverts the entire expansion back to the raw typed trigger and restores the pre-expansion session from a bounded 16-entry checkpoint ring (so undoing a nested child expansion restores the parent field cleanly); Redo restores text without resurrecting stale field cursors. |
| **Auto-clear & idle cost** | Leaving the outermost span `[outer.start, outer.end]`, multi-cursor creation, file switch, or external full-document replacement clears the session. When `session === null`, `StateField.update` returns `null` immediately (`O(1)`, zero `doc.toString()`, `Decoration.none` reused by reference, zero layout/selection listeners per `docs/develop/editor-performance.md`). |

### Cross-plugin runtime API

Following `docs/develop/plugin-apis.md`, `bob-snippets` exposes a frozen `app.plugins.plugins["bob-snippets"]?.api?.snippets` (`version: 1`) seam with `snapshot()`, `status()`, `resolveAt(text, caretUtf16, opts)`, `rankPicker(query)`, `openPicker(opts)`, `reload()`, and `onChange(fn)`, firing workspace event `bob-snippets:api-changed` on load/unload. Phase 1 requires zero edits to other plugins; Phase 2 can wire `bob-navigation-hotkeys`'s `proseField` controller (`189b-prose-field-controller.js`) in ~40 lines.

## Visual and interaction design

Beauty in an editorial Markdown vault means **zero layout shift, native theme harmony, and disappearing chrome**.

### In-editor tabstop choreography

`Decoration.mark` & zero-width `Decoration.widget`:

- **Active ranged/populated stop (`$1`):** Subtle warm-amber wash (`color-mix(in srgb, var(--color-orange, #d89a36) 16%, transparent)`) with a `1.5px solid var(--color-orange)` underline and `2px` radius — zero horizontal padding or font-metric shift. Native editor selection sits over default `${1:placeholder}` text so the first keystroke replaces it.
- **Upcoming stops (`$2`, `$3`, …):** Ranged defaults wear a `1px dotted var(--text-faint)` underline; empty stops render a zero-width `0px`-advance hairline tick (`::after`, warm amber at 45% opacity) showing exact landing spots without shifting a single character.
- **Exit stop (`$0`):** When `$0` differs from the last stop (e.g., past `?`, `` ` ``, or closing ```` ``` ````), a faint 25%-opacity hairline exit tick previews where the final `Tab` escapes.
- **Optional 180 ms expansion shimmer:** A soft background fade on newly expanded text (inspired by `bob-vim-yank-flash`, disabled automatically under `prefers-reduced-motion: reduce`).
- **Security invariant:** Never write placeholder glyphs or status text into document bytes; every hint is pure CM6 view decoration that vanishes the instant the session ends.

### Idle-hidden status-bar session capsule

- Completely absent (`display: none`) when no numbered tabstop session is active.
- Active: `⇥ 1/2 · send` (`tabular-nums`, amber `⇥`, muted canonical trigger, `aria-live="polite"` announcing `"Field 1 of 2"` on transitions). Nested: `⇥ 1/1 · cmd › 1/2 · keys`. Paused in Vim Normal mode: dimmed `⇥ 1/2 · Esc clear`. Clicking the capsule exits the session.

### Searchable Snippet Picker modal

**Activation (`Insert snippet…` / `Ctrl+G S`):** Command `bob-snippets:insert-snippet` (*Bob Snippets: Insert snippet…*) plus optional `Ctrl+G` → `S` leader (with a >250 ms delayed whisper hint `⌃G · S insert snippet · R reload catalog`, matching `bob-navigation-hotkeys`'s `Ctrl+W` prefix card). Companion commands: `expand-at-cursor`, `reload-catalog`, and `open-config`.

**Fixed 5-row list + multiline preview well (zero resize jitter, ~34rem max-width):**

- Groups canonical + capitalized alias onto one row, using Capture's deterministic 3-tier ranker (exact trigger → prefix trigger → case-insensitive body/description substring, alphabetical tie-break).
- Typing an uppercase query (`Fe`) auto-flips the row and preview to its exported capitalized alias (`For example`); `Shift+Enter` forces the capitalized variant even from a lowercase query.
- Rows show monospace trigger, secondary composed single-line summary (with `↵` glyph for multiline and quiet `picker only` pill when `direct_tab` is false), and right-aligned `⇥ N` field count.
- Below the 5 rows, a calm monospace **preview well** renders the full untruncated composed body as **plain DOM text nodes** (never `MarkdownRenderer`, preventing accidental embed/transclusion side effects) with warm-amber pill badges for `$1` / `${1:default}` and faint `$0`.

**Safe insertion:** Saves originating `{ view, filePath, docLength, selectionFrom, selectionTo, sessionSnapshot, catalogRevision }` on open. On `Enter`, `Tab`, or click, revalidates that the target note and range are still intact (replacing an explicit selection or inserting at the saved caret, respecting structural safety checks on fences/frontmatter while bypassing `direct_tab: false` and table-skip). If the underlying note changed while open, refuses cleanly with a quiet inline message rather than mutating the wrong offset. [The picker-destination decision diagram](#figure-picker-destination) traces the proposed validation order after selecting a picker-only trigger, checking note integrity, code fences, and frontmatter before editing the saved range or caret.

<div id="figure-picker-destination">

```mermaid
---
title: "When would the picker refuse to insert text?"
accTitle: "When would the picker refuse to insert text?"
accDescr: "Choosing h or x bypasses direct Tab restrictions. A changed note prevents insertion. Structural protections still apply before an explicit selection is replaced or text is inserted at the saved caret."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 250
---
flowchart TD
  PICK["`**Picker-only snippets**<br/>Choose h or x`"]
  TARGET{{"`**Note and range intact?**`"}}
  STRUCT{{"`**Fence or frontmatter?**`"}}
  SEL{{"`**Selection saved?**`"}}
  CHANGED["`**Refuse insertion**<br/>Show inline message`"]
  STOP["`**Protected text**<br/>Block insertion`"]
  REPLACE["`**Replace text**<br/>Use saved range`"]
  INSERT["`**Insert text**<br/>Use saved caret`"]
  PICK -.->|"Enter, Tab or click"| TARGET
  TARGET -.->|"No, note changed"| CHANGED
  TARGET -.->|"Yes"| STRUCT
  STRUCT -.->|"No"| SEL
  STRUCT -.->|"Yes"| STOP
  SEL -.->|"Yes"| REPLACE
  SEL -.->|"No"| INSERT
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class TARGET,STRUCT,SEL decision
  class PICK,REPLACE,INSERT outcome
  class CHANGED,STOP risk
  class TARGET,STRUCT,SEL,PICK,REPLACE,INSERT,CHANGED,STOP proposed
```

_Even picker-only snippets need a safe, unchanged destination before they can replace a selection or appear at the saved caret._

</div>

**Keyboard navigation and close compliance (`decisions:q-and-ctrl-bracket-mirror-esc`):** `Up`/`Down` and `Ctrl+N`/`Ctrl+P` navigate; `Ctrl+E` opens `snippets.yml`; `Esc` and `Ctrl+[` always cancel and restore editor focus and any prior session; `q` types normally in the search input and closes when focus leaves text controls (`q` is never bound to another action).

### Minimal Settings tab

`Settings → Bob Snippets`:

- Read-only status banner (`113 snippets · obsidian · a1b2c3d4`, skipped-entry count if any, `Reload` and `Open snippets.yml` buttons — never logs or displays raw bodies), `snipstop` executable path override, config path override, `Direct Tab mode` (`Follow snipstop config` / `Suffix & allowlist only` / `Picker only` / `Off`), `Local direct-Tab denylist` (comma-separated triggers), `Enable Ctrl+G S leader` (default On), `Skip direct Tab in Markdown tables` (default On), and `Show tabstop hints / expansion shimmer` toggles.

## Open questions and recommended defaults

Every design fork is resolved with a concrete default so `research.7a.plan` can proceed without ambiguity:

| Open Question | Recommended Default | Why |
|---|---|---|
| **Q1. Plugin packaging** | Standalone **[`bob-snippets`](#plugin-boundary-and-tab-precedence)** (`isDesktopOnly: true`) in `bob-plugins` | Avoids growing `bob-ledger-tools` (11.54 MB) or entangling its hotspot perf harness; matches `bob-emoji`, `bob-chips`, `bob-command-mode`, `bob-mail`. |
| **Q2. Upstream `snipstop` repo changes** | **None in v1** (use [`--scope obsidian`](#catalog-scope-and-strict-validation) + `check --strict --json` + `#{...}` quarantine) | Ships entirely within `bob-plugins` + config rollout today; add `--profile obsidian` upstream later only if Obsidian-specific `snippets.yml` policy is needed. |
| **Q3. Picker default shortcut** | **[`Ctrl+G` → `S`](#picker-shortcut-and-missing-cli-fallback)** two-key Scope leader enabled by default, with a **Settings toggle** (`enableCtrlGLeader: true`) | 100% muscle-memory parity with Bob Mac Capture (`Ctrl+G, S`), verified conflict-free across vault hotkeys/vimrc/plugins, Visual-mode excluded, 1-click disableable. |
| **Q4. Em-dash coexistence (`-` vs `--`)** | **Keep both in v1** (`bob-ledger-tools`: lone `-` → `— `; `bob-snippets`: `word--` → `word—`) | Zero parser overlap; preserves long-standing daily-note `-<Tab>` habit while unlocking Capture/TUI `word--<Tab>` prose dashes. |
| **Q5. English-word global triggers on `Tab`** | **Follow `snipstop` `direct_tab` by default** + 1-step Undo + empty `directTabDenylist` ready in Settings | Preserves full catalog parity on day 1 while giving an immediate local escape hatch for words like `as`, `can`, or `tab` if any bullet-indent friction appears. |
| **Q6. Nesting overflow at depth > 8** | **Refuse the 9th nested expansion cleanly** (keep current field & outer stops intact) | Safer in durable notes than Capture's silent eviction of the outermost unfinished fields (`cdx` safeguard). |
| **Q7. Missing CLI / failed reload behavior** | Missing CLI/file → silent `--` → `—` fallback (when Direct Tab is active); failed reload → **[keep last-good snapshot](#figure-catalog-failures)** + mark status `Stale` | Prevents transient half-saved YAML edits in `snippets.yml` from breaking `Tab` mid-sentence. |
| **Q8. Modal `<input>` / `<textarea>` prose fields** | **Defer to Phase 2**; ship frozen **[`api.snippets` v1](#cross-plugin-runtime-api)** in `bob-snippets` v1 | Keeps v1 tightly focused on CodeMirror 6 while making future `bob-navigation-hotkeys` `proseField` integration trivial. |

## Implementation and rollout blueprint

### Source fragment architecture

Keep every fragment in `plugins/bob-snippets/src/fragments.json` well below `bob-plugins`'s 1,000-line ceiling (`AGENTS.md`):

1. `010-load.js` — Defensive `obsidian`, `@codemirror/state`, `@codemirror/view`, `@codemirror/commands`, `@codemirror/language`, and desktop-guarded Node (`child_process`, `fs`, `os`, `path`) requires + constants.
2. `020-catalog-model.js` — Schema v1 & UTF-16 surrogate-safe bounds validator, `#{...}`/`#[...]` quarantine filter, `wordMap`/`suffixEntries`/`canonicalRows` builder, `--` → `—` fallback, and Capture-parity 3-tier Picker ranker.
3. `030-session.js` — Pure UTF-16 nested session engine (`expandRich` with depth-8 cap, `advanceForEditor`, `retreat`, `applyEdit` via raw intervals, continuation-line indentation math, 16-entry undo checkpoint ring).
4. `040-prose-guard.js` — Pure AST + line-lexical + word/suffix boundary + multiline standalone-line + table + Bank Month Row guard.
5. `050-store.js` — Executable & config resolver, paired `check --strict` + `export` async runner (file-stat race check, 5 s / 4 MiB bounds, monotonic generation counter), and parent-directory `fs.watch` (250 ms debounce).
6. `060-cm6-extension.js` — `snippetSessionField` (`StateField`), `Prec.high` `Tab` / `Shift-Tab` keymap, Vim Insert gate, Vim Normal `Esc`/`Ctrl+[` clear with 1-char stepback grace, `isolateHistory.of("full")` dispatch, and zero-shift tabstop decorations.
7. `070-status-pill.js` — Idle-hidden status-bar capsule (`⇥ k/N · trigger`, nested breadcrumb, paused Normal-mode state, polite ARIA announcements).
8. `080-picker-modal.js` — Fixed 5-row Snippet Picker modal with multiline text-node preview well, uppercase alias auto-flip & `Shift+Enter`, preimage-checked target insertion, `Ctrl+E` edit action, `decisions:q-and-ctrl-bracket-mirror-esc` close routing, and toggleable `Ctrl+G` → `S` Scope prefix.
9. `090-settings.js` — `PluginSettingTab` for catalog readout, path overrides, Direct Tab mode, local denylist, and UI toggles.
10. `100-plugin.js` & `110-exports.js` — `BobSnippetsPlugin` lifecycle, commands, frozen `api.snippets` v1, and CommonJS test exports.

### Verification gates and multi-repo rollout checklist

1. **Golden-vector & unit suite (`npm test`):**
   - Vendor `snipstop/fixtures/golden_vectors.json` into `bob-plugins/scripts/fixtures/snipstop-golden-vectors.json` and assert 100% parity across all UTF-16 expansion and session traces (emoji surrogate pairs `🧭`, ZWJ sequences `👩‍💻` / `👨‍👩‍👧‍👦`, `$2 / $1` non-monotonic visit order, trailing `$0` coalescing, nested push/retreat/advance, and indented multiline `cb`/`cbb`).
   - Unit-test Prose Guard positive/negative cases (frontmatter, inline/fenced code, math, comments, wikilinks `[[…]]`, block refs `((…))`, Dataview `[k:: v]`, Bob sigils, tables, `bank/YYYY-MM.md` transaction/stub/amount rows, `-` vs `word--` vs `--` vs `--3` vs `---`, and Unicode word neighbors) plus store reload races, broken YAML retention, and `#{project}` quarantine.
   - Unit-test CM6 integration alongside `bob-ledger-tools` (`Prec.highest` > `Prec.high`), verifying `se5`/`d0`/`ta`/`-` priority, [`d0<Tab>` remapping inside an open field](#figure-tab-inside-a-field), `${1:default}` non-empty selection `Tab` advancement, `cb` tabstop traversal *inside* newly inserted code fences, 1-step Undo/Redo checkpoint restoration, and `O(1)` idle `StateField.update` cost.
2. **Real headless Obsidian E2E (`xvfb-run` scratch vault, following `scripts/obsidian-copy-chips-e2e.cjs`):**
   - Verify Source & Live Preview with `vimMode: true` and `false`: `fe<Tab>`, `Fe<Tab>`, `word--<Tab>`, nested 2-field expansion, and `cb<Tab>` → language → `Tab` → body → `Tab` exit past closing fence.
   - Explicitly verify `@replit/codemirror-vim` behavior on ranged `${1:default}` selection in Insert mode (confirming typing replaces the default without slipping into Vim Visual mode; if CodeMirror-Vim treats a programmatic selection in Insert mode specially, normalize via select-mode or delete-on-first-char handling in the E2E gate before shipping).
   - Verify Insert `Esc` (session preserved across 1-char cursor stepback) → Normal `Esc` (session cleared), single `u` Undo, `[[` / `:` (`bob-emoji`) suggest popup priority, and `Ctrl+G S` Picker open/filter/uppercase flip/insert and `Esc` / `Ctrl+[` / `q` dismissal.
3. **Repository gates & multi-surface deployment:**
   - In **`bob-plugins`**: register unit scripts in `package.json`, add `bob-snippets` (`ceil(bytes * 1.05)`) to `scripts/plugin-bundle-budgets.json`, add `docs/bob-snippets.md`, `docs/index.md`, `docs/nav.yml`, and update `docs/develop/editor-performance.md` and `docs/develop/plugin-apis.md`; run `npm ci`, `npm run build`, `npm run docs:gen`, `npm test`, `npm run validate`, and `npm run docs:check`.
   - In **`chezmoi`** (`~/.local/share/chezmoi/home/dot_config/bob/config.yml` → `~/.config/bob/config.yml`): add `bob-snippets` under `plugins.sync` (`bob-cli/src/native/plugins/sync.rs:107` skips unconfigured plugin IDs) and apply via `chezmoi`.
   - In **`~/bob`**: add `.obsidian/plugins/bob-snippets/` to `~/bob/.gitignore` (preventing untracked bundle noise in vault git), deploy via `bob plugins sync`, and enable `"bob-snippets"` in `~/bob/.obsidian/community-plugins.json`.
   - Record the companion `decisions:` memory strand (`sase#^snipstop-decisions`, via `/sase_memory_write`) capturing Obsidian's warm `--scope obsidian` snapshot boundary, `Prec.high` below `bob-ledger-tools`, and zero-subprocess keystroke rule.

## References and evidence checked

### Report inputs

- **Target task:** `~/bob/bob.md#^snipstop-snippets-obsidian` (`bob__snipstop-snippets-obsidian`, depends on closed `dev#^snippy`; informs sibling `sase#^snipstop-decisions`)
- **Date:** 2026-12-19
- **Consolidated from:** `research.7a.cdx`, `research.7a.grk`, `research.7a.gem`, and lead verification across `bob-plugins`, `bob-mac-capture`, `snipstop`, `bob-cli`, and `~/bob`

### Evidence checked

- **Vault tasks & config:** `~/bob/bob.md#^snipstop-snippets-obsidian`, `~/bob/dev.md#^snippy`, `~/bob/sase.md#^snipstop-decisions`, `~/bob/.obsidian/{app.json,hotkeys.json,community-plugins.json}`, `~/bob/obsidian_vimrc.md`, `~/bob/.gitignore`, `~/.config/bob/config.yml` (`~/.local/share/chezmoi/home/dot_config/bob/config.yml`).
- **`bob-plugins`:** `AGENTS.md`, `package.json`, `scripts/plugin-bundle-budgets.json`, `scripts/test-plugin-bundle-budgets.cjs`, `scripts/test-plugin-background-cpu-performance.cjs`, `docs/develop/{editor-performance.md,plugin-apis.md}`, `plugins/bob-ledger-tools/src/{010-load-and-constants.js,030-snippets.js,170-plugin-lifecycle.js,241k-plugin-bank-actions.js,249za-plugin-gap-note-prompts.js,300-plugin-vim-and-snippets.js}`, `plugins/bob-emoji/src/030-emoji-model.js`, `plugins/bob-navigation-hotkeys/src/{189b-prose-field-controller.js,687-plugin-window-prefix.js}`.
- **`bob-mac-capture`:** `docs/{capture-panel.md,keyboard.md,settings.md}`, `Sources/CaptureCore/{CaptureSnippetSession.swift,CaptureSnippetProseGuard.swift,CaptureSnippetPickerRanker.swift,SnipstopModels.swift,SnipstopExecutableResolver.swift}`, `Sources/BobMacCapture/CaptureSnippetPickerView.swift`.
- **`snipstop` (`0.1.0`):** `crates/snipstop-core/src/{config.rs,export.rs,session.rs,variables.rs}`, `crates/snipstop/src/commands.rs`, `fixtures/golden_vectors.json`, `docs/{integrations.md,wire-contract.md,scopes-and-profiles.md}`.
- **`bob-cli` & decisions:** `src/native/plugins/sync.rs`, `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:q-and-ctrl-bracket-mirror-esc`, `glossary:capture-panel`.
