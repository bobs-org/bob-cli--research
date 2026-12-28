# Capture Panel Spellcheck: Design, Critique, and Implementation Strategy

> **Context:** Design research for `bead:bob-cli-19k` (*"Implement spellcheck for the capture panel!"*, superseding `bead:bob-cli-190`), building on the empirical macOS feasibility measurements from `bead:bob-cli-18y` (`research:202612/capture_panel_spellcheck/capture_panel_spellcheck.md`) and audited directly against the current `bob-cli` and `bob-mac-capture` codebases.

---

## Executive Summary

**Should we build this?** **Yes — with strict guardrails.** Capture Panel drafts become permanent, searchable vault records (tasks, project notes, Work Logs, notebook notes, record notes, and long SASE agent prompts). Typos captured at high speed hurt readability, degrade `bob capture-related` TF-IDF duplicate detection, and muddy Go To search and agent prompts. Furthermore, the Capture Panel's SwiftUI `TextEditor` does not currently pass `.autocorrectionDisabled(true)` (`CapturePanelView.swift:2551`), leaving a latent risk of macOS silent autocorrect mangling capture text (measured wrong on 138 of 1,000 typos in `bob-cli-18y`).

**The core risk** is that naive spellcheck in a syntax-dense quick-capture HUD creates visual overload ("rainbow soup" colliding with ~35 semantic ink colors, 5 background washes, and 5 existing underline roles), breaks right-click muscle memory, introduces double repaints per keystroke, or triggers false alarms on Bob/SASE/vault terminology.

**Recommended solution (summary):**

1. **Fix `bead:bob-cli-12n` first** (migrate all editor underlines to SwiftUI's `swiftUI.underlineStyle` with `Text.LineStyle`, clearing via `nil`) and move SASE LSP diagnostics from dotted red to **dash-dot** so **dotted red underline** belongs unambiguously to spellcheck.
2. **Keep `bob-cli` thin-client clean (`decisions:mac-capture-is-a-thin-client`):** add an additive, zero-I/O `prose_ranges: [[start, end], ...]` field to `bob capture-parse --format json` covering **structural Markdown & Bob prose only** — including prose spans that live inside structured constructs (`wikilink_alias`, `pomodoro_close_log_summary`, `drawer_bullet`, free-text `record_field_value`, and prose `template_field`) while excluding capture markers, inline/fenced code, URLs, Markdown link targets, inline `[field:: val]`, `#tags`, and `^block-id`.
3. **Keep spellcheck heuristics in `CaptureCore` (portable Swift, Linux-testable):** build a same-length space-masked mirror `NSString` (1:1 UTF-16 offset identity, single `NSSpellChecker` IPC call), optionally subtract `SaseLspStore` semantic tokens inside `sase_block_payload` so **SASE agent prompt prose is also spellchecked**, skip technical tokens (`snake_case`, `camelCase`, `ALL_CAPS`, digit tokens, flags, paths, orphan `'s`) and the active word touching the caret, and cache checked words per session so **already-checked words paint inside the single `applyHighlighting` pass with zero extra repaints**.
4. **Ship a quiet, keyboard-first + mouse-native correction UX:**
   - **Zero pixels when clean**; quiet `textformat.abc.dottedunderline N · ⌘;` footer pill only when misspellings exist.
   - **`⌘;`** opens an inline **Spelling Strip** tucked directly beneath the editor well (matching `SimilarTasksActionStrip` and `CaptureTaskTagMenuView`, never covering draft text, zero `NSPopover` focus glitches in a non-activating `NSPanel`), with rose highlight on the active word, `Return` / `1`–`5` one-key fixes, `I` Ignore, `L` Learn, `E` Edit, auto-advance across typos, saved-caret restoration, and `Esc` / `Ctrl-[` / `q` dismissal (`decisions:q-and-ctrl-bracket-mirror-esc`).
   - **Right-click** on any red-underlined word pops up a native `NSMenu` with guesses, Ignore, Learn, and standard Cut/Copy/Paste via `CapturePanelController.handleMonitoredEvent(.rightMouseDown)`.
   - **Every fix** uses `insertText` + `breakUndoCoalescing()` so one `⌘Z` restores the word and caret; **`Return` in the editor is never blocked or intercepted**.
5. **Ship Day-1 quietness without touching the hotkey path:** immediately ignore route stems, note titles, task types, tags, and machine names already cached in app memory (`CaptureTargetsCache` + `capture-parse`), plus add a warm, non-keystroke `bob capture-vocab` background feed for Obsidian's `.obsidian/app.json` `spellcheckDictionary` and frequent vault words (≥3 notes via `vault_cache`).

---

## 1. Critique of the Idea & Adjustments to Prior Assumptions

### Is Capture Panel Spellcheck a Good Idea?

| Dimension | Verdict | Evidence & Reasoning |
| --- | --- | --- |
| **User value** | **High** | Quick-capture drafts (`⌘\` → 3–8 s typing → `Return`) are prone to mechanical transpositions (`teh`, `abuot`, `recieve`). Because drafts land permanently in vault notes, fixing typos at capture time also protects `bob capture-related` TF-IDF scoring (`src/native/capture_related/tokenize.rs`) and Go To / Obsidian search. |
| **Performance risk** | **Low (if cached)** | `bob-cli-18y` measured `NSSpellChecker` on Bryan's M1 Mac (macOS 26.5) at **0.7 ms p50 / 0.9 ms p95** for 120 chars and **0.9 / 1.2 ms** async round-trip — zero new processes, well within `decisions:capture-keystrokes-have-latency-budgets`. |
| **False-positive / visual clutter risk** | **High if naive** | Unfiltered macOS spellcheck flagged **44 words / 100 tasks**; even syntax + identifier filtering left **13 / 100** (~1 false alarm per 8 captures). Without vault/Bob vocabulary and strict visual hierarchy, red underlines will clash with Bob's rich semantic palette and train Bryan to ignore them. |
| **Autocorrect risk** | **Unacceptable** | `bob-cli-18y` measured macOS autocorrect making **138 wrong silent edits per 1,000 typos (14%)**. Silent autocorrect must be explicitly disabled (`.autocorrectionDisabled(true)` + `isAutomaticSpellingCorrectionEnabled = false`). |

### Six Justified Requirement Adjustments (Critiquing `bob-cli-18y`'s Initial Sketch)

The earlier feasibility study (`research:202612/capture_panel_spellcheck/capture_panel_spellcheck.md`) proved `NSSpellChecker` + `swiftUI.underlineStyle` works on macOS 26.5, but stopped short of full product and systems design. Six concrete adjustments are warranted before planning:

1. **Include SASE recipe prompt prose (don't blindly skip `sase_block_payload`).**
   - *Gap:* `bob-cli-18y` excluded all non-neutral spans, which drops `sase_block_payload`. Yet some of the longest natural-language prose Bryan types in the Capture Panel is inside `%sase:` and ` ```sase ` prompts (for example, `bob-cli-19k`'s own prompt).
   - *Adjustment:* Keep `bob-cli` completely ignorant of SASE syntax (`src/native/capture_language/sase_block.rs` explicitly keeps payloads opaque), so `bob`'s `prose_ranges` omits `sase_block_payload`. On the Mac, whenever `SaseLspStore` has current semantic tokens (`SaseTokenOverlay.draftTokens(in:)`) for a recipe, subtract all LSP-tokenized ranges (`#xprompts`, `%directives`, `+projects`, args, operators, strings) and LSP diagnostics from the payload lines and spellcheck the remaining untokenized English prompt text. When `sase lsp` is off or cold, leave `sase_block_payload` unchecked rather than guessing SASE syntax.
2. **Add native right-click context menu parity (not just `⌘;`).**
   - *Gap:* Because `isContinuousSpellCheckingEnabled` must remain off on the SwiftUI `TextEditor`, right-clicking a custom-painted red underline produces a bare AppKit Edit menu with **zero spelling guesses** — violating decades of macOS muscle memory.
   - *Adjustment:* Intercept `.rightMouseDown` inside `CapturePanelController.handleMonitoredEvent` (which already monitors `.rightMouseDown` at `CapturePanelController.swift:3679`). When the click lands inside the glyph bounding rect of a marked misspelling in the backing `NSTextView`, pop up a native `NSMenu` with guesses, **Ignore in Draft**, **Learn Spelling**, and Cut/Copy/Paste. Clicks outside marked misspellings pass straight through to AppKit unchanged.
3. **Keep identifier heuristics out of `bob-cli` (`prose_ranges` = grammar only; `CaptureCore` = token filter).**
   - *Gap:* `bob-cli-18y` suggested `bob`'s `prose` field exclude identifiers like `bob_sync`. Mixing spellcheck token heuristics into `bob capture-parse` couples grammar JSON to macOS `NSSpellChecker` quirks and forces daily-train `bob-cli` releases (`decisions:bob-cli-releases-ride-a-daily-train`) for every false-positive tweak.
   - *Adjustment:* `bob capture-parse` emits semantic/Markdown `prose_ranges` only (markers, code spans/fences, URLs, Markdown link URLs, wikilink targets, inline fields, `#tags`, `^ids`, non-text record fields excluded; `wikilink_alias`, `pomodoro_close_log_summary`, `drawer_bullet`, free-text `record_field_value`, and prose `template_field` included). `CaptureCore` (portable Swift, tested via `just portable-check` on Linux) owns technical-word filtering (`snake_case`, `camelCase`, `ALL_CAPS`, digit tokens, paths, flags, orphan `'s`) and active-caret suppression.
4. **Resolve the `bob-cli-12n` underline collision with SASE LSP diagnostics.**
   - *Gap:* `SaseEditorPaint.swift:85` currently paints SASE LSP error diagnostics with `NSUnderlineStyle([.single, .patternDot])` + `NSColor.systemRed`. Because of `bead:bob-cli-12n`, those underlines are currently invisible on screen. The moment `bob-cli-12n` is fixed, SASE errors and spellcheck errors would draw **identical red dotted underlines**.
   - *Adjustment:* Fix `bob-cli-12n` across all 5 editor underline call sites (`CapturePanelModel.swift:32417, 32465, 32505, 32559, 32571` and `SaseEditorPaint.swift:85`), clear with `text.swiftUI.underlineStyle = nil`, and differentiate SASE LSP diagnostics as `.dashDot` (red/orange) so **dotted red** is reserved exclusively for spelling.
5. **Eliminate double repaints per keystroke via a session word cache.**
   - *Gap:* Running `NSSpellChecker.requestChecking` asynchronously on every parse triggers a *second* `TextEditor` attribute repaint (`3.8–6.5 ms` in `editor_probe.swift`) 1.2 ms after `applyHighlighting` already painted Bob's spans — doubling repaint work toward the 16 ms frame budget.
   - *Adjustment:* Keep a tiny per-session word-verdict cache (`word -> Bool`, invalidated on Learn/Ignore/vocab/language change) plus edit-delta range shifting (`shift(from:to:)`, matching `SaseTokenOverlay`). Inside `applyHighlighting`, already-checked prose words paint their underlines **synchronously in the single parse repaint**. Only newly completed, uncached words (after a delimiter or caret exit) invoke `NSSpellChecker.requestChecking` asynchronously, and a follow-up repaint fires **only if the marked range set actually changed** (zero extra repaints for the ~95% of words spelled right).
6. **Pull vocabulary quietness forward (don't ship noisy v1, and never read the vault from the Mac app).**
   - *Gap:* Shipping at 13 flags / 100 tasks risks immediate user fatigue on core terms (`bob`, `sase`, `athena`, `apollo`, `wikilink`, `gcal`, `snipstop`, `pomodoro`). Conversely, scanning the vault from Swift on panel open violates both `decisions:mac-capture-is-a-thin-client` ("the app never reads the vault") and the ≤ 60 ms hotkey budget.
   - *Adjustment:* Use a 2-layer zero-keystroke vocabulary feed:
     - **Immediate (zero extra commands):** seed `NSSpellChecker` ignored words from route stems/aliases/titles, task types, task tags, and machine names already in app memory (`CaptureTargetsCache` + `capture-parse`).
     - **Warm background lane (launch + vault change / Recheck Bob):** add a lightweight read-only `bob capture-vocab --format json` command backed by `vault_cache` that returns (a) Obsidian's `.obsidian/app.json` `spellcheckDictionary` (words Bryan already blessed in Obsidian) and (b) words appearing in ≥3 vault notes. Never runs on keystrokes or panel show.

---

## 2. Governing Constraints & Codebase Realities

This design is anchored in the following accepted decisions and verified codebase facts:

- **`decisions:mac-capture-is-a-thin-client`**: `bob-cli` is the sole authority for capture grammar; Bob Mac Capture never parses Bob syntax or reads the vault directly. All JSON additions must remain additive on `schema_version: 1` with `decodeIfPresent` fallback on older `bob`.
- **`decisions:capture-keystrokes-have-latency-budgets`**: Frozen Mac p95 budgets — hotkey-to-panel ≤ 60 ms, type/name menu ≤ 50 ms, settled preview ≤ 150 ms, local picker filter ≤ 16 ms, ≤ 1 process per lane per keystroke, nothing per keystroke scaling with the vault, hold-never-blank, and a mandatory before/after `scripts/dev/bench_capture` measurement (< 20% p95 regression gate).
- **`decisions:similar-tasks-are-a-settled-heads-up`**: Heads-up, never a gate — zero pixels when nothing matches, explicit draft edits only, **`Return` never intercepted or re-confirmed**, live Settings toggle.
- **`decisions:q-and-ctrl-bracket-mirror-esc`**: Every panel or card Esc dismisses also closes with `Ctrl+[` and (outside text fields) `q`. No strip action may claim `q`.
- **`decisions:bob-cli-releases-ride-a-daily-train`**: CLI and Mac ship independently; Mac Capture degrades gracefully (disabling spellcheck with an update caption in Settings) when `bob` omits `prose_ranges`.
- **SwiftUI `TextEditor` coupling (`BobMacCapture`)**: `attributedDraft` and `editorSelection` are referenced across **47 production sites** and **252 test sites** (`CaptureEditorState`, `CaptureDraftUndoManager`, `CapturePanelModel`, `CapturePanelController`, `AutosizingCaptureEditor`). Keeping SwiftUI `TextEditor` preserves undo filtering, IME/selection paint deferral (`CapturePanelModel.swift:32161`), `RecordRouteEmojiOverlay`, `moveGhostTitles`, `SaseLspStore`, and `TODO` highlights intact.
- **Confirmed live `bob capture-parse` gaps** (verified via `bob capture-parse --format json`, grammar 65):
  - Inline code (`` `bob_sync` ``), bare URLs (`https://example.com`), and Markdown links (`[teh link](https://...)`) currently emit **no span** in `spans`.
  - Prose inside structured features **does** emit spans (`wikilink_alias`, `pomodoro_close_log_summary`, `drawer_bullet`, `record_field_value`, `template_field`).
  - Therefore, client-side span inversion cannot tell prose from syntax; explicit `prose_ranges` from `bob` is structurally necessary.
- **Keybinding availability**: Verified across `CaptureKeyCommandRouter.swift` and `AppDelegate.swift:484` — `⌘;` (keyCode `41`), `⇧⌘;`, and `Edit → Check Spelling` are completely unused in Bob Mac Capture.

---

## 3. Alternatives Evaluated

### A. Spellcheck Engine

| Option | Latency (Mac) | Accuracy / Noise | Shares macOS `LocalDictionary`? | Verdict |
| --- | --- | --- | --- | --- |
| **macOS `NSSpellChecker` (`AppleSpell` XPC)** | **0.9 ms p95** (0 new processes) | **98.9%** recall, **91.3%** top-3; **5** flags/100 tasks w/ vault vocab | **Yes** (native across all Mac apps) | **Recommended** |
| Rust Hunspell (`spellbook`) inside `bob-cli` | +13–19 ms dictionary load *per spawn* | 99.9% recall, 90.6% top-3; **11–47** flags/100 tasks (2–5× noisier) | No | Reject for v1 (breaks parse budget without a daemon) |
| Embedded Swift / SymSpell | < 1 ms | Weak morphology/contractions; bundled assets to maintain | No | Reject |
| On-device LLM / Writing Tools | 200–1500+ ms; heavy RAM on 8 GB M1 | Context-aware, but far too slow for live typing | No | Out of scope (orthogonal future tool) |

### B. Editor Architecture & Rendering

| Option | Visual Quality | Implementation Risk | Testability | Verdict |
| --- | --- | --- | --- | --- |
| **Keep SwiftUI `TextEditor` + fix `bob-cli-12n` (`swiftUI.underlineStyle`) + `.rightMouseDown` `NSMenu`** | Native dotted red underlines; clean rose active-word wash; zero flicker | **Low** — surgical change; fixes 4 already-broken underlines in `bob-cli-12n` | **High** — `model.attributedDraft` + backing `NSTextView` storage both testable | **Recommended** |
| SwiftUI `.autocorrectionDisabled(false)` / AppKit `isContinuousSpellCheckingEnabled` | Broken — marks vanish on every Bob repaint; forces autocorrect on | N/A | N/A | **Disqualified** (proven broken in `bob-cli-18y`) |
| Migrate main editor to `NSViewRepresentable(NSTextView)` (like `GcalNoteEditorTextView`) | Direct `NSTextView.menu(for:)` + `NSTextLayoutManager` temporary attributes | **Very High** — rewrites 47 source + 252 test sites (undo, autosize, IME, overlays) | High once rewritten, massive migration cost | Reject for this task; keep as **Reopen Trigger** |
| Mutate `TextEditor`'s private `NSTextLayoutManager` rendering attributes | Zero `AttributedString` writes | **High** — fights SwiftUI's private text-layout ownership across OS updates | Fragile | Reject |

### C. Prose-Masking Ownership

| Option | Thin-Client Compliance | Maintenance Cost | Coverage | Verdict |
| --- | --- | --- | --- | --- |
| **`bob` emits semantic `prose_ranges` + `CaptureCore` filters technical tokens + `SaseLspStore` subtracts recipe syntax** | **100%** (zero Bob grammar in Swift; zero SASE internals in `bob`) | Low — filter tuning stays in Linux-testable `CaptureCore` | Complete (tasks, bullets, Work Logs, aliases, drawers, records, templates, SASE prompts) | **Recommended** |
| Mac inverts `capture-parse` `spans` (no `bob` change) | Violated (must re-lex code/URLs/Markdown in Swift) | High drift risk | Misses Work Logs, aliases, drawers, records, templates | Reject |
| `bob` emits pre-filtered spellcheck words | Couples Bob grammar to `NSSpellChecker` heuristics | High — every filter tweak needs a `bob-cli` train release | Misses SASE prompt prose | Reject |

### D. Correction UI Surface

| Option | Keyboard Speed | Mouse Feel | Non-Activating `NSPanel` Reliability | Verdict |
| --- | --- | --- | --- | --- |
| **Inline Spelling Strip (`⌘;`) + Native Right-Click `NSMenu` + Quiet Footer Pill** | **Best** (`⌘;` → `↩` → `↩` fixes 2 typos + restores caret) | **Native** (right-click word → guesses / Ignore / Learn) | **Rock-solid** — reuses auxiliary card layout, zero `NSPopover` focus bugs, never hides draft text | **Recommended** |
| Floating `NSPopover` under misspelled word | Good | Good | Fragile focus/z-order in `.nonactivatingPanel`; covers multi-line draft text; hard to test | Reject |
| Submit-time typo warning gate | Slows every capture | Annoying | Violates `decisions:similar-tasks-are-a-settled-heads-up` | **Strongly Reject** |

---

## 4. Detailed Architecture & Contract Design

### Component Ownership & Latency Budget

| Layer | Owner | Responsibility | When It Runs | Latency Cost |
| --- | --- | --- | --- | --- |
| **Grammar & Markdown prose** | `bob-cli` (`capture-parse`) | Emit additive `prose_ranges: [[start, end], ...]` (sorted, non-overlapping UTF-8 half-open ranges) | Existing `capture-parse` lane (no extra spawn) | < 0.05 ms (pure O(N) pass; 0 vault I/O) |
| **Vault & Obsidian vocabulary** | `bob-cli` (`capture-vocab`, new read-only command) | Return `.obsidian/app.json` `spellcheckDictionary` + words in ≥3 notes via `vault_cache` | Launch (delayed ~3 s), vault watcher change, Recheck Bob — **never per keystroke or panel show** | 0 ms on keystroke / hotkey |
| **Recipe prose subtraction** | `BobMacCapture` (`SaseLspStore`) | Subtract current `SaseTokenOverlay` tokens + LSP diagnostics from `sase_block_payload` | Already computed on `sase lsp` lane | 0 ms |
| **Token filter, mask & cache** | `CaptureCore` (`CaptureSpellMask`, `CaptureSpellFilter`, `CaptureSpellState`) | Build same-length space-masked UTF-16 `NSString`; filter technical tokens & caret word; shift held marks across edits; serve cached verdicts synchronously | Synchronous in `applyHighlighting` (portable Swift, Linux-tested) | < 0.1 ms |
| **OS spell engine & dictionary** | macOS (`NSSpellChecker` / `AppleSpell`) | Warm up once 2–3 s after launch; `requestChecking` only for uncached finished words; `guesses(forWordRange:)` on `⌘;` / right-click; `learnWord` / `unlearnWord` to `LocalDictionary` | Async off-main on finished uncached words; on-demand for suggestions | ~0.9–1.2 ms async; **0 extra repaints** on cache hit or clean word |
| **Visuals & interaction** | `BobMacCapture` (`CapturePanelModel`, `CapturePanelController`, `CaptureSpellingStripView`) | Paint `swiftUI.underlineStyle` red dots in `applyHighlighting`; render footer pill & inline Spelling Strip; handle `⌘;`, `⇧⌘;`, strip keys, and `.rightMouseDown` `NSMenu` | MainActor inside existing paint / event router | 0 ms when clean; single pass when marked |

### 4.1 `bob-cli` Contract: `prose_ranges` on `capture-parse`

Add one additive top-level field to `CaptureParseResult` (`schema_version: 1`; bump `grammar` to `66` so clients can report `"Update bob to enable spellcheck"` on older binaries while keeping `decodeIfPresent`):

```json
{
  "ok": true,
  "schema_version": 1,
  "grammar": 66,
  "input": "Ask teh dentist about `bob_sync` [[my_note|teh alias]] @work#Dev %p1",
  "prose_ranges": [[0, 22], [43, 52]],
  "...": "..."
}
```

**Exact inclusion / exclusion rules (single authority in Rust):**

- **Included prose regions:**
  1. Ordinary body text and authored child bullet bodies across `Task`, `Bullet`, `PomodoroTask`, `PomodoroNote`, `SubBullet`, `NotebookNote`, `NotebookSubNote`, `ProjectNote`, `PomodoroProjectNote`, `NotebookCreate`, `RecordNote`, `RecordUpdate`, `Incomplete`, and question-answer bullets under `TaskComplete`.
  2. Prose inside structured spans:
     - `wikilink_alias` (`[[target|teh alias]]` → `teh alias`)
     - `pomodoro_close_log_summary` (`x wired teh lexer` → `wired teh lexer`) and child Work Log bullet text/details
     - `drawer_bullet` (`- **Releese Notes**` → `Releese Notes`)
     - Free-text `record_field_value` (when `field.kind` is string/text; omit `choice`, `date`, `number`, `url`, `ref`, `bool`)
     - Prose `template_field` values and template literal prose outside `{N}` placeholders
  3. Markdown link display text (`[teh link](https://example.com)` → `teh link` only; destination URL excluded).
- **Excluded non-prose regions:**
  1. Every non-prose `SpanKind` (routes, sections, block IDs, task types, directives, Pomodoro operators/names/close lists, dependencies, blocked tasks, relations, `ref_url`, `gmail_url`, `wikilink_delimiter/target/heading/block_id`, `wikilink_task_*`, `req_marker`, `record_route/field_key/ref/section`, `sase_block_payload`, `sase_machine`, `interactive_placeholder`, `template_placeholder`).
  2. Line-leading Markdown list prefixes (`- `, `* `, `+ `, indentation) and standalone `>`/`<` transfer syntax.
  3. Inline code spans (`` `...` ``, including multi-backtick spans) and fenced code blocks (```` ```...``` ```` / `~~~...~~~`).
  4. Bare URLs (`https://...`, `http://...`, `file://...`, `obsidian://...`, `mailto:...`), Obsidian inline fields (`[key:: value]`), inline `#tags` (`#waiting`), and trailing `^block-id`.
  5. Trailing possessive `'s` / `’s` immediately glued to a stripped non-prose span (`[[bob]]'s`, `` `foo`’s ``) so masking never leaves a stray `'s`.
  6. Pure operator / locator modes (`PomodoroStart`, `PomodoroAdjust`, `PomodoroShift`, `PomodoroSplit`, `PomodoroMerge`, `PomodoroLink` without log, `TaskToggle`, `TaskTag`, `TaskDependency`, `TaskGoto`, `NotePull`, `Ref`) emit `prose_ranges: []` (omitted via `skip_serializing_if = "Vec::is_empty"`? **Important:** emit `"prose_ranges": []` explicitly — or add a capability bit — so Bob Mac Capture can distinguish *"new Bob says this draft has zero prose"* from *"old Bob predates `prose_ranges`"*! Emitting `"prose_ranges": []` unconditionally on grammar ≥ 66 is ~18 bytes and makes old-vs-new detection trivial and zero-ambiguity).

### 4.2 `bob-cli` Vocabulary Feed: `bob capture-vocab --format json`

A tiny, read-only, non-keystroke command using `vault_cache` (namespace `"spell-vocab"`, schema 1):

```json
{
  "ok": true,
  "schema_version": 1,
  "obsidian_dictionary": ["sase", "wikilink", "pomodoro", "athena"],
  "vault_words": ["bob", "chezmoi", "frontmatter", "snipstop", "subagent"]
}
```

- Reads `<vault>/.obsidian/app.json` → `spellcheckDictionary` (best-effort; missing/malformed file simply yields `[]`).
- Walks routable vault notes through `vault_cache::load_namespace` (skipping `.git/`, `.obsidian/`, `done/`, attachments — same per-file fingerprint cache as `wikilink-facts`), extracting per-file unique lowercase word sets and keeping words appearing in **≥ 3 notes** (matching `bob-cli-18y`'s optimal elbow that dropped false alarms from 13 to 5 per 100 tasks without hiding real typos).
- **Mac Capture scheduling:** called once ~3 s after launch, on `.obsidian/app.json` or vault-change debounce (e.g., at most every 5 minutes), and on Recheck Bob — **never on hotkey show or keystrokes**. Also merged in memory with route stems, aliases, note-title tokens, task types, task tags, and machine names from `CaptureTargetsCache` and `capture-parse`, then applied via `NSSpellChecker.shared.setIgnoredWords(_:inSpellDocumentWithTag:)` (measured at **< 1 ms** for 2,000 words in `checker_bench.swift`).

### 4.3 `CaptureCore` Same-Length Space Masking & Technical Token Filter

Instead of checking disjoint substrings and manually remapping offsets:

1. Validate `parse.proseRanges` with UTF-8 scalar boundary checks (malformed ranges degrade cleanly to `[]`).
2. If `SaseLspStore` holds current tokens for a `sase_block_payload`, union the untokenized non-diagnostic UTF-16 slices of that payload with the UTF-16 projection of `proseRanges`.
3. Construct a **same-length UTF-16 masked string** (`maskedUTF16.count == draft.utf16.count`): copy every UTF-16 code unit inside prose ranges verbatim; replace every code unit outside prose ranges with ASCII space `0x0020`, preserving `\n` (`0x000A`) and `\r` (`0x000D`) so sentence boundaries and line structure stay intact.
   - Because every UTF-16 index matches the original draft 1:1, **every `NSRange` returned by `NSSpellChecker` is directly valid in `draft` and `NSTextView`**, even with multi-byte emoji (`🍅`, `🪢`) and curly punctuation (`—`, `’`).
   - Passing the full masked string to `NSSpellChecker.requestChecking` executes in **one single IPC call** and preserves surrounding sentence context for accurate guesses and capitalization (`Teh` → `The`).
4. Filter each flagged `NSRange` through `CaptureSpellFilter.shouldFlag(word:range:in:caretUTF16:)` (pure Swift in `CaptureCore`, 100% unit-tested on Linux):
   - **Active caret guard:** skip if `range.location <= caretUTF16 && caretUTF16 <= NSMaxRange(range)` (unless the Spelling Strip is explicitly pinned to this word).
   - **Length / orphan guard:** skip length ≤ 1, or leading/trailing apostrophe fragments (`'s`, `’s`).
   - **Technical identifier guards:** skip tokens containing `_` (`bob_sync`), digits (`p95`, `v2`, `25m`, `bob-cli-19k`), `/` or `\` or `://` or `.` inside a token (`main.swift`, `foo.bar`), leading `-`/`--`/`@`/`#`/`$`/`%`, `ALL_CAPS` of ≥ 2 letters (`GTD`, `SASE`, `LSP`, `CLI`, `TODO`), and mixed internal capitals (`camelCase`, `TextEditor`, `macOS`, `iPhone`).
   - **Hyphenated words:** keep genuine English compounds (`follow-up`, `re-open`) checkable, while skipping 3+ segment kebab-case slugs (`capture-panel-spellcheck`, `bob-cli-19k`) and any hyphenated token whose parts are individually valid English/ignored words (preventing false flags on normal coined compounds like `non-activating` or `zero-cost`!).
   - **Contractions:** preserve both straight `'` and smart curly `’` inside words (`don't`, `don’t`, `can’t`).
5. **Session word-verdict cache & zero-flicker hold:**
   - Cache `(lowercasedWord, exactCapitalizedWord) -> isMisspelled` in memory per language + vocabulary revision.
   - On every `applyHighlighting`: shift held ranges via edit delta, immediately project cached verdicts synchronously inside `editor.transformAttributes` (**0 extra repaints!**), and dispatch `NSSpellChecker.requestChecking` asynchronously **only when at least one finished prose word is absent from the cache**.
   - On async callback: verify `(generation, exactDraftUTF8)` still matches; update cache; trigger repaint **only if the visible set of marked `NSRange`s changed**.

---

## 5. Visual Design & Interaction Specification

### 5.1 Editor Visual Hierarchy (Coordinated After Fixing `bob-cli-12n`)

Every underline in the Capture Panel editor must have an unmistakable semantic role:

| Meaning | `Text.LineStyle` Pattern | Color (Default / Increase Contrast) | Precedence |
| --- | --- | --- | --- |
| Links (`link`, `gmail_url`, `ref_url`, `record_ref`) | `.solid` | Link / status color | 1 (never spellchecked) |
| Template diagnostic error | `.solid` | `.systemRed` | 2 (suppresses spellcheck) |
| SASE LSP error / warning *(updated from `.dot`)* | `.dashDot` | `.systemRed` / `.systemOrange` | 2 (suppresses spellcheck) |
| Caret-active draft-ref endpoint | `.solid` | Category hue | 3 |
| Unconfigured task/Pomodoro theme | `.dash` | `.systemOrange` (0.7 / 1.0) | 4 |
| New notebook section (`create`) | `.dot` | `.systemPurple` (0.5 / 0.85) | 5 |
| **Misspelled prose word** | **`.dot`** | **`.systemRed` (0.75 / 1.0)** | **6 (prose only)** |
| **Active word in Spelling Strip** | **`.dot` + background wash** | **`.systemRed` underline + `.systemRed` wash (0.14 / 0.24)** | **Highlights target word** |

- **No foreground ink override:** Misspelled words keep their semantic ink (plain `.primary`, teal `wikilink_alias`, semibold purple `drawer_bullet`, teal `saseBlockPayload`), adding only the soft red dotted underline.
- **Quiet while typing:** The word under or immediately adjacent to the caret is never underlined until the caret leaves it (space, punctuation, newline, or cursor move).

### 5.2 Quiet Footer Pill (Zero Pixels When Clean)

When `misspellingCount == 0` (or while a modal picker/prompt/refusal/leader owns the footer): **0 pixels rendered**.

When `misspellingCount > 0` in the normal editor footer (`CapturePanelFooter.statusRow`, next to `statusLine`, yielding gracefully at narrow widths so `CaptureFooterActions` never clips):

```text
Ready   [ abc̲  2 · ⌘; ]                     [Templates 4] [Stash 2] [Discard] [Preview] [⌃↩ Open] [Capture]
```

- Uses Apple's SF Symbol `textformat.abc.dottedunderline` tinted soft `.systemRed` (0.85), monospaced digit count, and muted `· ⌘;` key hint inside a compact hairline capsule (`0.5 pt` stroke, matching `CapturePanelFooter`'s snippet-field capsule at `CapturePanelView.swift:2284`).
- Clicking the pill opens the Spelling Strip (same as pressing `⌘;`).

### 5.3 The Inline Spelling Strip (`⌘;`)

When the user presses **`⌘;`** (or clicks the footer pill), a sleek single-band card mounts directly between the editor well and the preview/auxiliary content — using the exact `.regularMaterial` + `capturePanelWellHairline(cornerRadius: 8)` + `CaptureKeycap` visual vocabulary of `SimilarTasksActionStrip` and `CaptureTaskTagMenuView`:

```text
╭──────────────────────────────────────────────────────────────────────────────╮
│  “abuot”   [1 about]  [2 bout]  [3 abort]     │   [I Ignore]  [L Learn]  [E] │
│  ↩ apply · 1–3 pick · ⌘; next · esc close                              1 / 2 │
╰──────────────────────────────────────────────────────────────────────────────╯
```

**Typography & styling details:**
- **Misspelled word**: monospaced `.callout.weight(.semibold)` in `.primary` with a subtle `.systemRed` dotted underline (or rose pill tint), visually tying the strip to the rose-washed word in the editor above.
- **Suggestion chips** (up to **5** guesses, fitting cleanly on one horizontal row, wrapping or capping to available width):
  - Default-selected chip (#1, which is right **81.3%** of the time) wears `.accentColor` fill + white text (matching `SimilarTasksActionStrip.stripChip` at `SimilarTasksBandView.swift:175`).
  - Each chip carries a crisp monospaced keycap (`1`–`5`) + candidate word in `.callout` (`about`).
  - **0-guess state** (gibberish like `asdfghjkl`): displays `No suggestions` in `.secondary`, with **`[E] Edit`** pre-selected as the default chip so `Return` immediately jumps the caret to the word for manual typing.
- **Action chips** (right of a subtle vertical hairline): `[I] Ignore`, `[L] Learn`, and `[E] Edit` — understated hairline outline chips that turn accent-filled if navigated to with `←`/`→`/`Tab`.
- **Hint & counter row** (compact `.caption2` `.secondary`, matching `SaseCompletionMenuDetails`): left-aligned key hints + right-aligned `1 / 2` monospaced counter (hidden if only 1 misspelling).
- **Fixed eye line preserved:** Because the strip lives inside `auxiliaryRegion` below the editor well, opening and closing it grows downward from the anchored eye line — the editor never jumps vertically.

### 5.4 Keyboard & Pointer Flow

```mermaid
---
title: "How does fixing a misspelling preserve typing flow?"
accTitle: "Keyboard and pointer correction lifecycle"
accDescr: "Typing keeps the active word unmarked; finished typos show dotted red underlines. Cmd-; opens the inline Spelling Strip that applies one-key fixes, auto-advances across typos, and restores the caret. Right-click opens a native context menu, and Return always submits immediately."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 22
    wrappingWidth: 240
---
flowchart TD
  TYPING["`**Typing in Draft**<br/>Active word stays unmarked`"]
  MARKED["`**Typos Underlined**<br/>Red dots + quiet footer pill`"]
  TRIGGER{{"`**How user acts?**`"}}
  SUBMIT["`**Submit Draft**<br/>Return never blocked`"]
  RMENU["`**Right-Click NSMenu**<br/>Fix, Ignore, Learn at pointer`"]
  STRIP["`**Spelling Strip**<br/>Active word washed rose`"]
  FIX["`**Apply via insertText**<br/>1 Cmd-Z, caret offset kept`"]
  MORE{{"`**More typos?**`"}}
  EDIT["`**Move Caret to Word**<br/>Manual retype in editor`"]
  RESTORE["`**Restore Saved Caret**<br/>Back to typing or capture`"]

  TYPING -->|"Word finished"| MARKED
  MARKED --> TRIGGER
  TRIGGER -.->|"Return"| SUBMIT
  TRIGGER ==>|"Cmd-;"| STRIP
  TRIGGER -.->|"Right-click word"| RMENU
  STRIP -->|"Return or 1-5"| FIX
  STRIP -->|"I Ignore / L Learn"| MORE
  STRIP -->|"E Edit"| EDIT
  STRIP -->|"Esc, Ctrl-[, q"| RESTORE
  FIX --> MORE
  MORE -->|"Yes (next)"| STRIP
  MORE -->|"No"| RESTORE

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3

  class TYPING,MARKED,STRIP,RMENU focus
  class STRIP,RMENU proposed
  class TRIGGER,MORE decision
  class SUBMIT,FIX,EDIT,RESTORE outcome
```

*Figure 1. Keyboard and pointer correction flow: `⌘;` opens the inline Spelling Strip and auto-advances across misspellings before restoring the saved caret; right-click pops up a native context menu at the pointer; `Return` in the editor is never blocked.* *(Measured SVG: 814.6 × 1134 px, fit 78.7%, rendered with `mmdc` 12.0.0.)*

**Exact keyboard contract while the Spelling Strip is open:**

| Key | Action |
| --- | --- |
| `Return` | Apply the highlighted chip (defaults to guess #1, or `Edit` when 0 guesses exist), then auto-advance to next misspelling or close & restore saved caret (adjusted for character delta) |
| `1`–`5` | Immediately apply that numbered guess (same auto-advance & undo semantics) |
| `Left` / `Right`, `Ctrl-P` / `Ctrl-N`, `Tab` / `Shift-Tab` | Move highlighted chip across guesses and `Ignore` / `Learn` / `Edit` |
| `I` | Ignore word for this draft/session (`NSSpellChecker.ignoreWord(_:inSpellDocumentWithTag:)`), clear its marks, auto-advance or close |
| `L` | Learn word permanently (`NSSpellChecker.shared.learnWord(_:)`), clear all occurrences in draft, show brief `"Learned “word” · Unlearn"` status action, auto-advance or close |
| `E` | Close strip and place caret at the end of the misspelled word for manual editing |
| `⌘;` / `⇧⌘;` | Skip to next / previous misspelled word (wrapping cleanly) |
| `Esc` / `Ctrl-[` / `q` | Close strip and restore saved caret (`decisions:q-and-ctrl-bracket-mirror-esc`) |
| `⌘Z` | Close strip (or refresh it) and undo the last edit natively in one step |
| `⌘↩` / `⌃↩` / `⌃C` / `⌃Tab` | Dismiss strip and pass through to capture/stash/panel-switch |
| Other unmodified printables | Consumed (prevents stray letters landing in the draft while looking at the strip, matching `StashPicker` and `TemplateShelf`) |

**Edge behavior:**
- **`⌘;` with 0 misspellings:** announces `"No spelling issues"` calmly in the footer status line; opens no UI.
- **`⌘;` targeting rule:** if the caret currently touches a misspelled word, target that word; otherwise target the next misspelled word after the caret, wrapping to the first misspelling in the draft.
- **Right-click on a misspelled word:** `CapturePanelController` hit-tests the backing `NSTextView` glyph rect (`characterIndexForInsertion(at:)` verified against the word's bounding rect so trailing whitespace never triggers). On hit, pops up a native `NSMenu` with top 5 guesses, separator, **Ignore in Draft**, **Learn Spelling**, separator, and Cut / Copy / Paste (plain text). Applying a right-click fix uses the exact same undoable `insertText` helper without opening the Spelling Strip.
- **Edit menu integration:** Add `Edit → Check Spelling` (`⌘;`) to `AppDelegate.makeEditMenu()` (`AppDelegate.swift:525`).
- **Accessibility:** VoiceOver announcements on strip open, replacement, ignore, and learn; Increase Contrast strengthens underline opacity (0.75 → 1.0), active rose wash (0.14 → 0.24), and hairlines; Reduce Motion disables strip transition animations.

### 5.5 Settings (`SettingsView` › `Spelling`)

Keep controls minimal and live-applying, matching `Similar Tasks` and `Typing Tips` (`docs/settings.md`):

- **Toggle:** `Check spelling while capturing` (default **On**; turning Off clears marks, cancels checks, closes strip immediately).
- **Toggle:** `Use Obsidian & vault vocabulary` (default **On**; applies live by updating `NSSpellChecker` ignored words and clearing the session cache).
- **Read-only status:** metadata only (never draft text!), e.g. `Active · en_US · 420 vault words` or `Update bob to enable spellcheck` on bob grammar < 66.
- **Caption:** `"Autocorrect stays off. Learned words are stored in macOS's system dictionary."`

---

## 6. Reliability & Edge-Case Checklist

1. **Undo / Redo:** Attribute-only underline paints remain invisible to `⌘Z` via `CaptureDraftUndoManager` (`CaptureDraftUndoManager.swift:115`). Every spelling replacement runs through `applyNativeRewriteToDraftEditor` (`breakUndoCoalescing` + `registerCaret` + `insertText` + `closeUndoGroupForNextEdit`), guaranteeing 1 `⌘Z` per fix with caret restoration.
2. **IME & Range Selections:** Painting inside `applyHighlighting` automatically inherits `editorSelectionIsNonEmptyRange` and `live?.holdsPaint == true` deferral (`CapturePanelModel.swift:32180`) — never collapses a drag selection or aborts accented/CJK IME composition.
3. **Cold `AppleSpell` Warmup:** Dispatch one low-priority throwaway check (`"ok"`) 2–3 s after `applicationDidFinishLaunching` (mirroring `SaseLspStore.warmUp`), hiding the rare ~250 ms cold-service launch off the hotkey path.
4. **Language Detection Pitfall:** Avoid passing `automaticallyIdentifiesLanguages`-only `nil` language on 3-word capture drafts (which can misclassify short English phrases as French/German). Pass `NSSpellChecker.shared.language()` (falling back to `Locale.preferredLanguages.first` / `"en_US"`) so macOS System Settings language is honored deterministically without short-phrase misfires.
5. **Unlearn Safety Net:** Accidental `L` (Learn) calls `NSSpellChecker.shared.learnWord(word)` and posts a brief clickable **Unlearn** button in the footer status line (calling `NSSpellChecker.shared.unlearnWord(word)` and invalidating the cache).
6. **Out-of-Scope Surfaces (Explicit):**
   - Pickers, filter fields, Block ID, Pomodoro Name, and Snippet Trigger fields keep `isContinuousSpellCheckingEnabled = false`.
   - `GcalNoteEditorTextView` (`Command-E`, which already uses an AppKit `NSTextView` with `GcalNoteSpan`) and Relation Label description fields are clean **follow-up candidates** that can reuse the same `CaptureSpellChecker` service in a later pass, keeping v1 tightly scoped to the Capture Panel editor.

---

## 7. Recommended Phased Implementation Plan

| Phase | Repo | Scope | Verification Gate |
| --- | --- | --- | --- |
| **Phase 1: Underline Key Fix (`bob-cli-12n`) + Autocorrect Guard** | `bob-mac-capture` | Migrate all 5 `NSUnderlineStyle` call sites + `SaseEditorPaint.swift` (changing SASE diagnostics to `.dashDot`) to `swiftUI.underlineStyle` (`Text.LineStyle`), clear via `nil`, add `.autocorrectionDisabled(true)` + `isAutomaticSpellingCorrectionEnabled = false`. | Assert actual `NSTextView.textStorage` attributes in hosted Mac tests; `Scripts/macos-ci-check`. |
| **Phase 2: `prose_ranges` on `capture-parse` (grammar 66)** | `bob-cli` | Emit additive `prose_ranges: [[start, end], ...]` covering all 30+ `EditorMode`s, wikilink aliases, Work Logs, drawers, free-text record fields, templates, Markdown links, inline/fenced code, URLs, inline fields, `#tags`, `^ids`, and possessive `'s` guards. | Comprehensive unit/golden tests across every capture mode & Unicode/emoji draft; paired interleaved A/B `scripts/dev/bench_capture` (< 20% p95 gate; target ~0% delta). |
| **Phase 3: Portable Spellcheck Engine (`CaptureCore`)** | `bob-mac-capture` | `CaptureSpellMask` (same-length UTF-16 space mask + SASE token subtraction), `CaptureSpellFilter` (technical tokens, caret guard, contractions, kebab-case), `CaptureSpellState` (word cache, edit-delta shifting, strip state machine, key routing). | `just portable-check` on Linux with exhaustive unit tests (emoji, curly quotes, SASE blocks, rapid typing, undo/redo offsets). |
| **Phase 4: Mac Integration, Spelling Strip, Right-Click & Settings** | `bob-mac-capture` | `CaptureSpellChecker` (`NSSpellChecker` warmup + async `requestChecking` + `guesses` + `learnWord`/`unlearnWord`), single-pass painting in `applyHighlighting`, footer pill, `CaptureSpellingStripView`, `⌘;`/`⇧⌘;` + `q`/`Ctrl-[`/`Esc` routing, `.rightMouseDown` native `NSMenu`, `Settings › Spelling`, signposts (`spellcheck-request`, `spellcheck-guesses`), and docs updates. | Hosted Mac tests (real `NSPanel` + `NSTextView` storage + right-click hit-test + undo/caret restore + VoiceOver labels); `Scripts/macos-ci-check`; `just docs-check`. |
| **Phase 5: Warm Vault & Obsidian Vocabulary (`bob capture-vocab`)** | `bob-cli` + `bob-mac-capture` | Add `vault_cache`-backed `bob capture-vocab --format json` reading `.obsidian/app.json` `spellcheckDictionary` + ≥3-note vault words; wire background launch/vault-change refresh in Mac Capture alongside in-memory `CaptureTargetsCache` terms. | `vault_cache` warm zero-read counter guard in `bob-cli`; Mac signpost check verifying 0 ms impact on hotkey & keystroke lanes; live Mac false-alarm spot check. |

### Reopen Triggers

Revisit this architecture if:
1. A future macOS release breaks `swiftUI.underlineStyle` rendering or `.rightMouseDown` hit-testing inside SwiftUI `TextEditor` (reopen **Option 2C**: `NSViewRepresentable(NSTextView)`).
2. Bryan wants identical spellcheck in a non-Mac surface (Linux/CLI or Obsidian plugin) or inline grammar checking beyond word-level typos.
3. Measured real-world false alarms with `capture-vocab` + `CaptureTargetsCache` still exceed ~5 per 100 captures, warranting user-configurable ignore rules or morphological tuning.
