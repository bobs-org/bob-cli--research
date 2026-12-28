# Spellcheck for the Capture Panel: Design and Critique

> **Question:** What is the best way to add spellcheck to the capture panel, and is it a
> good idea at all?

## Short answer

**Yes, build it, but keep it small and very quiet.** Use the spell checker built into
macOS. Let bob say which words to check, and let the app draw the marks. `⌘;` fixes the
nearest typo. Never autocorrect, and never block Return.

Three findings change the plan from the
[earlier report](../capture_panel_spellcheck/capture_panel_spellcheck.md) on this question:

1. **macOS can already rewrite drafts today.** The editor leaves macOS text replacement
   on. In a test copy of the editor, a 7-character draft became 17 characters. Fix this
   first.
2. **Vault words belong in version 1.** Without them, about 6 of every 7 marks are wrong.
3. **Remember results by word, not by position.** This removes the risk of a mark landing
   on the wrong text.

![The proposed design in light and dark. First, dotted marks and a status hint. Second, a one-row strip with three fixes. Third, a learned word.](capture_panel_spellcheck_design__cld.png)

*Figure 1. A mockup of the proposed design. The editor rows are real SwiftUI text editors
drawn on the Mac; the rest is a sketch, not the shipping app.*

## Is this a good idea?

**Yes, but the benefit is modest.** I checked the newest 1,200 distinct tasks in the
vault, from November 5 to December 28.

| | Count | Roughly |
| --- | ---: | --- |
| Clear typos that reached the vault | 20 | one every three days |
| Wrong marks, no vault words | 125 | two a day |
| Wrong marks, with vault words | 27 | one every two days |

The typo count is a floor. It covers task titles only, and not typos you noticed and
fixed yourself. Typos also hurt later: a misspelled title is harder to find by search or
to match as a duplicate.

So the feature earns its place only if it costs almost no attention. That rules out
anything that interrupts, guesses, or asks a question.

### What I would not do

| Idea | Why not |
| --- | --- |
| Turn on SwiftUI's own spellcheck | Marks vanish when bob's colors repaint, and it turns autocorrect on (earlier report) |
| Autocorrect | 14% of its automatic fixes were wrong (earlier report), and it changes text silently |
| Ask before capturing a draft with a typo | Adds a step to every wrong mark |
| An AI model to proofread | Slow for a two-second capture, and it may reword you |
| [Harper](https://github.com/automattic/harper), a Rust checker, inside bob | Took 640–760 ms to load, and bob starts fresh for each check |
| Grammar checking | Task titles are fragments, so most of them would look wrong |

## Changes to the requirements

The request was one line, so these are my additions. Each can be vetoed on its own.

1. **Added: turn off macOS text replacement in the draft editor.** This is a behavior
   change. If you rely on those shortcuts in Capture, say so. Snipstop already covers this
   need.
2. **Added: vault words in version 1.** The earlier report left them for later.
3. **Added: a guard, so the vault cannot teach your own typos.** `forcast` appears in 241
   notes and `seperate` in 13.
4. **Added: fix the underline bug first** (`bead:bob-cli-12n`). Until then, old underlines
   can stay on screen.
5. **Limited: the draft editor only.** Event notes, filters, and card fields come later,
   if wanted.
6. **Limited: no marks inside SASE recipes.** They mix prose with commands, and agents
   cope with typos.
7. **Limited: spelling only, in US English.**

## The design

### What you see

- **A red dotted line under a typo.** It appears once the caret leaves the word. A word is
  never marked while you type it. Only 2 of the 20 real typos were the last word of a
  draft, so little is lost.
- **One hint in the status line:** `2 possible typos · ⌘; to fix`. It shows only when the
  line would otherwise say `Ready`. No new button, badge, or sound.
- **Nothing at all when there is nothing to fix.**

### What you press

| Key | Action |
| --- | --- |
| `⌘;` | Open the fix strip for the nearest marked word, looking back from the caret first |
| `Return` or `Tab` | Use the selected fix. The caret goes back to where you were |
| `2`, `3` | Use that fix directly |
| `←` `→`, `⌃P` `⌃N` | Change the selection |
| `⌘;` again | Go to the next marked word |
| `0` | The word is right: learn it. Press again to undo while the strip is open |
| `Esc`, `⌃[` | Close the strip |
| Anything else | Close the strip and type as normal |

Most fixes are therefore `⌘;` then `Return`. `⌘;` is the usual macOS key for the next
misspelling, and the panel does not use it today. I avoided `⌘L` for Learn: Bob already
claims it while Highlights is in front, and Capture can open over Highlights.

**The strip is one row, not a list.** Three short words fit on one line, so the preview
below barely moves. It follows the key rules of the Similar tasks strip, so there is
nothing new to learn.

**The mouse already works.** Right-clicking a painted mark in my test showed macOS's own
menu: three suggestions, **Ignore Spelling**, and **Learn Spelling**.

### Small rules that keep it calm

- Hold the marks still while a picker or card is open, during input-method typing, and
  while text is selected. The painter already waits for the last two.
- Each fix is one `⌘Z`.
- Never read each mark aloud. VoiceOver reads the status hint, and the strip when opened.
- Keep red dots for spelling only. SASE recipe errors are also written as red dots, though
  the bug above may hide them today. Give them a different line when that bug is fixed.
- Add one setting: **Check spelling while typing**, on by default.

## How it works

1. **bob lists the words worth checking.** `capture-parse` gains one additive field, for
   example `"spelling": {"words": [[4,7],[16,21]]}`.
2. **The app looks up each word** in memory. Known answers paint at once, in the same pass
   as bob's colors.
3. **New words go to macOS** in the background. If one is wrong and still in the draft, the
   app repaints once.
4. **Suggestions load only on `⌘;`.**

### Why bob must pick the words

The app cannot work this out from the colors bob already sends:

- URLs and inline code come back with **no** color, so they look like prose.
- Work Log text and relation labels come back **with** a color, but they are prose.

bob should include task text, bullets, Work Log text, relation labels, and link aliases.
It should leave out markers, link targets, URLs, code, recipes, picker searches, and names
such as `foo_bar`, `iPhone`, or `API`. This keeps grammar in bob
(`decisions:mac-capture-is-a-thin-client`).

### Why remember by word

I checked 9,590 words twice, once in their sentence and once alone. **The answer matched
every time.** So an answer belongs to the word, not to a place in the draft, and three
problems disappear:

- A late answer cannot mark the wrong text.
- Marks do not flicker as you type.
- Most keystrokes need no check and no extra repaint.

Ask again about words marked wrong on each parse. That is how the app notices a word
learned from the right-click menu. It costs about 0.2 ms per word.

### Vault words

A new command, for example `bob capture-lexicon`, lists words found in three or more
notes. bob caches it per note, and the app loads it at launch and once a day, never on a
keystroke. From the vault as it stood before the test tasks, that was 6,792 words.

| Marks per 100 tasks | macOS | Harper | aspell |
| --- | ---: | ---: | ---: |
| Names like `foo_bar` skipped | 12.1 | 10.1 | 34.2 |
| Vault words skipped too | **3.9** | 4.3 | 5.4 |

With vault words, 20 of 47 marks were real typos (43%), up from 20 of 145 (14%). The list
hid none of the 20. Teaching it the two most common leftovers would reach 53%.

**The guard:** if macOS does not know a vault word, still mark it when all of these hold:

- it has six or more letters;
- macOS offers a single-word correction one edit away;
- that correction starts with the same letter.

This held back 78 of 784 words, about 30 of them plain misspellings, and added no marks on
the 1,200 tasks. Run it once per word as the word is typed. Checking the whole list took
almost a minute.

**Learn word is not enough by itself.** Your Mac's learned-word list is empty, so you have
never taught it a word. Learned words apply to every app that uses the macOS checker. That
should include Obsidian, because Electron
[uses the native checker on macOS](https://www.electronjs.org/docs/latest/tutorial/spellchecker),
but I did not test it.

## Speed

| Step | p50 | p95 | When |
| --- | ---: | ---: | --- |
| Check one word | 0.19 ms | 0.22 ms | first time it is seen |
| Check a whole task title | 0.5 ms | 0.9 ms | for comparison |
| Get suggestions | 11 ms | 19 ms | on `⌘;` |

This fits `decisions:capture-keystrokes-have-latency-budgets`: no new process on a
keystroke, and nothing that grows with the vault. **Not yet measured:** the cost of bob's
new word list. That decision requires a before-and-after bench.

If the checker is slow or missing, the panel shows no marks and works as it does now.

## Fix first: macOS can rewrite drafts today

The panel turns off smart dashes only. In a copy of the editor on your Mac, autocorrect,
text replacement, and grammar checking were all switched on.

| Test: type a word, then a space | Result |
| --- | --- |
| Common typos | Not changed |
| One of your macOS text replacements | **Rewritten, 7 characters to 17** |
| Same, with `.autocorrectionDisabled(true)` | **Still rewritten** |
| Same, with the editor's replacement flag off | Not changed |

The earlier report's fix was `.autocorrectionDisabled(true)`, which is not enough. Also set
`isAutomaticTextReplacementEnabled = false` in `CaptureEditorTextConfiguration`. The event
note editor, snippet card, and picker filter already do this; the main draft was missed.

## Recommended solution

Build it in this order. Step 1 is worth shipping even if you stop there.

1. **Mac: stop the rewriting.** Turn off text replacement and autocorrect, and fix
   `bead:bob-cli-12n`.
2. **bob: add the word list** to `capture-parse`, with a bench.
3. **bob: add the vault word list.**
4. **Mac: check and mark words,** with the status hint, the guard, and the setting.
5. **Mac: add the `⌘;` strip** with Learn and undo.

Do not turn marks on by default until step 3 is in. A checker that is wrong six times out
of seven teaches you to ignore it.

**Done means:**

- `Ask teh dentist abuot the crown` shows two marks, and `⌘;` `Return` fixes the nearer one
  without moving your typing position.
- URLs, code, routes, block IDs, and recipes never get a mark.
- `Return` captures exactly as it does now, marks or not.
- One `⌘Z` undoes one fix.
- The bench shows every keystroke budget still met.

**Look again if** wrong marks stay above about 5 per 100 tasks after a few weeks, or if you
want the same checks in Obsidian or the terminal. The second case would favor a checker
inside bob.

## How sure am I?

- **Measured on your Mac** (macOS 26.5): word checks, suggestions, the right-click menu, and
  the rewriting. These were small programs in a hidden window with simulated keys, **not the
  real app**. Confirm the rewriting by hand in Capture.
- **Measured on a busy Linux server:** Harper and aspell. Harper's load time on the Mac will
  differ.
- **Task titles stood in for drafts,** with links, code, and tags removed first. Some were
  probably written by agents.
- **I judged which marks were real typos by eye.** A few calls could go either way.
- **From the earlier report, not rechecked:** marks vanishing with SwiftUI's own spellcheck,
  the autocorrect error rate, and one-step undo.
- **Not tested:** learning a word, because I did not want to change your dictionary.

Checked against bob-mac-capture `16060aa9` and bob-cli `34d1ae7c6`.
