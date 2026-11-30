# Cabinet keymaps: a predictable ladder with an exact action preview

Independent research by **cdx**, 30 November 2026. Scope: design and implementation research, not a plugin change. No other report or researcher findings from this swarm were consulted.

**Recommendation:** migrate Properties to `-0`, make the first `-` consistently open a small action preview, and let `--` traverse a remembered expansion/collapse sweep. Properties always closes first. The preview should say exactly what the next key will do—**“Press `-` to expand Albums”**—and mark the same header. This is a good feature, with two necessary adjustments: the sweep must retain its direction, and the first `-` must stop immediately toggling cards with zero or one extra cabinet.

The source examined was `bob-plugins` commit `349456833baf38284905495c3263cbeb93cfde46`. Findings below distinguish existing behavior, logical consequences of the request, and proposed design. I inspected source and ran focused tests; I did not run or observe this new design in a live Obsidian session.

## What exists, and why it matters

The cabinet stack has one canonical visual order. Properties is last. Extra cabinets are numbered **from the bottom upward**: with three extras, the top has key `3`, the middle `2`, and the bottom `1`. Therefore the existing “highest-numbered open cabinet” rule really does collapse from the top, as requested. Keep this ordering. Assigning Properties `0` extends the existing spatial model naturally; it does not require renumbering anything. [Cabinet model](https://github.com/bobs-org/bob-plugins/blob/349456833baf38284905495c3263cbeb93cfde46/plugins/bob-ledger-tools/src/240wa-plugin-cabinet-model.js)

The current input behavior is less uniform than the phrase “the `--` keymap” suggests:

| Mounted extra cabinets | First `-` today | A second `-` today |
| --- | --- | --- |
| None | Toggles the separate card-details fold when available; otherwise falls through | A 350 ms habit guard can swallow the second press after an immediate toggle |
| One | Toggles that cabinet immediately | The same habit guard can swallow the second press |
| Two or more | Arms a numbered picker, with no toggle | Closes the topmost open extra; if none are open, opens extra `1` |

Properties is excluded from the existing `--` search. `_` toggles it directly or from an armed picker. `0` currently produces the invalid-digit nudge. The picker disarms after a successful action, so each subsequent ladder step requires another full `--`. These facts are implemented in the [picker](https://github.com/bobs-org/bob-plugins/blob/349456833baf38284905495c3263cbeb93cfde46/plugins/bob-ledger-tools/src/240wm-plugin-cabinet-pick.js) and [bare-key gate](https://github.com/bobs-org/bob-plugins/blob/349456833baf38284905495c3263cbeb93cfde46/plugins/bob-ledger-tools/src/248m-plugin-schema-double-equals.js).

The current preview already has a useful foundation: immediate numbered header badges, a footer overlay delayed by 150 ms, scoped key handling, semantic identity snapshots, Escape aliases, and a fallback overlay when the status bar is hidden. However, the footer lists cabinet names and current open/closed glyphs; it does **not** explain what another `-` will do. Its renderer parses a specifically formatted string ending in `_ Properties`. Changing only the text producer would lose its structured layout. [Picker preview](https://github.com/bobs-org/bob-plugins/blob/349456833baf38284905495c3263cbeb93cfde46/plugins/bob-ledger-tools/src/240wm-plugin-cabinet-pick.js#L77), [footer renderer](https://github.com/bobs-org/bob-plugins/blob/349456833baf38284905495c3263cbeb93cfde46/plugins/bob-ledger-tools/src/122-walker-footer-host.js#L28)

This belongs primarily in **bob-ledger-tools**, despite being a keymap change. Its capture-phase gate owns these card keys; starting with a global Vim mapping or bob-navigation-hotkeys would miss the actual owner. Command Mode also catalogs the existing command IDs.

## The requirement conflict must be resolved explicitly

A stateless interpretation of “when any non-properties cabinet is collapsed, expand the lowest collapsed cabinet” cannot preserve the collapse ladder.

Use `O` for open and `C` for closed, written top to bottom:

```text
All open       First --         Next --         Next --
O O O     →    C O O       →     O O O      →     C O O ...
               close top        reopen top      close top
```

After the first collapse there is a collapsed cabinet, so the new expansion rule immediately reverses the last action. The user can never collapse the remaining cabinets. The current implementation has the mirror limitation at the other endpoint: once all extras are closed, it opens `1`, then closes `1` on the next `--`.

This is not a sorting bug. The same partial arrangement can occur during either an opening sweep or a closing sweep. A single automatic command needs either remembered direction or a different interaction contract.

**Adjustment A — recommended:** interpret “expand when any are collapsed” as the rule for **starting or resetting a sweep**, not a condition reevaluated after every ladder action. Once a sweep starts, finish it before reversing direction. This preserves the important intention: repeated `--` progressively opens or progressively closes the stack instead of undoing itself.

**Adjustment B — recommended:** on an eligible card, the first `-` always arms a prefix and never changes disclosure state. This is necessary for a dependable `-0`: retaining immediate single-cabinet toggles would change the wrong cabinet before the user could type `0`. Delaying those toggles to distinguish a lone `-` from a sequence would introduce timing-dependent behavior. Consistent prefixes are the better tradeoff.

The cost of B is one extra keystroke for the current single-cabinet and details-fold shortcuts. The gain is one grammar across card types: `-` means “choose a cabinet action”; `0` means Properties; a positive digit means that extra; another `-` means the previewed next action.

## Proposed behavior contract

“Extra” means every mounted, actionable non-properties cabinet, **including Schema, Setup, and Outline**. It does not mean content cabinets only. The existing canonical order supplies top and bottom; DOM query accidents must not determine them.

| Input / condition | Proposed result |
| --- | --- |
| First `-` on an eligible card | Arm and preview; change no cabinet state |
| `-0` | Toggle Properties only |
| `-1` … `-9` | Toggle the selected extra only, using the displayed mapping |
| `--`, Properties open | Collapse Properties only; preserve the extra sweep’s direction |
| `--`, Properties closed, all extras closed | Begin expansion: open the lowest extra |
| `--`, Properties closed, expansion in progress | Open the lowest collapsed extra |
| `--`, Properties closed, all extras open | Begin collapse: close the highest open extra |
| `--`, Properties closed, collapse in progress | Close the highest open extra |
| `--`, mixed extras and no valid sweep history | Begin expansion: open the lowest collapsed extra |
| `--`, no extras, Properties closed, details fold exists | Toggle the existing details fold; preview names “card details” |
| `--`, no extras or details, Properties closed | No change; preview says “No other cabinets” and still offers `0` |
| Escape, `q`, Ctrl+`[` while armed | Cancel the prefix without changing disclosures or sweep direction |

Each successful command ends the prefix. **Two complete `--` sequences produce two steps; four literal dashes produce two steps, not three.** Do not introduce a sticky picker as part of this migration. Ignore held-key repeats.

A complete three-extra cycle, with Properties already closed, is:

```text
C C C → C C O → C O O → O O O → C O O → C C O → C C C
        open 1   open 2   open 3   close 3 close 2 close 1
```

Properties can interrupt anywhere. If it is opened midway through collapse, the next `--` closes Properties and the following `--` resumes that collapse. Never open Properties automatically. `-0` is a toggle; `--` is equivalent to its **closing action only when Properties is open**.

Retain sweep state for the note’s current application session, alongside the already session-only disclosure choices. Use the same normalized note identity and share it between panes showing that note. Do not store it in YAML, plugin settings, or a persistent database. Repainting or canceling a prefix must not reset a sweep; switching panes cancels the pending prefix but does not lose the note’s progress.

A successful manual change to an **extra**—a numbered pick, header click, reveal navigation, or another pane’s direct toggle—resets the sweep. The next `--` derives its starting direction from the resulting arrangement: all open means collapse; otherwise expand. Adding/removing eligible extras or a change to their effective defaults also invalidates the old sweep. Properties changes alone do not. Ordinary editing or waiting does not reset it, and no timeout selects the direction. If multiple panes temporarily disagree about the stack or disclosure state, cancel a pending action and reacquire consistent state instead of guessing.

The hidden-state cost is real: an identical partial arrangement can mean “continue collapsing” or “continue expanding.” The explicit next-action preview is therefore part of the feature’s correctness, not optional decoration.

## What the first `-` should show

The question to answer is **“What happens if I press `-` again?”**, not simply “Which cabinets exist?” Put the answer first, in ordinary words, and make the target visible in the card.

Use a compact **two-level action strip** in the existing footer overlay system, belonging to the active pane. The primary line appears immediately, without the current 150 ms delay. The secondary roster may retain a short delay to avoid visual noise for fast typists. No delay should block accepting the second key, and the prefix should not expire while the user is reading.

Illustrative layout after one `-`, with three collapsed extras:

```text
Card headers                          Cabinet action strip
┌─────────────────────────────┐       ┌──────────────────────────────────────┐
│ ▸ Areas                 [3] │       │ CABINETS · − pressed                │
│ ▸ Projects              [2] │       │ Press [−] to expand Albums          │
│ ▸ Albums   Expand next  [1] │  ←    │ Opening from the bottom             │
│                             │       │ 3 Areas ▸   2 Projects ▸   1 Albums ▸│
│ ▸ Properties            [0] │       │ 0 Expand Properties      Esc cancel │
└─────────────────────────────┘       └──────────────────────────────────────┘
```

This is a layout sketch, not a rendered screenshot. The input is the ASCII hyphen-minus key; a typographic minus may be used visually only if it cannot obscure which physical key to press. The copy “Press `-` to …” avoids a subtle trap: displaying only `--` after the user has already typed `-` can suggest that two more presses are needed. Documentation and resting tooltips should show complete sequences; the armed strip shows the remaining key.

Use these primary messages:

| Next action | Primary copy | Optional subordinate copy |
| --- | --- | --- |
| Properties open | `Press - to collapse Properties` | `Properties closes first` |
| Expanding a cabinet | `Press - to expand Albums` | `Opening from the bottom` |
| Closing a cabinet | `Press - to collapse Areas` | `Closing from the top` |
| Details fallback | `Press - to expand card details` or `… collapse card details` | None |
| No ladder action available | `No other cabinets` | `Press 0 to expand Properties` |

The secondary Properties choice also uses a verb—`0 Expand Properties` or `0 Collapse Properties`—rather than an ambiguous noun. Extra-cabinet chevrons show **current state**; the primary text shows **future action**. Never animate a chevron into the future state before execution.

Highlight exactly one target header with a quiet accent outline/tint and a small `Expand next` or `Collapse next` label. Keep its ordinary number badge. Avoid a second “minus” badge on the header, which would suggest a new direct mapping. Use the cabinet’s existing accent and drawer styling; no new bright color vocabulary or flashing pulse. Previewing must not move focus or scroll the note. If the target is offscreen, the action strip still names it; only execution may minimally reveal the relevant header.

Present the roster in the same **top-to-bottom semantic order** as the stack, even though its digits descend. That supports spatial matching. Do not render ten equal-weight key chips and bury the action among them. Properties stays visually separated as the bottom item, consistent with the cabinet role gap.

At narrow widths, keep the action verb and complete cabinet noun readable by wrapping. Let the secondary roster wrap into a short vertical list; drop decorative labels and directional subcopy before truncating anything needed to choose an action. Avoid the current strategy of squeezing every noun into a single row. On a 420 px pane, a compact pane-bottom tray is preferable to an overflowing application status bar. Reuse the overlay ownership, cleanup, and fallback lifecycle, with a pane-local presentation when the shared status bar cannot accommodate it. Test the largest actual stack rather than assuming a three-cabinet example represents every note.

After execution, remove the preview and its target highlight. Avoid creating a new toast for every successful ladder step; reuse the existing live-status channel for a short completion announcement. The changed drawer supplies visual feedback. Error or invalidation feedback remains explicit. This is a refinement of the current `Notice`-per-toggle behavior, not a prerequisite for the state-machine fix.

This design follows two established principles: visible choices reduce dependence on memory, and visible system state helps people predict and assess actions. The exact-action strip and target emphasis are my application of those principles to this interface, not evidence that this particular design has been usability-tested. [NN/g: recognition and recall](https://www.nngroup.com/articles/recognition-and-recall/), [NN/g: visibility of system status](https://www.nngroup.com/articles/visibility-system-status/)

## Reliability: one decision shared by preview and execution

Extract a small pure resolver that returns a structured action, for example:

```js
{
  kind: "albums",
  desiredOpen: true,
  direction: "expand",
  reason: "continue-expansion",
  number: 1
}
```

The resolver receives a validated snapshot of the eligible stack, Properties state, details state when needed, and sweep history. It is side-effect free. Both the primary preview and the second-key handler use it. This avoids a footer that promises “expand Albums” while an independently implemented handler closes something else.

Use semantic kinds for identity, with the note, active view, ordered membership, disclosure states, sweep revision, and prefix generation recorded as preconditions. Numbers are display mappings within that snapshot. They are not permanent identities. A pure, cancelable render should not itself advance or establish a sweep; commit sweep history only after an extra actually changes to the intended state.

Immediately before execution, re-collect and validate those preconditions. **If the target, desired result, or mapping changed since preview, consume the suffix, cancel, and show “Cabinets changed — press - again.”** Do not silently retarget the key to whatever now happens to be lowest. No mismatched preview should execute, even if the new target would be reasonable. A harmless repaint with identical semantic state can retain the preview; a disconnected or ambiguous view cannot.

The current toggle router already sends content cabinet actions through their disclosure controls and delegated folds through their registered owners. Keep those lifecycles so lazy bodies, session choices, accessibility state, and other panes remain coherent. Prefer a desired-state executor (`ensureOpen(kind, false)`) over a blind toggle, or at minimum revalidate and perform the toggle synchronously against the expected prior state. A Properties-collapse action must never reopen Properties if another event already closed it. Verify success before advancing history; failure leaves the sweep unchanged. [Toggle router](https://github.com/bobs-org/bob-plugins/blob/349456833baf38284905495c3263cbeb93cfde46/plugins/bob-ledger-tools/src/240we-plugin-cabinet-toggle.js), [view collection](https://github.com/bobs-org/bob-plugins/blob/349456833baf38284905495c3263cbeb93cfde46/plugins/bob-ledger-tools/src/240wd-plugin-cabinet-view.js)

The transient prefix and the durable-for-this-session sweep are different state owners. Keep the current globally active, view-bound prefix; store separate per-note sweep history. Otherwise the existing disarm function would erase the very direction needed for the next `--`.

Replace the cabinet footer’s regex-based presentation coupling with a typed cabinet overlay payload while preserving ordinary text overlays for other callers. The action, target, choices, current state, and cancel hint should be distinct fields. Pass the resulting accessibility sentence to the live region too; the current helper’s stored announcement text alone is not sufficient evidence that a screen reader receives it.

Preserve native input outside the feature’s established scope: Live Preview, Vim normal mode, bare input, and an eligible mounted card. Do not hijack `0` globally, counted Vim motions, registers, operator-pending input, insert/visual/replace modes, text controls, Source mode, or unrelated notes. An armed picker invoked by a palette command still works in Reading view. Treat the first `-` and its suffix as owned by one parser; keep event deduplication across scope/window/document capture, repeat suppression, and IME protection. Revalidate focus and modal/view ownership before the suffix.

A Properties-only card must now qualify for the prefix even without details. In particular, the existing `extras.length < 2` arm refusal and the header painter’s “nonempty numbering means armed” assumption must change. An **empty extra-number list can still be a valid armed `-0` picker**. Remove the obsolete minus habit guard for the new prefix path; leave the unrelated equals guard alone.

## Accessibility and visual stability

Keep disclosure headers as real operable controls with accurate `aria-expanded` and `aria-controls`; Enter/Space and normal Tab traversal remain available independently of the shorthand. This aligns with the WAI accordion pattern. Do not relabel the preview as a menu or dialog unless implementing the focus and keyboard semantics those roles imply. [WAI accordion pattern](https://www.w3.org/WAI/ARIA/apg/patterns/accordion/)

The preview should expose a concise polite announcement such as “Cabinets. Press minus to expand Albums. Press zero to expand Properties. Escape to cancel,” without moving focus. Avoid duplicate announcements from both parent and child live regions. Retain the existing behavior that returns focus to a cabinet’s disclosure when a focused descendant is being hidden; otherwise preserve editor focus. These are requirements to test with assistive technology, not a claim of tested compliance. [WAI status messages](https://www.w3.org/WAI/WCAG21/Understanding/status-messages.html), [existing focus handling](https://github.com/bobs-org/bob-plugins/blob/349456833baf38284905495c3263cbeb93cfde46/plugins/bob-ledger-tools/src/240wk-plugin-cabinet-chrome.js#L58)

Use text and shape as well as color for the target. Preserve forced-colors outlines and reduced-motion behavior. Existing cabinet motion is about 160 ms; reuse it rather than adding another sweeping animation. A static preview with a restrained fade is enough, and reduced-motion mode should remove nonessential transitions. Prefer no scroll on collapse unless needed to keep the focused control visible; on expansion reveal the header minimally, not the full potentially tall drawer. [WAI animation guidance](https://www.w3.org/WAI/WCAG22/Understanding/animation-from-interactions), [existing cabinet CSS](https://github.com/bobs-org/bob-plugins/blob/349456833baf38284905495c3263cbeb93cfde46/plugins/bob-ledger-tools/styles.css#L15216)

## Migration surface and governing constraints

The source-of-truth repository is `bob-plugins`; do not patch deployed vault plugin files. Likely implementation touchpoints are:

| Surface | Responsibility |
| --- | --- |
| `240wm-plugin-cabinet-pick.js` | Consistent prefix, `0`, action resolution, sweep lifecycle, preview validation |
| `240wa-plugin-cabinet-model.js` and session-state helpers | Preserve canonical numbering; add a small explicit sweep model without changing cabinet meanings |
| `248m-plugin-schema-double-equals.js` | Gate Properties-only cards; remove custom `_` route and obsolete minus guard |
| `240wk-plugin-cabinet-chrome.js` | `-0` resting badge / `0` armed badge; `-1` for one extra; target treatment; empty-extra armed state |
| `122-walker-footer-host.js` and `styles.css` | Typed preview, exact action, responsive layout, accessible status |
| Command registration and `bob-command-mode/src/160-sheet-rank.js` | Preserve command IDs; improve the misleading chooser display name |
| Cabinet, property-editor, family, architecture, and shortcut documentation | Explain the prefix, Properties priority, and remembered sweep using the same examples |
| Focused key/chrome/footer tests and cabinet E2E fixtures | Replace old expectations and cover lifecycle behavior |

Keep `toggle-card-properties` as the stable immediate Properties command for palette/custom bindings. Retain `toggle-card-details` as an ID for compatibility, but its visible name can become “Choose card cabinet” where it invokes the picker. Expose any details fallback clearly. Avoid changing unrelated `+` and `=` behaviors.

For `_`, recommend a clean migration: remove Bob’s custom interception and let the underlying Vim/user mapping handle it. A permanent hidden alias would leave two cabinet grammars and continue claiming a native key. Document the migration prominently. If a temporary compatibility alias is later requested, scope and retire it explicitly; it is not needed for this recommendation.

The governing decision **`decisions:cabinets-absorb-catalogs-at-render-time`** preserves fixed stack order, rendered-only absorption, and source catalogs. The feature changes session UI state only: no vault writes, no Bob subprocesses, no nested cabinet scrollers, no catalog reorganization. **`decisions:q-and-ctrl-bracket-mirror-esc`** requires cancel aliases to follow the same Escape dispatch and text-control exceptions. These decisions were read through the audited memory interface. The current `glossary:cabinet` describes `_` and the old ladder; a future implementation plan should cover its correction through the SASE memory decision workflow. This research does not revise accepted decisions or memory.

Implementation should edit source fragments, rebuild generated entrypoints, run relevant checks, and deploy via the repository’s required `bob plugins sync` workflow. These are downstream implementation obligations, not work performed by this report.

## Evidence, tests, and what remains uncertain

I ran the existing hermetic tests at the inspected source SHA:

```sh
node --test --require ./scripts/hermetic-bob-env.cjs \
  scripts/test-ledger-tools-cabinets-keys.cjs \
  scripts/test-ledger-tools-schema-double-equals.cjs \
  scripts/test-ledger-tools-cabinets-chrome.cjs
```

**Result: 63 passed, 0 failed.** These validate the existing implementation and confirm the integration points; they do not validate proposed behavior. In particular, an existing test explicitly requires Properties to be ignored by `--`, so that expectation must intentionally change.

I also enumerated a small independent pure model of the proposed sweep for one through nine extras: every open/closed arrangement, each initial direction (`unset`, `expand`, `collapse`), and a Properties-priority assertion. **3,066 initial state/direction combinations and 49,164 transitions passed** checks that each extra step changes exactly one cabinet, follows the correct spatial ordering, and reaches both fully open and fully closed arrangements within at most `2N` steps. The literal stateless rule reproduced the two-state loop shown above. This is a logic experiment, not a plugin implementation or a test of DOM lifecycle behavior.

The implementation acceptance criteria should include:

- Zero, one, and multiple extras; Properties-only cards; details-only fallback; no eligible card; delegated Schema, Setup, and Outline; config-provided mixed defaults.
- Entire expand/collapse cycles and manually created holes; Properties interruption during each direction; `-0` never changing extras; cancel/repaint not losing a sweep; manual extra changes rebasing it.
- Preview and execution agreeing across a second pane, data refresh, renamed/replaced note, reordered membership, disappearing target, disabled control, unload, blur, modal opening, focus change, and IME input.
- Four dashes causing exactly two actions; long pauses accepting the suffix; held keys causing no repeated changes; window/document/scope delivery acting once; unsuccessful actions not advancing direction.
- No hidden-preview mutations; no scroll or focus change at prefix time; focus recovery when collapsing a drawer; accurate announcements; hidden status bar; forced colors; reduced motion; narrow panes and zoom.
- Existing palette/Command Mode IDs, native Vim contexts, disclosure-click behavior, lazy mounting, source-catalog visibility, and zero vault-write/subprocess guarantees.

A short hands-on evaluation should ask Bryan to pause after one `-` and predict the next action, then traverse both complete sweeps, manually change a middle cabinet, and interrupt with Properties. The key unanswered empirical question is whether remembered direction feels natural after a long pause. The preview should make the answer legible; only actual use can establish whether the model feels effortless. If it does not, the separate-direction alternative below is preferable to adding more automatic heuristics.

## Alternatives and general critique

| Approach | Benefit | Cost / verdict |
| --- | --- | --- |
| Literal “any collapsed means expand” | Minimal code and no history | Breaks the collapse ladder through immediate reversal; reject |
| Remember direction across `--` steps | Preserves the desired one-command workflow and both full ladders | Needs explicit history, reset rules, and an always-trustworthy preview; recommended |
| `--` always collapses, a separate chord such as `-+` expands | Direction is always explicit; simplest state model | Changes the requested interaction and adds a key to learn; best fallback if remembered direction proves surprising; check existing prefix routing before assigning the chord |
| One command toggles all cabinets | Easy to explain | Removes the requested gradual control and can reveal a great deal of content; not the primary behavior |
| Keep immediate lone `-`, infer sequences using a timer | Preserves the old one-key shortcut | Makes outcomes depend on typing speed or requires undoing an early action; reject |
| Keep the picker open after every step | Fast repeated `-` | Changes the meaning of `----`, holds a mode longer, and complicates exit behavior; defer |

The migration itself is a good idea. `0` sits naturally below the existing bottom-up numbers, and the prefix groups the cabinet commands. The ladder is useful as a way to vary information density without choosing each cabinet individually. Its main weakness is direction ambiguity, not visual design. A beautiful implementation cannot compensate for a rule that oscillates or a preview that lies.

Do not try to solve that ambiguity with rapid-press timing, a hidden direction switch after inactivity, or an automatic “smart” choice based on viewport position. Each would add another variable the user cannot inspect. Prefer one explicit rule, one visible next action, and direct numbered choices as the escape hatch.

## Recommended solution

**Implement a uniform `-` prefix, Properties on `-0`, and a session-only per-note sweep for `--`.** Close Properties first without advancing the sweep. Otherwise expand bottom-up or collapse top-down, retaining direction until the endpoint; start a fresh mixed stack by expanding and reset after direct extra-cabinet changes.

Make the first `-` show **“Press `-` to expand/collapse [cabinet]” immediately**, highlight that exact header, and offer `0` plus the numbered alternatives in a quieter roster. Use one action resolver for preview and execution, and cancel if its preconditions change. Ship the direction-memory rule and the zero/one-cabinet prefix change as explicit requirement adjustments. This preserves the intended fluid ladder while making each individual press understandable, testable, and visually calm.
