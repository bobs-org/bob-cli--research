# Spellcheck in the capture panel

**Decision brief for Bryan · bob-cli-19k · cdx · 28 December 2026**

**Build it for the main Mac draft.** A typo in a one-line task can live in the vault for months. Give it a familiar dotted underline and a quick way to fix it. A user who hits Return without looking should capture exactly the same draft as before. The design succeeds when the only time spelling changes anything is when Bryan picks a replacement.

## What it should feel like

Imagine typing this with another app still frontmost. The dots represent a single underline in the editor.

```text
  Send reciept to Jo @fnce
       ·······
```

The route keeps its normal blue. The word keeps its normal ink. The line, preview and footer stay put. No badge, issue counter, extra card, notification, confirmation or red error state. When there is no issue, there is no new visual element.

**Press ⌘; or Control-click the dots.** A standard Mac menu opens next to the word. This sketch shows the keyboard version. The system supplies the actual guesses.

```text
  Send reciept to Jo @fnce
       ·······
       ╭─────────────────────────╮
       │ Spelling for “reciept”  │
       │   receipt               │
       ├─────────────────────────┤
       │   Ignore in This Draft  │
       │   Next Misspelling      │
       ╰─────────────────────────╯
```

Choose **receipt**. Only that occurrence changes. If the caret was at the end of the line it stays there, adjusted for the edit. If it was inside the word it lands at the corrected word’s end. The normal preview catches up. One ⌘Z brings back the typo and original caret. Esc while tracking dismisses only the menu. Return outside a menu keeps all existing meanings. Neither Tab nor Space accepts a correction.

### Requirements I would add or narrow

The current task asks for spellcheck without prescribing an engine or interaction. Its predecessor was canceled. The current task has no feedback specifying which approach to avoid. These choices are recommendations.

- **One surface.** Check authored titles, notes, requirement text, Work Log prose and multiple items in the same draft. Leave picker filters, Go To, separate event-note and snippet editors, previews, Refs and saved content alone.
- **Suggestions only.** No automatic spelling changes, grammar review, AI proofreading, submit gate or vault dictionary. Explicitly disable automatic spelling correction in this editor even if currently inherited from the system. Preserve smart quotes, existing text replacements, smart-dash suppression and Bob’s deliberate expansions. This is a change for someone who currently relies on inherited autocorrection.
- **Default on, one live switch.** Put **Check spelling in Capture** beside Typing Tips in Settings. Caption it “Press ⌘; or Control-click an underlined word to see suggestions. Spelling never changes automatically.” Off cancels work and removes spelling marks without disturbing other highlights. Follow `AppSettings.swift:85,305`, `SettingsView.swift:332` and `AppDelegate.swift:241` for persistence and live updates. No per-vault setup.
- **Bias toward silence.** Ordinary names may still get a mark. **Ignore in This Draft** handles repeated occurrences without teaching macOS a permanent word. Skip ambiguous technical text even if that occasionally misses a typo. Publish that limitation.

## What the editor and parser actually do

I inspected bob-cli `34d1ae7c6` and bob-mac-capture `16060aa93`. Source locations below are relative to those revisions. I ran read-only, synthetic `capture-parse` probes with isolated home, config and Bob directories using installed Bob `0.10.0+333.gd0d1c4a`, grammar 65. The installed revision and checkout have no diff under `src/native/capture*`. This was Linux research. I did not run the Mac UI, measure Mac latency, or test a particular system dictionary.

| Evidence | Design consequence |
|---|---|
| Mac `Package.swift`, `Sources/BobMacCapture/CapturePanelView.swift:2515–2579` and `CaptureEditorState.swift:18–54` | macOS 26, attributed SwiftUI [TextEditor](https://developer.apple.com/documentation/swiftui/texteditor) with bound selection. Editing plain characters triggers analysis. Attribute transforms preserve the cached plain draft. Keep that editor. |
| `CaptureEditorTextConfiguration.swift:16–73`, `CapturePanelController.swift:678–695,779–789,1243–1249` | The explicit draft configuration currently disables only smart dashes. The recursive helper touches **every editable text view** and skips a later walk while its weak cache is attached. It does not prove spelling is off. Apply any spelling policy to the verified draft only. |
| `CapturePickerFilterField.swift:185–187`, `CaptureSnippetCardFields.swift:173–178`, `GcalNoteEditorTextView.swift:88–89` | Other fields have deliberately different policies. Respect those boundaries, including when SwiftUI remounts the editor. |
| `CapturePanelModel.swift:7949–7970,28049–28100,32013–32079,32166–32265` | Selection alone can advance analysis generation. Writing attributes inside a selection callback can wedge the UI. Existing highlighting defers through composition or a live selection, then checks the parse, client and exact bytes. |
| `CapturePanelModel.swift:32347–32355,32412–32425,32501–32572` and `CaptureDraftUndoManager.swift` | Repaint clears underline attributes. Notebook sections can have purple dots, unknown types orange dashes and template errors red lines. Spell marks need an explicit place in the paint order. Attribute-only changes must preserve undo and redo. |
| CLI `docs/capture.md:12300`, `src/native/capture_language/editor_model.rs:9`, `src/native/capture_parse.rs:798–804,6670,7356`, Mac `Sources/CaptureCore/CaptureTextRanges.swift:106–145,206–224` | Bob already returns ordered half-open UTF-8 ranges in original input, diagnostics and separate TODO marks. Use original text and existing validation. Normalized bodies, rendered previews and searches for a repeated word lose position. |

### A small experiment that changes the design

I placed the same string, `reciept`, in prose and protected positions. I labeled the intended locations before comparing policies, first on 24 drafts and then on 14 boundary cases. This measures **what text a checker would be allowed to see**. It says nothing about which words Apple would flag. A protected hit is a possible nuisance or an unsafe target for a suggestion.

| Policy over 38 synthetic drafts | Prose positions exposed, want 39 | Protected positions exposed, want 0 |
|---|---:|---:|
| Entire raw draft | 39 | 32 |
| Exclude every Bob span | 38 | 11 |
| Bob spans with one prose exception, plus limited vetoes | 38 | 2 |

The simple exclusion loses `x fixed reciept` because `pomodoro_close_log_summary` covers the prose. Add a wikilink and Bob emits the link parts instead, so the same word suddenly qualifies. Conversely, a standalone URL has a `ref_url` span, while an inline URL, backticks and an email address can have no spans. A TODO owner is in `todo_marks`, independent of syntax spans.

The third policy passed all 53 positions in the first set. On the second set it exposed a relative Markdown destination and a bare filename, and hid prose joined by a slash. The full vectors and rules are below. **A few targeted vetoes buy most of the benefit.** The remaining gaps concern technical typography. They give us little reason to change Bob’s capture language.

## Which implementation earns its cost?

| Approach | Benefit | Cost and verdict |
|---|---|---|
| Enable continuous checking on the backing text view | Smallest change. Excellent control experiment for native underlines and menus. | No Bob exclusions. Two identical strings can be a typo and a route in the same line. Native Ignore by word hides both. The [checking](https://developer.apple.com/documentation/appkit/nstextview/iscontinuousspellcheckingenabled), [correction](https://developer.apple.com/documentation/appkit/nstextview/isautomaticspellingcorrectionenabled) and [grammar](https://developer.apple.com/documentation/appkit/nstextview/isgrammarcheckingenabled) controls are separate. Try on a Mac to establish the baseline. |
| Filter native results through an AppKit delegate | Can keep native spelling UI if you own the text view. | [Result filtering](https://developer.apple.com/documentation/appkit/nstextviewdelegate/textview%28_%3Adidchecktextin%3Atypes%3Aoptions%3Aresults%3Aorthography%3Awordcount%3A%29) uses ranges relative to the checked range. [Indicator filtering](https://developer.apple.com/documentation/appkit/nstextviewdelegate/textview%28_%3Ashouldsetspellingstate%3Arange%3A%29) controls display. Neither guarantees synchronization with Bob’s later parse. Taking over SwiftUI’s delegate, forwarding private behavior or replacing the editor risks binding, IME, undo and layout regressions. Reject here. |
| **Existing Bob ranges + asynchronous NSSpellChecker + existing painter** | Keeps Apple language support and Bob’s syntax ownership. One filtered list drives both markings and edits. No CLI change. | Own the menu and lifetime of a small list of ranges. Test on the real panel. **Best fit.** |
| Bob emits a new positive list of prose ranges | Strongest shared semantics for several clients or complex Markdown. | New producer, fixtures, protocol documentation, compatibility behavior and per-parse work. Revisit if technical false positives persist or another client needs the same distinction. |
| Bundle dictionaries, run a CLI linter or call a remote service | Could tune vocabulary or add grammar. | Dictionary updates, more scheduling or disclosure of draft text, with the same eligibility problem. Outside the useful scope. |

Apple documents [setSpellingState](https://developer.apple.com/documentation/appkit/nstextview/setspellingstate%28_%3Arange%3A%29) for temporary indicators. That contract does not guarantee suggestion menus or persistence through SwiftUI repaint. A short hosted comparison is worthwhile if native accessibility is better. Ship **one** renderer. Avoid reaching through [NSTextView.layoutManager](https://developer.apple.com/documentation/appkit/nstextview), which can switch the text system into compatibility mode.

## Recommended design in detail

### 1. One filtered copy, never an edited draft

Use a pure `CaptureCore` helper plus a small app-side coordinator. Keep the filtering and scheduler out of the large panel model. Feed them from the accepted parse and existing editor lifecycle. Follow `decisions:mac-capture-is-a-thin-client`.

1. Require a current, supported parse with the same client, analysis generation and **identical UTF-8 bytes** in `parse.input`, `plainDraft` and the live editor. A missing, failed, stale or malformed reading yields no actionable marks. Unknown span kinds are protected. Leave capture compatibility unchanged. On older Bob versions lacking reliable opaque recipe spans, suspend this optional feature, using the existing `CaptureGrammarGate.supportsSaseBlocks` capability.
2. Reuse `validatedSpanRanges` and convert with `NSRange(range, in: draft)`. Protect every span except the explicit `pomodoro_close_log_summary` prose exception. Also protect TODO **headers** and ranged diagnostics. Keep TODO bodies eligible except where another exclusion wins. Skip ambiguous record values, drawer titles, link aliases, template slots, machine names and whole opaque recipe payloads in v1. A zero-width placeholder protects no letters. For an unranged blocking parse error, skip that reading.
3. Add a bounded pass over original text for generic code, URLs, email, paths and identifier-shaped tokens. Extend the tested baseline to handle backtick runs and fences, simple Markdown destinations and filename-like tokens. Preserve ordinary punctuation, contractions, accents and non-Latin words. Keep slash-joined tokens quiet for now. Avoid guessing capture syntax in Swift. `CaptureSnippetProseGuard.swift` has useful examples, but its trigger-oriented API scans prefixes, permits missing parses and sometimes allows recipe text. Calling it for every word would be slow and incorrect. Avoid using palette category `.neutral` as authority because new kinds default to it.
4. Union the exclusions. Build an ephemeral checking string by replacing protected content with a space **per UTF-16 code unit**, retaining CR/LF and all unprotected characters. Never insert this copy into the editor. Request the whole copy from offset zero. Reject zero, invalid, overflowing, overlapping, split-grapheme, masked or truncated-word results. Require that the original and checked substring match exactly and that the result belongs wholly to one eligible run. Use a sorted sweep, without rescanning the draft per word. Never replace by searching for a string.

A measured example is `🍏 Café reciept #reciept` with decomposed é. Bob’s type range is bytes [20,28), AppKit’s range is UTF-16 [17,25). With composed é those become [19,27) and [16,24). Swift string equality can consider the drafts equal. Use `.utf8.elementsEqual`, as in `CaptureLiveTodoHostedTests.testMarksPaintOnlyTheBytesBobRead`.

If more capture-specific exceptions emerge, move that decision to the producer. An additive optional `prose_ranges` on the existing schema-1 `capture-parse` response could give ordered original-input byte ranges, with an empty list meaning no prose and absence indicating an older producer. Reuse Bob’s code scan in `src/native/capture_links.rs:227,1164` and study `task_todos/mask.rs:55–81` before extracting common exclusions. Its rules for strikeouts, comments and links belong to TODO detection. Preserve those separately. No change to how captures parse or write.

### 2. Run after typing settles

- On the verified main editor, turn off automatic spelling correction, built-in continuous checking and grammar while Bob owns this policy. Keep those off with the feature disabled so “off” actually removes marks. Use `canBeDraftEditor` plus live identity, window and responder checks. Reconcile settings on attachment, replacement and focus. Keep the existing cache optimization and do not reconfigure the whole view tree on each key. Verify that stock contextual toggles cannot silently start a second checker.
- Start with **300 ms after the last character edit** and a matching parse, whichever comes later. Avoid adding two serial debounces. Defer the word being typed until a boundary or about **700 ms** of stillness so the last word of a one-line draft eventually gets checked. Reuse a result on that timer. Explicit ⌘; includes the current word. These timing choices are tuning proposals.
- Use [NSSpellChecker.shared](https://developer.apple.com/documentation/appkit/nsspellchecker) lazily and [requestChecking](https://developer.apple.com/documentation/appkit/nsspellchecker/requestchecking%28of%3Arange%3Atypes%3Aoptions%3Ainspelldocumentwithtag%3Acompletionhandler%3A%29) for spelling only. Maintain one in-flight request and the newest pending snapshot. The callback can arrive on an arbitrary context. Return value data to the main actor before touching UI. Bound waits, retire timed-out tickets, drop late responses, avoid automatic retry loops and never block submit or preview. No extra Bob process, vault access, clipboard read, text log or app network request. The user’s configured macOS spelling service sees eligible text. Avoid blanket promises about every installed service.
- Key results by draft lifetime, edit revision, Bob identity, exact input and exclusions. A caret-only reparse can reuse the checked text once the **new** parse confirms the same mask. Never authorize a menu action from an old revision, even after A → B → A. On edit immediately retire affected targets. Preserve already proven marks on unchanged earlier words only if their ranges and protection are still valid. No speculative shifting through arbitrary edits.
- Keep a [unique document tag](https://developer.apple.com/documentation/appkit/nsspellchecker/uniquespelldocumenttag%28%29) for the living draft. [Ignore](https://developer.apple.com/documentation/appkit/nsspellchecker/ignoreword%28_%3Ainspelldocumentwithtag%3A%29) retires outstanding results and rechecks that draft. Retain the tag across Escape/reopen and failed submit. Stop work while hidden. [Close the tag](https://developer.apple.com/documentation/appkit/nsspellchecker/closespelldocument%28withtag%3A%29) on successful capture, discard, stash, replacement with a different draft or teardown. Stash restores start fresh. Persist neither words nor suggestions.

### 3. Paint quietly and correct deliberately

**Paint.** Use the existing guarded `editor.transformAttributes` path. Compose a thin `NSUnderlineStyle([.single, .patternDot])` in dynamic system red only on eligible runs free of a higher-priority underline. No font, background, ink, line-height or character change. Preserve the gold TODO treatment and picker wash. A result refresh reuses the common paint path without requesting analysis. Clear inherited marks on edit and reapply current marks after the normal underline reset. Never publish inside the selection callback. Hold paint during marked input, range selection or a modal edit and retry safely after it ends. On/off, repeated painting and clearing must leave redo intact.

**Keyboard.** Adapt the familiar [Mac spelling gestures](https://support.apple.com/en-ie/guide/mac-help/mchlp2299/27/mac/27). Route exact ⌘; locally while the draft owns focus. The app’s `AppDelegate.makeEditMenu` has no spelling action. `CaptureKeyCommandRouter.typedEqualsProbeKey` already excludes Command from the plain semicolon alias. Keep the chord out of the global hotkey registry. Resolve the mark under the caret first, otherwise the next one, wrapping once. “Next Misspelling” advances past that target. Keep the typing caret unchanged when browsing. Scroll the target into view and anchor at [firstRect](https://developer.apple.com/documentation/appkit/nstextinputclient/firstrect%28forcharacterrange%3Aactualrange%3A%29). If checking is pending, expedite once and cancel the open intent on any intervening input, focus or selection change. Announce “No spelling suggestions” on a completed clean check, “Spelling unavailable” on failure, only after explicit invocation. Give the draft a VoiceOver action for spelling and expose the target and suggestions as named menu items. No narration while typing. Avoid raw [checkSpelling:](https://developer.apple.com/documentation/appkit/nstext/checkspelling%28_%3A%29), which searches the whole text.

**Pointer.** After the existing type-ahead flush in `CapturePanelController.handleMonitoredEvent`, hit-test only secondary click or Control-click on an actual mark using [characterIndex(for:)](https://developer.apple.com/documentation/appkit/nstextinputclient/characterindex%28for%3A%29) in screen coordinates. Preserve ordinary contextual editing. Prototype prepending the spelling group to a per-event copy of the view’s [context menu](https://developer.apple.com/documentation/appkit/nsview/menu%28for%3A%29), retaining Cut, Copy, Paste and accessibility. Validate actual selection behavior and duplicate entries on macOS 26. If copying breaks edit actions, offer an explicit spelling menu on Control-click over the exact mark and preserve the normal secondary-click menu. Test whether the system distinguishes these events before promising that fallback. Do not take over SwiftUI’s delegate. The existing [local monitor](https://developer.apple.com/documentation/appkit/nsevent/addlocalmonitorforevents%28matching%3Ahandler%3A%29) can leave unrelated events untouched. [NSMenu](https://developer.apple.com/documentation/appkit/nsmenu/popup%28positioning%3Aat%3Ain%3A%29) handles tracking, arrows, Return and Escape. Verify key-up and repeats never submit or hide the panel accidentally. Finish menu tracking before editing and use the expected selection after any native contextual selection. See Mac `Refs/RefsPanel.swift:283–326` for an in-app example.

**Action.** Fetch up to five distinct [guesses](https://developer.apple.com/documentation/appkit/nsspellchecker/guesses%28forwordrange%3Ain%3Alanguage%3Ainspelldocumentwithtag%3A%29) on demand against the same copy, word range and tag. Respect the system language and returned orthography. With no usable guesses, keep Ignore and manual editing. Exclude empty, unchanged, control-bearing or syntax-bearing replacements. Never learn globally as a side effect.

On acceptance revalidate the target, expected selection, current word bytes, editor identity, draft revision, masks, read client and live editable state. Abort during composition, a multi-range selection, a picker, a snippet session, a pending rewrite or a submit. An expired choice does nothing. Apply one plain-text replacement via the focused `CaptureNativeRewriteEdit` path with caret restoration and undo boundaries (`CapturePanelController.swift:58–76,1869–1951`). Avoid its picker fallback. Use one normal model update and analysis, suppressing duplicate echoes and typed-key intent. Keep `decisions:capture-type-expansion-types-the-lead` intact, including its separate undo groups and Return guard. No capture, automatic marker expansion or whole-draft reassignment from a spelling reply. Subsequent preview and submit still belong to Bob.

## How to decide it is ready

Start with a hosted Mac prototype of **one fake mark next to a route** and a real control-click. Compare the unmodified flags and native continuous checking. Prove the chosen renderer survives Bob repaint, the context menu preserves normal editing, and one correction is undoable before building out rules. If the panel cannot safely host the interaction, address that first. A rewritten editor would be a separate decision.

| Verification | Passing result |
|---|---|
| Portable `CaptureCore` fixtures | Exercise the cases below, unknown and malformed spans, repeated words, emoji, combining characters, CRLF, right-to-left and mixed-language prose. Round-trip byte and UTF-16 ranges. Invalid ranges never trap or become edits. |
| Fake checker and clock | Out-of-order, late, missing and empty replies, changing parse or client, active-word delay, disabling, clear/restore, hide/reopen, cancel and failure. No stall, stale action, cross-draft ignore, extra subprocess or edit on a paint. |
| Hosted `BobMacCaptureTests` | Extend `CaptureEditorTextConfigurationTests`, `CaptureLiveTodoHostedTests`, `CaptureUndoHostedTests` and `HostedCaptureEditor`. Include native composition, selected text, smart dashes/quotes, a bare semicolon alias, type lead undo, picker acceptance, snippet Tab, paste, stash and immediate Return with work in flight. One accepted suggestion makes one undo step and one normal analysis. Compare submitted bytes before and after. |
| Interactive macOS 26 | Use an enabled-language dictionary. Check final-word typos, guesses, no guesses, ignore, two monitors, wrapping/scroll, dark/light, Increase Contrast and VoiceOver. Compare panel height and caret, menu dismissal, app activation and native edit actions. Never pin exact Apple suggestions in CI. |
| Performance | Compare off/on on the same Mac with single lines, rapid edits, a large paste and many markers. Record only timings/counts. Use `scripts/dev/bench_capture` for CLI baselines and Mac `Scripts/capture-perf-report` plus spelling request/paint and menu-open signposts for the app. Check for cold first-use stalls and repeated full scans. |

Follow `decisions:capture-keystrokes-have-latency-budgets` and `docs/develop/capture-performance.md`. Keep Mac p95 hotkey ≤60 ms, type/name ≤50 ms, picker open ≤100 ms, local filtering ≤16 ms, preview settle ≤150 ms, first parse after commit ≤25 ms and related tasks ≤50 ms. A budget miss or regression over 20% blocks landing unless a new decision accepts the tradeoff. The spelling settle timer does not extend the preview budget. The CLI bench alone cannot verify an app feature.

Document the supported behavior in Mac `docs/capture-panel.md`, `docs/keyboard.md` and `docs/settings.md`. Follow the repo’s docs and portable checks, compile the Mac targets, and use the required monitored `Scripts/macos-ci-check` before landing and `--landed` after pushing. This report changes no product code.

## Reproducible probe notes

Each line is an independent argument to read-only `bob capture-parse -f json -- <draft>`. Decode the quoted draft as JSON first. Use empty, disposable `HOME`, `XDG_CONFIG_HOME` and `BOB_DIR`. The left column labels each literal occurrence of `reciept`, in order, even inside another token. **1** means expose to spelling and **0** means protect. These are my design judgments.

To reproduce the third policy, exclude occurrences intersecting any non-summary span, ranged diagnostic or TODO header. In the original text, also find simple backtick runs or whitespace-delimited tokens with the Python pattern `\x60[^\x60]*\x60|\S+`. Veto a match if it starts with a backtick, contains `@`, `/` or `_`, or matches `[a-z][A-Z]`. Convert positions to UTF-8 bytes before comparing. This intentionally small experiment does not implement the proposed richer filename or Markdown safeguards.

```text
10   "Send reciept @reciept"
10   "🍏 Cafe\u0301 reciept #reciept"
1000 "Check reciept [[reciept#reciept|reciept]]"
10   "Link reciept ((reciept))"
110  "Check reciept\n- [ ] reciept ^reciept"
100  "reciept &reciept:reciept"
10   "Check reciept %sase: reciept"
10   "Check reciept\n```sase\nreciept\n```"
1    "x fixed reciept"
10   "x fixed reciept [[reciept]]"
0    "!reciept"
0    "https://reciept.test"
10   "Email reciept to reciept@exmple.test"
10   "Read reciept at https://exmple.test/reciept"
01   "Review `word reciept here` for reciept"
10   "Fix reciept at src/reciept.swift"
101  "Send reciept to TODO(reciept): reciept"
1000 "Try reciept @reciept+reciept %o:reciept"
101  "Fix reciept\n\n@reciept Repair reciept"
1    "Please log reciept %z1415"
10   "Check reciept against recieptCode"
101  "Do reciept\n- **reciept**\n  - reciept"
10   "Bring reciept for [link](https://example.org/reciept)"
10   "%t Send reciept {0}\n\nreciept"

0    "See [details](reciept) today"
11   "Mention (reciept) or 'reciept'"
0    "Open reciept.md"
1    "reciept/voucher overdue"
0    "Check `reciept"
1    "Return to reciept ASAP"
1    "Cover reciept in **bold**"
1110 "Fix the reciept\n- [ ] Verify reciept\r\n- [ ] reciept ^reciept"
1    "Discuss Brien's reciept with Zoë"
1    "Re-read reciept’s details"
1    "Discuss reciept with @yourname"
0    "See `word` then `reciept code`"
1    "Review [reciept now](wiki)"
1    "reciept周"
```

Three boundary cases deserve permanent regression coverage. The simple policy passed `[details](reciept)` and `reciept.md` to the checker and suppressed `reciept/voucher`. Protect destinations and likely filenames in the first release, and explicitly accept the occasional slash omission. Reconsider that heuristic if real use shows a higher cost.

## Recommended solution

Ship **default-on, suggestion-only spelling in the main Mac draft**. Use the current Bob parse to protect syntax, check a filtered copy asynchronously with macOS, draw one quiet dotted line, and make ⌘; and Control-click converge on the same verified, undoable edit. Keep the rest of Capture unchanged. Revisit Bob’s protocol only if real examples show its existing ranges cannot protect the text that matters.
