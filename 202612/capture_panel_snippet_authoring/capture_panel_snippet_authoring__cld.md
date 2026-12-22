# Adding Snipstop snippets from the capture panel

> **Question.** What is the best way to add new Snipstop snippets from Bob Mac Capture, with very few keypresses, and with the chezmoi change committed and applied automatically? Is the plan a good idea, and what should change?

Researcher: `cld`. Date: 2026-12-22. Bead: `bob-cli-13n`.

## Bottom line

**Build it, with changes.** Add one small card to the capture panel, opened with `⌃G T`:

- Select the phrase, press `⌃G T`, type the trigger, press Return. That is three keys plus the trigger.
- With nothing selected, type `cpan the capture panel` and press Return. Space moves from trigger to text, because a trigger can never contain a space.
- The snippet works as soon as the card closes. Commit and push happen ten seconds later, in the background, after an Undo window.

Three things in the brief need to change:

1. **The dotfiles repo is public.** Automatic push publishes the text, so the card must say so, and Undo must work before anything enters Git.
2. **The hard part is the save, not the card.** Snipstop already writes the chezmoi source and applies it, but I reproduced a failure that leaves a half-saved snippet and then blocks the retry. Fix that first.
3. **Commit and push belong in `snipstop`**, as a new `snipstop publish` command. They do not belong in Swift, in `bob`, or in the capture grammar. `bob-cli` needs no code change.

## Is this a good idea?

Yes. The history shows steady use, and today's tool costs more than it should.

| Fact | Value | Source |
| --- | --- | --- |
| Snippet adds since 2026-07-01 | 72 | chezmoi Git log, `Add snippet …` commits |
| Snippet updates since 2026-07-01 | 24 | same, `Update snippet …` commits |
| Global snippets today | 114 | `snipstop list --json` |
| Median snippet length | 18 characters | same |
| Snippets with fields (`$1`) | 44 | same |
| Multi-line global snippets | 2 (`cb`, `cbb`) | same |
| Snippets with a description | 1 (`--`) | `snippets.yml` |

That is about four snippet changes a week. The typical snippet is a short phrase with no description, so a two-field card covers nearly all of them.

One of today's commits is `chore: Add snippet cpan`, which maps `cpan` to "the capture panel". I use it as the worked example below.

### What SASE does today

SASE's composer opens a snippet pane with `⌃G t`. [Its docs](https://sase.sh/reference/tui/snippets/) describe up to five surfaces: a location picker, a name panel, the pane, a save confirmation, and a follow-up chooser for commit and apply.

| Flow for `cpan` | Keys beyond trigger and text | Retype the phrase? | Surfaces |
| --- | --- | --- | --- |
| SASE `⌃G t` | 6, or 7 with the location picker | Yes | 4 or 5 |
| Proposed, nothing selected | 4 (`⌃G`, `T`, Space, Return) | Yes | 1 |
| Proposed, phrase selected | 3 (`⌃G`, `T`, Return), plus selecting | No | 1 |

These counts come from the docs and code, not from a timed session.

**Worth copying:** the `T` key, live trigger checks, the digest guard against stale writes, instant availability after saving, and keeping the draft when a write fails.

**Worth leaving behind:** the location picker, the separate confirmation, and the follow-up chooser. Both follow-ups are already on by default there, so the chooser mostly asks for a Return.

### Where the brief falls short

- **"Automatically commit" hides a publishing decision.** `gh repo view` reports the dotfiles repo as `PUBLIC`. Capture drafts hold names, plans and work details. A mistaken save would be public within seconds, and deleting it later does not remove it from history.
- **"Apply the chezmoi changes" is too broad.** The chezmoi repo tells agents to run `chezmoi update -a --force` after commits. That command pulls and applies every dotfile. Its scripts can restart Hammerspoon, reload tmux and sync the crontab. A snippet key should apply one file.
- **"Adding" is only three quarters of the need.** One change in four since July was an update. If the trigger already exists, the card should let you edit it.
- **Saving here does not reach every machine at once.** Athena and Apollo see a new snippet after their next `chezmoi update`. I found no scheduled job that runs it.

## What I tested

All tests ran on Athena in throwaway homes and repos, using Snipstop 0.1.0 and chezmoi 2.13.1.

| Test | Result | What it means |
| --- | --- | --- |
| `snipstop add` with the short PATH that macOS gives GUI apps | Source written, then exit 2 because `chezmoi` was not found. Deployed file unchanged | The save is half done but reported as failed |
| Retry the same `add` with chezmoi available | Refused: `already exists`. Deployed file still unchanged | The user is stuck |
| Deployed file edited by hand, then apply | chezmoi prompts, gets no terminal, exits 1 | Snipstop's apply needs `--force` for this one file |
| `chezmoi apply <file>` | Took 0.05 s. Did not run the Neovim export script | Fast enough. Neovim has its own file watcher, so this is minor |
| `git add file` then `git commit -m` | Also committed another file that was already staged | SASE's helper has this shape. Use `git commit -- <path>` |
| `git pull --rebase` with other changes staged | Refused | Needs `--autostash` |
| Two machines add neighbouring triggers | Rebase conflict | Must stop cleanly |
| The same with `merge=union` | Merges, but the list is no longer sorted | Snipstop then appends new entries at the bottom. Not worth it |
| chezmoi `autoCommit`, direct edit then `apply` | No commit was made | It does not cover Snipstop's writes |
| chezmoi `autoCommit`, then `chezmoi add` | Committed every dirty file | Too broad |
| `snipstop add` of `costs $5 now` | Expands to `costs  now` | Selected text must have `$` escaped |
| Global snippet containing `#{project}` | Refused | The card needs a plain message |
| Body calling a missing snippet, `#[nope]` | Accepted with no warning | Add a warning |
| Empty body | Accepted | Must be refused |
| New key under `settings:` in `snippets.yml` | Whole catalog rejected as `unknown field` | v1 must not add a config key |
| `snipstop add --dry-run --json` | 9 ms | Fast enough for live checks |

The last-but-one row matters most for rollout. SASE, Obsidian, Neovim and the Mac app all read this file through Snipstop. One new key would break every copy that had not been upgraded.

## Recommended design

### Opening the card

| Situation | Action | Result |
| --- | --- | --- |
| Phrase selected in the draft | `⌃G T` | Text is filled in. The cursor is in Trigger |
| Nothing selected | `⌃G T` | Both fields are empty. The cursor is in Trigger |
| Searched for a snippet that does not exist | Return on the `New snippet "cpan"` row in the `⌃G S` picker | Trigger is filled in. The cursor is in Text |

`⌃G` is already the panel's leader key, with only `U` and `S` in use. `T` matches SASE's authoring key. `⌃G ⌃T` should work too, so Control can stay held. The leader hint becomes:

```text
⌃G · U toggle line case · S insert snippet · T new snippet · esc cancel
```

An **Edit → New Snippet…** menu item makes the feature discoverable.

**Never fill Text from the clipboard automatically.** TextExpander offers [a hotkey that does this](https://textexpander.com/learn/using/preferences/hotkey), and Alfred can [save a clipboard-history entry with ⌘S](https://www.alfredapp.com/help/features/snippets/). Here the destination is a public repo and clipboards hold passwords. `⌘V` is one deliberate key.

### The card

It uses the same place, material, corner radius and hairline as the snippet picker, so it looks like part of the panel. The draft stays visible and does not move.

**New snippet, phrase selected**

```text
╭──────────────────────────────────────────────────────────────╮
│  ⇥  cpan▏            →   the capture panel                    │
│ ──────────────────────────────────────────────────────────── │
│  ✓ New        cpan → the capture panel                        │
│               Cpan → The capture panel                        │
│ ──────────────────────────────────────────────────────────── │
│  ↩ save · space text · esc cancel          ◌ public dotfiles  │
╰──────────────────────────────────────────────────────────────╯
```

**Trigger already in use, phrase selected**

```text
│  ⇥  cout▏            →   the capture panel                    │
│ ──────────────────────────────────────────────────────────── │
│  ● In use     cout → the command output below                 │
│ ──────────────────────────────────────────────────────────── │
│  ⌘↩ replace · esc cancel                   ◌ public dotfiles  │
```

**Text with fields**

```text
│  ⇥  ctx              →   see $1 for context▏                  │
│ ──────────────────────────────────────────────────────────── │
│  ✓ New        ctx → see ‹1› for context              ⇥ 1      │
```

**Receipt, shown in the panel after the card closes**

```text
  ✓ cpan saved · ⌃G Z undo                    publishing in 8 s
  ✓ cpan published
  ⚠ cpan works here · not published: GitHub unreachable   Retry
```

Design rules:

- **The preview is the centre of the card.** It shows the exact expansion, including the capitalized form, with fields drawn as small chips.
- **One status line, one meaning.** Green for new, amber for in use, red for invalid. Each also has a word and a symbol, so colour is never the only signal.
- **Fixed height.** Status changes never resize the card.
- **No description field.** Only 1 of 114 snippets has one.
- **No scope picker.** The card saves to `global`. When the cursor is inside a SASE recipe it saves to `sase` and shows a `SASE only` chip.

### Behaviour rules

1. **Space, Tab or a click moves from Trigger to Text.** Shift-Tab goes back.
2. **Return saves when both fields are valid.** From Trigger with Text empty, it moves to Text.
3. **Return never overwrites text you have not seen in the field.** If the trigger is in use and Text is empty, moving to Text loads the current body for editing, and Return then updates it. If Text already has something, only `⌘↩` replaces.
4. **Selected text is literal; typed text is Snipstop syntax.** `$5` in a selection is escaped. `$1` typed into the card is a field. The preview shows which one you have.
5. **Saving does not change the draft.** The exception is the picker route, where you were trying to insert a snippet. There the new snippet is inserted at the saved cursor.
6. **Escape, `⌃[` and, outside text fields, `q` close the card**, following `decisions:q-and-ctrl-bracket-mirror-esc`. The draft and selection come back unchanged.
7. **A failed save keeps the card open** with everything you typed.

Messages for the less common cases:

| Case | Message |
| --- | --- |
| Illegal trigger | `Letters, numbers and _ only` |
| One-letter trigger | `Saves, but Tab won't expand it here. Use ⌃G S` |
| Multi-line text | `Works in SASE and Obsidian. Capture skips multi-line snippets` |
| `#{project}` outside a recipe | `#{project} works only in SASE snippets` |
| Calls a missing snippet | `No snippet named nope` |
| Snipstop too old | `Update snipstop to save snippets` |

### Saving, then publishing

The two stages are separate on purpose. Saving must be instant and certain. Publishing depends on the network and can wait.

```mermaid
---
title: "What happens after Return saves a snippet?"
accTitle: "What happens after Return saves a snippet?"
accDescr: "Proposed flow. Return writes the chezmoi source and applies one file, so the snippet works at once. Undo is open for ten seconds. Then Snipstop publishes only if nothing else would go along; otherwise it holds and says why."
config:
  flowchart:
    rankSpacing: 26
    nodeSpacing: 40
    wrappingWidth: 260
---
flowchart TD
  SAVE["`**Return**<br/>Write source, apply one file`"]
  LIVE["`**Snippet works**<br/>Card closes, receipt shows`"]
  UNDO["`**Undone**<br/>Nothing entered Git`"]
  ONLY{{"`**Only this change?**`"}}
  PUSH["`**Commit and push**<br/>Rebase first if behind`"]
  DONE["`**Published**<br/>Receipt fades`"]
  HELD["`**Held**<br/>Still works here, reason shown`"]
  SAVE -->|"write and apply succeed"| LIVE
  LIVE -->|"Undo within 10 s"| UNDO
  LIVE -->|"10 s pass"| ONLY
  ONLY -->|"Yes"| PUSH
  ONLY -->|"No, other edits or commits"| HELD
  PUSH -->|"push accepted"| DONE
  PUSH -->|"conflict, hook or network error"| HELD
  HELD -.->|"Publish now"| ONLY
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class SAVE,PUSH focus
  class ONLY,HELD decision
  class LIVE,UNDO,DONE outcome
```

_In the proposed flow, a snippet works before Git is involved, and anything unexpected holds the publish without breaking the snippet._

**Publish only what the card wrote.** If `snippets.yml` had other uncommitted edits, or the repo had other unpushed commits, hold and name them. The receipt then offers **Publish all**. Otherwise pressing Return could make unrelated work public.

**Hold on trouble instead of repairing.** On a rebase conflict, abort the rebase, keep the local commit and say so. Conflicts should be rare, because they need two unsynced machines to add neighbouring triggers.

**Survive a quit.** The app records which triggers are waiting. At the next launch it calls `publish` again. A second save during the ten seconds joins the same commit.

### Who owns what

| Part | Owner | Change |
| --- | --- | --- |
| Trigger rules, YAML edit, one-file apply | `snipstop` | Fix the save, add richer preview JSON |
| Commit, rebase, push | `snipstop` | New `publish` command |
| Card, keys, receipt, undo timer | `bob-mac-capture` | New |
| Capture grammar and vault writes | `bob` | None |

This fits `decisions:mac-capture-is-a-thin-client`: Swift renders and orchestrates, and never decides syntax. The app already calls `snipstop export` directly, so calling `snipstop add` follows the existing pattern. `decisions:obsidian-snippets-use-warm-snipstop-snapshots` also says that every catalog change lands in `snipstop` first.

**Changes to `snipstop add`**

- Find `chezmoi` before writing anything. Apply with `--force`, limited to this one file.
- If the source already holds the identical snippet, finish the apply and report success. This makes a retry safe.
- Return distinct error kinds, such as `already_exists` and `needs_variable`. Today both are `validation`.
- In `--dry-run --json`, add the existing body, the Capture expansion with its fields, and the reason if Capture would skip it.
- Refuse an empty body. Warn about missing `#[calls]`.

**New `snipstop publish`**

```text
snipstop publish [--expect TRIGGER]... [--all] [--dry-run] [--no-push] [--json]
```

- It compares the catalog in `HEAD` with the working file and writes the message itself: `chore: Add snippet cpan`. This matches the existing history.
- It commits only the catalog path, rebases with `--autostash` when behind, pushes, then re-applies the file if the pull changed it.
- It runs without prompts (`GIT_TERMINAL_PROMPT=0`, SSH `BatchMode=yes`).
- It is safe to repeat. JSON output reports `published`, `held` or `nothing_to_do`, with a reason.
- It takes flags only. It adds no key to `snippets.yml`.

SASE can adopt the same command later and retire its own helper.

**Mac app environment.** The Snipstop client currently passes the app's own environment, so `chezmoi` may not be found. The `bob` environment builder adds the Homebrew and Cargo paths but drops `SSH_AUTH_SOCK`, which an SSH push may need. The write client needs both.

**Speed.** This follows `decisions:capture-keystrokes-have-latency-budgets`. The card opens from the catalog already in memory. Live checks run in their own latest-wins lane, outside every `bob` lane, and the last valid preview stays visible while a check runs.

## Requirement adjustments

| # | Brief | Adjusted requirement | Why |
| --- | --- | --- | --- |
| R1 | Commit automatically | Commit **and push** automatically, after a 10 s Undo window | An unpushed commit is invisible to other machines. Once public, text cannot be taken back |
| R2 | Not mentioned | Show `public dotfiles` on the card | The save publishes text |
| R3 | Apply the chezmoi changes | Apply only `snippets.yml`, before the commit | It works at once, and no other dotfile changes |
| R4 | Add new snippets | Add, and edit or replace when the trigger exists | A quarter of changes since July were updates |
| R5 | The appropriate config file | Always the one Snipstop catalog, with no location step | There is only one user catalog |
| R6 | Automatic | Hold and explain when other edits or commits would go along | Avoids publishing unrelated work |
| R7 | In the capture panel | Put the Git work in `snipstop` | Every Snipstop client can use it |
| R8 | Not mentioned | Fix the half-saved failure before building the card | I reproduced it. The card would hit it on any Mac where the app cannot find `chezmoi` |

Left out of v1: deleting and renaming, descriptions, project overlays, a hotkey outside the panel, and suggested triggers. I tested suggestions against the current catalog. Initials matched 17 of 113 word triggers, and eight simple rules together matched 40. A guess that is usually wrong would slow typing down.

## Alternatives considered

| Option | Verdict | Reason |
| --- | --- | --- |
| **Card, plus `snipstop publish`** | **Recommended** | Fewest keys, one owner for the catalog, reusable everywhere |
| Capture syntax, such as a `%` directive | No | Mixes a config edit into a vault capture. `$1` and `#[…]` would collide with capture sigils |
| `bob snippets add` wrapper | No | `bob` has no snippet code today. This adds a layer that only forwards |
| Swift runs Git and chezmoi | No | Puts repo logic in the UI, and no other client could reuse it |
| Call `sase snippet add` and SASE's commit helper | No | Makes Capture depend on SASE, and that helper can commit other staged files |
| chezmoi `autoCommit` and `autoPush` | No | Tested: misses direct edits, and commits everything on `chezmoi add` |
| Do nothing and keep using SASE | Reasonable fallback | Works, but you must leave the draft and retype the phrase |

If only one part gets built, build the Snipstop part. `snipstop add cpan "the capture panel" && snipstop publish` would already remove most of the friction in any terminal.

## Build order

1. **Snipstop save fixes.** Done when the half-saved test passes: a missing `chezmoi` writes nothing, and a retry succeeds.
2. **`snipstop publish`.** Done when throwaway-repo tests cover other staged files, other edits, other unpushed commits, being behind, a conflict, a failing hook and no network.
3. **The card.** `⌃G T`, selection, live preview, replace and edit, receipt, Undo, and resuming after a quit. Needs the repo's macOS CI gate.
4. **The picker's `New snippet "…"` row**, plus docs for the keyboard, panel and settings pages.

Each step is useful alone. Steps 1 and 2 must be installed on the Mac before step 3 ships. The card should check for `publish` support and otherwise say that Snipstop needs an update.

**How to check the finished feature**

- Select "the capture panel" in a draft, press `⌃G T`, type an unused trigger, press Return. The draft is unchanged, and the trigger expands on the next Tab.
- Press `⌃G Z` within ten seconds. The snippet is gone, and `git log` shows nothing new.
- Repeat without Undo. One commit appears on GitHub and touches only `snippets.yml`.
- Repeat with Wi-Fi off. The snippet still works and the receipt offers Retry.

## Confidence and open points

**High confidence:** the failure tests, the usage numbers, the repo's visibility and the ownership split.

**Not verified:** the Mac was offline, so I could not check where `chezmoi` is installed there, whether the app can push over SSH, or the state of its dotfiles checkout. Check these before step 2. If an SSH push from the app fails, saving still works and publishing holds.

**Judgement calls:** the `T` key, the ten-second window, and the exact wording.

**One decision for Bryan:** are you comfortable with snippets going public automatically after ten seconds? I recommend yes, because SASE's flow already pushes to the same public repo. The alternative is to stop after the local commit and publish with one extra key.

**Follow-up noticed, not filed:** SASE's `run_git_commit_push_sync` runs `git add <file>` and then `git commit` with no path, so it can commit unrelated staged files. I confirmed that Git behaviour in a throwaway repo, not by running SASE.

## Sources

**Code and docs read**

- `snipstop` `1c59025`: `commands.rs` (`add`), `app.rs` (`apply_plan`), `config.rs` (chezmoi target and apply), `yaml_edit.rs` (edit plan, digest guard, sorted insert), `docs/`. The installed build is `be532a5`.
- `sase` `59382eae3a`: `docs/reference/tui/snippets.md`, `post_write_operations.py`, `macro/write_targets.py`, and the prompt-bar snippet save modules.
- `bob-mac-capture` `e1c70167`: `CaptureKeyCommandRouter.swift` (leader), `CaptureSnippetPickerView.swift`, `SnipstopCatalogStore.swift`, `SnipstopProcessClient.swift`, `BobEnvironment.swift`, and the docs.
- `chezmoi` `7d81beb6`: `snippets.yml`, its history, `AGENTS.md`, the run scripts and the Neovim Snipstop module.
- Prior research: `research:202612/snipstop_obsidian_snippets/snipstop_obsidian_snippets.md`.

**Decisions cited**

- `decisions:mac-capture-is-a-thin-client`
- `decisions:obsidian-snippets-use-warm-snipstop-snapshots`
- `decisions:capture-keystrokes-have-latency-budgets`
- `decisions:q-and-ctrl-bracket-mirror-esc`

**Web**

- [chezmoi daily operations](https://www.chezmoi.io/user-guide/daily-operations/), which warns that `autoPush` can publish secrets from a public repo
- [chezmoi apply](https://www.chezmoi.io/reference/commands/apply/)
- [TextExpander hotkeys](https://textexpander.com/learn/using/preferences/hotkey)
- [Alfred snippets](https://www.alfredapp.com/help/features/snippets/)
- [Raycast snippets](https://manual.raycast.com/snippets)
