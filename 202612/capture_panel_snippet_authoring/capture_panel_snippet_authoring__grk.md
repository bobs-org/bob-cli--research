# Add a snippet from the capture panel

**Question.** How should Bob Mac Capture let Bryan add a Snipstop snippet in a few keystrokes, write it to the chezmoi-managed catalog, and leave it applied and committed?

**Answer.** One card in the panel's existing auxiliary slot. The selection is the body. He types a short trigger and presses Return. `snipstop add` writes the chezmoi source and applies the home file. The panel then commits that one file when it was clean, and pushes only when that commit is the branch's only unpushed commit. The draft stays put.

This is worth building. The phrase is born in the capture panel, and the catalog he would be editing is the same one the panel already expands. The latest snippet commit on the dotfiles repo is `chore: Add snippet cpan` (`7d81beb6`), and `cpan` expands to "the capture panel". The gesture belongs where that sentence was typed.

## Do not copy the SASE prompt composer

SASE's prompt composer (`gt`, or Ctrl-G t) is a good catalog citizen and a poor model for this panel. Its own reference, "Authoring a snippet from the prompt bar", is six steps: a location picker, a name step, a dedicated snippet pane, a save confirmation with a diff, a post-write chooser for commit-and-push and chezmoi apply, then focus restored to the prompt. That fits a TUI where authoring is the activity. Capture is a transient menu-bar editor. The body is already on screen, and there is only one config file.

Keep these ideas from that flow:

- Snipstop is the only writer. SASE reaches it through the Rust catalog mutator; Capture should reach it through `snipstop add --json`. The panel already shells out for `snipstop export` and must not grow a second YAML editor.
- A collision is visible before the write. Return on an existing trigger keeps the old body.
- Chezmoi redirection comes from `settings.chezmoi` on the snippet file, which is already `true`. Apply is scoped to that one home file. It is not `chezmoi update`.
- The commit subject already used for this file is `chore: Add snippet <trigger>`.

Leave the rest. There is no location picker, no snippet pane, no diff modal, and no checkbox for "also commit". Those steps are how a fast gesture becomes a chore.

SASE's scope heuristic is also the wrong default here. `infer_default_snippet_scope` sends every multiline body, and any SASE directive or macro reference, to the `sase` scope. Bryan's catalog does the opposite on purpose. `cb` and `cbb` are multiline and global. `rctxp` contains `#research` and `%m` and is global, because those characters are prompt text he wants expanded in Capture and in Obsidian. Copying the heuristic would hide the snippets he is most likely to create.

## Adjustments to the task

These change the written requirement. Each one is deliberate.

1. **Apply stays inside `snipstop add`.** When `settings.chezmoi` is true, snipstop already writes `~/.local/share/chezmoi/home/dot_config/snipstop/snippets.yml` and runs a scoped `chezmoi apply` on `~/.config/snipstop/snippets.yml`. The panel must not apply the whole dotfiles tree.
2. **Commit is automatic only for a clean `snippets.yml`.** `git commit` of that path would otherwise publish whatever else was already edited in the file. A dirty file is still saved and applied. The panel says it did not commit.
3. **Push is automatic only when it publishes this commit alone.** The task asks for commit and apply. A push is the extra step that makes the snippet show up on the other machines, and it is also the step that would publish every unpushed dotfiles commit. Push only when `@{upstream}..HEAD` was empty before this commit. Otherwise commit locally and say why the push was withheld. No upstream is the same as "not even": commit, do not push.
4. **The destination is the global section of that one file, unless the body contains `#{`, `{{`, or `{%`.** There is no `scopes.capture` today, and creating one would hide the snippet from Obsidian. The capture profile is already "global snippets, plus `scopes.capture` if it exists", then minus multiline bodies and bodies that require variables. Prompt prose belongs in `snippets:`.
5. **Do not file every multiline body under `scopes.sase`.** Multiline global snippets already expand inside a recipe fence, and in Obsidian. The card says when ordinary Tab will skip them.
6. **Return never overwrites.** Replacing an existing trigger takes `f`, then Return. The fast path cannot destroy `fe`.
7. **No suffix triggers, no description field, and no direct-Tab override in this version.** `snipstop add` has no `--direct-tab` flag. A one-letter trigger follows today's rule and stays picker-only. The card says so. A later `--direct-tab` flag is a small snipstop follow-up, not part of the gesture.
8. **The panel does not offer a project `.snipstop.yml`.** Capture does not know a Snipstop project root. A Bob route is not one.
9. **Triggers are stored in lowercase.** The catalog's convention is `fe`, with `Fe` generated because `capitalize_aliases` is true. The card says "Stored as fe, so Fe expands too."
10. **A body over 32 KB is refused.** A stray select-all must not land in the dotfiles repo. From 2 KB up, the card warns and still allows the save.

Editing, renaming, and deleting existing snippets are out of this task. So is a matching gesture in Obsidian. Obsidian keeps its own warm snapshot and will see the file on its next reload.

## The card

The card uses the snippet picker's chrome and the same auxiliary slot: regular material, 8 pt corners, the existing hairline, the same shadow. The editor stays visible above it, with the selection still highlighted. The panel's eye line does not move, and the card's height is fixed: a title row, one trigger line, a three-line body well that scrolls inside itself, one sentence, and the footer. Filtering and typing must not resize it. Reduce Motion skips the small crossfade on the scope pill. VoiceOver reads the title, the trigger, the scope, the body, and the one sentence.

```text
┌ ⇥  New snippet                         global ┐
│  ⇥ eye                                        │
│  ┌──────────────────────────────────────────┐ │
│  │ the eye line                          1  │ │
│  └──────────────────────────────────────────┘ │
│  Tab expands it here, in Obsidian, and in SASE│
│  ↩ save · esc cancel · s scope · $ hole       │
└───────────────────────────────────────────────┘
```

The `1` is an amber capsule drawn over a `$1` in the body, the same idea as the Obsidian picker's tabstop badges and the panel's `⇥ k/N` field capsule. The stored text stays `$1`. The trigger is monospaced, in the editor's ink. A bad trigger uses the orange already used for a dirty version. A collision uses the amber of those capsules.

### Keys

Ctrl-G today arms `U` (line case) and `S` (insert snippet). `N` is free.

| Keys | Result |
| --- | --- |
| Ctrl-G, then N | Open the card. The leader footer becomes `⌃G · U case · S insert · N new snippet · esc cancel`. |
| Edit → New Snippet… | Same card. The item sits next to Insert Snippet… and is disabled unless the panel is the focused editor. |
| Type the trigger | Local check only. No process per keystroke. |
| `s` | Flip `global` and `sase`. The pill word changes in place. |
| `$` | Insert the next tabstop at the caret, or at the end of the body when the trigger is focused. `$1`, then `$2`, through `$9`. |
| `b` or a click in the well | Edit the body. Escape there returns to the trigger. |
| Return | Save, when the sentence below says the save is allowed. |
| Escape from the trigger | Close the card. The draft and the selection are unchanged. No confirmation: the only thing discarded is the typed trigger. |
| `f`, then Return | Replace, and only while the card is showing a collision. |

Return inside the card never submits the draft. That matches the insert picker, where Return inserts and does not capture.

Opening the card is a picker-class open: it paints from the warm capture catalog, and the budget in `decisions:capture-keystrokes-have-latency-budgets` is 100 ms, with 16 ms as the goal. Trigger checks stay on the local filter budget, 16 ms. `snipstop list --scope sase --json` runs once when the card opens and merges when it returns. It must not block the first key. The save itself is off the keystroke lanes.

### What becomes the body

1. A selection that contains something other than whitespace, with at most one trailing newline removed when the selection included the line break.
2. Otherwise the current physical line, with leading and trailing whitespace removed.
3. Otherwise an empty well, focused, and Return does nothing until there is a body.

The panel does not strip list markers or task syntax. That would be a second capture grammar, which `decisions:mac-capture-is-a-thin-client` exists to prevent. If the line is `- [ ] #task write the card`, that whole line is the body, and he can see it and edit it before Return.

### The one sentence

The sentence under the body is the confirmation. It is one line, and it changes as he types.

| Situation | Sentence |
| --- | --- |
| Ready, global, more than one letter, one line, no variable | Tab expands it here, in Obsidian, and in SASE. |
| Ready, one letter | Picker only. Tab does not expand a one-letter trigger. |
| Ready, global, more than one line | Tab skips this outside a recipe. A recipe and Obsidian still have it. |
| Ready, `sase` scope | SASE recipes only. Ordinary Tab will not show it. |
| Stored lowercase | Stored as eye, so Eye expands too. |
| Collision in this scope | ⇥ fe already expands to "for example". Return keeps it. |
| Same trigger in the other scope | ⇥ bd already lives in sase. A global eye would show outside recipes and stay hidden inside them. |
| Alias such as `Fe` of `fe` | Fe is the capital form of fe. Pick another trigger. |
| Global body containing `#{...}` | Global snippets cannot require a variable. Press s for the sase scope. |
| Empty trigger or empty body | Type a short trigger and a body. |
| Trigger other than letters, digits, and underscore | Letters, digits, and underscore only. |
| Body over 2 KB and at most 32 KB | This selection is long. Return still saves it. |
| Body over 32 KB | This selection is too long to save as a snippet. |

Return is inert unless the sentence is one of the ready sentences, including the long-selection warning. A collision's Return keeps the old snippet and closes the card. `f` rewrites the footer to `↩ replace ⇥ fe · esc cancel` and puts the new body in the well, with the old body quoted in the sentence (`Replaces "for example".`). That second Return is the overwrite.

### The second door

Ctrl-G S stays the insert picker. Its footer gains `N new`. When the filter matches nothing and the typed text folds to a legal trigger, the empty state becomes one row, `Create ⇥ eye`, in place of "No matching snippets". Return on that row opens this card with the trigger filled and the body seeded. It does not save. A snippet that will be committed deserves one look at the body.

`N` from inside the picker does the same thing, using the filter text when it is a legal trigger.

## Where Return writes

```mermaid
---
title: "Where does Return put a new snippet?"
accTitle: "New snippet destination"
accDescr: "Return keeps an existing trigger. A free trigger is saved in the global section unless the body has a variable or template brace, which selects the sase scope."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 20
    wrappingWidth: 220
---
flowchart TD
  Q1{{"`**Trigger already used?**`"}}
  Q2{{"`**Body has a variable or brace?**`"}}
  KEEP["`**Keep the old body**<br/>Return does not replace`"]
  REPLACE["`**Replace that trigger**<br/>only after f, then Return`"]
  GLOBAL["`**Global section**<br/>Capture, Obsidian, and SASE`"]
  SASE["`**sase scope**<br/>recipe snapshot only`"]
  Q1 -->|Yes| KEEP
  KEEP -.->|f then Return| REPLACE
  Q1 -->|No| Q2
  Q2 -->|No| GLOBAL
  Q2 -->|variable or brace| SASE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class Q1,Q2 decision
  class GLOBAL,SASE outcome
  class KEEP,REPLACE risk
```

Return keeps an existing trigger. A new trigger is stored in the global section, where Capture, Obsidian, and SASE all see it, unless the body contains `#{`, `{{`, or `{%`, which selects the sase scope. Pressing `s` flips that choice. The flip to global is refused while the body still contains `#{...}`, because snipstop rejects that as `unguarded_variable`.

Rendered with mermaid-cli 12.0.0. The figure is 771 by 586 px and fits a research page at 84.7%.

"Variable or brace" is deliberately smaller than SASE's detector. `#{name}` is a Snipstop variable: the capture profile omits it, and a global entry that needs one fails validation. `{{` and `{%` are template braces, the shape of the `forw` recipe snippet, which already lives in `scopes.sase`. A `#macro` or a `%directive` in ordinary prompt prose stays global. He can still press `s` when he knows better.

The collision index is the warm capture catalog plus one `snipstop list --scope sase --json`. That list labels each trigger `global` or `sase` and includes aliases, so `Fe` collides with `fe` and a global `bd` warns about the existing sase `bd`. The capture profile alone cannot see `bd`, because `scopes.sase` is not part of `--profile capture`.

Word triggers only. `validate_snippet_trigger` allows `[A-Za-z0-9_]+`. The existing `--` em dash is a suffix entry and stays hand-authored.

Omit `--scope` for the global section. `parse_scope` treats any passed name as a named scope, so `--scope global` would create `scopes.global`, which nothing loads as the global section. Pass `--scope sase` only for the sase scope.

## What happens after Return

The card stays up through the disk work. It does not blank, and it does not close on a failure. The draft remains editable underneath, still unsent.

1. **Dry-run.** `snipstop add --json --dry-run --expected-digest <sha> <trigger> -`, with the body on stdin. This returns `read_path`, `write_path`, `via_chezmoi`, `before_digest`, and a diff. It writes nothing.
2. **Preflight.** When `via_chezmoi` is true, resolve `chezmoi` and `git` as absolute binaries, the same way the panel already resolves `snipstop`: no login shell. Look in `~/.local/bin`, `/opt/homebrew/bin`, `/usr/local/bin`, and `/usr/bin`. If chezmoi is missing, stop before the real add. The menu-bar app's `PATH` is too small to rely on, and snipstop looks up `chezmoi` on `PATH` only after it has written the source.
3. **Cleanliness.** `git status --porcelain -- <write_path>` must be empty. Record `git rev-list --count @{upstream}..HEAD` as well. An untracked file counts as not clean.
4. **Add.** The same command without `--dry-run`, passing `before_digest` as `--expected-digest`. Add `--force` only after `f`. Prepend the resolved tool directories to the subprocess `PATH` so snipstop's chezmoi lookup succeeds. On digest conflict (exit 3), say the file changed and offer Return to dry-run again. Do not force past a conflict.
5. **Apply failure.** snipstop writes the source and then applies. If apply fails, the source may already contain the snippet and the command still exits non-zero. Do not add a second time. If a fresh list shows this trigger with this body, retry `chezmoi apply <read_path>` with the resolved binary, then continue. `read_path` is the home file; `write_path` is the chezmoi source when `via_chezmoi` is true.
6. **Commit.** When the preflight was clean and `via_chezmoi` is true, `git add -- <write_path>` and `git commit -m "chore: Add snippet eye"` (or `chore: Update snippet eye` after a replace). Pathspec only. No `--no-verify`, and no `-a`. `GIT_TERMINAL_PROMPT=0`. A hook failure leaves the card up with the hook's first line; Return retries the commit and does not write the snippet again.
7. **Dismiss, then maybe push.** The card closes after the commit attempt. The footer whispers once: `⇥ eye saved and applied`, or the more specific line below. Push runs after that, in the background, only when the branch was even with upstream. Timeout 30 seconds. A failed push updates the whisper and leaves the commit in place.

```mermaid
---
title: "When does a save commit or push?"
accTitle: "Commit and push policy"
accDescr: "A clean snippets file is committed. Push runs only when that commit is the branch's only unpushed commit. A dirty file is applied and left uncommitted."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 240
---
flowchart TD
  Q1{{"`**Was the file clean?**`"}}
  Q2{{"`**Was the branch even?**`"}}
  DIRTY["`**Applied, not committed**<br/>other edits stay uncommitted`"]
  AHEAD["`**Committed, not pushed**<br/>the branch was already ahead`"]
  PUSH["`**Committed and pushed**<br/>this commit is the only new one`"]
  Q1 -->|No| DIRTY
  Q1 -->|Yes| Q2
  Q2 -->|No| AHEAD
  Q2 -->|Yes| PUSH
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class Q1,Q2 decision
  class PUSH outcome
  class DIRTY,AHEAD risk
```

A clean snippets file is committed. Push runs only when the branch was even with its upstream, so this commit is the only one published. A dirty file is applied and left uncommitted.

Rendered with mermaid-cli 12.0.0. The figure is 760 by 562 px and fits a research page at 85.9%.

Whispers, one line each:

- `⇥ eye saved and applied`
- `⇥ eye saved and applied. Not committed: snippets.yml already had other edits.`
- `⇥ eye saved, applied, and committed. Not pushed: the dotfiles branch was already ahead.`
- `⇥ eye saved, applied, committed, and pushed.`
- `⇥ eye saved and applied. Not committed: chezmoi redirection is off.`
- `⇥ eye saved, applied, and committed. Push failed.`

When redirection is off, snipstop has written the home file directly and there is no chezmoi source commit to make. Bryan's file has `chezmoi: true`, so this line is the abnormal case. Say it anyway.

After a successful apply, refresh the catalog through the same path as Recheck Snippets. The watcher on the config's parent should also see chezmoi's write; the explicit refresh covers a dropped event so Tab works on the new trigger without reopening the panel. One Command-Z undoes editor text only. It does not undo the catalog.

Timeouts, off the main thread: dry-run and add 10 seconds, chezmoi apply 20 seconds, commit 20 seconds, push 30 seconds. A second save while one is in flight is refused with `Still saving ⇥ eye`.

## What this does not build

- A snippet IDE: no rename, no delete, no diff viewer, no description, no suffix mode.
- A `bob snippet` command. This is not capture grammar and not a vault write, so it does not go through `bob`. A third writer beside snipstop would be the failure mode the thin-client decision already rejected for Lua.
- A new `scopes.capture` layer.
- An Obsidian authoring command. Worth a later task. It is not required for the panel to feel finished.
- A `--direct-tab` flag. Worth adding to snipstop if one-letter Tab expansion becomes a real wish.

## Where the code goes

The decision function belongs in CaptureCore, next to the snippet-picker ranker: body seeding, lowercase folding, trigger legality, scope suggestion, the sentence, and the commit/push policy from the two preflight facts (clean file, unpushed count). Those tests do not need a window.

The card, the Ctrl-G N binding, the menu item, and the process calls belong in the app target. `SnipstopProcessClient` grows an add invocation. The view does not shell out. Docs to update, in the Mac repo's capture-panel and keyboard pages that mount into bob-cli: the leader, the card, the save whispers, and the statement that Return does not capture. The plan for that work states the lane (picker open, local filter, one background save) and shows a bench before and after, per `decisions:capture-keystrokes-have-latency-budgets`.

Catalog truth stays in snipstop, per `decisions:obsidian-snippets-use-warm-snipstop-snapshots`. Capture reads an export and writes only by `snipstop add`. Obsidian continues to reload its own snapshot.

No snipstop change is required for the first version. Two small ones would make the failure path cleaner later: include `apply_target` in the add JSON, and add `--direct-tab`. Neither should block the card.

## Tests that lock the design

- Selection, then the physical line, then an empty well. Marker characters stay in the body.
- `Eye` is stored as `eye`. `Fe` collides with `fe`. `--` and a space are rejected locally.
- `hello` is global. `hello #{project}` suggests sase, and global Return is inert. `hello #research` stays global. A newline stays global and changes the sentence.
- `s` flips only `global` and `sase`.
- Return on a collision keeps the old body. `f` then Return is the only replace.
- A body over 32 KB does not save. A body of 2 KB warns and does.
- Commit policy from the two facts: dirty → no commit and no push; clean and ahead → commit, no push; clean and even → commit and push; no upstream → commit, no push; `via_chezmoi` false → no commit.
- The dry-run digest is the digest passed to the real add. Exit 3 retries the dry-run. `--force` is absent unless `f` was pressed. `--scope` is absent for global.
- Return in the card does not submit the draft. Escape restores the trigger focus from the body before it closes. One snippet save at a time.
- The card height does not change while the trigger is typed.

## Decisions

- `decisions:mac-capture-is-a-thin-client`. The panel orchestrates. It does not parse capture syntax to clean up a body, and it does not become a second editor of `snippets.yml`.
- `decisions:capture-keystrokes-have-latency-budgets`. The card paints from warm state, checks locally, and saves off the keystroke lanes. It holds its content while the save runs.
- `decisions:obsidian-snippets-use-warm-snipstop-snapshots`. The catalog change lands through snipstop. Obsidian hears about it from its own snapshot, not from a keystroke.

The SASE decisions roster has no record that governs snippet authoring. The prompt composer's behavior is an interface to copy from selectively, not a rule.
