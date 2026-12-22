# Adding Snipstop Snippets from the Mac Capture Panel

> **Bead:** `bob-cli-13n` (`bob.md#^cap-panel-new-snippet`)  
> **Date:** 2026-12-22  
> **Researcher:** `gem`  
> **Scope:** `bob-mac-capture`, `snipstop`, `chezmoi`, `bob-plugins` (`bob-snippets`), `bob-cli`, and `sase` (prior art)

---

## 1. Executive Summary & Recommendation

**Verdict: Yes — this is a genuinely high-leverage feature, provided we design it specifically for a macOS non-activating panel rather than porting `sase`'s 4-screen TUI flow, and provided we decouple fast local `chezmoi apply` from asynchronous `git commit` + `push`.**

Snippets are born in the middle of typing — literally an hour before filing this task, Bryan added `cpan: "the capture panel"` (`chezmoi` commit `7d81beb6`). Because **Bob Mac Capture** is already Bryan's globally accessible, sub-60 ms non-activating `NSPanel` (`⌘\` / `⌃⇧⌘I`) and already embeds a `snipstop` client (`SnipstopCatalogStore`, `CaptureSnippetPickerView`, `⌃G, S`), adding snippet authoring there turns Capture into a **system-wide, zero-context-switch snippet creator** that converges Capture, Obsidian (`bob-snippets`), Neovim (`config/snipstop.lua`), and (via Git) SASE on remote machines (`athena`/`apollo`).

**Recommended Solution at a Glance:**

1. **UX — One Unified Inline Auxiliary Card (not a multi-step wizard):**
   - Opens in the existing auxiliary card slot directly below the capture editor (preserving your live draft, selection, caret, and undo stack untouched above it).
   - **Three zero-friction entry paths:**
     - `⌃G, T` (and `⌃G, ⌃T`) from the editor — exact muscle-memory twin of `sase`'s `Ctrl+G t`, sitting cleanly beside `⌃G, S` (*Insert snippet*) in the `⌃G` leader bar.
     - **Selection-to-Snippet:** highlight text in your draft → `⌃G, T` → Body is prefilled, Scope is smart-inferred, focus lands on Trigger → type trigger + `↩` (**2 chord keys + trigger + `↩`**).
     - **`⌃G, S` miss-to-create:** search in the existing Insert Snippet picker → on zero matches, press `↩` on `＋ New snippet "<query>"` (or press `⌘N` anytime) → morphs in place into the card with Trigger prefilled and focus on Body.
   - **Progressive disclosure:** Trigger + Body + live Scope pill (`Global` | `SASE`) + live Capability badge (`Capture ✓`) on screen by default; Description, Match Mode (`word`/`suffix`), Auto-Capitalize, and Direct Tab stay neatly tucked behind a collapsible `⌃O` Options drawer (because 95%+ of `snippets.yml` entries are plain `trigger: "body"` shorthand).
   - **Safe inline collision guard & fast edit:** typing an existing trigger dims `↩` and reveals `⚠ Already in global: "…" · ⌘E load to edit` with a compact inline before/after diff — zero modal hops.
2. **Architecture — `snipstop` is the Thin-Client Backend (`bob-cli` stays at 0 lines changed):**
   - Respects `decisions:mac-capture-is-a-thin-client` and `decisions:obsidian-snippets-use-warm-snipstop-snapshots`: **zero YAML editing in Swift** and **zero Snipstop/chezmoi coupling in `bob-cli`**.
   - Small, additive JSON upgrades to `snipstop add` handle validation, `# keep-sorted` atomic YAML 1.2 writes, SHA-256 optimistic concurrency (`--expected-digest`), scoped `chezmoi apply`, partial-apply reporting, and `--dry-run` preview metadata.
3. **Two-Phase Save & Sync Pipeline (Fast Local + Serialized Async Git):**
   - **Phase 1 (~80–150 ms, local-only, blocks card close):** `snipstop add --json` writes `~/.local/share/chezmoi/home/dot_config/snipstop/snippets.yml` and runs **scoped** `chezmoi apply ~/.config/snipstop/snippets.yml` under a **GUI-safe `PATH`** (fixing a critical LaunchServices `PATH` gap!). Capture immediately reloads both `capture` and `sase` snapshots; Obsidian and Neovim auto-reload via file watchers. The card closes immediately — the new snippet works on the **very next `Tab`**, even offline.
   - **Phase 2 (~0.5–3 s, non-blocking background actor):** A serialized `ChezmoiGitSyncActor` runs `git commit --only -m "chore: Add snippet <trigger>" -- home/dot_config/snipstop/snippets.yml` (never sweeping unrelated staged dotfiles!) and safely pushes to `origin` (`pull --rebase` only on a clean worktree, with guaranteed `rebase --abort` on conflict). Offline, dirty, or auth failures preserve the local commit cleanly and surface a calm notification + Retry button in Settings › Snippets.

---

## 2. Critique of the Plan & Proposed Requirement Adjustments

### 2.1 Honest Critique: What Is Great vs. What Would Go Wrong If Built Naively

**Why the core idea is strong:**
- **Matches the exact moment of need.** You discover missing snippets *while typing* — in Capture tasks, inside `%sase:` recipes, or in any macOS app. Jumping to a terminal, SSHing to `athena`, or opening `sase tui` just to add `cpan: "the capture panel"` breaks flow.
- **Capture already pays the integration cost.** `bob-mac-capture` already resolves `snipstop`, runs `SnipstopProcessClient`, watches `~/.config/snipstop/snippets.yml` via `FSEvents`, and owns the `⌃G` leader (`U` case toggle, `S` insert snippet).
- **One write updates four tools.** Because `snippets.yml` already has `settings.chezmoi: true`, writing once and running scoped `chezmoi apply ~/.config/snipstop/snippets.yml` updates Capture, Obsidian (`bob-snippets`), and Neovim (`config/snipstop.lua`) automatically without extra glue.

**Four traps in a naive reading of the brief:**
1. **Copying `sase`'s TUI wizard would ruin the Mac UX.** `sase` chains **five** sequential modals/panes (`gt` → Location Picker → Trigger Name Modal → Dedicated Snippet Pane → Save Confirm Modal → Post-Write Actions Modal) because SASE manages multiple config files (project `.snipstop.yml`, user `snippets.yml`, macro files) in a terminal split. Capture has **one** `snippets.yml` and **two** real scopes (`global` vs `sase`). A single unified card eliminates 3–4 screen transitions.
2. **Blocking on `git commit` + `git push` before closing would feel sluggish and brittle.** `chezmoi`'s remote is `git@github.com:bbugyi200/dotfiles.git` (SSH). On flaky Wi-Fi, wake from sleep, or an airplane, a synchronous push stalls the capture panel for 2–10+ seconds or fails and leaves the user wondering whether their snippet saved. Worse, if commit/push runs *before* `chezmoi apply` (as SASE's post-write modal orders them), a failed push blocks local application!
3. **LaunchServices GUI `PATH` breaks `snipstop`'s `chezmoi apply` today.** `SnipstopProcessClient.swift` currently passes raw `ProcessInfo.processInfo.environment` (`/usr/bin:/bin:/usr/sbin:/sbin`), while `snipstop-core/src/config.rs` calls bare `Command::new("chezmoi")`. Inside a `.app` bundle launched from Login Items, `chezmoi` in `/opt/homebrew/bin/chezmoi` is not on `PATH` and **every write would fail `chezmoi apply` with `ENOENT`** unless fixed.
4. **Naive `git add <file> && git commit` and `.githooks/pre-commit` hazards in `chezmoi`.**
   - `sase`'s `run_git_commit_push_sync` runs `git add -- <file>` then `git commit -m <msg>`, which accidentally sweeps any *other* files already staged in `~/.local/share/chezmoi` into the snippet commit! Using `git commit --only -- <rel_path>` prevents cross-contamination.
   - `chezmoi/.githooks/pre-commit` (configured by `chezmoi/scripts/setup-git-hooks.sh`) invokes `bd sync --flush-only` and `git add .beads/issues.jsonl`. If `bd` is present and unhealthy on the Mac, or modifies `.beads/issues.jsonl` during a `--only` commit, that legacy hook can reject snippet commits unexpectedly. This must be verified/handled explicitly during implementation.

### 2.2 Explicit Requirement Adjustments

| # | Original Requirement / Assumption | Proposed Adjustment | Justification |
|---|---|---|---|
| **A1** | "automatically commit and apply the chezmoi changes" (implies one synchronous step, commit before apply) | **Apply first (Phase 1, ~100 ms, local), then commit & push asynchronously in background (Phase 2).** | Snippet is live on the very next `Tab` even offline; Git/SSH latency never stalls the panel; push failure never blocks local availability. |
| **A2** | Mentions commit & apply, silent on `git push` | **Automatically push to `origin` after committing (default ON, toggleable in Settings › Snippets), with safe offline/dirty fallback.** | Without `push`, snippets created on the Mac never reach `athena`/`apollo` (where SASE runs). Safe fallback keeps the local commit and offers a Retry button instead of failing loudly or clobbering dirty dotfiles. |
| **A3** | "apply the chezmoi changes" (could imply full `chezmoi apply` / `chezmoi update`) | **Strictly scoped `chezmoi apply ~/.config/snipstop/snippets.yml`** (already built into `snipstop`). | Runs in ~40 ms, never touches unrelated in-progress dotfiles edits or slow `run_onchange_*` install scripts, and still triggers live watchers in Capture, Obsidian, and Neovim. |
| **A4** | Task filed under `bob-cli` (`bob-cli-13n`) | **Zero changes to `bob-cli`; make `snipstop` the thin-client backend and `bob-mac-capture` the UI + git sync client.** | Preserves `decisions:mac-capture-is-a-thin-client` and `decisions:obsidian-snippets-use-warm-snipstop-snapshots`. `bob-cli` currently has zero Snipstop/chezmoi dependencies and shouldn't gain them. |
| **A5** | "adding new snipstop snippets" (create-only) | **Include safe inline collision guard + `⌘E` load-to-edit (overwrite with diff), while deferring delete (`rm`) and rename (`mv`).** | Typing an already-defined trigger happens constantly. Blocking accidental overwrites and letting `⌘E` load the existing body reuses the exact same `snipstop add --force` plumbing and saves enormous friction without turning Capture into a full catalog manager. |
| **A6** | "very few keypresses" (open-ended) | **Add Selection-to-Snippet (`⌃G, T` with draft selection) + `⌃G, S` miss-to-create + `⌃↩` Save & insert.** | Cuts the two most common real-world workflows to **3 control keys + trigger** (selection extract) or **zero trigger retyping** (search miss). |
| **A7** | Scope selection unspecified | **Auto-infer `global` vs `sase` scope (overridable via `⌃S`), defaulting `sase` inside `%sase:` recipes or on SASE syntax/multiline.** | Matches Bryan's live `snippets.yml` (~110 `global`, ~18 `scopes.sase`, 0 other scopes) and prevents `unguarded_variable` errors or Capture-omitted multiline globals. |
| **A8** | Post-save panel lifecycle unspecified | **Mid-draft save returns focus to your draft (panel stays open); empty-draft save hides the panel and posts a macOS notification.** | Eliminates a wasted trailing `Esc` during global quick-add from other apps (`⌘\` → `⌃G, T` → save → right back to Slack/Chrome/Obsidian) while preserving flow during task/recipe drafting. |

---

## 3. Ground-Truth Context Across the Ecosystem

### 3.1 How `sase`'s Prompt Composer Handles Snippet Authoring (Context & Inspiration)

Inspecting `sase/docs/reference/tui/snippets.md`, `sase/src/sase/snippet/`, and `sase/src/sase/ace/tui/modals/` reveals a mature backend paired with a TUI-constrained multi-modal frontend:

- **What `sase` gets genuinely right (worth adopting):**
  1. **Smart scope inference (`sase/src/sase/snippet/scope.py`):** Infers `sase` if the body contains multiple lines, `#{...}` variables, Jinja (`{{`, `{%`, `{#`), SASE `%directives`, or `#macro` invocations (excluding `#[call]` snippet splices and `# Heading`); otherwise `global`. Explicit user overrides stay pinned (`infer_scope_unless_overridden`).
  2. **Plain-word capability badges (`snippet_scope_ux.py`):** Immediately tells the user where the snippet will work (`Capture ✓`, `Capture ✓ · 2 fields`, `Global · Capture skips multiple lines`, `SASE only`) before they save.
  3. **Live prefix neighbors & collision analysis (`snippet_name_modal.py`):** Lists nearby existing triggers in memory (zero disk I/O) and distinguishes fresh creation, same-scope overwrite, and cross-scope shadowing.
  4. **Optimistic concurrency via SHA-256 digest (`expected_digest`):** Refuses silent overwrites if `snippets.yml` changed on disk while authoring, offering reload vs explicit overwrite.
  5. **Immediate live publishing (`_publish_saved_snippet`):** The saved snippet is usable on the very next `Tab` without restarting the app.
  6. **Partial-apply separation (`source_saved` vs `chezmoi_applied`):** Never pretends a failed `chezmoi apply` means the YAML edit didn't happen; offers a targeted Retry Apply.

- **What to leave behind in the TUI (don't copy into Mac Capture):**
  1. **5-screen modal gauntlet:** Location Picker → Trigger Name Modal → Dedicated Snippet Pane → Save Confirm Modal → Post-Write Actions Modal. Necessary in a multi-repo terminal TUI; unnecessary ceremony in Mac Capture where there is only one `snippets.yml`.
  2. **Manual post-write confirmation modal (`PostWriteActionsModal`):** Bryan explicitly wants commit + apply to happen *automatically* from Capture, without an extra `[x] Commit & push / [x] Apply chezmoi` modal every time.
  3. **`git add <file> && git commit -m <msg>` (`post_write_operations.py`):** Sweeps unrelated staged changes in `~/.local/share/chezmoi` into the snippet commit, and runs commit/push *before* `chezmoi apply`.

### 3.2 What `snipstop` Already Provides — and the 4 Small Gaps to Close

`snipstop` (`crates/snipstop-core/src/yaml_edit.rs`, `config.rs`, `crates/snipstop/src/commands.rs`, `app.rs`) **already implements 85% of the backend**:

- `snipstop add <TRIGGER> [BODY]` (with `-` reading stdin so leading `-`, quotes, and newlines never collide with CLI flags) already supports `--scope`, `--match <word|suffix>`, `--no-capitalize`, `--description`, `--force`, `--dry-run`, `--expected-digest <SHA>`, and `--json`.
- **Comment & `# keep-sorted` preservation:** `yaml_edit.rs` inserts/replaces entries alphabetically using `keep_sorted_key`, preserves `# yaml-language-server` headers and `# keep-sorted start/end` markers, quotes YAML 1.1 booleans/numbers (`"n"`, `"--"`), and chooses shorthand strings vs `|-` literal blocks automatically.
- **Built-in chezmoi redirection:** When `settings.chezmoi: true` (already enabled in Bryan's `snippets.yml`), `resolve_write_target` automatically redirects writes to `~/.local/share/chezmoi/home/dot_config/snipstop/snippets.yml`, refuses `.tmpl` sources safely, writes atomically (`NamedTempFile` + `fsync` + `persist` + directory `fsync`), and runs scoped `chezmoi apply ~/.config/snipstop/snippets.yml`.
- **Exit codes:** `0` ok, `1` validation/duplicate/cycle/scope violation, `2` usage/I/O/config error, `3` SHA-256 digest conflict.

**Four concrete gaps found in `snipstop` today:**

| Gap | Exact Code Location | Impact on Mac Capture | Clean Additive Fix |
|---|---|---|---|
| **1. Bare `chezmoi` lookup** | `snipstop-core/src/config.rs:406` (`Command::new("chezmoi")`) | Fails with `ENOENT` under macOS LaunchServices `PATH` unless caller injects Homebrew/local paths. | Fix in **both**: pass GUI-safe `PATH` from Capture *and* probe standard locations (`/opt/homebrew/bin/chezmoi`, `/usr/local/bin/chezmoi`) in `snipstop` if bare lookup returns `NotFound`. |
| **2. Partial-apply failure loses structured state** | `snipstop-core/src/yaml_edit.rs:118`, `snipstop/src/app.rs:321` | If atomic write succeeds but `chezmoi apply` fails, `plan.apply()` returns `Err`, omitting `source_saved: true`, `write_path`, `apply_target`, and `written_digest` from `--json`. | Emit structured `source_saved`, `chezmoi_applied`, `apply_target`, and `apply_error` in `snipstop add --json` (exiting non-zero only if `source_saved` is false, or via a dedicated structured outcome). |
| **3. Missing `--direct-tab` CLI flag** | `snipstop/src/cli.rs:134`, `commands.rs:425` (`direct_tab: None`) | Cannot author 1-letter direct-Tab triggers (like Bryan's `n`/`q`/`r`/`s`/`w`) or opt an entry out of Capture direct Tab via CLI. | Add `--direct-tab <true\|false>` on `snipstop add`. |
| **4. `--dry-run --json` omits preview/profile metadata** | `snipstop/src/app.rs:301` | Capture cannot show authoritative `#[call]` expansion preview, stop count, `capture_eligible` / omission reason, non-blocking warnings (`missing_target`), or cross-scope existence without re-parsing YAML. | Add additive fields to `snipstop add --dry-run --json`: `apply_target`, `composed`, `stops_count`, `capture_eligible`, `capture_omission_reason`, `diagnostics`, and `existing` (if trigger exists in any scope). |

### 3.3 Current State of `bob-mac-capture`, `chezmoi`, and `bob-plugins`

- **`bob-mac-capture`:**
  - `SnipstopCatalogStore.swift` already runs `SnipstopProcessClient` (`export --profile capture --format json --offsets utf16`), lazily loads `--scope sase` on first `%sase:` recipe, watches `~/.config/snipstop/snippets.yml` via `FSEvents` (250 ms debounce), and keeps last-good snapshots on error.
  - **Important detail:** `SnipstopProcessClient` currently passes `ProcessInfo.processInfo.environment` directly instead of a GUI-safe `PATH` builder like `BobEnvironmentBuilder.swift`.
  - **Important detail:** Because `--profile capture` omits multiline globals (`cb`, `cbb`) and `--scope sase` loads lazily, the warm Capture snapshot does *not* initially know about multiline or `sase`-scoped triggers. Opening the New Snippet card should immediately paint from the warm snapshot (<16 ms) and fire one fast background `snipstop list --json` (~10 ms) to hydrate the full all-scopes collision index + `before_digest`.
  - `CaptureKeyCommandRouter.swift` already owns the `Ctrl-G` editor leader (`editorLeaderBindings`: `"u": .toggleLineCase`, `"s": .openSnippetPicker`), with footer `⌃G · U toggle line case · S insert snippet · esc cancel`. Neither `⌃G, T` nor `⌘N` is bound anywhere in Capture.
  - `CapturePanelView.swift` hosts compact frosted `.regularMaterial` cards with `.capturePanelWellHairline(cornerRadius: 8)` in the auxiliary region (e.g., `CaptureSnippetPickerView` at width 520 pt, `CanceledDraftStashPicker`, `SavedTemplateShelf`, `RelationCard`), keeping the capture editor mounted above at the fixed eye line.
- **`chezmoi`:**
  - `home/dot_config/snipstop/snippets.yml` has `version: 1`, `settings.capitalize_aliases: true`, `settings.chezmoi: true`, `settings.capture.tab_mode: all`, ~110 global snippets, and 18 `scopes.sase` snippets — all inside `# keep-sorted start/end` blocks.
  - Remote is `origin git@github.com:bbugyi200/dotfiles.git` (SSH; macOS uses `ControlMaster auto` + keepalives in `private_github.conf.tmpl`).
  - Commit convention seen in `7d81beb6`: `chore: Add snippet cpan`.
  - `home/.chezmoiscripts/run_onchange_after_export_snipstop_nvim.sh.tmpl` exports VS Code snippets on full `chezmoi apply`, **and** `home/dot_config/nvim/lua/config/snipstop.lua` independently watches `~/.config/snipstop/snippets.yml` via `libuv` (`watch_parent_dir`) plus checks `stat_is_newer` on `FocusGained` and startup — so scoped `chezmoi apply ~/.config/snipstop/snippets.yml` keeps Neovim fresh automatically!
- **`bob-plugins` (`bob-snippets`):**
  - `plugins/bob-snippets/src/050-store.js` runs `fs.watch` on `~/.config/snipstop`'s directory and reloads its `--scope obsidian` and `--scope sase` snapshots automatically whenever `chezmoi apply` updates `snippets.yml`.

### 3.4 Governing Decisions Audit

| Decision | How This Design Complies |
|---|---|
| `decisions:mac-capture-is-a-thin-client` | `bob-cli` stays untouched; `snipstop` is the sole semantic authority for snippet grammar, composition, validation, YAML editing, and `chezmoi apply`; Capture decodes additive JSON with `decodeIfPresent`. |
| `decisions:obsidian-snippets-use-warm-snipstop-snapshots` | Atomic write + scoped `chezmoi apply` ensures Obsidian's `fs.watch` never observes a half-written `snippets.yml`. |
| `decisions:capture-keystrokes-have-latency-budgets` | Zero subprocesses on hotkey or per keystroke in the card; local prefix search/syntax tinting runs in <1 ms; `snipstop add --dry-run` runs only on 150 ms settle on its own non-interfering lane; existing capture lanes have 0 ms regression. |
| `decisions:capture-sigils-say-where-what-how` | We explicitly reject inventing a `%snip` capture-grammar sigil, keeping capture syntax purely about vault destinations/tasks/notes. |
| `decisions:q-and-ctrl-bracket-mirror-esc` | `Esc` and `Ctrl-[` always close the New Snippet card; `q` types normally inside text fields (Trigger, Body, Description) and closes only when focus is outside text controls. |
| `decisions:idle-capture-shows-ledger-agenda` | Opening the card yields the auxiliary slot cleanly without moving the editor's fixed eye line; dismissing returns immediately to the cached idle agenda with zero blank frame. |

---

## 4. UX & Visual Design: Intuitive, Ultra-Fast, and Beautiful

### 4.1 Choosing the Right Surface: Inline Auxiliary Card vs. Alternatives

| Criterion | Capture Grammar (`%snip …`) | Full-Panel Mode (like `⌘E` Event Notes) | **Unified Inline Auxiliary Card (Recommended)** |
|---|---|---|---|
| Keeps live draft visible while authoring | Destroys/conflicts with draft | Hides draft (`.opacity(0)`) | **Draft stays visible right above at fixed eye line** |
| Handles `@`, `#`, `%`, `--`, `$1`, newlines cleanly | Broken (collides with Bob grammar) | Clean | **Clean dedicated fields** |
| Transition from `⌃G, S` Insert Snippet picker | Awkward | Abrupt full-panel swap | **Morphs in place in the exact same slot** |
| Respects `decisions:mac-capture-is-a-thin-client` | Violates (pollutes `bob-cli`) | Compliant | **Compliant** |
| Visual weight for a 1-line snippet | Minimal | Heavy for 10-char phrase | **Compact (~200 pt), grows smoothly for multiline** |

### 4.2 Entry Points & Keypress Budget

Every entry path converges on the same inline card (`CaptureNewSnippetCardView`), pre-seeding whatever context already exists:

1. **`⌃G, T` (and `⌃G, ⌃T`) from the capture editor:**
   - Directly mirrors `sase`'s `Ctrl+G t` / `Ctrl+G Ctrl+T` and extends Capture's existing `⌃G` leader footer:
     `⌃G · U toggle line case · S insert snippet · T new snippet · esc cancel`
   - Accepting both `T` and `⌃T` after `⌃G` avoids dropped chords if the user hasn't released Control yet.
   - **If text is selected in the capture editor:** pre-fills **Body** with the selection, smart-infers **Scope** (`sase` if selection is inside a `%sase:` recipe or contains SASE syntax/newlines, else `global`), and focuses **Trigger**.
   - **If no text is selected:** focuses **Trigger** (empty), defaulting Scope to `sase` if caret is inside a `%sase:` recipe else `global`.
2. **Seamless Promotion from `⌃G, S` (Insert Snippet Picker):**
   - **Zero-match creation:** When typing a query like `cpan` in `⌃G, S` yields 0 matches, replace the dead-end `"No matching snippets"` placeholder with an active primary row: `＋ New snippet "cpan"   ↩ create`. Pressing `↩` morphs the card in place into New Snippet with `Trigger = cpan` and **focus already in Body**.
   - **Anytime `⌘N` inside `⌃G, S`:** Morphs into New Snippet immediately (seeding Trigger if the filter query is a valid trigger token, else empty).
3. **App Menus (discoverability + mouse accessibility):**
   - `Edit → New Snippet…` (right beneath `Edit → Insert Snippet…`), and optional menu-bar item `New Snippet…` (opens Capture Panel directly into the New Snippet card while preserving any hidden draft).
4. **Optional single-chord fast path (see Open Decisions §7.4):**
   - `⌃G, T` is 2 keypresses with zero conflict and 100% `sase` parity. If Bryan also wants a 1-chord direct opener from the Capture editor (matching `⌘E` Event Notes and `⌘M` Meeting Notes), **`⌘N`** is completely unbound in Capture and can serve as an exact alias for `⌃G, T`!

**Keypress Budget Comparison (Adding `cpan` → `"the capture panel"`):**

| Workflow | Keystrokes | Sequence |
|---|---|---|
| **SASE TUI (`gt`)** | ~10 control keys + text | `gt` → `↩` (location) → `cpan` → `↩` (name) → `the capture panel` → `↩` (open confirm) → `↩` (confirm) → `↩` (commit/apply) |
| **Mac Capture — From scratch (empty draft)** | **4 control keys + text** | `⌃G` `T` → `cpan` → `Tab` (or `↩`) → `the capture panel` → `↩` *(panel auto-hides)* |
| **Mac Capture — From draft selection** | **3 control keys + trigger** | *(select phrase)* → `⌃G` `T` → `cpan` → `↩` *(caret restored)* |
| **Mac Capture — From `⌃G, S` search miss** | **4 control keys + body** | `⌃G` `S` → `cpan` → `↩` → `the capture panel` → `↩` *(trigger not retyped)* |
| **Mac Capture — Create & use immediately** | **4 control keys + text** | `⌃G` `T` → `cpan` → `Tab` → `the capture panel` → `⌃↩` *(saved & inserted at caret)* |

### 4.3 Visual Design & Card States

The card adopts Bob Mac Capture's macOS 26 material language: `.regularMaterial` well, `RoundedRectangle(cornerRadius: 8)`, `.capturePanelWellHairline(cornerRadius: 8)` (respecting Reduce Transparency and Increase Contrast), monospaced trigger/body wells matching `RefsRenameCardView` and `CaptureSnippetPickerView`, and `snipstop`'s semantic template tinting (**amber** `$1`/`${1:default}`/`$0`, **cyan** `#[call]`, **purple** `#{var}`).

#### State 1: Default Clean Card (New Snippet — 95% Case)

```text
╭────────────────────────────────────────────────────────────────────╮
│ ⇥ NEW SNIPPET                     [ Global | SASE ]    Capture ✓  │
├────────────────────────────────────────────────────────────────────┤
│ Trigger   [ cpan                                       ]   Cpan   │
│           similar: cmt · cout · coutt                              │
│                                                                    │
│ Body      ┌──────────────────────────────────────────────────────┐ │
│           │ the capture panel                                    │ │
│           └──────────────────────────────────────────────────────┘ │
│                                                                    │
│ ▸ Options  word · auto-cap · direct Tab                     ⌃O    │
├────────────────────────────────────────────────────────────────────┤
│ snippets.yml · chezmoi apply, commit & push                        │
│ ↩ Save   ⌃↩ Save & insert   ⌃S Scope   ⎋ Cancel                    │
╰────────────────────────────────────────────────────────────────────╯
```

- **Trailing alias chip (`Cpan`)** sits subtly inside the right edge of the Trigger well whenever auto-capitalization produces a distinct alias — teaching Snipstop's runtime alias magic without any extra text.
- **No redundant preview box for plain strings.** If Body is plain prose (`the capture panel`), showing `"Preview: the capture panel"` wastes vertical height. The live preview strip appears *only* when Body contains `#[call]` splices, `$N` tabstops, or diagnostics.

#### State 2: Composed / Parameterized SASE Snippet (Smart Scope Auto-Flip + Live Preview)

```text
╭────────────────────────────────────────────────────────────────────╮
│ ⇥ NEW SNIPPET                   [ Global | SASE • ]    SASE only  │
├────────────────────────────────────────────────────────────────────┤
│ Trigger   [ rev_epic                                   ] Rev_epic │
│           similar: repic · res · rs                                │
│                                                                    │
│ Body      ┌──────────────────────────────────────────────────────┐ │
│           │ Check #[epic] and summarize $1                       │ │
│           └──────────────────────────────────────────────────────┘ │
│           ↳ Check the #{project}-$1 epic bead and summarize $2    │
│             ⇥ 2 fields · auto-scoped to SASE (#[epic] uses #{…})  │
│                                                                    │
│ ▸ Options  word · auto-cap · direct Tab                     ⌃O    │
├────────────────────────────────────────────────────────────────────┤
│ snippets.yml · chezmoi apply, commit & push                        │
│ ↩ Save   ⌃↩ Save & insert   ⌃S Scope   ⎋ Cancel                    │
╰────────────────────────────────────────────────────────────────────╯
```

- Notice the quiet `•` auto indicator on `SASE •` and the 1-line composed preview returned by debounced `snipstop add --dry-run --json` (showing renumbered tabstops `$1`, `$2` and catching any `scope_violation`, `direct_cycle`, or `missing_target` before you press `↩`).

#### State 3: Collision Guard → Inline Edit (`⌘E`) with Compact Diff

```text
╭────────────────────────────────────────────────────────────────────╮
│ ⇥ EDIT SNIPPET (overwrite)        [ Global | SASE ]    Capture ✓  │
├────────────────────────────────────────────────────────────────────┤
│ Trigger   [ cpan                                       ]   Cpan   │
│           ⚠ Updating existing global snippet                       │
│                                                                    │
│ Body      ┌──────────────────────────────────────────────────────┐ │
│           │ the Mac capture panel                                │ │
│           └──────────────────────────────────────────────────────┘ │
│           - cpan: "the capture panel"                              │
│           + cpan: "the Mac capture panel"                          │
│                                                                    │
│ ▸ Options  word · auto-cap · direct Tab                     ⌃O    │
├────────────────────────────────────────────────────────────────────┤
│ snippets.yml · chezmoi apply, commit & push                        │
│ ↩ Update   ⌃↩ Update & insert   ⌃S Scope   ⎋ Cancel                │
╰────────────────────────────────────────────────────────────────────╯
```

- Before pressing `⌘E`, typing an already-defined trigger `cpan` shows `⚠ Already in global: "the capture panel"   [⌘E Load to edit]` and disables `↩` so you can never overwrite a snippet by accident. Pressing `⌘E` populates Body, flips the header to amber `EDIT SNIPPET`, unlocks `↩` as **Update** (`--force`), and renders a 2-line diff inline.

#### State 4: Expanded Options Drawer (`⌃O`) & `⌃G, S` Miss-to-Create

```text
▾ Options                                                       ⌃O
  Description  [ Em dash                                           ]
  Match        (● Word   ○ Suffix)    Auto-cap  [✓]    Direct Tab  [ Auto ▾ ]
```

```text
╭─ 🔍 cpan ────────────────────────────────────────────── 0 of 110 ─╮
│ ＋  New snippet "cpan"                                   ↩ create │
├───────────────────────────────────────────────────────────────────┤
│ ↩ create snippet · ⌘N new · esc cancel                            │
╰───────────────────────────────────────────────────────────────────╯
```

### 4.4 Keyboard Contract & Flow Diagram

| Key | In Trigger | In Body | In Description (`⌃O`) |
|---|---|---|---|
| `Return` | If Body is non-empty & valid → **Save**; if Body is empty → move focus to Body | **Save** (guarded on collision / invalid) | **Save** |
| `Ctrl-Return` | **Save & insert** at saved draft caret (when draft is active) | **Save & insert** at saved draft caret | **Save & insert** |
| `Shift-Return` / `Option-Return` | Consume | Insert literal newline (auto-grows up to 6 lines, flips Scope to `SASE` unless pinned) | Consume |
| `Tab` | Move focus to Body | Move focus to Trigger (or Description when `⌃O` open) | Move focus to Trigger |
| `Shift-Tab` | Move focus to Body (or Description) | Move focus to Trigger | Move focus to Body |
| `Ctrl-S` | Toggle Scope (`Global` ⇄ `SASE`, pins override) | Same | Same |
| `Ctrl-O` | Toggle Options drawer | Same | Same |
| `Cmd-E` | When trigger collides → load existing snippet for editing | Same | Same |
| `Esc` / `Ctrl-[` | Close card & restore editor focus/caret | Same | Same |
| `q` | Types `q` (text control exception per `decisions:q-and-ctrl-bracket-mirror-esc`) | Types `q` | Types `q` |

**Figure 1** summarizes how every entry point flows through the single inline card and returns cleanly to the caller.

```mermaid
---
title: "How do entry paths flow through the unified snippet card?"
accTitle: "UX entry and exit flows for adding a snippet in Capture Panel"
accDescr: "Three entry paths open the same inline card below the capture editor, pre-filling trigger or body when available; Return saves and either restores an active draft or hides an empty panel."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 14
    wrappingWidth: 220
---
flowchart TD
  E1["`**Ctrl-G, T (empty)**<br/>Focus Trigger`"]
  E2["`**Ctrl-G, T (selection)**<br/>Prefill Body · focus Trigger`"]
  E3["`**Ctrl-G, S miss / Cmd-N**<br/>Prefill Trigger · focus Body`"]

  CARD["`**Unified Inline Card**<br/>Neighbors · smart scope · Ctrl-O`"]
  COLL{{"`**Trigger exists?**`"}}
  GUARD["`**Collision Banner**<br/>Guarded · Cmd-E edits`"]
  SAVE["`**Save (Return / Ctrl-Return)**<br/>Write, apply & reload`"]
  DRAFT{{"`**Draft non-empty?**`"}}
  RET["`**Return to Draft**<br/>Restore caret · Ctrl-Return inserts`"]
  HIDE["`**Hide Panel**<br/>Post macOS confirmation`"]

  E1 --> CARD
  E2 --> CARD
  E3 --> CARD
  CARD ==> COLL
  COLL -.->|Yes| GUARD
  GUARD -.->|"Cmd-E + Return"| SAVE
  COLL -->|No| SAVE
  SAVE --> DRAFT
  DRAFT -->|Yes| RET
  DRAFT -->|No| HIDE

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24

  class E1,E2,E3,CARD focus
  class COLL,DRAFT,GUARD decision
  class SAVE,RET,HIDE outcome
```
*Caption: Every entry path — `Ctrl-G, T`, draft selection extract, `Ctrl-G, S` picker miss, or existing-trigger edit — converges on one inline card below the capture editor, saving in one `Return` and either restoring an active draft or hiding cleanly when the draft was empty. (Rendered with `@mermaid-js/mermaid-cli@12.0.0`: 760.6 × 1122 px, 79.6% PDF fit.)*

---

## 5. System Architecture & Reliability Engineering

### 5.1 Two-Phase Save & Chezmoi Sync Pipeline

Splitting local persistence from remote Git synchronization gives **instant local usability (~100 ms)** and **zero-stall, zero-data-loss remote convergence**. **Figure 2** shows the exact handoffs across `bob-mac-capture`, `snipstop`, local file watchers, and `chezmoi`'s Git repository.

```mermaid
---
title: "How do local apply and async chezmoi git sync decouple?"
accTitle: "Two-phase snippet save and chezmoi sync sequence"
accDescr: "Bob Mac Capture calls snipstop add locally to validate, update the chezmoi source, and apply snippets.yml so Capture, Obsidian, and Neovim converge immediately; an async actor then commits only snippets.yml and pushes safely."
---
sequenceDiagram
  autonumber
  participant CAP as Mac Capture
  participant SNIP as snipstop CLI
  participant GIT as Chezmoi Git

  rect rgb(232, 241, 251)
    Note over CAP,SNIP: Phase 1 — Local write & apply
    CAP->>SNIP: snipstop add --json<br/>(GUI-safe PATH + digest)
    SNIP->>SNIP: Validate, keep-sorted write<br/>& scoped chezmoi apply
    SNIP-->>CAP: ok, write_path, digest
    Note over CAP,SNIP: Capture, Obsidian & Neovim<br/>reload immediately
  end

  rect rgb(255, 247, 230)
    Note over CAP,GIT: Phase 2 — Serialized async sync (0.5–3 s)
    CAP-->>GIT: Enqueue commit + push
    GIT->>GIT: git commit --only<br/>-- snippets.yml
    alt Clean tree & online
      GIT->>GIT: git push (rebase if behind)
      GIT-->>CAP: Synced
    else Offline, dirty, or conflict
      GIT-->>CAP: Keep commit · Retry
    end
  end
```
*Caption: `snipstop` owns validation, atomic `# keep-sorted` YAML writing, and scoped `chezmoi apply` on a fast ~100 ms local path so Capture, Obsidian, and Neovim converge immediately, while a serialized background actor commits only `snippets.yml` and pushes safely without blocking typing. (Rendered with `@mermaid-js/mermaid-cli@12.0.0`: 798.5 × 1050 px, 81.8% PDF fit.)*

### 5.2 Exact `snipstop` Contract & Compatibility

**Phase 1 invocation (stdin body avoids all flag-escaping hazards):**

```bash
snipstop add <TRIGGER> - --json \
  --expected-digest <BEFORE_SHA256> \
  [--scope sase] \
  [--match suffix] \
  [--no-capitalize] \
  [--direct-tab true|false] \
  [--description "..."] \
  [--force]
```

**Recommended additive fields on `snipstop add --json` (compatible with `decodeIfPresent`):**

```json
{
  "ok": true,
  "command": "add",
  "dry_run": false,
  "trigger": "cpan",
  "scope": "global",
  "read_path": "/Users/bbugyi/.config/snipstop/snippets.yml",
  "write_path": "/Users/bbugyi/.local/share/chezmoi/home/dot_config/snipstop/snippets.yml",
  "apply_target": "/Users/bbugyi/.config/snipstop/snippets.yml",
  "via_chezmoi": true,
  "before_digest": "a1b2c3...",
  "after_digest": "d4e5f6...",
  "written_digest": "d4e5f6...",
  "source_saved": true,
  "chezmoi_applied": true,
  "apply_error": null,
  "composed": "the capture panel",
  "stops_count": 0,
  "capture_eligible": true,
  "capture_omission_reason": null,
  "diagnostics": [],
  "diff": "..."
}
```

- **Backward compatibility:** Current `snipstop` already supports `add <TRIGGER> - --json --expected-digest --dry-run --force --scope --match --no-capitalize --description`. `bob-mac-capture` decodes every newly added field with `decodeIfPresent` and omits `--direct-tab` unless the user explicitly overrides it from `Auto` (and retries or shows an upgrade hint if an older `snipstop` rejects `--direct-tab`).
- **Eager local reload:** Immediately after Phase 1 returns `source_saved && (chezmoi_applied || !via_chezmoi)`, `SnipstopCatalogStore.refresh(reason: "snippet added")` runs without waiting for `FSEvents`' 250 ms debounce, refreshing *both* the `capture` profile snapshot and (if already loaded or if the new snippet is `sase`-scoped) the `sase` scope snapshot.

### 5.3 GUI-Safe Environment & Safe Chezmoi Git Sync (`ChezmoiGitSyncActor`)

Building a dedicated `SnipstopEnvironmentBuilder` (mirroring `CaptureCore/BobEnvironment.swift` and `bob-cli/src/native/ob.rs`) eliminates the three classic macOS GUI subprocess bugs:

1. **GUI-safe `PATH`:** Prepends `/usr/bin:/bin:/usr/sbin:/sbin:/opt/homebrew/bin:/usr/local/bin:~/.local/bin:~/.cargo/bin:~/bin` plus `/etc/paths` and `/etc/paths.d/*` (zero login shell!), and preserves `SNIPSTOP_CONFIG`, `XDG_CONFIG_HOME`, `SSH_AUTH_SOCK`, and `GIT_SSH_COMMAND`.
2. **Non-interactive Git/SSH guards:** Injects `GIT_TERMINAL_PROMPT=0` and (if unset) `GIT_SSH_COMMAND="ssh -o BatchMode=yes -o ConnectTimeout=10"`, plus `-c maintenance.autoDetach=false -c gc.autoDetach=false` on every `git` call so background GC never holds `HEAD.lock` (matching `bob-cli/src/native/ob.rs`).
3. **Serialized FIFO Actor (`ChezmoiGitSyncActor`):** Adding two snippets back-to-back queues them cleanly so two Git processes never collide on `.git/index.lock`.

**Exact Phase 2 Git sequence (only when `via_chezmoi == true`):**
1. Resolve `gitRoot` via `git -C <parent(write_path)> rev-parse --show-toplevel` and compute `relPath`. Abort safely (non-fatal) if not inside a Git worktree.
2. Check `git -C <gitRoot> status --porcelain -- <relPath>`. If empty (no-op edit), finish cleanly.
3. **Scoped commit:**
   - Verify trackedness (`git ls-files --error-unmatch -- <relPath>`). If untracked (rare first-time init), run `git add -- <relPath>` first.
   - Run `git -C <gitRoot> commit --only -m "chore: Add snippet <trigger>" -- <relPath>` (or `chore: Update snippet <trigger>` on overwrite).
   - Bounded retry (3 attempts, 200 ms backoff) only if stderr reports transient `.git/index.lock` contention — never blindly unlink a live lock!
   - **Pre-commit hook audit note:** Before shipping, verify `chezmoi/.githooks/pre-commit` (`bd sync --flush-only`) on the Mac. Because `chezmoi` has migrated to SASE beads rather than legacy `bd`, either verify `pre-commit` exits 0 cleanly under `commit --only` or retire/guard the obsolete `bd` hook in `chezmoi`.
4. **Safe push (when Settings › Snippets › *Auto-push chezmoi* is ON, default ON):**
   - Run `git -C <gitRoot> push` (15 s timeout).
   - If rejected as non-fast-forward:
     - Check `git -C <gitRoot> status --porcelain`.
     - If **completely clean**: run `git -C <gitRoot> pull --rebase`. If clean, retry `git push`. If rebase fails/conflicts, immediately run `git -C <gitRoot> rebase --abort` so `~/.local/share/chezmoi` is never left wedged!
     - If **dirty** (other uncommitted dotfiles): do **not** run `pull --rebase` or `--autostash`. Keep the local commit safely on `master` and report a calm warning.

### 5.4 Failure-Mode & Recovery Matrix

| Failure Mode | What Happens | User-Visible Feedback | Data Safety |
|---|---|---|---|
| `snipstop` binary missing or override invalid | `⌃G, T` reports calm inline banner; `Save` disabled | `"Install snipstop or set its path in Settings › Snippets"` | No write attempted |
| Invalid trigger / cycle / `scope_violation` / `unguarded_variable` | Phase 1 exits `1` (or caught on `--dry-run`) | Exact `snipstop` diagnostic shown inline in red; card stays open for correction | Zero bytes written |
| Concurrent edit on disk (`snippets.yml` changed externally) | `snipstop add --expected-digest` exits `3` | Inline amber conflict banner showing disk value + **`Reload & compare`** / **`Overwrite`** | No blind overwrite |
| `.tmpl` backed chezmoi file | `snipstop` refuses with `ChezmoiTemplateUnsupported` | Clear inline error naming `.tmpl` refusal | Source untouched |
| Source written, `chezmoi apply` fails | `source_saved: true`, `chezmoi_applied: false` | Card stays open with amber banner + **`Retry Apply`** button | Source saved cleanly |
| `git commit` fails (e.g., hook error) | Phase 1 already succeeded & applied locally | Non-blocking macOS notification + Settings › Snippets `Sync` row (`Retry Sync`) | Snippet works locally |
| Offline / SSH timeout / auth failure during `git push` | Local commit stays intact on `master` | Calm notification (`Saved 'cpan' · committed locally, push pending`) + **Push Pending** in Settings | Committed & live locally |
| Remote ahead + dirty `~/.local/share/chezmoi` | Rebase skipped safely; no `--autostash` gamble | Notification (`Committed locally · push skipped: uncommitted chezmoi changes`) | Unrelated dotfiles untouched |
| Remote ahead + rebase conflict | `git rebase --abort` runs automatically | Notification (`Committed locally · rebase conflict on remote`) | Repo left clean on local commit |
| App quits while Phase 2 push is in flight | Local write + apply already finished; cancel push cleanly on terminate | Next sync or manual `git push` catches up | Zero corruption |

### 5.5 Latency Budget Accounting (`decisions:capture-keystrokes-have-latency-budgets`)

| Operation | Lane | Target Budget | Mechanism |
|---|---|---|---|
| `⌃G, T` open card | Main actor (sync) | **≤ 16 ms** | Pure SwiftUI view mount from warm `SnipstopCatalogStore`; background `snipstop list --json` hydrates full-scope index off-main (~10 ms). |
| Typing in Trigger / Body | Main actor (sync) | **≤ 4 ms** | Pure local regex syntax tinting, scope inference, and prefix neighbor lookup over ~130 in-memory entries. Zero subprocesses per keystroke. |
| Authoritative validation / `#[call]` preview | Dedicated `snippet-dry-run` latest-wins lane | **≤ 50 ms** (after 150 ms settle) | Fires only when Trigger+Body are non-empty and contain `#[` or on collision; never contends with `bob` capture lanes. |
| Save (Phase 1: write + scoped `chezmoi apply`) | Dedicated `snippet-write` lane | **≤ 200 ms** | Atomic local file write (~5 ms) + scoped `chezmoi apply` (~40–80 ms) + warm catalog refresh (~10 ms). |
| Sync (Phase 2: `git commit` + `push`) | Background `ChezmoiGitSyncActor` | **0 ms UI stall** | Runs completely after card dismissal. |
| Existing Capture keystroke lanes | Unchanged | **0% regression** | No new work on `capture-parse`, `capture-complete`, `capture-rewrite`, or `capture --dry-run`. |

---

## 6. Alternatives Considered

| Approach | Summary | Verdict & Why |
|---|---|---|
| **1. Unified Inline Card + `snipstop` Backend + Async Git Actor (Recommended)** | Single inline card in Capture's auxiliary slot, `snipstop add --json` for write+apply, background `ChezmoiGitSyncActor` for `commit --only` + safe `push`. | **Best balance** of speed (3–4 control keys), beauty, zero-duplication thin-client architecture, and offline/dirty-tree resilience. |
| **2. Port `sase`'s 4-Modal Flow into Capture** | Location picker → Trigger modal → Body sheet → Diff confirm → Post-write commit/apply modal. | **Rejected.** Solves multi-repo TUI problems that don't exist in Capture; adds 6+ unnecessary keypresses to every save. |
| **3. Capture Grammar Directive (`%snip trigger body`) via `bob-cli`** | Extend `bob capture` grammar to write snippets and run chezmoi. | **Rejected.** Violates `decisions:mac-capture-is-a-thin-client` and `decisions:capture-sigils-say-where-what-how`; destroys active drafts; cannot cleanly author bodies containing `@`, `#`, `%`, or newlines. |
| **4. Put `git commit` + `git push` Directly Inside `snipstop add`** | Add `--commit --push` flags to `snipstop` so every CLI consumer runs Git inside `snipstop`. | **Not recommended for v1.** Conflates a public standalone snippet engine with personal dotfiles VCS policy, couples local apply latency to SSH push latency unless split into two commands anyway, and loses Capture-native retry/notification UX. *(Reopenable if `bob-snippets` in Obsidian later wants identical auto-commit/push — at that point extract a tiny `snipstop sync` helper or shared script.)* |

---

## 7. Recommended Solution & Implementation Roadmap

### 7.1 Concrete Phased Plan

#### Phase 1 — `snipstop` Additive CLI & Reliability Hardening (`snipstop` repo)
1. **Chezmoi binary fallback (`snipstop-core/src/config.rs`):** If `Command::new("chezmoi")` returns `NotFound`, probe `/opt/homebrew/bin/chezmoi`, `/usr/local/bin/chezmoi`, and `~/bin/chezmoi` before failing.
2. **Structured partial-apply outcome (`yaml_edit.rs`, `app.rs`):** Split atomic file write from `run_chezmoi_apply` in `apply_plan` so `--json` always reports `source_saved`, `chezmoi_applied`, `apply_target`, `written_digest`, and `apply_error` instead of collapsing a post-write apply failure into a generic exit-2 error.
3. **Add `--direct-tab <true|false>` to `snipstop add` (`cli.rs`, `commands.rs`)** and wire it into `SnippetDetails.direct_tab`.
4. **Enrich `snipstop add --dry-run --json`:** Return `composed`, `stops_count`, `capture_eligible`, `capture_omission_reason`, `diagnostics`, and `existing` (trigger presence across scopes).
5. **Tests & docs:** Golden JSON tests in `crates/snipstop/tests/cli.rs`, regenerate `docs/cli-reference.md` (`just docs-check`), and update the installed `snipstop` binary on the Mac.

#### Phase 2 — `CaptureCore` Backend, Environment & Git Sync (`bob-mac-capture` repo)
1. **`SnipstopEnvironmentBuilder`:** Build a GUI-safe environment (reusing `BobEnvironmentBuilder`'s `PATH` + `/etc/paths*` logic while preserving `SNIPSTOP_CONFIG`, `XDG_CONFIG_HOME`, `SSH_AUTH_SOCK`, `GIT_SSH_COMMAND`) and wire it into `SnipstopProcessClient` and the new mutation client.
2. **`SnipstopMutationClient` (`CaptureCore`):**
   - `listAllSnippets()` (`snipstop list --json` + `doctor --json` digest/chezmoi status) for full-scope collision checks.
   - `dryRunAdd(...)` and `add(...)` invoking `snipstop add <trigger> - --json --expected-digest <sha>` with body piped over stdin.
   - Decodes all new fields with `decodeIfPresent` for graceful compatibility with older `snipstop`.
3. **`CaptureNewSnippetSession` (portable state machine in `CaptureCore`):**
   - Pure Swift trigger validation, local prefix-neighbor search, smart scope inference (`inferScope` matching `sase/src/sase/snippet/scope.py` + recipe-caret context), capability badge derivation, template syntax token spans (amber `$N`, cyan `#[call]`, purple `#{var}`), collision & `⌘E` edit-mode state, and `before_digest` conflict recovery.
   - Exhaustive unit tests running under `just portable-check` on Linux!
4. **`ChezmoiGitSyncActor` (`CaptureCore`):**
   - Serialized FIFO background actor executing scoped `git commit --only -- <rel_path>`, clean-worktree-only `pull --rebase` (with guaranteed `rebase --abort`), non-interactive `git push`, bounded `index.lock` retry, and typed sync status (`synced`, `committedPushPending`, `commitFailed`) with manual `retrySync()`.
   - Unit tests against temporary local + bare Git repositories (dirty worktree, unrelated staged file, remote ahead clean, remote ahead dirty, conflict abort, offline push failure)!

#### Phase 3 — Mac Capture Panel UI, Wiring & Visual Polish (`bob-mac-capture` repo)
1. **`CaptureNewSnippetCardView` (`BobMacCapture`):**
   - Unified inline frosted card in the auxiliary slot (`CapturePanelView.swift`), height-measured cleanly without shifting the editor eye line.
   - Body `NSTextView` wrapper with live amber/cyan/purple syntax tinting, auto-growing 2–6 lines, native undo, and IME safety.
   - Header Scope segmented toggle (`⌃S`), live Capability capsule, Trigger well with trailing Capitalized Alias chip, inline collision/edit diff banner (`⌘E`), conditional live composed preview strip, and collapsible Options drawer (`⌃O`).
   - Full VoiceOver labels/hints, Increase Contrast hairlines, Reduce Transparency support, and render fixtures (light + dark, default + collision/edit + SASE composed states).
2. **Keyboard Routing & Entry Points (`CaptureKeyCommandRouter.swift`, `CapturePanelController.swift`, `CapturePanelModel.swift`):**
   - Add `"t": .openNewSnippetComposer` (and `⌃T` while leader armed) to `Ctrl-G` leader; update `editorLeaderStatusHint` to `⌃G · U toggle line case · S insert snippet · T new snippet · esc cancel`.
   - Selection-to-Snippet prefill when `editor.selectedRange().length > 0`.
   - Update `CaptureSnippetPickerView` (`⌃G, S`) with zero-match `＋ New snippet "<query>"` row and `⌘N` morph-in-place.
   - Wire `⌃↩` (*Save & insert*) reusing `acceptSnippetPickerEntry` (so `$1` tabstops become live immediately in the draft!).
   - Wire `Esc` / `Ctrl-[` and `q` text-control exception per `decisions:q-and-ctrl-bracket-mirror-esc`.
   - Add `Edit → New Snippet…` menu item and empty-draft auto-hide + macOS `UNUserNotificationCenter` toast.
3. **Settings › Snippets & Diagnostics:**
   - Add **Auto-commit & push chezmoi** toggle (default ON), **Last sync** metadata row (never exposing trigger/body text), and conditional **Retry Sync** button when a background push is pending.
4. **Verification:**
   - `just portable-check` + Mac scratch typecheck + `Scripts/macos-ci-check` before landing + `Scripts/macos-ci-check --landed` after push.
   - Verify `chezmoi/.githooks/pre-commit` behavior on Mac (retire or guard legacy `bd` check if it interferes with `git commit --only`).

### 7.2 Three Quick Decisions for Bryan to Confirm

1. **Direct single-chord shortcut alongside `⌃G, T`?** Should `⌘N` inside the Capture editor also open the New Snippet card directly (1 chord, matching `⌘E` Event Notes and `⌘M` Meeting Notes), or should `⌃G, T` (plus `⌘N` inside `⌃G, S`) be the sole keyboard entry? *(Recommendation: bind both `⌃G, T` and `⌘N` — zero conflict, fastest possible empty-draft flow, and preserves `sase` muscle memory.)*
2. **Commit message trailer:** Match SASE's `chore: Add snippet <trigger>\n\nSASE_TYPE=snippet` or keep plain `chore: Add snippet <trigger>`? *(Recommendation: plain `chore: Add snippet <trigger>` — clean Conventional Commit without attributing a Capture edit to SASE.)*
3. **Empty-draft post-save behavior:** Auto-hide the panel with a macOS notification (recommended for zero-trailing-`Esc` system-wide quick-add), or stay open on the idle agenda with a transient banner?
