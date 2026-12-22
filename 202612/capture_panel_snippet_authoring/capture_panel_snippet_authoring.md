# Adding Snipstop snippets from the capture panel — consolidated research

> **Research query:** What is the best way to add support to the capture panel for adding
> new snipstop snippets, drawing on how sase's prompt composer handles this without being
> limited to what its TUI does, so that it takes very few keypresses and automatically
> commits and applies the chezmoi changes once the snippet is in the appropriate config
> file? Is this plan a good idea, or would a different approach be better, and which
> requirement adjustments are justified and should be called out? The design must be
> intuitive, reliable, and beautiful, and the analysis must end with a recommended
> solution.

![Infographic: Turn a phrase into a snippet, a proposed design for Bob Mac Capture, with 72 additions and 24 updates since July 2026. The key sequence is select text, Ctrl G, T, type a trigger, Return. A mockup shows "the capture panel" selected in a draft above a New snippet card with trigger cpan, a global scope badge, and a public dotfiles marker; cpan then Tab expands to the phrase and the draft stays unchanged. Step 1, save locally: Snipstop applies only snippets.yml and verifies the result, and Tab works offline. Step 2, publish in the background: commit only if the catalog was clean, and push only if every waiting commit changes just that file. A footer says to fix partial saves and retries before shipping the card.](capture_panel_snippet_authoring_infographic.png)

## Bottom line

**Build it.** All four researchers (cdx, cld, grk, and gem; see [their
reports](#input-reports)) independently said **build**, and [the usage
evidence](#is-it-worth-building) backs them.

**The shape of the feature:** select a phrase, press `⌃G T`, type a trigger, press
Return. [One inline card](#the-card), no wizard. `snipstop` writes the chezmoi source,
applies the one deployed file, and the snippet works on the very next Tab. Commit and
push happen automatically afterward, governed by [guards](#what-gets-published) that can
never publish anything the card did not show. `bob-cli` changes by **zero lines**; the
work lands in `snipstop` ([new `publish` command](#the-snipstop-publish-command) plus
[hardening](#harden-snipstop-add-first)) and `bob-mac-capture` (the card).

Three things to know before planning:

- **The lead makes eight requirement adjustments**, [each called
  out](#what-changes-from-the-brief). They include pushing as well as committing, applying only the
  one snippet file, and fixing snipstop's half-save failure before building the card.
- **The dotfiles repo is public**, so every push publishes snippet text permanently.
  Whether to auto-push is the first of the [open questions](#open-questions); the
  recommended default is yes, with the snippet-only guard.
- **The Mac was offline** for all four researchers and the lead, so several Mac facts are
  [known unknowns](#known-unknowns) to check during implementation. None block planning.

## Is it worth building

The chezmoi Git log shows **72 snippet adds and 24 updates since 2026-07-01** — about
four catalog changes a week — and the newest commit (`7d81beb6`,
`chore: Add snippet cpan`, mapping `cpan` to "the capture panel") was literally born
while working on the capture panel, hours before this task was filed. Today each of those
changes costs a context switch into SASE's six-step TUI flow or a hand edit plus commit
plus apply. The capture panel already embeds a snipstop client, owns a `⌃G` leader, and
is the surface where the phrase being promoted is usually sitting selected on screen.

## What changes from the brief

These are the requirement adjustments, explicitly called out. D-numbers refer to [the
rulings on the researchers' disagreements](#where-the-researchers-disagreed).

| # | Brief said | Adjusted to | Why |
| --- | --- | --- | --- |
| R1 | "automatically commit … the chezmoi changes" | Commit **and push**, but apply-first and asynchronously, with the D3 guards | Without push the snippet never reaches athena/apollo; with naive push, unrelated unpushed work goes public. |
| R2 | "apply the chezmoi changes" | Apply **only** `~/.config/snipstop/snippets.yml` (snipstop's built-in scoped apply), never `chezmoi update -a --force` | The repo-wide update instruction is an agent rule for dotfiles commits; from a snippet key it would pull and re-apply every dotfile and run `run_onchange` scripts. The scoped apply takes ~40–80 ms and still triggers Obsidian's and Neovim's file watchers. |
| R3 | "adding new … snippets" | Add **and** guarded edit of an existing trigger (D7); delete/rename stay out | 24 of 96 snippet commits since July were updates. |
| R4 | "the appropriate config file" | Always the one user catalog (`home/dot_config/snipstop/snippets.yml`), global section by default, `scopes.sase` per D5; **no location picker, no new `scopes.capture`** | There is only one catalog; a capture-only scope would hide new snippets from Obsidian. |
| R5 | implied synchronous "commit then apply" | **Two-phase:** save+apply+verify first (snippet live in ~100–200 ms, even offline), then commit+push in the background with a receipt | Git/SSH latency and failures must never stall the panel or block local availability. |
| R6 | not mentioned | The card carries a quiet `public dotfiles` marker | The destination repo is public; the user should know what Return publishes. |
| R7 | filed under bob-cli | **Zero `bob-cli` code changes**; work lands in `snipstop` and `bob-mac-capture` | All four researchers agree; capture grammar and vault writes are untouched, per `decisions:mac-capture-is-a-thin-client` and `decisions:capture-sigils-say-where-what-how` (no `%snip` sigil). |
| R8 | not mentioned | **Fix snipstop's half-save failure before building the card** | Reproduced independently by cld and cdx: with `chezmoi` absent from `PATH` (the default for a LaunchServices GUI app), `snipstop add` writes the source, fails the apply with exit 2, and the retry is then refused as `already exists`. The card would hit this on day one. |

## The recommended experience

### Ways to open the card

All entry points converge on one card:

1. **`⌃G T`** (or `⌃G ⌃T`) in the editor. With a selection, the body is prefilled with
   exactly the selected text and focus lands in Trigger; with no selection, both fields
   are empty and focus is in Trigger.
2. **From the `⌃G S` insert picker:** when the filter matches nothing and the query
   folds to a legal trigger, the empty state becomes one actionable row —
   `＋ New snippet "cpan"` — and Return on it opens the card with the trigger filled
   and focus in Body (never a direct save: a snippet headed for a public repo deserves
   one look). `⌘N` inside the picker does the same at any time. The create row is never
   ranked above a real match.
3. **`Edit → New Snippet…`** beside Insert Snippet…, for discoverability.

Keypress budget for the headline flow: select the phrase, then **`⌃G`, `T`, trigger,
`↩`** — three control keys plus the trigger, no retyping of the phrase, draft and
selection untouched. SASE's equivalent is six to seven keys across four or five
surfaces plus retyping the body.

### The card

One fixed-height card in the snippet picker's auxiliary slot, using the picker's
chrome: `.regularMaterial`, 8 pt corners, the existing hairline, same margins. The
draft stays visible and highlighted above it; the editor's eye line does not move.
Status changes never resize the card.

```text
╭──────────────────────────────────────────────────────────────╮
│  ⇥  New snippet                                     global   │
│                                                              │
│  Trigger   [ cpan▏            ]   Cpan                       │
│  Text      [ the capture panel                            ]  │
│                                                              │
│  ✓ cpan ⇥ → the capture panel · works here, Obsidian, SASE   │
│  ↩ save · ⌘E edit · ⌃S scope · esc cancel    ◌ public dotfiles│
╰──────────────────────────────────────────────────────────────╯
```

- **Trigger** is monospaced; the trailing `Cpan` chip teaches `capitalize_aliases`
  without a sentence. Local validation only (letters, digits, underscore — snipstop's
  `validate_snippet_trigger`); triggers are stored lowercase per catalog convention.
- **Text** is the editor font; a selected body is literal (snipstop escapes `$`, so
  `pay $10` round-trips as seven characters); text *typed* in the card is snipstop
  syntax, so a typed `$1` is a field. The preview line always shows the compiled truth,
  with tabstops drawn as small amber capsules (`see ‹1› for context  ⇥ 1 field`). If a
  literal body cannot be escaped losslessly (cdx found such sequences), refuse with a
  plain message rather than mangle.
- **One status sentence, one meaning,** color plus word plus symbol (never color
  alone): new (`✓`), collision (`● cout already expands to "the command output below" ·
  ⌘E edit`), alias conflict (`Fu is the capital form of fu — pick another trigger`),
  one-letter trigger (`Saves, but picker-only here — Tab skips one-letter triggers`),
  multiline (`Capture Tab skips this outside recipes; Obsidian and SASE still get
  it`), `#{…}` outside sase (`#{project} needs the sase scope — ⌃S`), cross-scope
  shadow, missing `#[call]` target warning, body too long (warn ≥ 2 KB, refuse > 32 KB),
  snipstop too old (`Update snipstop to save snippets` — insertion keeps working).
- **Keys:** Tab/Shift-Tab traverse fields; Return in Trigger moves to a non-empty Text
  or saves; Return in Text saves (Shift-Return inserts a newline); `⌃S` flips scope;
  `⌘E` loads a colliding snippet for editing; Esc, `⌃[`, and (outside text fields) `q`
  close and restore the exact origin — editor caret, selection, or picker query and
  row — per `decisions:q-and-ctrl-bracket-mirror-esc`. Return in the card never
  submits the capture draft; a held `⌘↩`/Return must never fall through to Capture &
  Open. A failed save keeps the card open with everything typed.
- Respect Reduce Transparency, Increase Contrast, Reduce Motion; VoiceOver reads
  title, trigger, scope, body, and the status sentence; IME marked text is respected.

### When the trigger is taken

Return **never** overwrites. A collision shows the existing expansion, `⌘E` loads its
body for editing, the header flips to "Edit snippet", and Return then updates
(`--force` + `--expected-digest`); an alias conflict asks for another trigger instead.
The collision index is the warm capture catalog plus one background
`snipstop list --json` (the capture profile alone cannot see `scopes.sase` or
multiline entries), compared across canonical triggers **and** generated aliases in
both scopes. [The taken-trigger diagram](#figure-trigger-conflicts) separates the two
kinds of conflict this check would find: an alias that needs a different trigger, and an
existing snippet that `⌘E` could load for editing.

<div id="figure-trigger-conflicts">

```mermaid
---
title: "How would Capture handle a taken trigger?"
accTitle: "Proposed handling of two snippet conflicts"
accDescr: "Capture checks both scopes. A generated alias calls for a different trigger. For an existing trigger, Return cannot replace the snippet until Command E loads it for editing."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 210
---
flowchart TD
  BOTH["`**Check both scopes**<br/>Global and SASE`"]
  KIND{{"`**What matched?**`"}}
  ALIAS["`**Fu is an alias for fu**<br/>Pick a new trigger`"]
  TAKEN["`**Existing trigger**<br/>Show its expansion`"]
  BLOCK["`**No overwrite**<br/>Return does nothing`"]
  EDIT["`**Edit snippet**<br/>Load its existing text`"]
  UPDATE["`**Guarded update**<br/>Verify the digest`"]
  BOTH -.-> KIND
  KIND -.->|Generated alias| ALIAS
  KIND -.->|Trigger| TAKEN
  TAKEN -.->|Return| BLOCK
  TAKEN -.->|Command+E| EDIT
  EDIT -.->|Return| UPDATE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class BOTH,TAKEN,EDIT focus
  class KIND,BLOCK decision
  class ALIAS,UPDATE outcome
  class BOTH,KIND,ALIAS,TAKEN,BLOCK,EDIT,UPDATE proposed
```

_An alias conflict requires a new trigger, while updating an existing snippet requires Command+E to load its text before Return._

</div>

### After a save

The card closes back to its origin with a one-line receipt whisper, and the picker
route restores the query with the new row selected (Return there inserts at the saved
caret — the one case where the draft changes, because insertion was the user's goal).
[The card-return diagram](#figure-snippet-card-return) follows the editor and picker
routes side by side, from which field the proposed card focuses to where saving or
cancelling would put you back.

<div id="figure-snippet-card-return">

```mermaid
---
title: "Where would the snippet card return you?"
accTitle: "Proposed editor and picker routes"
accDescr: "The editor supplies the selected text and focuses Trigger. The picker supplies the trigger and focuses Text. Escape restores either origin. A picker save selects the new row, and only a later Return inserts it."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 14
    wrappingWidth: 185
---
flowchart TD
  subgraph EDITOR["From the editor"]
    E["`**Selected phrase**<br/>Press Ctrl+G,<br/>then T`"]
    ET["`**Trigger focused**<br/>Selection fills Text`"]
    E -.->|Open card| ET
  end
  subgraph PICKER["From the insert picker"]
    P["`**New snippet row**<br/>Valid trigger,<br/>no matches`"]
    PT["`**Text focused**<br/>Query fills Trigger`"]
    P -.->|Return opens card| PT
  end
  ES["`**Back in editor**<br/>Draft and selection<br/>unchanged`"]
  CANCEL["`**Restore origin**<br/>Prior selection or<br/>picker query and row`"]
  PS["`**Back in picker**<br/>Query restored,<br/>new row selected`"]
  INSERT["`**Insert snippet**<br/>At the saved caret`"]
  ET -.->|Save| ES
  ET -.->|Esc| CANCEL
  PT -.->|Esc| CANCEL
  PT -.->|Save| PS
  PS -.->|Return| INSERT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class E,P,ET,PT focus
  class ES,PS,INSERT outcome
  class CANCEL muted
  class E,P,ET,PT,ES,PS,INSERT,CANCEL proposed
  style EDITOR fill:none,stroke:#3B78C2
  style PICKER fill:none,stroke:#3B78C2
```

_Both routes preserve the draft on save, and only a later Return in the picker inserts the snippet at the saved caret._

</div>

The receipt lines:

```text
⇥ cpan saved, applied, committed, and pushed.
⇥ cpan saved and applied. Not committed: snippets.yml already had other edits.
⇥ cpan saved, applied, and committed. Not pushed: other dotfiles commits are waiting · Publish all
⇥ cpan saved, applied, and committed. Push failed · Retry
```

## Where the snippet goes and what gets published

### Destination and scope

Destination: the global `snippets:` section unless
[D5](#where-the-researchers-disagreed) selects `scopes.sase`.
**Implementation trap confirmed twice (cdx, grk): never pass `--scope global`** —
snipstop's `parse_scope` treats it as a named scope and writes a `scopes.global`
section that nothing reads. Omit `--scope` for global; pass `--scope sase` only for
sase.

### What gets published

Saving has two phases (adjustment R5): save, apply, and verify first, then commit and
push in the background with a receipt. The push guard is ruling
[D3](#where-the-researchers-disagreed): push only when every
unpushed commit touches only the snippet catalog path.

```mermaid
---
title: "What happens after Return saves a snippet?"
accTitle: "Two-phase snippet save and publish policy"
accDescr: "Return writes the chezmoi source and applies one file so the snippet works at once; snipstop publish then commits only a clean snippets.yml and pushes only when every unpushed commit is a snippet-catalog commit, holding with a reason otherwise."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 30
    wrappingWidth: 240
---
flowchart TD
  SAVE["`**Return**<br/>snipstop add writes the chezmoi<br/>source, applies snippets.yml`"]
  LIVE["`**Snippet live**<br/>catalog verified, Tab works`"]
  Q1{{"`**Was snippets.yml clean?**`"}}
  DIRTY["`**Applied, not committed**<br/>receipt names the other edits`"]
  COMMIT["`**git commit --only snippets.yml**<br/>chore: Add snippet cpan`"]
  Q2{{"`**Unpushed commits all snippet-only?**`"}}
  PUSH["`**Pushed**<br/>public dotfiles repo updated`"]
  HELD["`**Committed, not pushed**<br/>reason shown, retry offered`"]
  SAVE ==>|"write and apply verified"| LIVE
  LIVE --> Q1
  Q1 -->|No| DIRTY
  Q1 -->|Yes| COMMIT
  COMMIT --> Q2
  Q2 -->|Yes| PUSH
  Q2 -->|"No, or push fails"| HELD
  HELD -.->|"Publish all / retry"| Q2
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class Q1,Q2 decision
  class LIVE,PUSH outcome
  class DIRTY,HELD risk
```

*The snippet is live before Git is involved; publishing commits only a clean
`snippets.yml` and pushes only when every unpushed commit is itself a snippet-catalog
commit, so nothing the card did not show can reach the public repo.* (Rendered with
`@mermaid-js/mermaid-cli@12.0.0` under the PDF config: 646 × 1034 px, fit 86.3%.)

## Who owns what

| Part | Owner | Change |
| --- | --- | --- |
| Trigger rules, YAML edit, digests, scoped apply, validation, preview JSON | `snipstop` (`add`) | Hardening + additive JSON (below) |
| Commit, guarded push, hold reasons | `snipstop` (new `publish`) | New command |
| Card, keys, receipts, catalog refresh, orchestration | `bob-mac-capture` | New card + `SnipstopProcessClient` add/publish invocations + GUI-safe environment |
| Capture grammar, vault writes | `bob-cli` | **None** |

### Harden snipstop add first

These `snipstop add` changes are a prerequisite: they block the card.

1. **Resolve `chezmoi` before writing anything** (fixes the half-save), probing GUI
   locations (`/opt/homebrew/bin`, `/usr/local/bin`, `~/.local/bin`) when the bare
   lookup fails; apply with `--force` scoped to this one file (cld showed a hand-drifted
   target otherwise hangs on a prompt the GUI can never answer — close stdin, bounded
   timeout).
2. **Idempotent retry:** if the source already holds the identical trigger+body, finish
   the apply and report success instead of `already exists`.
3. **Structured partial state in `--json`:** `source_saved`, `chezmoi_applied`,
   `apply_target`, `apply_error`, distinct error kinds (`already_exists`,
   `needs_variable`, …) instead of one generic validation error.
4. **Richer `--dry-run --json`:** compiled expansion, stop count, `capture_eligible` +
   omission reason, and `existing` (trigger/alias presence across all scopes), so the
   card never grows a second YAML parser. Refuse an empty body; warn on a missing
   `#[call]` target (today it saves silently and only `check --strict` catches it).
5. **Literal mode** for selection-sourced bodies: escape `$` (and reject losslessly
   unescapable sequences with a named reason).

[The save-recovery diagram](#figure-partial-save-recovery) traces the proposed order:
find `chezmoi` before writing, let an identical retry resume at the apply, then have
Capture verify the refreshed catalog.

<div id="figure-partial-save-recovery">

```mermaid
---
title: "How would Snipstop recover from a failed apply?"
accTitle: "Proposed local save and retry"
accDescr: "A missing chezmoi prevents a write. If applying fails after a write, retrying the same trigger and text completes the apply. Capture verifies the refreshed entry before reporting success."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 22
    wrappingWidth: 235
---
flowchart TD
  FIND{{"`**Found chezmoi?**`"}}
  STOP["`**Stop**<br/>Write nothing`"]
  WRITE["`**New snippet**<br/>Write the source file`"]
  APPLY["`**Apply**<br/>Only snippets.yml`"]
  PART["`**Partial save**<br/>Source saved, apply failed`"]
  RELOAD["`**Capture**<br/>Refresh the catalog`"]
  CHECK{{"`**Entry and revision match?**`"}}
  OLD["`**Verification failed**<br/>Keep last good catalog`"]
  LIVE["`**Verified**<br/>Show the saved receipt`"]
  FIND -.->|No| STOP
  FIND -.->|Yes| WRITE
  WRITE -.-> APPLY
  APPLY -.->|Failed| PART
  PART -.->|"Retry identical<br/>trigger and text"| APPLY
  APPLY -.->|Applied| RELOAD
  RELOAD -.-> CHECK
  CHECK -.->|No| OLD
  CHECK -.->|Yes| LIVE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class FIND,CHECK decision
  class STOP,PART,OLD risk
  class LIVE outcome
  class FIND,STOP,WRITE,APPLY,PART,RELOAD,CHECK,OLD,LIVE proposed
```

_An identical retry would resume the failed apply without treating the saved trigger and text as a duplicate._

</div>

### The snipstop publish command

`snipstop publish` is new:

```text
snipstop publish [--expect TRIGGER]... [--all] [--dry-run] [--no-push] [--json]
```

Commits only the catalog path (`git commit --only -- <path>`, message
`chore: Add snippet <trigger>` / `chore: Update snippet <trigger>`, matching history);
pushes under the D3 guard; runs promptless (`GIT_TERMINAL_PROMPT=0`, SSH
`BatchMode=yes`, bounded timeouts, no `--no-verify`, never touches the index beyond
the pathspec, serialized so two saves never race `.git/index.lock`); is idempotent and
reports `published` / `held` / `nothing_to_do` with a reason. It adds **no key** to
`snippets.yml` — cld proved any unknown `settings:` key makes every un-upgraded
consumer reject the whole catalog.

### Mac-side essentials

- **GUI-safe environment** for the snipstop client: the current
  `SnipstopProcessClient` passes the raw app environment, whose LaunchServices `PATH`
  omits Homebrew and `~/.local/bin`; the write path needs the `BobEnvironment`-style
  `PATH` **plus** `SSH_AUTH_SOCK` (which the bob builder drops) for the push.
- **Verified refresh before "saved":** after apply, refresh the warm catalog through
  the existing `SnipstopCatalogStore` generation machinery and confirm the new
  canonical entry (and the sase snapshot when relevant) at the expected revision —
  never synthesize success in Swift, and retain last-good entries on failure, per
  `decisions:obsidian-snippets-use-warm-snipstop-snapshots`.
- **Latency,** per `decisions:capture-keystrokes-have-latency-budgets`: card open is
  picker-class (≤ 100 ms, goal ≤ 16 ms from the warm catalog); per-keystroke checks are
  local-only (≤ 16 ms, zero subprocesses); the authoritative dry-run runs on settle in
  its own latest-wins lane (measured ~9 ms on athena); the save runs off the keystroke
  lanes entirely; existing lanes take 0 ms new work. The plan must name lanes and show
  `scripts/dev/bench_capture` / `Scripts/capture-perf-report` before and after; a
  budget miss or >20% regression blocks landing.
- Obsidian and Neovim need nothing: both already watch the deployed file
  (`bob-snippets` `fs.watch`; nvim libuv watcher), and the scoped apply's atomic write
  feeds them. The skipped `run_onchange` Neovim VS Code export waits for the next full
  apply by design.

## Where the researchers disagreed

The four reports agree on the surface (one inline card, snipstop as sole writer, no
bob-cli change) and split on seven points. The lead ruled on each.

| # | Disagreement | Positions | Ruling and why |
| --- | --- | --- | --- |
| D1 | Leader key | `T` (cdx, cld, gem) vs `N` (grk) | **`⌃G T`**, accepting `⌃G ⌃T` while Control is held. Three-to-one, and it is SASE's exact `Ctrl+G t` muscle memory. The leader hint becomes `⌃G · U toggle line case · S insert snippet · T new snippet · esc cancel`. |
| D2 | Who owns Git | New snipstop command (cdx's `author`, cld's `publish`) vs Swift actor (grk, gem) | **A new `snipstop publish` command** (cld's shape). snipstop already crossed the "generic engine" line — chezmoi redirection and scoped apply live in snipstop-core today — so catalog VCS policy is a natural extension. It is Rust-testable on Linux in throwaway repos, reusable from any terminal (`snipstop add x … && snipstop publish` alone kills most friction), and SASE can later retire its own commit helper, which demonstrably sweeps unrelated staged files. Swift stays the orchestrator and renderer, which the thin-client decision explicitly permits. gem's "capture-native retry UX" survives: retry is re-invoking an idempotent command. |
| D3 | Push policy | Never push (cdx) · push after a 10 s undo window (cld) · push only when branch even (grk) · push with clean-tree rebase (gem) | **Push automatically, guarded: only when every unpushed commit touches only the snippet catalog path.** grk's "branch even" rule deadlocks after one failed push (the backlog itself blocks the next push); generalizing to "all unpushed commits are snippet-only" keeps publishing self-healing while still guaranteeing nothing but card-shown content goes public. Never `--autostash`, never force; on non-fast-forward, `pull --rebase` only on a fully clean tree with a guaranteed `rebase --abort`, else hold and say why. cdx's no-push loses because without push the other machines never converge and SASE's existing flow already pushes to this same public repo by default. |
| D4 | Undo window | 10 s delayed publish with `⌃G Z` undo (cld) vs none (others) | **No undo window in v1.** The card shows exactly the two fields that will become public, with a `public dotfiles` hint; nothing implicit is committed. The window needs persistence across quit, commit joining, and a timer — real machinery for a 4-saves-per-week flow whose existing SASE path publishes immediately. Reopen if a regretted publish actually happens. |
| D5 | Scope heuristic | SASE-style (multiline or SASE syntax → `sase`; gem) vs narrow (`#{`, `{{`, `{%` only; grk) | **The narrow rule.** Bryan's catalog refutes SASE's heuristic on purpose: `cb` and `cbb` are multiline **and global**, and `rctxp` holds `#research` and `%m` and is global, because those characters are prose he wants expanded everywhere. Auto-select `sase` only when the body *requires* it (a `#{…}` variable, or `{{`/`{%` template braces) or when invoked from inside a confirmed SASE recipe payload; `⌃S` toggles, and the flip to global is refused while a `#{…}` remains (snipstop rejects it as `unguarded_variable`). |
| D6 | Trigger suggestion | Auto-suggest a lowercase initialism (cdx) vs none (cld tested: initials match only 17 of 113 triggers; eight rules together only 40) | **No suggestion.** A guess that is usually wrong slows the common path; the trigger is 2–4 keys. |
| D7 | Overwrite gesture | None in v1 (cdx) · `⌘↩` replace (cld) · `f` then Return (grk) · `⌘E` load-to-edit (gem) | **Include guarded editing via `⌘E`** — a quarter of catalog changes since July were updates, so create-only leaves the feature unfinished. grk's bare `f` and `s` keys conflict with focused text fields; modifier chords do not. Return **never** overwrites: a collision shows the existing expansion, `⌘E` loads its body for editing, the header flips to "Edit snippet", and Return then updates (`--force` + `--expected-digest`). |

Also rejected: grk's current-physical-line body seeding when nothing is selected (three
of four prefer explicit content only, and with a public destination, explicit wins —
an empty focused body well costs one paste or one select-line gesture); gem's
empty-draft auto-hide with macOS notification (a surprise mode switch; stay open with a
receipt); and cdx's full `prepare`/`create`/`resume` transactional protocol (its
verification spirit survives in cheaper form: idempotent `add`, idempotent `publish`,
structured partial-state JSON, and a verified catalog refresh before the card says
"saved").

## Left out of the first version

Out of scope for v1: delete and rename; descriptions (1 of 118 entries has one) and an options drawer;
suffix matching and a `--direct-tab` override (one-letter triggers stay picker-only,
and the card says so); a `scopes.capture` section; a capture-grammar sigil or
`bob snippets` wrapper; an Obsidian authoring command; a global hotkey outside the
panel; trigger suggestions; the undo window (D4). Each is a deliberate cut with a
reopen path, not an oversight.

## Build order and acceptance

### Build order

1. **snipstop `add` hardening.** Done when, in a throwaway home: missing `chezmoi`
   writes nothing; a retry after a half-save succeeds; `--scope global` abuse,
   alias-theft in both directions, literal `$`, empty body, and missing-call cases all
   behave as specified.
2. **`snipstop publish`.** Done when throwaway-repo tests cover: other staged files,
   other catalog edits, other unpushed commits, remote ahead (clean and dirty), rebase
   conflict with guaranteed abort, failing hook, no network, double invocation, and the
   snippet-only backlog push. The chezmoi pre-commit hook's behavior under
   `commit --only` is verified on the Mac clone.
3. **The card** in bob-mac-capture: `⌃G T`, selection prefill, live status, `⌘E` edit,
   receipts, GUI-safe environment, verified refresh. Gated by `Scripts/macos-ci-check`
   before landing and `--landed` after push (via `/sase_monitor`), plus the scratch
   typecheck and bench rules in that repo's `AGENTS.md`.
4. **The picker's create row and `⌘N`**, plus docs: the Mac repo's capture-panel and
   keyboard pages (which mount into Bob's docs site — `just docs-check`).

Steps 1–2 are useful alone in any terminal and must be installed on the Mac before
step 3 ships; the card detects an old snipstop and degrades to a setup hint while
insertion keeps working.

### Acceptance script

Select "the capture panel" in a draft → `⌃G T` → type an unused
trigger → Return: draft and selection unchanged, Tab expands the trigger without
reopening the panel, exactly one new commit on GitHub touching only `snippets.yml`.
Repeat with Wi-Fi off: the snippet still works; the receipt reads
`committed · push failed · Retry`, and the next save's publish clears the backlog.
Repeat with a dirty `snippets.yml`: saved and applied, not committed, reason named.
Type an existing trigger: Return is inert until `⌘E`. Then the usability check cdx
proposed: Bryan saves a selection, invents one from scratch, and recovers from a taken
trigger with no instructions — success is predicting where each snippet works and
trusting what entered Git.

## Open questions

Each has a recommended default.

1. **Auto-push to the public repo?** Default **yes** with the snippet-only guard —
   SASE's flow already pushes these to the same public repo, and the guard means only
   card-shown text can publish. The one-key alternative (stop after local commit,
   `Publish` on the receipt) is a settings toggle if Bryan ever wants it.
2. **Also bind a one-chord `⌘N` in the editor** (beside `⌃G T`)? Default **no** for
   v1 — three entry points suffice; add it later if the leader proves slow in practice.
3. **Empty-draft post-save behavior:** default **stay open** showing the receipt over
   the idle agenda; gem's auto-hide + notification is a later refinement if the
   "quick-add from another app" pattern emerges.
4. **Commit message trailer:** default plain `chore: Add snippet <trigger>` (matches
   `7d81beb6`; no SASE trailer on a Capture edit).
5. **Multiline bodies in the card:** default **allowed** (the body well grows to a few
   lines and scrolls), stored global unless D5 says otherwise, with the capability
   sentence stating where Tab will skip them.

## Known unknowns

Check these during implementation; none block planning.

The Mac was offline for all four researchers and the lead: the Mac's `chezmoi` install
location, whether the app's environment can complete an SSH push, whether
`core.hooksPath` is configured on the Mac's `~/.local/share/chezmoi` clone, and real
Mac latency for the save path (all Linux timings — add dry-run ~9 ms, scoped apply
~50 ms — are feasibility readings only, and Mac acceptance stays Mac-measured per the
latency decision). If the push proves impossible from the app, saving and committing
still work and publish degrades to `held`.

## Evidence and sources

### The question as the lead framed it

Should Bob Mac Capture let Bryan create Snipstop snippets from the capture panel, with
very few keypresses and the chezmoi change committed and applied automatically — and if
so, how?

Lead: `final`, consolidating `cdx`, `cld`, `grk`, and `gem` plus the lead's own
verification. Date: 2026-12-22. Bead: `bob-cli-13n`.

### What the lead verified independently

| Fact | Result | Why it matters |
| --- | --- | --- |
| Dotfiles repo visibility | `gh repo view bbugyi200/dotfiles` → **PUBLIC** | Every push publishes snippet text permanently. The card must say so, and the publish step must never sweep in unrelated work. |
| `snippets.yml` at chezmoi `HEAD` | `version: 1`, `capitalize_aliases: true`, `chezmoi: true`, `capture.tab_mode: all`; **114 global + 17 `scopes.sase` entries**; no `scopes.capture` | Confirms cdx's exact counts; one catalog, two real scopes. |
| chezmoi `AGENTS.md` | Mandates `chezmoi update -a --force` after commits — an **agent** rule for dotfiles-landing agents | The panel deliberately does not follow it: a snippet save applies exactly one file ([adjustment R2](#what-changes-from-the-brief) above). |
| chezmoi `.githooks/pre-commit` | A legacy `bd` flush hook; exits 0 when `bd` is missing; its `git add .beads/issues.jsonl` stages but — under `git commit --only` — does not enter the commit. `core.hooksPath` was **not** set in the checkout inspected | gem's concern is real but likely benign; verify the Mac clone's hook config during implementation. |
| `CaptureKeyCommandRouter.swift:1514` | `editorLeaderBindings` holds only `"u"` and `"s"`, and the lookup **lowercases** the second key (line 1536) | `T` is free, `⌃G T` ≡ `⌃G t`, and both `s`/`S` keep Insert. |
| Decisions roster (148 records) | No record governs snippet authoring directly; the governing neighbors are `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:obsidian-snippets-use-warm-snipstop-snapshots`, `decisions:q-and-ctrl-bracket-mirror-esc`, `decisions:capture-sigils-say-where-what-how` | The thin-client record explicitly gives the Mac app "process orchestration" while demanding **exactly one semantic implementation** — the frame for the [ownership ruling](#where-the-researchers-disagreed) above. |

**Verified directly by the lead:** chezmoi checkout at `7d81beb6`
(`home/dot_config/snipstop/snippets.yml`, `.githooks/pre-commit`, `AGENTS.md`, snippet
commit history), `gh repo view bbugyi200/dotfiles`, bob-mac-capture master
(`CaptureKeyCommandRouter.swift` leader bindings and lowercasing), and the full
decisions roster plus `decisions:mac-capture-is-a-thin-client`,
`decisions:capture-keystrokes-have-latency-budgets`, and
`decisions:obsidian-snippets-use-warm-snipstop-snapshots` in full.

### Input reports

All four are in this directory:

- `capture_panel_snippet_authoring__cdx.md` (fixture experiments: `--scope global`
  regression, alias theft, digest/resume semantics, export verification)
- `capture_panel_snippet_authoring__cld.md` (usage statistics, half-save reproduction,
  public-repo analysis, `snipstop publish` shape, catalog-key compatibility test)
- `capture_panel_snippet_authoring__grk.md` (scope-heuristic evidence, commit/push guard
  design, status-sentence catalog)
- `capture_panel_snippet_authoring__gem.md` (GUI `PATH` gap, snipstop gap analysis with
  code locations, two-phase pipeline, pre-commit hook audit)

### Decisions the plan must cite

The three records the lead read in full (`decisions:mac-capture-is-a-thin-client`,
`decisions:capture-keystrokes-have-latency-budgets`, and
`decisions:obsidian-snippets-use-warm-snipstop-snapshots`) plus
`decisions:q-and-ctrl-bracket-mirror-esc` and
`decisions:capture-sigils-say-where-what-how`. The accepted publish policy (D3) is new
ground: once implemented and accepted, it deserves its own decision record.
