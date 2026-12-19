# Snipstop snippets in Obsidian

Research for `^snipstop-snippets-obsidian` (`bob__snipstop-snippets-obsidian`).
Written 2026-12-19 by researcher grk.

**Verdict.** Ship it. The catalog, the wire format, and the two polished hosts
already exist, and the vault is the surface where those snippets are still
missing. The one-line brief — "work just like the capture panel or the SASE
TUI" — is the right instinct and the wrong spec if it is implemented
literally. Obsidian should take Capture's keyboard, prose guard, and warm
snapshot, take the TUI's multiline bodies and field selection, and leave
SASE-only scope, prompt variables, and in-place authoring where they are.

## What the task actually says

The in-progress task in `~/bob/bob.md` is:

> Add support for snipstop snippets to Obsidian!

It depends on `dev#^snippy`, which closed on 2026-12-19 after the engine
landed as the public `snipstop` tool. The only behavior note, added
2026-12-19 08:44, is that the snippets should work just like they do in the
capture panel or in SASE's TUI. There is no keymap, no catalog filter, no
statement about the Tab key Obsidian already uses, and no visual spec. A
sibling task, `sase#^snipstop-decisions`, asks for a decision strand in
bob-cli and another in SASE once the engine exists. This report is the
design that strand should record on the bob-cli side.

## The idea is sound

On this machine the live catalog (`~/.config/snipstop/snippets.yml`, read
2026-12-19 through `snipstop list --json`) holds 113 entries. All of them
are global. Forty-four carry `$` placeholders. Two are multiline (`cb` and
`cbb`, both short fenced-code templates). None use `#{variables}` or
`#[calls]`. Two are single-letter (`h` → `http://`, `x` → `macro`).

Those triggers are already muscle memory in two places:

- Bob Mac Capture expands a warm `snipstop export --profile capture` snapshot
  on Tab, walks numbered fields, and offers a 5-row Insert Snippet card
  (`docs/capture-panel.md` § Snippets, `docs/keyboard.md`).
- The SASE prompt composer expands the same catalog on Tab, selects
  `${N:default}` text, nests a trigger typed inside a field, and indents
  continuation lines (`docs/reference/tui/snippets.md`).

Obsidian is where the notes, task bodies, and prompt drafts are written.
Typing `fe` or `adj` there today inserts the letters. That is the gap.
`dev#^snippy` removed the reason to wait: composition, tabstops, UTF-16
offsets, and the Capture JSON document are a library plus a CLI, not a
feature trapped inside one app.

A second snippet engine inside the vault would be the wrong way to close
the gap. `decisions:mac-capture-is-a-thin-client` keeps capture grammar in
bob-cli and leaves the Mac app to present JSON. Snippet expansion is the
same shape of problem with a different engine: `snipstop-core` composes the
catalog once, and each host applies a snapshot. Capture already refused
in-process Rust for this catalog and reads the export instead
(`snipstop` `docs/integrations.md`). Obsidian, a JavaScript plugin, should
do the same.

## Where a literal reading goes wrong

"Just like the capture panel or the TUI" names two hosts that disagree.

| | Capture panel | SASE TUI | What Obsidian should do |
| --- | --- | --- | --- |
| Catalog | `--profile capture`: global plus `scopes.capture`. Drops multiline and any entry with required variables. 111 of 113 current entries survive; `cb` and `cbb` are the omissions. | Global plus `scopes.sase`, including multiline and `#{project}`. | A new `obsidian` profile: global plus `scopes.obsidian`, multiline kept, `scopes.sase` excluded, unresolved variables omitted. |
| Tab | Prose-guarded direct Tab. Single-letter word triggers stay off unless allowlisted. Nested triggers inside a field win, depth 8. | A trigger at the caret always beats field advance. Nesting, then the outer field. | The same trigger-beats-advance rule, after the vault's own ledger triggers. |
| Fields | `⇥ k/N` capsule while numbered fields remain. Escape keeps the session. | The default text is selected. Shift-Tab retreats. | Select the placeholder. Show `⇥ k/N` in the status bar. Leave Escape alone. |
| `--` | `wait--` becomes `wait—`. Bare `--`, `--3`, `---`, and a line that is only `--` plus digits stay ASCII, because those are Pomodoro shifts. | Suffix `--` completes after word characters. | Port Capture's suffix guard. It already protects thematic breaks and frontmatter fences. |
| Authoring | None. The CLI and the TUI write `snippets.yml`. | `gT`, the save-location picker, and `sase snippet add`. | None in this slice. |
| Failure | Missing `snipstop` serves a silent `--` → `—` fallback. A bad export keeps the last good catalog. Status is a count and a short revision, never a body. | The composer warns on an unresolved `#{project}`. | Capture's failure policy. |

Two further facts about *this* vault make a straight port unsafe.

**Tab is already taken.** `bob-ledger-tools` registers Tab at
`Prec.highest` (`src/170-plugin-lifecycle.js`) and expands, in order of
`TRIGGER_RE` in `src/010-load-and-constants.js`:

- `se<X>` Pomodoro starts, including the event-run and off-clock rules
- `dN`, `DN`, `tN`, `dtN` dates and times
- `ta` task birth stamps
- a single trailing `-` into an em dash plus a space (`src/020-time-and-pomodoro.js`,
  `src/030-snippets.js`)

`--`, `---`, and longer hyphen runs are left alone so thematic breaks
survive. Bank rows are refused. The command is "Expand Bob snippet". A
Snipstop handler that wins this race will break daily-note editing. A
handler that never consults it will make `se` and `fe` feel like two
different products.

**The note is not a draft.** Capture can veto a trigger with
`bob capture-parse` because the whole buffer is a capture draft
(`CaptureSnippetProseGuard.swift`, Layer B). A vault note is not. Putting
that parse on Tab would also put the editor on a lane
`decisions:capture-keystrokes-have-latency-budgets` reserves for the
capture panel (nothing per keystroke scales with the vault; local picker
filter ≤ 16 ms; warm snapshots, latest-wins). The latency decision does
not govern Obsidian. The lesson does: expand from memory, and never spawn
`snipstop` or `bob` on the keystroke.

## Requirement adjustments

These replace the single sentence on the task. Each one is a change to
the written brief.

1. **Add an `obsidian` export profile.** Reusing `--profile capture` drops
   `cb` and `cbb`, the two templates that exist to insert a fence into a
   note. Reusing the unfiltered catalog will, the next time
   `sase snippet add` classifies a multiline or `#{project}` body into
   `scopes.sase`, expand a SASE prompt inside a diary entry. The profile
   loads `snippets:` and `scopes.obsidian` only, keeps multiline bodies,
   omits entries whose transitive `required_vars` are non-empty, and
   reuses `settings.capture.tab_mode` plus the allowlist so one switch
   governs direct Tab in both Capture and Obsidian. `schema_version`
   stays 1. The `profile` string becomes `"obsidian"`.
2. **Ledger triggers win.** `se…`, `dN` / `DN` / `tN` / `dtN`, `ta`, and a
   lone `-` expand through `bob-ledger-tools` even inside a Snipstop
   field. Snipstop runs only when that expander returns false.
3. **Port Capture's lexical guard, and add a frontmatter veto.** Keep the
   word boundaries, the `--` shift and thematic-break veto, fenced and
   inline code, `[[…]]` and `((…))`, and the sigil-token veto (`@ # % / ^ ~ & * =`,
   any token containing `/` or `://`). Add a veto while the caret is
   inside the opening YAML block. Do not call `capture-parse`.
4. **Single-letter triggers stay off Tab.** With `tab_mode: all`,
   `direct_tab_enabled` is false for a one-character word trigger unless
   it is allowlisted (`config.rs`). `h` and `x` are picker-only. Tab after
   a lone `x` must indent, not insert `macro`.
5. **No SASE authoring, no `#{project}`, no project overlay.** The plugin
   does not write `snippets.yml`. It does not pass `--project-dir`. A
   vault, and a repo opened as a note, must not pick up a `.snipstop.yml`
   that happens to sit beside the file.
6. **Escape keeps its Obsidian and Vim jobs.** Capture retains the session
   on Escape because Escape also closes the panel. In a note, swallowing
   Escape would break modal close and Vim normal mode. The session is
   passive: it lives while the caret stays inside the inserted range, and
   it disappears when the caret leaves, when the insertion is undone, or
   when the catalog revision changes underneath it. The inserted text
   stays.
7. **Vim normal mode does not expand.** When `CodeMirrorAdapter.Vim` is
   present, Snipstop Tab runs only in insert mode. Ledger's current Tab
   handler does not make this check; leave that behavior as it is.
8. **The picker has no default hotkey.** Capture's `Ctrl-G, S` leader
   collides with Vim. The command is `Insert snippet…`. Bryan binds it
   if he wants a chord.
9. **Source positions, both editor modes.** Use Obsidian's Editor API
   (`getCursor`, `getLine`, `replaceRange`, `setSelection`), which ledger
   already uses in source mode and Live Preview. Apply `stops_utf16`
   with JavaScript string indexes. Do not reparse `$1` in the plugin, and
   do not map offsets through Live Preview widgets.

## Recommended solution

A new `bob-snippets` plugin in `bob-plugins`, fed by one new Snipstop
profile. The plugin matches triggers and applies precomputed text. The
engine stays in `snipstop`.

### Catalog

```bash
snipstop export --profile obsidian --format json --offsets utf16
```

The document is the existing `schema_version: 1` export
(`docs/wire-contract.md`): sorted entries, `stops_utf16`, `exit_utf16`,
`direct_tab`, `match`, `description`, and a `revision` of `sha256:<hex>`.
JavaScript strings are UTF-16 code units, which is why Capture asks for
`--offsets utf16` and why this host must too. The plugin rejects any other
`schema_version`.

Load it off the keystroke. Resolve the binary the way Capture does
(absolute override, otherwise `~/.cargo/bin/snipstop`, `~/bin/snipstop`,
`/opt/homebrew/bin/snipstop`, `/usr/local/bin/snipstop`) and let `snipstop`
resolve `--config` / `$SNIPSTOP_CONFIG` / XDG itself. Watch the parent of
the resolved `snippets.yml`. Refresh on launch, on that watch, and when
the Obsidian window regains focus. Keep the last good document when an
export fails. A missing binary or a missing file serves one silent
fallback entry, `--` → `—`, and the settings row says
`Built-in fallback · -- → —`. A healthy row says
`111 snippets · a1b2c3d4` and never a trigger or a body. Export errors
never enter the note.

`check --profile obsidian` prints the same inclusion report Capture
already has, with multiline no longer an omission reason.

### Tab

One keymap, owned by `bob-snippets`, registered at `Prec.highest`.
`bob-ledger-tools` skips its own Tab keymap when `bob-snippets` is
enabled, and exposes the function it already has (`expandFromActiveEditor`
/ the gap-note wrapper) for the new plugin to call first. When
`bob-snippets` is off, ledger Tab is unchanged. Two independent
`Prec.highest` keymaps would depend on registration order; the explicit
handoff is the reliable version.

```mermaid
---
title: "Which expander should Tab run in a note?"
accTitle: "Obsidian Tab routing for snippets"
accDescr: "Tab checks the ledger trigger, then a guarded Snipstop trigger, then an open snippet field, and otherwise leaves the key to Obsidian."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TD
  Q1{{"`**Ledger trigger?**`"}}
  Q2{{"`**Guarded snippet?**`"}}
  Q3{{"`**Open field left?**`"}}
  LEDGER["`**Ledger snippet**<br/>Date, start, task, dash`"]
  EXPAND["`**Snipstop expand**<br/>Nest when a field is open`"]
  ADVANCE["`**Next field**<br/>Select the placeholder`"]
  DEFAULT["`**Obsidian Tab**<br/>Indent or focus`"]
  Q1 -->|Yes| LEDGER
  Q1 -->|No| Q2
  Q2 -->|Yes| EXPAND
  Q2 -->|No| Q3
  Q3 -->|Yes| ADVANCE
  Q3 -->|No| DEFAULT
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class Q1,Q2,Q3 decision
  class LEDGER,DEFAULT muted
  class EXPAND,ADVANCE outcome
  class EXPAND,ADVANCE proposed
```

*Tab runs the ledger snippet first, then a prose-guarded Snipstop trigger,
then an open snippet field, and only then Obsidian's own Tab. Dashed boxes
are the new path. Rendered with mermaid-cli 12.0.0 at 710.68×736 px
(fit 91.9%).*

![Which expander should Tab run in a note?](obsidian_snipstop_tab_route.png)

Concretely:

- A collapsed caret only. A real selection leaves Tab alone.
- Vim, when loaded, only in insert mode.
- Ledger expander returns true → done. `se`, `d5`, `ta`, and a lone `-`
  stay vault grammar. The gap-note prompt after a Pomodoro start stays
  with ledger.
- Otherwise, the word or suffix touching the caret is looked up in the
  in-memory snapshot. `direct_tab` must be true, and the lexical guard
  must allow it. `fe` and `Fe` expand. `wait--` becomes `wait—`. Bare
  `--` does not. `h` and `x` do not.
- A match replaces the trigger in one CodeMirror transaction, with
  continuation lines indented by the trigger line's leading whitespace
  (the planner already knows how; pass that indent or apply it to the
  exported text before the transaction). The first numbered stop's
  default is selected. If the only stop is the exit, the caret sits
  there and no capsule appears.
- The same match inside a live field nests, up to depth 8, matching
  Capture. The nested stops are visited first, then the outer ones.
- Shift-Tab retreats and reselects. On the first field it returns false
  so outdent still works, matching Capture's keyboard table.
- Advancing off the last numbered field clears the session and then
  returns false, so that same Tab can indent.

Bank rows stay ineligible. Call ledger's existing bank guard when that
plugin is loaded; otherwise refuse paths under `bank/`.

### The field, the capsule, the card

Beauty here is restraint. The note should not grow chrome.

- The active placeholder is a normal editor selection. `${1:host}` arrives
  with `host` selected, so the next character replaces it. Empty stops
  are a caret. The selection is the amber moment; a decoration may tint
  it, and the text must stay readable on the vault's light and dark
  themes.
- While a numbered field remains, the status bar shows a hairline capsule
  `⇥ 2/5`. It is absent otherwise. Its accessible name is `Field 2 of 5`.
  It does not reserve space in the note, and it does not move the caret
  line.
- `Insert snippet…` opens a suggester fixed at five visible rows, the
  same bound Capture uses so filtering cannot resize the card
  (`CaptureSnippetPickerView`, `snippetPickerVisibleRows = 5`). Each row
  is the trigger in semibold, the description in dim type, and a `⇥ N`
  badge when the export has numbered stops. Rank is exact trigger, then
  prefix, then description or body. Return or Tab inserts at the caret
  that was saved when the card opened, and starts the same session Tab
  would. Escape closes and puts that caret back. The footer reads
  `↩/⇥ insert · ↑↓ move · esc cancel`. The card lists canonical triggers;
  aliases still match while typing. `h` and `x` are reachable here.
- One undo step undoes the insertion and clears the session. A failed
  export never flashes a notice into the writing flow.

### What this slice leaves alone

- Writing or renaming snippets. `snipstop add` / `edit` and the TUI stay
  the editors. Chezmoi redirection and digest conflicts are already
  solved there.
- `scopes.sase`, macro projections, and `#{project}`.
- Capture's profile, prose guard, and picker.
- Ledger's expander internals, including its lack of a Vim-mode check.
- A default hotkey.

### Build order

1. **snipstop.** `HostProfile::Obsidian`, the omission report, a golden
   export, and a paragraph in `docs/integrations.md`. `cb` is included.
   A fixture with `required_vars` is omitted. `scopes.sase` is omitted.
   `schema_version` is still 1.
2. **Plugin core.** Snapshot loader, lexical guard, transaction, session,
   and the ledger Tab handoff. Port the positive and negative cases in
   `CaptureSnippetProseGuardTests.swift` (word boundaries, `--`, fences,
   links, sigils, emoji and ZWJ caret positions) and add frontmatter
   cases. Replay two `stops_utf16` vectors from
   `fixtures/golden_vectors.json`, including the ZWJ vector, by applying
   the exported numbers rather than reparsing the template.
3. **Chrome.** Status capsule, suggester, settings row, executable
   override. Docs page in `bob-plugins` describing the observable keys
   and the guard. A bob-cli decision strand, as `^snipstop-decisions`
   already asks for, whose claim is: Obsidian expands a warm
   `profile: obsidian` snapshot on Tab after ledger triggers and after
   the lexical guard; it does not spawn `snipstop` per keystroke and it
   does not load `scopes.sase`.

That is the whole feature. After it lands, `fe` in a note and `fe` in
Capture insert the same words, `se` in a daily note still starts a
Pomodoro, and a code fence still comes from `cb` only when the caret is
prose.

## Evidence

- Task text and the 2026-12-19 note: `~/bob/bob.md` at `^snipstop-snippets-obsidian`. Closed dependency: `~/bob/dev.md` at `^snippy` (completion 2026-12-19). Follow-up decision task: `~/bob/sase.md` at `^snipstop-decisions`.
- Engine: `snipstop` README, `docs/integrations.md`, `docs/wire-contract.md`, `docs/scopes-and-profiles.md`, `docs/syntax.md`; `HostProfile` and `direct_tab_enabled` in `crates/snipstop-core/src/config.rs`; export document in `crates/snipstop-core/src/export.rs`; planner in `crates/snipstop-core/src/session.rs`.
- Capture host: `bob-mac-capture` `docs/capture-panel.md` § Snippets, `docs/keyboard.md` Tab row and snippet-picker keys, `docs/settings.md` catalog status, `Sources/CaptureCore/CaptureSnippetProseGuard.swift`, `Sources/BobMacCapture/CaptureSnippetPickerView.swift`.
- TUI host: `sase` `docs/reference/tui/snippets.md` § Snippets and § Usage.
- Vault Tab owner: `bob-plugins` `plugins/bob-ledger-tools/src/170-plugin-lifecycle.js`, `010-load-and-constants.js` (`TRIGGER_RE`), `020-time-and-pomodoro.js`, `030-snippets.js`, `300-plugin-vim-and-snippets.js`.
- Decisions read for this design: `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`. Glossary: `glossary:capture-panel`.
- Live catalog, 2026-12-19: `snipstop list --json` (113 global entries, 44 with `$`, no `#{` or `#[`); `snipstop check --profile capture --json` (111 included, `cb` and `cbb` omitted as multiline). `snipstop show` previews: `h` is `http://`, `x` is `macro`, `cb` / `cbb` are short fences.
