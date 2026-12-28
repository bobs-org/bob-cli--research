# Spellcheck for the capture panel

> **Question.** What is the best way to spellcheck Bob Mac Capture's capture panel, and what should change in the obvious plan before anyone builds it?
>
> Bead `bob-cli-19k`. The capture panel is the Mac window, not an Obsidian editor. Yesterday's measurement report (`research:202612/capture_panel_spellcheck/capture_panel_spellcheck.md`, bead `bob-cli-18y`) is the evidence this design keeps. The span map below is new, from `bob capture-parse` grammar 65 on 2026-12-28.

## Recommendation

Build a quiet, advisory mark. bob names the prose. The Mac asks the system spell checker only after the draft settles. The app paints a dotted red underline on the finished word, and offers fixes in the same kind of menu completion already uses. Return still captures.

![When does a word earn a spelling mark?](capture_panel_spellcheck_design__grk_marks.png)

*Figure 1. A mark appears only after the draft settles, only inside bob's prose, and never on the word the caret is still in. Return still captures. Rendered 756 × 934 px, fit 86.4%.*

This is a good idea. Task titles, note bullets, and close-log lines are the prose Bryan rereads in walks and on the day ribbon. The capture panel is where that prose is born, and it is the one editor that cannot flip on macOS's own spellcheck switch. Yesterday's probe showed why: bob's color pass wipes the system dots, and the SwiftUI switch that keeps them also turns autocorrect on.

It is a bad idea if the first version underlines routes, tags, `bob-cli`, and the word currently being typed, or if a typo grows a dialog in front of Return. That version would train Bryan to ignore red, and then the feature is dead.

The resting panel stays as calm as it is today. Dots show up on a pause, on a finished word, in prose only. The footer grows one quiet line when the caret sits in a marked word, and nowhere else.

```text
Recieve the build from athena                         @dev
   ······

footer, only while the caret is inside that word:
receive                                         Capture
```

Click the dots, or press ⌘;, and a short menu opens under the word. It uses the completion menu's type, width, and keys. Three guesses, then Learn and Ignore. Return replaces the word only while this menu is open. Escape closes the menu and leaves the panel up. With the menu closed, Return captures the draft, dots and all.

```text
Recieve the build
   ┌──────────────────┐
   │ receive          │
   │ recieve          │
   │ recieves         │
   ├──────────────────┤
   │ Learn word       │
   │ Ignore           │
   └──────────────────┘
```

## What to keep from yesterday

The engine choice is right, and the numbers are good enough to stop shopping.

| Fact | Measured on the Mac, 2026-12-27 |
| --- | --- |
| Check a 120-character draft | 0.9 ms p95 |
| Check 1,500 characters | 3.9 ms p95 |
| Typos caught, of 1,000 | 989 |
| Right fix in the first three guesses | 913 |
| Autocorrect wrong | 138 of 954 automatic fixes (14%) |
| Hunspell flags, same filter stack | about 2× the macOS checker |

Hunspell inside bob loses on noise and on a 13–19 ms dictionary load every process. A LanguageTool or model call loses on latency, network, and style edits nobody asked for. The SwiftUI `.autocorrectionDisabled(false)` switch loses because it ties spellcheck to autocorrect, and because the native dots vanish when the panel repaints bob's colors.

bob names the ranges. The app checks and paints. That split matches `decisions:mac-capture-is-a-thin-client`: grammar stays in bob, pixels stay in the app. No new process, and nothing on the keystroke path that grows with the vault, which is what `decisions:capture-keystrokes-have-latency-budgets` requires.

I did not re-run that bench. The design below assumes those numbers, and it says where a new bench is still owed.

## Requirement adjustments

The task is one line: implement spellcheck. Yesterday's plan filled that in with five steps. These are the changes I would make before that plan is built. Each one is a requirement change, not a polish note.

1. **Advisory, never a gate.** A draft full of dots still captures. No confirm dialog, no "fix spelling?" step, no change to the Capture button. This follows `decisions:similar-tasks-are-a-settled-heads-up`: a heads-up never intercepts Return.

2. **Marks wait for a settle, and they skip the live word.** Yesterday's plan checked on every parse and skipped the word being typed. Keep the skip. Move the check off the keystroke paint path onto the same kind of settle the similar-tasks band already uses (about 350 ms with no edits). While the user is still typing, hold the marks whose text is unchanged, and drop a mark the moment the bytes under it change. A 1 ms check is cheap. A red flash on every half-typed word is not. The rare 250 ms first call to a cold spelling service must not sit on the 50 ms keystroke lane.

3. **Prose is a new field, not a new span kind.** Yesterday said to add prose ranges to `capture-parse`. Do that as a sibling array, `prose: [{start, end}]`, on the existing `schema_version: 1` object. `CaptureSpan.kind` is a free string, and `captureSemanticCategory` paints every unknown kind as `.neutral`. An older Mac app, which installs separately from bob, would then tint every title. A new JSON field is ignored by Codable. A new span kind is not.

4. **Prose is not "whatever has no span today."** I parsed representative drafts. The gaps include URLs, inline code, hyphenated names, bullet markers, and `**` drawer stars. The spans include real prose the gaps miss: close-log summaries, wikilink aliases, and relation labels. A checker aimed at the gaps would nag `https://` and miss `teh` inside `[[note|teh alias]]`.

5. **Paint with the AppKit underline key the clearer already resets.** Yesterday's probe, in a small `TextEditor`, found that `NSUnderlineStyle` never reached the screen and told the app to use SwiftUI's `Text.LineStyle` (a bare `.single`). In the shipping painter the opposite bug is already filed. `clearEditorHighlightAttributes` assigns `NSUnderlineStyle([])`. Link underlines and template diagnostics assign bare `.single`, which lands in SwiftUI's key and is never cleared (`bead:bob-cli-12n`, still ready). Endpoint underlines assign `NSUnderlineStyle.single` on purpose, and the comment in `paintHighlighting` says why. Spelling marks must use that AppKit key, dotted, so the existing clear removes them. Fix the two stuck `.single` sites in the same change. Otherwise a stuck link line will sit under a spelling mark and look like spellcheck cannot make up its mind.

6. **The menu is a completion menu, and ⌘; does not jump the caret by surprise.** ⌘; is free: the semicolon alias bails out when Command, Control, or Option is held (`CapturePanelController`, the modifier guard above the `;` arm). Use it. If the caret is already in a marked word, open that word. If it is not, move to the next mark and open it. Clicking the dots opens the menu in place and does not move the caret. While any other menu or picker is open, ⌘; does nothing. Return replaces only while the spelling menu is open. The first Escape closes the menu and leaves the panel open, the same as completion. Learn and Ignore are rows in that menu, not a second card.

7. **No vault scan, and no hyphenated tokens, in the first version.** Yesterday's sixth step, "ignore words found in three or more notes," waits. It teaches repeated typos, it reads the vault when the panel opens, and Learn already writes the macOS user dictionary. Also exclude any token that contains a digit, `_`, `/`, `@`, `#`, `%`, or a hyphen. That drops `bob-cli`, `bob_sync`, `P2`, and `@unknown-route` (a hyphenated `@` token is unspanned today). The cost is that `well-known` is not checked. In this vault the identifiers outnumber the hyphenated English words. Apostrophes stay, so `don't` is one word.

8. **Turn autocorrect off in the policy the panel already has, and leave the system language alone.** `CaptureEditorTextConfiguration.configure` disables smart dashes and leaves every other substitution alone, including whatever autocorrect the backing `NSTextView` inherited. Set `isAutomaticSpellingCorrectionEnabled = false` and `isContinuousSpellCheckingEnabled = false` there. The second flag stops AppKit from drawing a second set of dots that the color pass will wipe. Do not set SwiftUI's autocorrection back on to "get spellcheck." Use the system spelling language. Do not hardcode English, and do not add a language picker.

9. **One settings switch, on by default.** "Check spelling" next to the similar-tasks switch. When it is off, the lane does not run and the footer stays empty. Thresholds and word lists do not become settings.

10. **Out of scope for this task.** Obsidian's editor, `bob capture` in the terminal, the calendar note editor, the refs panel, grammar or style underlines, and a portable Hunspell engine. The calendar editor is a real `NSTextView` and could take the system checker directly. That is a different surface and a different task.

## What bob has to call prose

`bob capture-parse` on these drafts, grammar 65. `GAP` is bytes with no span. Those gaps are not a prose signal.

| Draft | Spans | Left unspanned |
| --- | --- | --- |
| `Recieve the build from athena @dev` | route `@dev` | the whole title, including `Recieve` |
| `See https://ex.com/a and `code`` | none | the URL and the code |
| `[[note\|teh alias]]` | alias `teh alias` is a span | nothing; the typo is inside a span |
| `x build the thing` | `pomodoro_close_log_summary` | nothing; the sentence is a span |
| `=deep work #focus` | name `deep`, type `#focus` | ` work ` |
| `- **Next steps** write teh notes` | none | markers, title, and `teh` together |
| `Fix teh @unknown-route bug` | none | `@unknown-route` is invisible to the span list |
| `Buy milk @notanote` | route `@notanote` | `Buy milk` |
| `@dev+spellcheck-cpan fix teh typo` | route and block id | `fix teh typo` |

So the `prose` array is an allow-list bob computes while it parses. It does not read the vault. It emits half-open UTF-8 ranges, on character boundaries, the same way spans do.

Include the letter runs, apostrophes allowed, from:

- task and note body text
- drawer titles, without the `- ` marker or the `**` stars
- the natural-language tail of a Pomodoro name (`work` in `=deep work`), and not the theme token itself
- `pomodoro_close_log_summary` text
- wikilink alias text
- relation-label text
- record titles and free-text field values

Exclude, even when they sit in a gap today:

- every marker span (routes, ids, tags, types, directives, placeholders, sigils, sase payloads)
- theme tokens, configured or not (unknown names already take the dashed orange underline)
- URL-shaped runs and backtick code, which bob already has to see so that `&` and `*` inside them stay literal
- any token containing a digit, `_`, `/`, `@`, `#`, `%`, or a hyphen
- the bullet marker and the drawer stars

Emit one range per contiguous stretch, so `Recieve the build from athena` is one range and the checker still has a sentence. Do not emit `bob-cli` inside that stretch. An empty array means "nothing to check," which is the right answer for `+5`, a bare route, and an unfinished picker query.

An older bob omits `prose`. The app then checks nothing. Spellcheck appears when both sides are new, and capture behavior is unchanged either way.

## How it should look

The editor already has five underlines. Spelling takes a sixth, and it never paints over the others. If a range already has an underline after the grammar pass, that underline wins.

| Meaning | Line | Color |
| --- | --- | --- |
| Link | solid | link color |
| Draft-ref endpoint, while the caret rests there | solid | label color |
| Unknown theme name | dashed | orange, 70% |
| New notebook section | dotted | purple, 50% |
| Template diagnostic | solid | red |
| **Spelling** | **dotted** | **system red** |

AppKit has no wavy underline. Dotted red is the macOS spelling mark, and it is quieter than a squiggle next to syntax color. With Increase Contrast, use a solid red line. Dots disappear when the user has asked for stronger marks. The dotted purple section line and the dotted red spelling line can both exist. They do not share a range: section names are spans, and spelling only paints empty underline runs.

Paint the dots in the same pass as the other underlines, after them, using `NSUnderlineStyle([.single, .patternDot])` and an underline color. Do not use a bare `.single`. Attribute-only paints must keep going through `CaptureDraftUndoManager`, which already drops undo steps whose characters did not change. A settle must not become an undo step. A replacement is one undo step, named as a spelling change, because it goes through the normal text edit.

Zero extra chrome. No count badge, no banner, no gutter. The footer gains a single secondary line, the first suggestion, only while the caret is inside a marked word and the menu is closed. That line is also the VoiceOver announcement. Clicking it opens the menu. When another mark sits elsewhere in a long or bulk draft, the same line offers Next, which moves the caret to that word and opens the menu. Similar tasks already obeys "zero pixels unless there is something to say." Spelling should too.

Guesses are fetched when the menu opens (yesterday: 12.5 ms p50, 25 ms p95), not for every mark on the settle.

## How it should behave

The lane is new, and it is settled, not per keystroke.

- One in-flight check, latest draft wins, previous marks held until the result arrives.
- Drop the result if the draft changed while the check ran.
- Drop any match that overlaps the word containing the caret. The mark appears once the caret leaves the word, or once a boundary (space, punctuation, newline) is typed after it.
- If the spelling service fails or is still cold, show no marks and no error. Capture does not depend on it.
- Run one throwaway check at launch so the rare 250 ms cold start is paid before the first draft.
- A replacement, Learn, and Ignore all happen on the main actor after the menu choice. Learn calls `NSSpellChecker.learnWord` and writes the user dictionary for every Mac app. Ignore lasts for this app session and writes nothing to the vault. Say that in the row subtitle so Learn is an intentional gift to the whole Mac, not a silent capture preference.
- The check runs on the system language. A draft in another language gets that language's checker only if macOS is set to it.

`decisions:capture-keystrokes-have-latency-budgets` asks every capture change to name its lane and show a bench. This one:

| Lane | Budget | What to show |
| --- | --- | --- |
| Keystroke parse and paint | unchanged, ≤ 50 ms type/name | `prose` is derived from spans already built. No vault read. Bench `capture-parse` before and after on athena, and keep the Mac keystroke signpost flat. |
| Settled spelling | off the keystroke lane; same settle family as similar tasks | Mac signpost: the check is not inside the keystroke paint. p95 of the check itself should stay near yesterday's 1 ms for a normal draft. |
| Menu open | only on ⌘; or click | suggestion p95 ≤ 25 ms, yesterday's number, re-measured once inside the app. |

A budget miss blocks the landing unless a new decision records the trade. Athena floors do not qualify as the Mac acceptance. That is the decision's rule, and it applies here.

## What I would not build

- **Autocorrect.** Wrong 14% of the time, and it edits a grammar-sensitive draft in silence. `--3` is already protected from smart dashes for this reason.
- **A submit-time modal.** It puts a speed bump on the gesture the panel exists to make.
- **Footer-only, with no dots.** The user cannot see which word. The footer is the hint. The dots are the location.
- **Green grammar underlines.** Capture shorthand would light them up constantly.
- **A vault-mined dictionary.** Learn covers the names Bryan wants kept. A scan that trusts any word in three notes will also trust a typo he made three times.
- **Hunspell in bob, "so the terminal matches."** No second client is asking. The thin-client decision reopens for a new transport, not for a second dictionary.

## Build order

**1. bob-cli.** Add `prose` to `capture-parse` JSON, schema version still 1. Fixture the drafts in the table above, plus a bulk draft, a `%t` template (`{0}` is not prose), a backtick, a URL, a wikilink alias, and a close log. `docs/capture.md` gains the field. No CLI flag. Old clients ignore it.

**2. Mac, marks.** Decode `prose` with `decodeIfPresent`. On the settled lane, call `NSSpellChecker.requestChecking` over those ranges, map UTF-8 to the editor's UTF-16 the way highlight spans already do, and paint dotted red with the AppKit key. In the same change, point the link underline and the template-diagnostic underline at `NSUnderlineStyle.single` so `bead:bob-cli-12n` clears. Disable continuous checking and autocorrect in `CaptureEditorTextConfiguration`. Add the settings switch, on by default.

**3. Mac, menu.** Click and ⌘; open the completion-styled menu. Return, Escape, and one-step undo behave as specified. Footer hint and Next. VoiceOver reads the footer line.

Ship 1 and 2 together only if the Mac can hide the marks behind the switch. A bob that emits `prose` early is safe. A Mac that paints before the menu exists is already useful: the dots tell the truth, and the user can retype.

## How Bryan checks

1. Open Capture and type `Recieve the build @dev`. Pause. Dotted red appears under `Recieve` only, after the pause, not while the caret is still in the word. `@dev` stays the route color, with no dots.
2. Press Return. The task is captured with the typo. No dialog.
3. Type it again. Press ⌘;. The menu offers `receive` first. Return replaces that word and leaves the draft open. ⌘Z restores `Recieve` in one step.
4. Type `bob-cli`, `bob_sync`, a URL, and `` `capture-parse` ``. None of them get a dot.
5. Turn Check spelling off. The dots do not return on the next settle.

## Limits

- The speed and accuracy numbers are yesterday's, from small programs on the M1, macOS 26.5, not from the shipping panel. The menu's suggestion latency still needs one measurement inside the app.
- The span table is from the athena `bob` on 2026-12-28, grammar 65, not from a Mac paint.
- I did not click the shipping panel. The underline-key claim is from `paintHighlighting`, `clearEditorHighlightAttributes`, and `bead:bob-cli-12n`, plus yesterday's separate `TextEditor` probe. Those two sources disagree about `NSUnderlineStyle` in a toy editor. The shipping code and the filed bug agree with each other, and the design follows them.
- English typos were the measured set. The design uses the system language and does not claim a second-language score.
- Hyphenated English words are intentionally unchecked in v1.

## Decisions

- `decisions:mac-capture-is-a-thin-client` — bob owns what is prose; the app owns the check, the dots, and the menu.
- `decisions:capture-keystrokes-have-latency-budgets` — the check is a settled lane, `prose` adds no vault read, and the change has to show a bench.
- `decisions:similar-tasks-are-a-settled-heads-up` — settle, hold, zero extra chrome, and Return never changes while the menu is closed.
- `decisions:bob-cli-releases-ride-a-daily-train` — `prose` is additive at schema version 1. No breaking JSON, no version bump.
