# Snipstop in Obsidian · Keep Tab predictable

Independent design research by cdx · 19 December 2026 · `bob.md#^snipstop-snippets-obsidian`

**Build it.** A familiar abbreviation should turn into finished Markdown in one keystroke. A template should briefly show where to type next, then disappear into the note. A small searchable picker covers the moments when you forget a trigger. The biggest risk is teaching someone that Tab can unexpectedly rewrite a list item, a date or a link.

I would add Snipstop to the existing **Bob Ledger Tools** editor integration. Use the installed CLI’s **`--scope obsidian` UTF-16 JSON export** in the background. Keep the existing Bob shortcuts, give explicit completions first refusal, and use one local editor transaction per expansion. There is a concrete reason to choose this scope. It includes all 111 current Capture snippets unchanged **and both of the current multiline code-fence templates**. Copying Capture’s filter would omit two of the most useful templates for Markdown.

## What the task means

The task asks for Snipstop in Obsidian and says it should work like the Capture Panel or SASE’s TUI. The linked prerequisite `dev.md#^snippy` is checked off. Its intent was shared snippets with room for host-specific ones and one place to maintain them. I retrieved both tasks with read-only `bob query`. There is no detailed implementation plan on the Bob task. I have treated the shared editing experience as the brief.

The two examples agree on the important part. Type the exact spelling, press Tab, edit fields, expand a second trigger inside a field, then return to where you left off. They disagree on the catalog, how to search, and when Tab belongs to the surrounding editor.

| Question | Bob Mac Capture | SASE TUI | Proposed Obsidian behavior |
| --- | --- | --- | --- |
| Which definitions? | Global + Capture overlay, single-line and variable-free | Global + SASE overlay, project and macro context | Global + optional Obsidian overlay, multiline, no project inference |
| Direct expansion | Guarded Tab, respects eligibility | Exact word or longest suffix, then field motion, then list shift | Guarded Tab with exported eligibility and Markdown-specific checks |
| Finding a snippet | Ctrl-G then S, five-row insert card | `gT` or Ctrl-G then capital T, browse, edit and inspect references | **Insert Snipstop snippet…** in the command palette, optional user binding, five visible rows |
| Finishing | Shift-Tab stays at field one, Escape can hide the panel with state retained | Session can end into list shifting | Shift-Tab stays at field one. Finishing never indents on the same key. Escape ends field guidance and keeps the edit. |

Evidence comes from `bob-mac-capture` at `2571e66a`, `docs/capture-panel.md` and `docs/keyboard.md`, plus `Sources/CaptureCore/CaptureSnippet{Resolver,ProseGuard,PickerRanker,Session}.swift`. For `sase` at `640e39937d` see `docs/reference/tui/{snippets,prompt-completion-panels}.md` and `src/sase/ace/tui/widgets/{_snippets,_prompt_text_area_key_handling}.py`. The TUI’s Tab branch near line 557 tries expansion before moving forward.

## The experience I would ship

### From memory

A short phrase needs no UI. With a synthetic `fe → for example` definition, `Fe` then Tab inserts `For example` using the exported alias. No trailing space is invented. No completion menu appears while typing. An immediate Undo recovers `Fe`.

For the synthetic `send → Send ${1:what} to ${2:whom}.$0`, the native selection is the current field. In this sketch brackets are the selection, `│` is the caret, and the count sits in the active editor’s chrome. None of these marks enters the note.

```text
             send│
Tab          Send [what] to whom.                      ⇥ 1/2
type         Send notes│ to whom.                      ⇥ 1/2
Tab          Send notes to [whom].                     ⇥ 2/2
type         Send notes to Sam│.                       ⇥ 2/2
Tab          Send notes to Sam.│
```

Tab on an untouched selection keeps the default. Shift-Tab revisits the previous field, including any edited default. If you type a child trigger in place of `what`, Tab expands it first. When its last field finishes, go straight to `whom`. Never reinterpret an untouched default, the tail of an inserted phrase, or the text of a previous expansion as a new trigger. Track a fresh typed edit in the current field to disambiguate nesting.

**The revealing case is a code fence.** On a blank line, a synthetic `fence` followed by Tab inserts an opening fence with the caret at its language slot, a body line and a closing fence. Type `rust`, Tab, type code, Tab. The caret lands immediately after the closing fence, exactly at the exported exit. The editor must allow field movement inside this newly created code block while refusing to expand ordinary words there. A single “in code, ignore Tab” check would strand both real multiline templates.

### When the trigger is forgotten

Use one compact, searchable modal in the active window. Open it only on request. Keep focus in a real search field, leave the underlying note visible, and show the exact insertion before accepting. In this sketch, the first result has two fields.

```text
╭────────────────────────────────────────────────────╮
│  Insert snippet                         3 matches  │
│  ⌕  sen│                                           │
│                                                    │
│ ▌send      Send what to whom.             2 fields │
│  sent      Sent for review                         │
│  follow    Please send a copy.                     │
│                                                    │
│  Send ‹what› to ‹whom›.                            │
│  ↑ ↓ choose          ↵ or ⇥ insert      Esc close  │
╰────────────────────────────────────────────────────╯
```

- Group by `canonical`. Rank exact spelling, prefix, then case-insensitive body or description substring. Break ties by canonical spelling. Show the matching exported capitalized form when requested. Never synthesize aliases. Keep selection by identity while filtering. Empty query lists all canonical rows alphabetically.
- Use a fixed-width trigger column in the editor’s monospace font, normal reading font for the expansion and right-aligned muted field counts. Preview the **composed text**, since only one observed spelling carried a description. Show `↵` in multiline rows. Give the selected row a quiet accent edge and background, with a full wrapping, scrollable preview for long or multiline content. For short plain text, omit a redundant preview. Indicate picker-only or Bob-reserved spellings on their row.
- Aim for 34rem wide within the window, at most five rows. At narrow widths drop secondary metadata before truncating triggers. Use theme variables such as `--text-normal`, `--text-muted`, `--interactive-accent` and `--background-modifier-hover`, a hairline divider, and no permanent status item or animated toast. Use native selection, a fine underline under future defaults and a hollow tick at empty stops. No extra line height or shifting text. Give only the current session a small `⇥ k/N` indicator in a non-layout overlay at the editor edge. Count actual positive stops by ordinal, excluding the exit. Show the child count during nesting.
- Arrows or Ctrl-N/P move. Enter, Tab or click accepts once. Shift-Tab never edits the note from the picker. Keep Ctrl-J/K local to the picker if offered. Escape, Ctrl-[ and `q` close through the same path, with `q` typing in the search field, per `decisions:q-and-ctrl-bracket-mirror-esc`. Preserve the previously active session on cancellation if its editor still matches.
- Use a labelled search combobox and listbox with an active option, an accessible selected preview, visible focus and a polite “Field 1 of 2” announcement only on transitions. Respect high contrast, reduced motion, zoom, light and dark themes. Render untrusted preview strings as text nodes. Rendering Markdown could activate embeds or plugin processors.
- The picker **inserts at the saved caret** or replaces a single explicit selection wholly in a safe region. It never guesses a word to delete. Say “Replace selection” when applicable. For a mistyped abbreviation, select it first. Empty results say “No snippets match” with a clear-filter action. Loading, unavailable and stale catalogs have distinct messages and a Recheck action. Empty Enter stays put.

The styling and command choices follow Obsidian’s [plugin guidelines](https://docs.obsidian.md/plugins/releasing/guidelines) and [command guidance](https://docs.obsidian.md/plugins/ui/commands). A new global Ctrl-G prefix would intercept existing editor input. Offer a bindable command first, with a Capture-style chord only if the user configures it.

## What I measured

On athena, `snipstop 0.1.0`, with the active configuration and no project overlay, I compared parsed entry objects from three read-only exports. I counted aliases separately and compared the trigger spellings against the actual Ledger Tools `helpers.parseTrigger` via the test’s Obsidian stubs. No private catalog bodies are reproduced here.

| UTF-16 JSON export | Canonical | Spellings | Eligible for direct Tab | Multiline canonical | Bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| `--profile capture` | 111 | 221 | 217 | 0 | 67,805 |
| Default global | 113 | 225 | 221 | 2 | 69,768 |
| `--scope obsidian` | 113 | 225 | 221 | 2 | 69,770 |

- All Capture entry objects were present unchanged in the Obsidian export. Global and Obsidian entry arrays were identical today. The equality is contingent on the installed catalog. A synthetic `scopes.capture` entry stayed exclusive to Capture and a `scopes.obsidian` entry stayed exclusive to Obsidian. Combining these two flags exited 2.
- Of 113 canonical entries, **41 need numbered fields**. There were 34 with one, six with two and one with three. Three more had only an exit stop. Only two canonical entries were picker-only under the current `all` setting. Both multiline entries contain paired backtick fences and two numbered fields. None of the live entries exercised nonempty defaults, so synthetic tests matter.
- **Zero** current spellings matched the existing Bob parser on their own. This does not make Tab conflict-free. The `--` suffix has a deliberate non-expansion rule in Bob, and four eligible spellings matched a small hand-picked list of common English words. A future user-defined `ta` or `se` must also be predictable.
- Over 32 sequential Node 22.14.0 child launches of the proposed export, elapsed spawn-to-output was **6.39 ms median, 7.46 ms p95**, with **0.24 ms median** JSON parse time measured separately. These measurements cover the warm local CLI only. The typing path can avoid this cost entirely.

### Why a successful export needs validation

I passed synthetic YAML to the installed CLI. The following are observed results. These cases matter more for safe updates than the happy path.

| Input | Observed behavior | Design implication |
| --- | --- | --- |
| Reference to `#[missing]` | Scoped export succeeded with the literal call. Capture export also exposed it. Scoped strict check exited 1. | Never authorize expansion from exit status alone. |
| Two entries that call one another | Scoped export exited 0 with residual calls. Strict check returned cycle errors. | Reject a broken refresh, retain the previous snapshot for diagnosis. |
| `#{project}` in a named Obsidian entry | Even scoped strict check succeeded and export left the variable in the text. | Exclude unresolved entries from both insertion paths. Never infer a SASE project from the note. |
| Absent explicit config file | Successful schema 1 empty export | Distinguish missing config, intentionally empty catalog and transient replacement. |
| Numeric order differs from source order | `$2 / $1` produced locations 3, 0, 3 for indices 1, 2, 0. | Preserve visit order. Sorting by position corrupts the session. |

Reproduce the first case with a disposable file, with no project overlay.

```yaml
version: 1
snippets:
  sample: '#[missing]'
```

```sh
snipstop --config ./sample.yml check --scope obsidian --strict --json
snipstop --config ./sample.yml export --scope obsidian --format json --offsets utf16
```

The key distinction is visible in `snipstop` at `f3dcb80`. See `crates/snipstop-core/src/config.rs` (`LoadedCatalog::load`, `from_parsed`, `direct_tab_for_spelling`), `export.rs` (`export_json`), `variables.rs`, and `crates/snipstop/src/commands.rs` (`check` and `export`). A named scope selects definitions. Only the Capture profile adds its special filter. The exporter still uses `settings.capture` for `tab_mode` and `direct_tab` in a named scope, and exports with an empty variables map. Do not assume an Obsidian profile or an independent Tab policy exists.

## The part most likely to break

### One decision per key

In `bob-plugins` at `ef7b4472`, all fragment paths below are relative to `plugins/bob-ledger-tools/src/` unless specified.

- `170-plugin-lifecycle.js:116–125,162–171` registers **Expand Bob snippet** (`expand-ledger-time-range-snippet`) and a `Prec.highest` CodeMirror Tab binding. Extend this dispatch point. A second high-priority handler would make load order determine edits.
- `010-load-and-constants.js:321–326`, `020-time-and-pomodoro.js` and `030-snippets.js` cover `ta`, `se…`, `tN`, `dN`, `DN`, `dtN` and the single dash. These can stamp task metadata, handle offsets and move the caret. Keep the existing implementations.
- `300-plugin-vim-and-snippets.js:279–390` resolves an active view, guards single-cursor edits, and adjusts calendar ranges. `241k-plugin-bank-actions.js:823` bars transaction rows, stubs and amounts. `249za-plugin-gap-note-prompts.js:204` wraps a landed start to offer a Gap Note. A false return can mean either “forbidden” or “no trigger”. Never implement `oldExpand() || trySnipstop()`. Never run the Gap Note wrapper on a catalog edit.
- `scripts/test-ledger-tools-snippets.cjs:248–333` and `docs/bob-ledger-tools.md` encode the dash contract. `scripts/test-ledger-tools-gap-note-prompts.cjs` pins the prompt behavior.

Use an explicit synchronous decision with outcomes such as pass, built-in, insert, move or end. Keep `Expand Bob snippet` as the direct command. The following precedence is intentional.

| Order | Condition | Who owns the key |
| --- | --- | --- |
| 1 | Another modal, active suggestion or completion, composition, read-only view, foreign focus, multiple ranges or protected Bank Row | The existing owner. Do not initiate a Snipstop edit. The picker handles its own keys. |
| 2 | Shift-Tab in a valid session | Return to the preceding field. At the first, stay there and consume. Otherwise Shift-Tab passes through outside a session. |
| 3 | Tab in a live field | Expand only a fresh, wholly contained, safe child trigger first. Otherwise move or finish, including inside generated code. Recognize the session’s selected default before rejecting arbitrary selections. Suppress Bob writers here so a field value like `ta` remains data. |
| 4 | No session, eligible legacy trigger | Existing Bob route including range and Gap Note behavior. A direct collision belongs to Bob. The picker can still insert the catalog spelling. |
| 5 | No session, explicit typed spelling in safe prose | One exact, eligible Snipstop expansion. A miss returns false synchronously, with no pending edit. |
| 6 | Anything else | Leave indentation, folding, focus, outdent, tables and Vim to their current owners. |

Keep the command’s original ID and route it through the same checks. It may explicitly request an existing eligible trigger without a recent typing event. It should retain the original feedback on a miss. The separate picker is the route for `direct_tab: false`. Apply new context restrictions to Snipstop, preserving existing Bob behavior outside sessions. Test legacy gestures before moving any shared checks earlier.

**Context rules for new expansion.** Require a writable Markdown note in Source or Live Preview with the receiving editor focused, one collapsed caret, Vim off or positively in insert mode, and no IME composition. For direct Tab, require a current typed edit ending at that caret. Clear this evidence on cursor movement away, paste, reload or another view taking focus. This lets Tab on a revisited bullet indent even when its last word is a trigger. An explicit command or picker remains available. No trigger-on-space, automatic replacement on paste or prefix completion.

Use exact case-sensitive lookup of the complete ASCII word token, with Unicode-aware neighbors to avoid cutting a longer word. Allow normal boundaries such as start, whitespace, or opening prose punctuation. Require a right boundary too. Check the longest matching punctuation suffix, with no fallback to a shorter suffix after a protected or disabled longer match. Honor `tab_mode: off` and each exported `direct_tab` flag. New punctuation triggers that overlap structural Markdown should remain picker-only until they have tests.

**A narrow dash exception.** Preserve the single `-` behavior exactly, including its space and existing exclusions. Permit a catalog-provided `--` only attached to preceding prose, e.g. `word--│` becomes `word—│` with no added space. Require a right boundary. Keep bare `--`, `--3`, `---`, longer runs, command flags, YAML delimiters and table separators literal. This explicitly changes the old attached-double-dash behavior. Keep the legacy parser and its tests intact, document the new outer route, and add an integration test for that distinction. If the CLI is missing, add no fallback double dash.

Check syntax across the **whole candidate span**, plus bounded lexical checks for incomplete constructs. Veto frontmatter, inline and fenced code, math, comments, URL/path tokens, tags, block IDs, Markdown links and embeds, `[[…]]`, `((…))`, inline fields, managed metadata, tables and Bob-owned structural lines. Permit ordinary sentence text inside task descriptions and bullets. Preserve link, task and emoji suggesters’ Tab even when a filter has no selected row. For multiline expansion require a trigger alone on a line apart from indentation, or a blank insertion line from the picker. Do not guess list continuations, block quotes or table escapes. The picker observes the same structural limits and explains a refusal. Allow ordinary backticks in the inserted result. Test the destination before the edit and the mapped session after it.

Use `plugins/bob-emoji/src/030-emoji-model.js:681` as a precedent for checking syntax ancestors. Check parse coverage first and decline when context is uncertain. [CodeMirror’s syntax tree can be incomplete](https://codemirror.net/docs/ref/#language.syntaxTreeAvailable). Inspect the local token and available tree on demand. Never scan from byte zero or call `bob capture-parse` on a note. Keep [CodeMirror’s Tab escape mechanism](https://codemirror.net/examples/tab/) available by using its keymap and letting Escape reach the host after clearing session state.

## Implementation I would choose

### A small catalog service inside Ledger Tools

Use the optional Node patterns in `236-plugin-stats-data.js` and the refresh lifecycle in `241tnb-plugin-snapshot-service.js`. Ledger Tools supports mobile, so keep the new service desktop-only with guarded imports. Never require Node at module load. No changes to `bob-cli`, Mac Capture or the vault format are necessary for the first release.

1. Resolve a trusted executable locally, following Mac Capture’s `SnipstopExecutableResolver.swift` candidates (`~/.cargo/bin`, `~/bin`, Homebrew, `/usr/local/bin`) plus conventional Linux user and system bins. Support an absolute machine-local override. Never accept an executable path from a note, synced vault setting or project file. Use direct process arguments, no shell, no vault working directory, no note text, and no `--project-dir`. Resolve config using `SNIPSTOP_CONFIG`, then XDG, then `~/.config/snipstop/snippets.yml`.
2. After layout is ready, run the two commands shown above against that same resolved file, asynchronously. Use Mac’s `SnipstopProcessClient.swift` bounds as a starting point, 5 s and 4 MiB per invocation. Require strict check success, no unexpected diagnostics and a valid export. Check file identity, size and high-resolution modification time around the pair. Discard and retry if changed. The pair can race with edits, and the check result has no revision to compare. Do a final conservative check on exported text for unresolved `#{name}` or `#[…]` markers and quarantine affected entries. A literal example can be hidden by this rule. Report the skipped count. If literal examples or variable support become important, add a filtered, diagnostic-bearing export upstream instead of growing a JS parser.
3. Accept schema 1, `profile: "obsidian"`, a valid revision, recognized mode, unique nonempty triggers, canonical references, expected types and UTF-16 fields. Check finite safe integers, nonnegative in-bounds ranges, no split surrogate pairs, strictly increasing positive indices and at most one final zero consistent with the exit. Permit a missing zero and non-monotonic locations. Reject unsupported line endings before insertion to prevent offsets shifting. Mirror the useful checks in `Sources/CaptureCore/SnipstopModels.swift:219–325`. Keep immutable exact, suffix and canonical search indexes in memory.
4. Watch the config’s parent to handle atomic renames. Debounce bursts, recheck on window focus and expose **Recheck snippets**. Keep one refresh in flight plus the newest request, drop late generations and cancel on unload. No process, disk read, full-document copy or vault traversal per keystroke. For a failed refresh keep the last good list visibly marked stale in the picker with insertion disabled. Suspend new direct expansions until a valid refresh succeeds. A valid empty catalog clears deleted entries. An already inserted session still finishes using its captured positions. Keep logs to count, revision prefix, timings and error category. No raw stderr, bodies, trigger history, queries or note excerpts.
5. Show a small settings readout with scope, availability, count and Recheck. Offer **Direct Tab**, **Picker only** and **Off** locally. Local settings may restrict exported eligibility, never broaden it. Start the pilot with explicit enablement. Once the compatibility checks pass, use Direct Tab where a valid catalog is present. Off tears down only the Snipstop service and field decorations.

### Native editor changes with a small session model

Register a [CodeMirror 6 editor extension](https://docs.obsidian.md/plugins/editor/extensions) with a per-editor state field and effect, using the host’s modules. Ledger Tools already loads `StateField`, `StateEffect`, `editorInfoField` and `syntaxTree` defensively. Resolve the note from the event’s editor and verify it matches the Markdown view, including pop-outs and splits. For palette entry isolate the [untyped editor bridge](https://docs.obsidian.md/plugins/editor/communicating) behind a checked adapter. If unavailable, disable the new route.

- **Insert.** Apply `changes`, first selection, a session effect and `scrollIntoView` in one dispatch. Use `userEvent: "input.complete"` and [`isolateHistory.of("full")`](https://codemirror.net/docs/ref/#commands.isolateHistory) to separate trigger typing, expansion and the next edit. See `248n-plugin-bank-note-stage.js:433` for the local import precedent. Never do a second edit after an uncertain dispatch. Navigation produces selection/effects only and adds no text history. Undo and redo clear session state. A redo restores text without resurrecting a stale field session.
- **Place.** JS string positions and the requested wire offsets are UTF-16. Add the replacement start exactly once. Use the first numbered range or the exit for plain text and zero-only entries. Honor the exported visit order, including repeated-index single visits, coalesced trailing exits and an interior `$0`. Never reparse `$` or convert the composed text to a second template syntax.
- **Indent.** For LF text, prefix each continuation line with the trigger line’s leading tabs/spaces. For each original offset `p`, add `indent.length × count(LF before p)`. Map start and end separately and transform the exit too. This matches `snipstop-core/src/session.rs`. For a two-space indent and synthetic `🧭 $1\n$2.`, offsets 3, 4, 5 become 3, 6, 7 relative to insertion. The first line already has its indentation.
- **Track.** Remap edits using the transaction’s changes. Empty stops stick right, ranged defaults and containing spans stick left at the start and right at the end. At the start of a nonempty replacement, explicitly test sticky-right behavior. I observed `mapPos(start, +1)` stay at the start there, while Snipstop’s `remap_sticky_right` maps it to the inserted end. For this edge use the actual changed ranges, or invalidate ambiguous edits. Retain a separate active edit range for nesting, since a zero-width stop can move as its contents grow.
- **Navigate.** Splice a child’s fields after the current stop, remap the parent first, resume the parent’s next field after the child and retain backward traversal. A plain child just edits the parent. Limit nesting to eight, with a safe refusal at the limit. Finish at the outer exit on one Tab, even if that point coincides with the caret. Skip intermediate child exit markers on the forward path. Preserve `Shift-Tab` history while active. No field UI for plain or exit-only entries.
- **Invalidate.** Clear on leaving the owned region, unrelated selection, multi-cursor, external replacement, file or view switch, destruction, undo/redo or explicit Escape/Ctrl-[. Keep the note text. Pass Escape through to Vim. Temporary focus in this picker is a special case. Save the originating view, file identity, document version, range, selection, mode and catalog generation. On acceptance, revalidate before one dispatch. If anything changed, do nothing and show “Note or snippets changed. Reopen the picker.” Never insert into the newly active note. Ignore late callbacks and duplicate acceptance.
- **Paint.** Use [editor decorations](https://docs.obsidian.md/Plugins/Editor/Decorations) derived from the state field. Do not write marker bytes or modify CodeMirror’s content DOM. There is no editor-wide listener on ordinary text when no session is active beyond tracking the last typing gesture.

## Alternatives and explicit adjustments to the brief

| Choice | What it buys | Why I would choose differently |
| --- | --- | --- |
| Copy Capture’s export and fallback exactly | Simplest consumer, good single-line filter | Loses both fences, imports Capture-only definitions and changes double-dash behavior even when the tool is absent. |
| Use SASE’s full registry or add a Bob CLI bridge | Rich prompt-specific values, potentially central policy | Introduces macro and project semantics into a note, or adds a version boundary without new data. Keep authoring and composition in Snipstop. |
| Use [CM6 native snippets](https://codemirror.net/docs/ref/#autocomplete.snippet), VS Code export or a generic expander plugin | Less session code | CM6 groups same-name fields and deactivates on leaving the active field. VS Code export omits suffixes by default. Translation loses the ready-made position plan and still needs custom nesting, context and key ownership. |
| Build a standalone Obsidian plugin | Independent disablement, distribution outside Bob | Competes for the existing Tab binding and would have to coordinate the bank and Gap Note guards. Revisit only with a stable host routing API or a second non-Bob deployment. |
| Add `--profile obsidian` now | Central filtering and a future independent Tab policy | The existing named scope works for the current catalog. Make an upstream profile the next step if the two-command check proves fragile, filtering grows, or host eligibility must diverge. |

**Changes I am proposing, beyond the task text**

1. Target desktop Markdown Source and Live Preview first. Defer mobile, Reading view, properties, Canvas, Command Mode and Bob’s modal text fields. The latter already have completion and recall key owners. Later opt in eligible free-text controls via `bob-navigation-hotkeys/src/189b-prose-field-controller.js` and `api.proseField` with a separate undo adapter. Never attach a global textarea listener.
2. Include multiline templates on standalone lines, keep SASE-only and Capture-only entries separate, and inherit the exporter’s current Capture eligibility settings. Keep management in Snipstop. Do not add a second catalog, a snippet editor, project discovery or live `#[…]` interpretation in existing notes.
3. Require fresh typing for direct Tab, limit attached double dash, and avoid a new global shortcut. Keep list shifts available on revisited text. Protect field navigation even inside inserted fences. End sessions on editor Escape, while picker Escape restores the session. At the depth limit preserve the outer fields instead of silently discarding them.
4. Make stale catalog entries read-only and omit Capture’s built-in fallback. An occasional missed expansion has a cheap recovery. Silently inserting a deleted template in a durable note is harder to discover.

## Evidence and acceptance before rollout

`decisions:q-and-ctrl-bracket-mirror-esc` governs the picker. `decisions:mac-capture-is-a-thin-client` and `decisions:capture-keystrokes-have-latency-budgets` govern Capture. I use them as precedents for keeping semantics in the engine and avoiding work on keystrokes. They do not impose Mac budgets on Obsidian.

**Verified in research.** The installed scoped exporter matched all four UTF-16 expansion cases in Snipstop’s `fixtures/golden_vectors.json`. A small disposable JavaScript replay using CodeMirror changes reproduced all 17 expected steps in its three session traces, including nesting, retreat, out-of-order fields and a family emoji. Those are raw engine transitions. The editor’s one-key exit policy needs separate tests. In jsdom 26.1, CodeMirror state 6.7.6, view 6.44.2 and commands 6.11.2, a highest-priority Tab replacement of `🧭 send` selected `what` at [8,12), stayed selected after settling, and two undo operations separately reverted the next edit and expansion. The same probe passed with `@replit/codemirror-vim` 6.4.0 in insert mode. These probes exercised individual editor operations.

**Unverified in the host.** The isolated Linux Obsidian renderer exited before the synthetic plugin could run. Actual Obsidian key order, theme rendering, Vim handling, pop-out focus, IME and Mac behavior remain to be checked. No live notes, installed plugins or configuration were changed.

| Gate | What would convince me |
| --- | --- |
| Catalog and model | Pin synthetic UTF-16 fixtures from the cited Snipstop revision. Test aliases, literal dollars, repeated and sparse indices, default ranges, child push/return/retreat, empty and interior exits, depth 8, indentation, ZWJ, combining marks and surrogate rejection. Test stale and out-of-order refreshes, absent CLI, missing file, valid empty file, malformed data, oversize output and atomic saves. |
| Editor coexistence | Exercise the real highest-priority handler alongside the existing snippet, Bank Row and Gap Note tests. Verify `ta`, `D-1`, `dt0`, `se` in parentheses, single and repeated dashes, trigger collisions, ordinary bullets, task prose, links, emoji, tables, YAML, IME, multiple carets and both generated fences. A declined key produces zero Snipstop transactions and falls through once. |
| Desktop pilot | Use the scratch-vault pattern in `scripts/obsidian-editor-viewport-e2e.cjs`. Exercise actual keys with Vim on/off, Source and Live Preview, two notes, split views, pop-outs, undo/redo, rapid reloads, picker-open edits, and unloading mid-refresh. Inspect light/dark and narrow screenshots, native selection, VoiceOver, Escape then Tab, and the absence of persisted decoration text. |
| Cost and reversibility | Proposed targets on the target desktop are under 2 ms p95 for warm routing before dispatch, under 16 ms for local filtering, under 100 ms to first warm picker paint, and zero subprocesses per keystroke. Compare short and long notes with the real catalog and 10× synthetic entries. Picker-only and Off must immediately restore ordinary Tab behavior outside legacy Bob shortcuts. |

Implement in Ledger Tools’ `src/` fragments and `fragments.json`, keeping each hand-edited fragment at or below 1,000 lines. Add tests to the explicit unit scripts. Run `npm ci` after checkout. Build, regenerate the inventory and verify with `npm run build`, `npm run docs:gen`, `npm test`, `npm run validate` and `npm run docs:check` in that order. Deploy the verified change through `bob plugins sync`. Start with the loader and picker plus one undoable insertion, then field navigation and guarded Tab, then test the combined experience on desktop before enabling direct expansion by default.

## Recommended solution

Ship **one Snipstop integration in Bob Ledger Tools**. Load `snipstop export --scope obsidian --format json --offsets utf16` off the typing path, validate it, and share it between an explicit five-row picker and the existing Tab dispatcher. Make the first demonstration a phrase, a nested two-field sentence and a fenced code block, followed by a normal list indent and Undo. If those gestures feel ordinary and the note contains only what the writer expected, the feature has earned its place.
