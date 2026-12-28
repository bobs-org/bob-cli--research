# Spellcheck for the Capture Panel: Final Recommendation

> **Question:** What is the best way to add spellcheck to the capture panel, and is it a
> good idea?

## Verdict

**Build it, but keep it small and quiet.** Use the spell checker built into macOS. bob
says which words to check, and the app underlines the wrong ones. `⌘;` fixes the nearest
typo. Nothing is ever corrected for you, and Return captures exactly as it does now.

**Fix two existing problems first.** In test copies of the editor, macOS could rewrite a
draft as you type, and most of the panel's custom underlines never appeared. That step is
worth shipping even if you stop there.

![The proposed design in light and dark. First, dotted marks and a status hint. Second, a one-row strip with three fixes. Third, a learned word with Undo.](capture_panel_spellcheck_design__cld.png)

*Figure 1. A mockup from the `cld` report, and the design I recommend. The editor rows are
real SwiftUI editors drawn on a Mac. The rest is a sketch.*

## Is it a good idea?

**Yes, but the payoff is modest.** The `cld` report checked the newest 1,200 distinct
tasks:

| | Count | Roughly |
| --- | ---: | --- |
| Clear typos that reached the vault | 20 | one every three days |
| Wrong marks, without vault words | 125 | two a day |
| Wrong marks, with vault words | 27 | one every two days |

Typos do cost something later. A misspelled title is harder to search for, and harder to
match as a duplicate. But at this rate, the feature is only worth having if it costs almost
no attention. That rules out autocorrect, a warning before capture, badges, and sounds.

## Where the reports disagreed

All four reports chose the macOS checker, dotted red underlines, `⌘;`, no autocorrect, and
no change to Return. I tested or checked the points where they split.

| Question | Answer | Evidence |
| --- | --- | --- |
| Which underline type shows on screen? | SwiftUI's `Text.LineStyle`, cleared with `nil` | In my Mac test, `NSUnderlineStyle` never reached the text view. A bare `.single` did, and today's clearing code left it there. `cdx` and `grk` had this backwards. |
| How do you turn autocorrect off? | The SwiftUI modifier **and** the AppKit flags | With flags alone, SwiftUI turned autocorrect back on after typing. The text replacement flag stayed off. |
| Does right-click already offer fixes? | Not reliably | The first right-click on a typo offered fixes in 6 of 28 fresh test editors. A later click on a second typo did in 24 of 24. |
| Can the app work out the prose by itself? | No, bob should | URLs and inline code come back with no span. Work Log text does have one. bob already masks code, links, and URLs to find TODOs (`src/native/task_todos/mask.rs`). |
| Do vault words belong in version 1? | Yes, with a guard | They cut wrong marks by 78%. But 38 known misspellings appear in three or more notes, led by `forcast` in 241. |
| Can Obsidian's own dictionary help? | No | `gem` proposed reading it, but the vault's `app.json` has no word list. |
| Menu, or one-row strip? | Strip | It never covers the draft, and it works like the Similar tasks strip. |

## Changes to the requirements

The task was one line, so these are my additions. You can veto any of them alone.

1. **Added: stop macOS from rewriting drafts.** This turns off your macOS text
   replacements in the draft editor only. `cld` saw one turn 7 characters into 17. The event
   note, snippet, and picker fields already turn them off, and Snipstop covers the need.
2. **Added: fix `bead:bob-cli-12n` first.** Some dashed and dotted underlines will then
   show for the first time.
3. **Added: vault words, with the guard,** before marks are on by default.
4. **Limited: the main draft only.** Not event notes, filters, or card fields.
5. **Limited: no marks inside SASE recipes.** They mix prose with commands, and agents cope
   with typos. `gem` would include them; I would wait until you miss it.
6. **Limited: spelling only,** in the checker's current language. No grammar, no language
   picker.
7. **Dropped: an Ignore button.** Leaving a mark alone already ignores it.

## The design

### What you see

- **A red dotted line under a typo,** once the caret leaves the word. Never while you are
  typing it.
- **One hint in the status line:** `2 possible typos · ⌘; to fix`. It appears only where
  the line would otherwise say `Ready`.
- **Nothing at all** when nothing is wrong.

Red dots must mean spelling and nothing else. SASE recipe errors use them in the code
today, so change those to dash-dot. If a word already has another underline, that one wins.

### What you press

| Key | Action |
| --- | --- |
| `⌘;` | Open the strip for the nearest typo, looking back from the caret first. This includes the word at the caret. |
| `Return` or `Tab` | Use the selected fix, close the strip, and put the caret back |
| `2`, `3` | Use that fix |
| `←` `→`, `⌃P` `⌃N` | Change the selection |
| `⌘;` again | Go to the next typo |
| `0` | The word is right: learn it. Press again to undo. |
| `Esc`, `⌃[` | Close the strip |
| Anything else | Close the strip and act as normal |

- **The strip does not jump to the next typo after a fix.** If it did, a Return meant to
  capture could apply a second fix.
- **Holding Return must never fix and then capture.** Ignore key repeats until the key is
  released.
- **`q` types a letter,** as in the Similar tasks strip, because focus stays in the draft.
  This follows the text-field exception in `decisions:q-and-ctrl-bracket-mirror-esc`.
- **Learning applies to every Mac app** that uses the system dictionary. The strip says so.
- **With no suggestions,** the strip says `No suggestions` and offers only Learn. Return
  then closes the strip.
- **With no typos,** `⌘;` shows `No typos found` in the status line.
- **Right-click on a marked word** should always offer the fixes. When the macOS menu lacks
  them, the app adds them at the top.

### Rules that keep it safe

- Each fix is one `⌘Z`, and it brings the caret back.
- Before a fix, confirm the draft and the word have not changed. If they have, do nothing.
- Hold the marks still during input-method typing and while text is selected. The painter
  already does this.
- If the checker is slow or missing, show no marks and no error.
- VoiceOver reads the status hint and the strip, never each mark.
- One setting: **Check spelling while typing.**

## How it works

1. **bob lists the words worth checking.** `capture-parse` gains
   `"spelling": {"words": [[4,7],[16,21]]}`, as byte ranges in the original draft. bob
   always sends it, even when empty. If it is missing, bob is too old and the feature stays
   off.
2. **The app remembers an answer for each word,** not for each position. `cld` checked
   9,590 words in a sentence and alone, and the answers always matched. A late answer
   therefore cannot mark the wrong text.
3. **Known words are marked in the same repaint as bob's colors.** New words are checked in
   the background, and the app repaints only if one is wrong.
4. **Suggestions load only when asked for.**

**Words bob includes:** task text, bullets, drawer titles, Work Log text, relation labels,
link aliases, the text of Markdown links, and free-text record fields.

**Words bob leaves out:** markers, link targets, URLs, code, recipes, block IDs, inline
fields, template slots, and names such as `foo_bar`, `p95`, `iPhone`, or `API`. Hyphenated
words are checked in parts.

**Why bob sends words, not prose ranges:** the vault list and the draft must split words the
same way. One splitter in bob guarantees that, and the app needs no text rules of its own.
This fits `decisions:mac-capture-is-a-thin-client`.

### Vault words

A new read-only command, for example `bob capture-lexicon`, lists words found in three or
more notes. The app loads it at launch and once a day, never on a keystroke.

**The guard:** still mark a vault word when macOS does not know it, it has six or more
letters, and the first suggestion is one edit away with the same first letter.

I tested this on 10,371 vault words. macOS did not know 1,136 of them, including 36 listed
misspellings:

- The guard caught **28 of the 36**. It missed short ones such as `mapp`, and two-edit ones
  such as `refererence`.
- It also held back 92 other words. Some are real typos the list lacks, such as
  `insentive`. Others are fine, such as `pydantic` and `vimium`, and would need one Learn
  each.

Two looser versions caught 2 or 3 more listed typos but held back 14 to 41 more other
words, so I would keep this one. Run it once per word, the first time that word is typed.

### Speed

| Step | p50 | p95 | When |
| --- | ---: | ---: | --- |
| Check one word | 0.19 ms | 0.22 ms | first time it is typed |
| Get suggestions | 11 ms | 19 ms | on `⌘;`, or once for a guarded word |
| First check, spell service not running | about 250 ms | – | rare; hide it with a check at launch |

These are the researchers' Mac numbers. Nothing here starts a process on a keystroke or
grows with the vault, so it should fit
`decisions:capture-keystrokes-have-latency-budgets`. **Not yet measured:** the cost of bob's
word list. That decision requires a before-and-after `scripts/dev/bench_capture` run.

## Recommended solution

Build four steps. Steps 1 and 2 can run at the same time.

| Step | Repo | Work | Done when |
| --- | --- | --- | --- |
| **1. Clean up** | Mac | Add `.autocorrectionDisabled(true)`. Turn off text replacement, autocorrect, and grammar in `CaptureEditorTextConfiguration`. Move every editor underline to the SwiftUI type, and SASE errors to dash-dot. | Tests read the real text view, not the model. Typing a macOS shortcut leaves the draft alone. |
| **2. Words** | bob | Add `spelling.words` and `capture-lexicon`, sharing one word splitter. | The 38 sample drafts in the `cdx` report pass. The bench stays within budget. |
| **3. Marks** | Mac | Word memory, guard, dots, status hint, setting. | URLs, code, routes, IDs, and recipes never get a mark. |
| **4. Fixes** | Mac | The `⌘;` strip, Learn with undo, right-click. | The check below passes in the real app. |

**How you check it:** type `Ask teh dentist abuot the crown`. Two words get dots. `⌘;` then
`Return` fixes `abuot` and leaves the caret at the end. One `⌘Z` brings it back. `Return`
captures at any point, dots or not.

**Look again if** wrong marks stay above 5 per 100 tasks after a few weeks, or if you want
the same checks in Obsidian or the terminal. The second case would favor a checker inside
bob.

## Open questions, with defaults

| Question | Default |
| --- | --- |
| Do you rely on macOS text replacements in Capture? | No. Turn them off. |
| On or off when it ships? | On, once steps 2 and 3 are both in |
| Check recipe text too? | No |
| Mark the last word if you pause on it? | No. `⌘;` still covers it. Only 2 of the 20 real typos were the last word. |
| Record a decision? | Yes: "Capture spelling marks are advisory and never change a draft" |

## What I did not do

- **Nothing was tested in the real app.** My Mac tests (macOS 26.5) and the researchers'
  were small programs in hidden windows with simulated events. Check step 1 and right-click
  by hand.
- **I did not recheck** the 1,200-task counts, the speed numbers, the matching answers for
  9,590 words, or the text replacement test. Those come from `cld`.
- **The misspelling list** is [codespell's](https://github.com/codespell-project/codespell).
  It misses typos it does not know, and some vault notes were not written by you.
- **Not tested:** learning a word, because that would change your dictionary.

## Rejected options

| Option | Why not |
| --- | --- |
| SwiftUI's own spellcheck | Its marks vanish when bob's colors repaint, and it turns autocorrect on |
| Autocorrect | 14% of its fixes were wrong in the earlier test |
| Warn before capturing | Adds a step to every wrong mark |
| Hunspell or Harper inside bob | More wrong marks (Hunspell) or a slow load (Harper) on every run |
| An AI proofreader | Too slow for a two-second capture, and it may reword you |
| Replace the editor with a custom one | A large rewrite that this feature does not need |

## Sources

- Reports in this folder: [`cdx`](capture_panel_spellcheck_design__cdx.md),
  [`cld`](capture_panel_spellcheck_design__cld.md),
  [`grk`](capture_panel_spellcheck_design__grk.md), and
  [`gem`](capture_panel_spellcheck_design__gem.md)
- [Earlier measurements](../capture_panel_spellcheck/capture_panel_spellcheck.md), from
  `bead:bob-cli-18y`
- Decisions: `decisions:mac-capture-is-a-thin-client`,
  `decisions:capture-keystrokes-have-latency-budgets`,
  `decisions:similar-tasks-are-a-settled-heads-up`,
  `decisions:q-and-ctrl-bracket-mirror-esc`
- Checked against bob-cli `34d1ae7c6` and bob-mac-capture `16060aa9`
