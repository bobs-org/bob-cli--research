# Save a phrase as a Snipstop snippet in Bob Capture

**Decision brief · bob-cli-13n · cdx · 22 December 2026**

**Build it.** The best moment to name a shortcut is just after writing the phrase for the third time. Select “follow up” in Capture, press **⌃G T**, see `fu` already selected in a small card, and press **⌘↩ Create**. Go right on writing. The phrase, its selection, and the undo stack are still there. Next time, type `fu⇥` in prose.

The valuable part is the combination of one shortcut and a save after selection, a clear promise about where the snippet will expand, and a save that can survive Git or chezmoi failing halfway through. A shortcut that silently commits the wrong text, changes an existing expansion, or claims success while Tab still fails will be hard to trust.

## What I would change in the brief

| Decision | Why |
| --- | --- |
| Create from an explicit selection or start blank. Never silently use the entire draft, clipboard, current task, or selection in another app. | A snippet enters Git history. A draft can contain several tasks, private notes, or a recipe. Select All is already an explicit whole-draft action. |
| Keep one deliberate Create action. Automate local commit, targeted apply, and verification after it. | The single action authorizes all three. No second confirmation, deployment checklist, or background save on blur. |
| Commit locally on this Mac. No push, pull, force, or whole-home update. | Publishing to another machine is a separate decision. An unplugged Mac should still work. The cost is that a local commit must later be synced through the normal dotfiles workflow. |
| Create word triggers only in v1. Reject overrides, renames, deletions and punctuation rules. | These operations can change other snippets, existing Tab behavior, or Bob syntax. SASE and the source file already provide power editing. Existing suffix expansion remains intact. |
| Separate saving from inserting and from capturing. | Saving a selection must never replace it with itself, file a task, execute a recipe, or close Capture. A picker user can still insert with Return. |

This is an editor operation. No new capture sigil, `bob capture` subcommand, vault write, template shelf entry, or new settings page is warranted. A phrase like `follow up` belongs in Snipstop. A reusable whole capture with routes belongs on the existing template shelf.

## The interaction I would ship

### One card, two entry points

- **In the editor**, use **⌃G T** or **Edit → New Snippet…**. Keep **⌃G S** for Insert. Add “T new snippet” to the existing one-key leader hint. Match SASE's `Ctrl+G t`. Accept held-Control `Ctrl+G Ctrl+T` only while the leader is armed. Bare Ctrl-T still opens the shelf. Preserve both `s` and `S` for Insert because the leader lowercases its second key.
- **In Insert Snippet**, show a quiet **＋ New ⌘N** button in the filter bar, including on an empty list. Prefill the trigger from a word query. Keep Return, Tab, and click on results exclusively for insertion. Never rank a synthetic Create row ahead of a real snippet. Scope ⌘N to this picker so Refs keeps Link to Today.
- Carry the editor's saved selection into either path. Use exactly the selected plain text as the body, including spaces. With no selection leave the body blank. With a usable picker query and no body, focus the body. Otherwise focus the trigger, with any suggestion selected so typing replaces it. Blank or whitespace-only fields cannot save.
- Suggest a lower-case initialism once for two to four plain words if both it and its capitalized variant appear free. A reasonable first pass handles ASCII words only. Leave the field empty on ambiguity. Preserve typed case, never append a random digit, never change the suggestion under the user's fingers. A warm check is provisional until the source has been checked.

### How it should look

The editor stays at the same eye line. In the example, “follow up” remains highlighted in the retained draft. Replace the auxiliary content with one material card. The bottom line occupies the panel's existing action area while this mode owns focus.

```text
  Ask Jo to follow up tomorrow
  ╭────────────────────────────────────────────────────────────╮
  │  ⇥  New Snippet                           Shared        ▾  │
  │                                                            │
  │  Trigger     [ fu           ]    Also Fu                   │
  │  Text ▾      [ follow up                                ]  │
  │                                                            │
  │  Preview     fu  ⇥    →    follow up                       │
  │  Available in Capture, SASE and Obsidian                   │
  ╰────────────────────────────────────────────────────────────╯
  esc Back       Commits to dotfiles and applies here   ⌘↩ Create
```

Use the picker's 8 pt corners, hairline, native material and panel margins. Align both field edges, use the editor font for prose, monospace for the trigger and keycaps, and reserve the accent for focus and the primary action. The “Preview” line is a **read-only expansion preview**. Render default values as lightly underlined fields with their visit numbers and mark the exit caret. For plain text the line can collapse to `fu⇥ → follow up`. Show a picker keycap in place of Tab when direct expansion is off. Do not promise Tab inside every syntactic context.

Reserve one status line so checking, conflicts and success do not move the text. Replace a generic warning with the remedy, e.g. **“Fu is the capitalized form of fu. Choose another trigger.”** or **“One letter · Picker only. Add a letter for Tab.”** Only offer that remedy if the export policy supports it. Give an incomplete first keystroke a neutral hint. A disclosure beside the destination reveals the resolved file, section, and local Git behavior without exposing a path picker.

Use the existing height clamp and keep the action area visible. On narrow panels put scope on its own line, wrap the status, and scroll the body before hiding actions. Keep the draft visible but inactive. Disable competing footer actions at the command layer as well as visually. Follow Reduce Transparency, Increase Contrast and Reduce Motion. Use explicit VoiceOver labels, a sensible focus order and one announcement per settled verdict. Never rely on a color dot or a key glyph alone.

### Keyboard and focus contract

| Starting point | Actions, excluding text entry | Result |
| --- | --- | --- |
| Selection and a good suggestion | ⌃G, T, ⌘↩ | Three key events or chords, including the two-step leader. No typing or review dialog. |
| Selection with own name | ⌃G, T, type trigger, ⌘↩ | Selected suggestion is replaced. |
| Empty editor | ⌃G, T, type trigger, Tab, type or paste body, ⌘↩ | Create without a throwaway capture. |
| Already searched for `fu` | ⌘N, type or paste body, ⌘↩, Return if desired | Reopen the filtered picker on the new row. Return inserts once at the saved anchor. |

Return in Trigger moves to Text. Return in Text is a newline. Tab and Shift-Tab traverse controls. Offer ⌘↩ from either field, plus the clickable **Create**. Keep ⌘S for the existing template workflow outside the card. The new controls get their own undo manager and plain paste. Disable draft aliases, completion, Tab expansion and capture submission in the card. Respect IME marked text and consume repeat events through key-up, including when a successful save switches modes. A held ⌘↩ must never fall through to Capture & Open.

Escape or Ctrl-[ returns to the exact origin. Keep an edited, unsaved snippet in memory for the current panel session with **Resume** and an explicit **Discard**. Restore picker query, row by canonical identity and scroll position on Back. Keep the draft, UTF-16 selection, active snippet fields and undo history unchanged. Do not put authoring text in the capture stash, template history or a launch. On quit with unsaved edits, offer a choice. After Create starts, Escape may hide progress, but cannot cancel a commit already in flight. Restore a pending result on re-show without stealing focus from a newer draft.

A successful direct save returns to the editor with **“Created fu · type fu⇥ in prose”**. A picker save restores its query if the new row still matches, otherwise searches the new trigger. If the new scope is unavailable here, preserve the prior selection and name the actual destination. Never insert automatically.

## Where the snippet belongs

I inspected the plain source `home/dot_config/snipstop/snippets.yml` in chezmoi at `7d81beb6`. The repo's `.chezmoiroot` is `home`. The file uses version 1, `settings.chezmoi: true`, capitalized aliases, Capture Tab mode `all` and sorted sections. It contains **114 shared definitions and 17 under `scopes.sase`**. It has no Capture-specific section today. The latest change, `cpan` for “the capture panel”, adds exactly one shared line. That is the common case to optimize.

Of the 114, 102 are word triggers of length 2–4. For the 34 bodies matching exactly two to four ASCII alphabetic words separated by single spaces, lower-case initials reproduced 17 real triggers. That small sample supports a suggestion without telling us how often Bryan would accept it. It explains why suggesting `fu` is useful and why the suggestion should be selected. Bryan chose `cpan` where initials would give `tcp`.

| Menu choice | Write location | What the user gets |
| --- | --- | --- |
| **Shared** (default in ordinary Capture) | Top-level `snippets` | Eligible in ordinary Capture, SASE and Obsidian, subject to each consumer's filters. |
| **Capture only** | `scopes.capture` in the same file | Ordinary Capture profile. Excluded from the SASE recipe catalog, even in this same window. Create the section through Snipstop on first use. |
| **SASE only** (default inside a confirmed recipe payload) | `scopes.sase` | SASE and the recipe portion of Capture. Only a fence accepts multiline text. `#{project}` requires a binding in Bob. |

**Critical distinction.** Snipstop's `--profile capture` composes shared entries and the Capture layer, then filters. It is a read profile. In the current **Snipstop CLI** shared Add takes **no scope flag**. In a fixture `--scope global` successfully wrote `scopes.global` and the new trigger never appeared in Capture. SASE's separate CLI accepts `-s global` with different semantics. Use a typed destination in the new operation, mapping Shared to `SnippetScope::Global`.

Take the context from a byte-current Bob parse and the existing `SasePayload` mapping. Never infer it by looking for a marker in the text. `SasePayload.containing` only accepts ranges wholly within **one** line. For a multiline recipe selection, map both endpoints into the same validated payload, take the corresponding slice of payload text, and show the result without structural indentation. Expansion will add the prefix back. A mixed selection or unavailable parse must not silently choose a recipe destination. Keep literal text visible and require a deliberate scope choice if ownership is unclear. A user override always wins.

### Prevent surprises before Create

1. **Plain text by default.** A selected `pay $10` must expand to those seven characters. I saw unescaped `$10` become field 10. Let Snipstop encode literal text and prove that the canonical export round-trips exactly with no editable fields or unexpected exit. Some sequences have no simple escape today. Even `\#{project}` failed global validation. If lossless saving is impossible, say why and leave the body intact.
2. Offer **Template** in the Text menu. Show the actual expansion of `please review ${1:the patch} by $2.` with “the patch” selected first and a second empty field. Use Snipstop's own compiler for calls, variables, defaults and stops. An Insert Field affordance can come later. Switching modes changes the interpretation and preview while preserving the typed source. This matters because 44 shared bodies in the inspected file contain a dollar or snippet call/variable opener. Scope and template interpretation are separate choices.
3. Require a nonempty word trigger under Snipstop's rules. Check exact spellings, existing aliases, the proposed aliases, and scope overrides against the unfiltered source. Compare effective entries before and after so adding an exact name cannot silently change a caller or take a spelling from another snippet. Prefix neighbors are hints, never blockers by themselves. If the same name and source body already exist, show **Already saved** and offer **Show in picker** when available. No empty commit. Distinguish this from an unfinished prior save.
4. Run strict full-catalog validation and inspect the **candidate export**. A clean exit from a profile check can still mean an omitted snippet. For ordinary Capture require the canonical trigger in that export. Offer **Use SASE only** for multiline or project-dependent content. Never silently strip lines or broaden its audience. Allow an explicit SASE-only save from ordinary Capture with **“Available in SASE fences”** or **“Needs a bound project”** as applicable. For v1 limit template variables to what the destination can supply. Shared multiline authoring for other editors can stay in the source editor. Preserve all existing definitions.
5. Preview `direct_tab` from export and keep the existing prose guard and completion priority. A single-character trigger can legitimately be picker-only. Show how to reach it. A shared snippet can also meet a project overlay or macro projection outside Bob. Do not claim to check every project or guarantee immediate availability in another running editor.

## What to borrow

**SASE.** Its `gt` / `Ctrl+G t` path leads from a location/scope and trigger flow into a separate pane and a save confirmation. It shows name conflicts, keeps typed input during preparation, fingerprints the physical destination and restores focus. Its `gX` flow can promote existing text. Borrow those protections and the mnemonic. Merge the panels into one because a new word trigger has no overwrite diff to review.

There is a real documentation trap. `docs/reference/tui/snippets.md` describes optional post-save commit/push and apply. The current TUI also handles a source save with an apply failure **before** the chooser. The pinned Rust bridge attempts targeted apply when the mutation plan redirects via chezmoi. A successful source mutation can then be published in that TUI session independently of deployment. Copying that sequence would give Bob a second live catalog and an ambiguous meaning for “saved”. Use one verified export instead.

**Mac precedents.** [Alfred](https://www.alfredapp.com/help/features/snippets/) promotes a selected clipboard-history item directly into a prefilled snippet. Use that idea with the editor selection Bob already owns. [Raycast](https://manual.raycast.com/snippets) separates Create from Search and distinguishes keyword expansion from manual access. Keep the two actions distinct even when they share a card. [Apple's text replacements](https://support.apple.com/guide/mac-help/replace-text-punctuation-documents-mac-mh35735/mac) also make a two-field pair familiar. There is no need for a mandatory title, description or collection picker.

## Experiments that changed the recommendation

I ran installed Snipstop 0.1.0 and chezmoi 2.13.1 on Linux with disposable HOME and XDG directories, copies of the inspected YAML and a minimal replica of the chezmoi source layout. The real vault, dotfiles and Git history were untouched.

| Probe | Observed result | Design consequence |
| --- | --- | --- |
| Strict checks and UTF-16 exports | 112 canonical entries and 223 spellings in Capture, including 110 direct-Tab canonical entries. SASE had 131 canonical entries and Obsidian 114. | A warm picker cannot establish uniqueness. Two existing shared bodies are multiline. |
| Add `fu` with body “follow up” to the source copy | One inserted line inside the sorted section. Target remained unchanged until deployment. After scoped apply, all three UTF-16 exports had the expected revision, `fu → follow up`, `Fu → Follow up`, and `direct_tab: true` for both. | Preserve comments and lexical ordering through Snipstop. |
| Add `Ac` over generated `Ac` from `ac`, or add shared `epic` while `scopes.sase.epic` exists | Both accepted without force. `Ac` changed ownership. `epic` expanded differently in the two catalogs. | Exact same-section collision checks are insufficient. |
| Add a call to a missing target, then strict check | Add succeeded. Strict check failed. A two-line shared body also saved but was absent from the Capture export. | Run strict validation and test inclusion before touching the source. |
| Stale expected digest, then redirected Add with chezmoi unavailable | Stale digest exited 3 without a write. Missing apply exited 2 with the source changed and target unchanged. Repeating Add exited 1 on duplicate. | A failed process does not imply a failed write. Resume by stage. |
| Resolve with `chezmoi source-path` and apply just the live path with `--exclude=scripts` | Target matched the new source. An unrelated dotfile and a sentinel script were untouched. After manual target drift, a subsequent apply prompted and exited 1 on EOF, preserving the edit. | Preflight drift, close stdin, refuse force, verify actual target bytes. |

For reproducibility, set the fixture's `.chezmoiroot` to `home`, copy the source to both `.local/share/chezmoi/home/dot_config/snipstop/snippets.yml` and `.config/snipstop/snippets.yml` beneath that temporary home, and run with its own PATH. Use `add --json --dry-run TRIGGER -` with body via stdin, then target a **disposable source copy** explicitly with `-c` for candidate tests. Compare `check --strict`, `export --profile capture` and `export --scope sase`. Count distinct `canonical` keys separately from entry count. The regular Add stdin reader removes one terminal line ending. A new structured request should preserve exact content.

In 35 sequential warm filesystem runs each, the observed median / nearest-rank p95 including process and Python JSON handling were **8.5 / 9.8 ms** for Add dry-run, **6.5 / 8.6 ms** for Capture export and **4.2 / 4.9 ms** for strict check. These are Linux feasibility readings, with no Git work, and cannot qualify Mac interaction latency. I did not run the Mac app, a live composer session or a real Git commit.

## Implementation and reliability

### Put the operation with the writer

| Approach | Assessment |
| --- | --- |
| Call `sase snippet add` from Swift | Wrong contract. Its documented interface takes a positional template, uses SASE project semantics, and offers no commit-and-verify operation. Importing the TUI's chooser would add a large dependency to a small local action. |
| Run ordinary `snipstop add` then Git | Attractive but applies before the commit on a managed target. An apply error loses the normal success payload, including the useful digests. The JSON diff can expose surrounding private snippets. |
| Point `snipstop -c` at a checked source or scratch copy and orchestrate in Swift | Viable for a prototype. I verified that an explicit path inside the usual source root bypasses redirection. Doing it safely would put Git state, path policy, crash recovery and candidate preparation in a second client. |
| **Add an opt-in managed create operation to Snipstop's Rust CLI** | **Preferred.** It already owns config resolution, typed scopes, compilation, sorted edits, digests, atomic replacement and export. Keep Git and process orchestration in the CLI layer. The core library remains reusable without Git. The Mac client owns interaction, progress and refresh. |

The additional CLI release and failure handling are the main cost. Keep existing Add and export behavior compatible. If Snipstop cannot take a Git dependency even at its CLI boundary, a small companion built against `snipstop-core` can implement exactly this interface. Shipping two independent writers would undermine the point of the feature.

**Proposed interface.** Add a new command and let `snipstop author --json` accept one versioned request over stdin. Use `prepare`, `create` and `resume` operations. Keep trigger and body out of argv, shell scripts, logs, signposts, crash text and clipboard history. The intended definition is of course stored in Git. Render that consequence in the card.

- `prepare` receives a request ID, destination enum, trigger, plain/template mode and body. Return normalized destination metadata, errors or named conflicts, alias, the compiled UTF-16 preview, actual availability, and an opaque plan fingerprint covering the exact request, paths, source and deployed digests, expected Git parent and candidate bytes. Never return the whole file or unified diff. This is read-only. Check compatibility on first card open, never on hotkey-to-panel. Missing or old tools leave insertion working with a specific setup hint.
- Use warm hints while typing and one cancellable, latest-only preparation after a short idle interval or immediately on demand. Reuse a prepared result only for matching inputs. No subprocess on individual editor keystrokes or Tab. Keep the last preview visible while validating, visually marked stale. If Create arrives early, pin that intent to this edit generation and finish validation immediately. Proceed without another key only if the displayed destination and promised meaning hold. A changed verdict, new edit, or dismissal invalidates pending intent.
- `create` repeats the request with its fingerprint. Revalidate under lock. An operation ID identifies a single attempt across double clicks, timeouts and restart. Return stage, domain error code, commit ID when known, expected file digest, and allowed recovery. `resume` accepts that ID and reconciles evidence on disk before advancing. Treat malformed output, cancellation and timeouts as **unknown outcome** until reconciled. Never replay a timed-out write on speculation.

### Save once, verify every boundary

1. **Resolve and protect.** Use the same executable override, `SNIPSTOP_CONFIG` / XDG / home resolution and environment as export. Resolve trusted executables explicitly in the GUI environment. Start no shell and accept no client-supplied arbitrary path. Require a plain, regular, tracked source managed by chezmoi. Cross-check Snipstop's resolved write path against [`chezmoi source-path TARGET`](https://www.chezmoi.io/reference/commands/source-path/) and the Git worktree. Refuse unexpected symlinks, templates, mapping disagreements, missing sources, unmanaged direct-write fallback and target drift. Snipstop currently guesses the conventional source root and can fall back to a direct write if the plain source is absent. Fail closed here.
2. **Plan on the actual source.** Acquire a per-source advisory lock for creation. Re-resolve paths, compare fingerprints and require the target, worktree source, index entry and HEAD blob to agree for this plain file. Refuse unresolved merges, rebases, detached HEAD and ambiguous Git state. Leave unrelated edits alone. Use `plan_upsert_file` or `plan_upsert_in_text` with force off and strict missing-target handling. Validate all scopes and compile the candidate through the real export pipeline. Check the only semantic addition is the requested definition and allowed aliases. Refuse an unrelated rewrite.
3. **Record and write.** Before mutation store a private, atomic recovery record outside the repo with operation ID, path identity, parent, pre/post digests and stage, without the body or diff. Recheck immediately before `apply_text_atomically` with the source digest. Bypass `MutationPlan::apply` for this operation because it also deploys. Verify the resulting bytes. The lock coordinates cooperating writers only. Digest checks and rename cannot exclude an arbitrary external editor changing a file between checks.
4. **Commit only this file.** With the source still exactly the candidate, use a path-limited [`git commit --only`](https://git-scm.com/docs/git-commit) with a literal tracked path, e.g. subject `chore: Add snippet fu` following `7d81beb6`. Use a separate argument for each value. Never add all, stash, reset, remove index locks, bypass hooks or change signing settings. Verify parent, changed paths, committed blob, index and worktree. `--only` reads the worktree and protects unrelated staged paths. Simultaneous edits to the same file remain a risk. Check again immediately, fail on unexpected hook changes, and halt for inspection on any mismatch. Do not deploy an unidentified commit.
5. **Apply on this Mac.** Verify source and target again. If target already matches the committed bytes, record convergence. Otherwise run [`chezmoi apply --exclude=scripts TARGET`](https://www.chezmoi.io/reference/commands/apply/) on the deployed absolute path only, with closed stdin and a bounded timeout. Re-read and compare target bytes. Check for conflicting [automatic Git settings](https://www.chezmoi.io/reference/configuration-file/variables/) and document any local hooks before enabling this workflow. The helper itself never requests publication. The linked checkout's `AGENTS.md` full-update instruction governs agents landing dotfiles. This is a **proposed runtime policy** for a person saving one file. [`chezmoi update`](https://www.chezmoi.io/reference/commands/update/) can pull and apply other changes. A targeted apply deliberately skips the Neovim export in `home/.chezmoiscripts/run_onchange_after_export_snipstop_nvim.sh.tmpl`. Its cache can wait for a normal full apply.
6. **Confirm the running panel can use it.** Explicitly request refresh through `SnipstopCatalogStore`. Request the SASE snapshot when needed, even if never opened before. Coalesce watcher events and a pre-save export through the existing generation machinery. Wait for the intended snapshot's verified revision **and** expected canonical entry, spelling, text, stops and Tab status. On current file-backed exports without overlay, revision is `sha256:` plus the file digest. An in-memory `LoadedCatalog::from_config` hashes serialized config instead, so use the planned file bytes as the comparison basis. A ready Capture snapshot alone cannot confirm SASE because the scoped export can fail independently. Retain last-good entries on failure. Never synthesize a success entry in Swift.

**Recovery should sound like a useful next action.** Persist the last proven step across app exit. On reopening reconcile source, HEAD, index and deployed digest before offering any write. An identical request already applied is a no-op. A foreign edit invalidates the recovery action.

| Last proven state | Card copy and allowed action |
| --- | --- |
| No write or source changed during planning | “Snippets changed. Review again.” Reload checks, preserving both fields. |
| Candidate in source, Git failed | “Written to dotfiles. Commit failed.” **Retry commit** only with the same verified diff and parent. Otherwise show the file for inspection. |
| Commit verified, deploy failed | “Committed locally. Apply failed.” **Retry apply** only if the deployed target is still at its original digest. If already correct, continue to refresh. |
| Target verified, export failed | “Applied. Capture couldn't reload snippets.” **Recheck Snippets** only. Keep old expansions working. |
| Timeout or unexpected parent, blob, path or target | “Checking what was saved…” Reconcile first. If uncertain, show **Review source** with a short sanitized reason. Never undo another writer's edit. |

There is no atomic transaction spanning a filesystem, Git, chezmoi and a running app. Stage-specific recovery earns its cost. A daemon, generic job system, remote sync UI or a second snippet manager would be disproportionate.

## Delivery and acceptance

1. **Prove the writer in temporary homes first.** Test sorted YAML and comments, deliberate `--scope global` regression, leading and trailing whitespace, quoted keys, literal currency, unsupported escaping, composed multiline text, missing calls, cycles, alias theft in both directions and overrides hidden from Capture. Include an unrelated staged change, dirty snippet source, target drift, template, unexpected redirect, concurrent saves, hooks, signing failure, apply prompt, lost response and a crash after each durable step. Require exactly one new local commit touching one file, zero network operations requested by the writer and no unrelated state changed.
2. **Integrate one presentation state in Bob Mac Capture.** Route keys and Edit menu through the existing controller's guards. Put card state, origin and save progress in a dedicated model. Use a separate bounded stdin-capable process client. Test marked text, key repeat, overlay precedence, active nested fields, paste, hide/re-show, quit, late responses, narrow windows, dark/light and VoiceOver. Confirm zero `bob capture` submissions during create. A two-line fence selection must round-trip without double indentation. An older Snipstop must retain Insert and Tab.
3. **Measure and verify on Mac.** Follow `decisions:mac-capture-is-a-thin-client`, `decisions:capture-edits-sase-blocks` and `decisions:capture-keystrokes-have-latency-budgets`. The new lane is explicit snippet authoring only. Compare before/after with `scripts/dev/bench_capture` and `Scripts/capture-perf-report`. Keep p95 hotkey ≤60 ms, picker open ≤100 ms, local filtering ≤16 ms and settled preview ≤150 ms. Check existing snippet Tab/paint and catalog refresh signposts. A budget miss or >20% regression blocks landing. Compile Swift and run portable tests plus the project's monitored `Scripts/macos-ci-check` before landing and `Scripts/macos-ci-check --landed` after push. Keep the Obsidian warm snapshot boundary in `decisions:obsidian-snippets-use-warm-snipstop-snapshots` intact.
4. **Run a short usability check.** Ask Bryan to save a selected phrase, invent a fresh shortcut from an empty panel, and recover from a taken trigger without instructions. Observe whether he can predict where each works and whether he trusts what entered Git. Then simulate an apply failure and ask him to finish without retyping. Success means unchanged draft and selection, one commit, a working expansion without restart, and no accidental capture. If the selection shortcut is overlooked, improve the menu, leader and picker hint before adding a new global hotkey.

### Source map for implementation

| Checkout and revision | Evidence worth opening |
| --- | --- |
| bob-cli `453140b9` | `docs/develop/decisions.md`, `docs/develop/capture-performance.md` and the decision IDs above. |
| bob-mac-capture `e1c70167` | `docs/capture-panel.md`, `docs/keyboard.md`, `docs/sase-recipes.md`. In `Sources/BobMacCapture` see `CaptureKeyCommandRouter.swift` lines 1514 and 2152, `CapturePanelController.swift` line 690, `CapturePanelModel.swift` lines 3011–3225, `CaptureSnippetPickerView.swift`, `SnipstopCatalogStore.swift` and `AppDelegate.swift`. In `Sources/CaptureCore` see `SasePayload.swift`, `CaptureSnippetResolver.swift`, `CaptureSnippetProseGuard.swift`, `SnipstopProcessClient.swift` and `SnipstopCatalogRefreshState.swift`. |
| SASE `59382eae3a` and pinned sase-core `15db61c1` | `docs/reference/tui/snippets.md` lines 227–250 and 350–396, `src/sase/ace/tui/actions/agent_workflow/_prompt_bar_save_macro_snippets_{io,confirm,save}.py`, `src/sase/snippet/_mutation_upsert.py` and the core `crates/sase_core/src/snipstop_bridge.rs` lines 588–666. |
| Snipstop `1c59025` | `crates/snipstop/src/{app,commands}.rs` for scope parsing, stdin, Add and JSON. `crates/snipstop-core/src/yaml_edit.rs` lines 112–183, 453–540 and 1201 onward for redirection, edits and ordering. `config.rs` lines 359–479, 606–749 and 928 onward for resolution, filtering and revisions. `docs/{scopes-and-profiles,syntax,wire-contract}.md` for consumer behavior. |
| chezmoi `7d81beb6` | `.chezmoiroot`, `home/dot_config/snipstop/snippets.yml` lines 1–16, 48 and 138 onward, the Neovim script above and the one-line `cpan` commit. |

## Recommended solution

Ship **⌃G T → New Snippet → ⌘↩ Create** in the existing panel, with a selected phrase prefilled, an editable trigger suggestion, a visible scope and the actual expansion preview. Put **＋ New** in Insert Snippet for the moment a search comes up short. Default to Shared in prose and SASE only in a confirmed recipe. Keep the original draft intact. Give Snipstop one opt-in operation that validates the proposed catalog, commits the exact source change locally, applies only that target and supports resuming an interrupted save. Close the card as successful only when Bob has verified the result in the right catalog.
