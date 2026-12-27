# Spellcheck for the Capture Panel

> **Question:** Is there a fast, reliable way to implement spellcheck for the capture
> panel?

## Answer

**Yes. Use the spell checker built into macOS, let bob say which words are prose, and
have the app draw the underlines.** A check takes about 1 ms, starts no new process, and
caught 989 of 1,000 test typos.

The obvious shortcut, turning on SwiftUI's own spellcheck, does not work here. Its marks
disappear each time the panel applies bob's colors.

| | Result | Measured on the Mac |
| --- | --- | --- |
| **Fast?** | Yes | 0.9 ms p95 for a 120-character draft |
| **Catches typos?** | Yes | 98.9% caught; the right fix is in the first 3 guesses for 91% |
| **Quiet?** | Yes, once filtered | flagged words fall from 44 to 5 per 100 tasks |
| **Safe to autocorrect?** | No | 14% of its automatic fixes were wrong |

![The same draft drawn four ways. Underlines painted by the app and macOS's own dots both show. The macOS dots are gone after a repaint, and underlines using the panel's current type never show.](editor_marks.png)

*Figure 1. Real renders of a SwiftUI `TextEditor` set up like the panel's. Only marks the
app paints itself, with SwiftUI's underline type, are still there after a repaint. The
second row was drawn by calling AppKit's `setSpellingState` directly.*

## Why the built-in switch fails

- **Marks vanish when you stop typing.** Bob's colors are applied after each parse, and
  that wipes the native marks. They came back only after another keypress, and more than
  0.3 s later.
- **It brings autocorrect with it.** The one SwiftUI setting that keeps spellcheck on,
  `.autocorrectionDisabled(false)`, also turns autocorrect on. Setting AppKit's flag
  directly is undone by SwiftUI, which
  [another developer also reported](https://developer.apple.com/forums/thread/744800).
- **It checks everything,** including routes, links, and block IDs.

## Recommended design

![Flow: typing runs bob capture-parse. Its spans go to painting colors, and its prose ranges go to the macOS spell checker. If the draft is unchanged, red underlines are painted; otherwise the result is dropped. Command-semicolon opens fixes.](check_flow.svg)

*Figure 2. Blue steps exist today, except for bob's new prose ranges. Yellow and green
steps are new. The check runs beside the existing work, so typing never waits for it.*

1. **bob: add `prose` ranges to `capture-parse`.** They leave out markers, link targets,
   URLs, inline code, and identifiers such as `bob_sync`. Today URLs and inline code come
   back with no span, so the app cannot tell them from words. This keeps grammar in bob
   (`decisions:mac-capture-is-a-thin-client`).
2. **Mac: check in the background.** Call `NSSpellChecker.requestChecking` on the prose.
   Drop a result if the draft has changed, and skip the word being typed.
3. **Mac: paint marks in the same pass as bob's colors.** Use SwiftUI's
   `Text.LineStyle`, not `NSUnderlineStyle`, which never reaches the screen (Figure 1,
   last row). Keep the current marks until new ones arrive.
4. **Mac: `⌘;` fixes a word.** It jumps to the nearest marked word and offers three
   guesses plus **Learn word**. `⌘;` is the usual macOS key, and the panel's key list
   does not use it. A fix made through `insertText` undid in one step in the prototype.
5. **Mac: turn autocorrect off** with `.autocorrectionDisabled(true)`. The flag is on by
   default in this kind of editor, and the panel only turns off smart dashes. I did not
   see it change any text.
6. **Later: teach it the vault's words.** Ignore words found in three or more notes. This
   takes flags from 13 to 5 per 100 tasks. Build the list when the panel opens, never per
   keystroke.

Steps 1 to 5 are a useful first version. Step 6 can wait to see whether **Learn word** is
enough.

## Speed

| Step | p50 | p95 | When |
| --- | ---: | ---: | --- |
| Check 120 characters | 0.7 ms | 0.9 ms | each parse |
| Check 1,500 characters | 3.5 ms | 3.9 ms | each parse |
| Background check, there and back | 0.9 ms | 1.2 ms | each parse |
| Repaint with marks | 3.8 ms | 6.5 ms | each parse |
| Repaint without marks | 4.0 ms | 6.1 ms | today |
| Get suggestions for a word | 12.5 ms | 25 ms | only on `⌘;` |
| First check, app just started | 11–13 ms | – | once |
| First check, macOS spell service not running | about 250 ms | – | rare |

For scale, `bob capture-parse` itself took 30 ms p50 on the same Mac. The slow first
check is easy to hide: run one throwaway check in the background when the app starts.

This fits `decisions:capture-keystrokes-have-latency-budgets`: no new process, and nothing
that grows with the vault on a keystroke. That decision also requires a before-and-after
bench for the new `prose` field, which does not exist yet.

## Reliability

![Bar chart of words flagged per 100 tasks. macOS falls from 44 to 21, 13, and 5 as filters are added. Hunspell falls from 143 to 103, 47, and 11.](false_alarms.svg)

*Figure 3. Each filter removes noise, and the macOS checker is quieter at every step. Of
the last 16 words it flagged, 4 were real typos and 12 were mostly names and products.
The filters hid no clear typo.*

| 1,000 test typos | macOS | Rust Hunspell |
| --- | ---: | ---: |
| Caught | 989 | 999 |
| Right fix is the first guess | 813 | 820 |
| Right fix is in the first three | 913 | 906 |
| Autocorrect: right / wrong | 816 / 138 | – |

## Options compared

| Option | Verdict | Why |
| --- | --- | --- |
| **macOS checker, app paints** | **Use this** | Fast, quiet, and the marks stay |
| SwiftUI's built-in spellcheck | No | Marks vanish; forces autocorrect on |
| Hunspell engine inside bob | Not now | 2–5× more flags, and loading its dictionary adds 13–19 ms to every run |
| Autocorrect | No | Wrong 14% of the time, and it changes text silently |

The Hunspell option becomes worth another look if you want the same spellcheck outside
the Mac app.

## A bug found along the way

The panel already paints some dashed and dotted underlines with `NSUnderlineStyle`, for
example under unconfigured type names. In my test editor that style never reached the
screen. The existing tests would not notice, because they read the draft's stored style
and not the drawn view. I added this evidence to `bead:bob-cli-12n`, which covers the same
mix-up. Fix it first or together with this work.

## What I did and did not test

- **Tested on:** Bryan's M1 Mac, macOS 26.5, in small programs with an invisible window
  that never took focus. **Not tested inside the real app.**
- **Tasks:** the 300 newest open tasks stood in for drafts. They hold more links than
  typed drafts do, so the unfiltered numbers are probably high.
- **Vault words** came from the vault as it was before the oldest of those tasks, so the
  test text could not teach the checker.
- **Typos:** 500 from the [codespell](https://github.com/codespell-project/codespell)
  list and 500 random slips in common vault words. A slip that spells another real word,
  such as "form" for "from", is not caught by this kind of checker and was not counted.
- **Hunspell** ran on apollo with the `spellbook` 0.4.2 crate and the `dictionary-en`
  4.0.0 word list. Its load time would differ on the Mac.
- **English only.**
- **Rerun it:** [`checker_bench.swift`](checker_bench.swift) (speed) and
  [`editor_probe.swift`](editor_probe.swift) (painting, clearing, and undo).
