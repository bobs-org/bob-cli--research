# Cabinet `-0` migration and `--` expansion ladder

*Research report (`__mus`) — whether to move Properties from `_` to `-0`,
give `--` an expansion ladder, and how to preview `--`.*

## Question

Migrate the `_` cabinet keymap to `-0` and improve `--`:

1. When the Properties cabinet is expanded, `--` should always collapse it
   (just like `-0` would).
2. `--` already collapses cabinets one at a time from the top when all
   (non-Properties) cabinets are expanded. It should also expand them one
   at a time from the bottom when any are collapsed.
3. Make it obvious what `--` will do after the user presses `-` the first
   time.
4. Lead the design: intuitive, reliable, beautiful.

## Verdict

Yes, with two corrections. **Migrate `_` to `-0` and give `--` Properties
priority — both are good ideas. Do not ship the expansion ladder exactly as
specified (pure-state "any collapsed → expand bottom"); it ping-pongs and
can never fully collapse via `--` alone. Ship `--` as a suggested bulk
action with direction memory instead, and make the suggestion the preview.**

Recommended end state:

- `-` is the only cabinet Vim prefix. `1`–`9` toggle extras bottom-up
  (`1` is just above Properties), `0` toggles Properties, `-` accepts a
  visible suggestion, `esc`/`q`/`Ctrl-[` cancels. Bare `_` falls through
  to Vim.
- First `-` arms and shows a suggestion: `–– closes X` or `–– opens Y`.
  Second `-` accepts it. Digits override. The suggestion is painted both
  in the walker-footer overlay and on the target header.
- Suggestion priority: Properties-open → close Properties; else continue
  the stored per-note direction (opening → open lowest collapsed;
  closing → close highest open), flipping at the extremes. Manual
  digit/click toggles steer the direction.

This keeps the request's spirit (one key to step through cabinets),
fixes the oscillation, frees an important Vim motion, and makes `--`
self-explanatory. Details and alternatives below.

Governing rule: `decisions:cabinets-absorb-catalogs-at-render-time` —
none of this may move, rewrite, or hide the stored callouts; cabinets
stay a render-time projection with full fail-open. See `glossary:cabinet`.

## What exists today

All paths are in `bob-plugins` (`plugins/bob-ledger-tools/`).

- Vocabulary and order: `src/240wa-plugin-cabinet-model.js`
  (`PROPERTY_CARD_CABINET_KINDS`, `propertyCardCabinetOrder`,
  `propertyCardCabinetNumbering`). Numbers count upward from the bottom
  extra: with extras `[Areas, Projects, Notebooks]` top-to-bottom, the
  bottom extra is `1` and the top is `3`. Properties is rank 100 and
  never numbered.
- Routing: `src/240wm-plugin-cabinet-pick.js` (`propertyCardCabinetRoute`,
  `propertyCardCabinetPickArm`, `propertyCardCabinetPickOnCaptureKey`).
  Zero extras → details fold; one extra → toggle at once; two or more →
  arm a cancel-safe numbered pick. Digits toggle, `-` toggles the
  highest-numbered open extra or opens cabinet `1` when none are open
  (skipping Properties), `_` toggles Properties, anything else disarms.
- Toggle: `src/240we-plugin-cabinet-toggle.js`
  (`propertyCardCabinetToggle`); Properties state:
  `src/240p-plugin-property-card-foot-state.js`
  (`propertyCardToggleProperties`, `propertyCardFootIsOpen`); content
  state: `src/240wb-plugin-cabinet-state.js` (session-only, per-path).
- Bare-key gate: `src/248m-plugin-schema-double-equals.js`
  (`propertyCardBareKeyGate`, `handleSchemaDoubleEqualsKeydown`). `-`,
  `_`, `=`, `+` act only in Live Preview Vim normal mode, in content,
  with no operator/count/register/buffer. A 350 ms minus-guard swallows
  a fast second `-` after an immediate single toggle so the old `--`
  habit fires once.
- Overlay: `propertyCardCabinetPickFooterText` renders
  `▤ Cabinets 1 Albums ▾ · 2 Areas ▸ _ Properties esc` with `▸`/`▾`
  per state; `src/122-walker-footer-host.js` paints it into the status
  bar (or a fallback strip) with shed logic (`esc` sheds first, then
  nouns ellipsize, keycaps never clip). Digits light on headers via
  `propertyCardCabinetPaintPick` in `src/240wk-plugin-cabinet-chrome.js`.
- Docs: `docs/cabinets.md` ("The `-` pick", "Keys"), `docs/property-editor.md`
  ("card key family"), `docs/develop/architecture.md` (bare arms),
  `docs/record-card.md` (`_` row). Tests:
  `scripts/test-ledger-tools-cabinets-keys.cjs` (footer text, route,
  `--` top-down, `1`-opens-when-closed, cancel/notice/snapshot cases),
  plus the real-Obsidian `scripts/obsidian-cabinets-e2e.cjs` gate.

So today `--` is collapse-only (plus "open `1` from all-closed"), and
`_` is a second bare prefix alongside `-`.

## Critique

### Migrate `_` to `-0`: yes, do it

Pros:

- **Frees `_`.** `_` in Vim is "first non-blank of current line (with
  count, upward)" — a heavily used motion. `-` is also a Vim motion
  (`[count]` lines upward), but consolidating two hijacked prefixes
  into one (`-` plus digits) halves the Vim surface and returns `_`
  everywhere. The gate already falls through when no card is actionable,
  so freeing `_` is strictly more Vim-compatible.
- **Mnemonic.** Properties sits below cabinet `1`, so `0` is the
  natural next number downward. Footer changes from `_ Properties` to
  `0 Properties`; keycaps change from `_` to `0`; the "numbers count up
  from the bottom" rule already taught in `docs/cabinets.md` gains its
  endpoint for free.
- **Ergonomics.** `_` is `Shift+-`; `-0` is two unshifted top-row keys
  in a rolling motion. For a frequent Properties toggle this is no
  slower in practice, and `--` closing Properties gives a fast
  close-path without even typing `0`.

Costs and adjustments (all justified, call-outs):

1. **Two keystrokes to open Properties.** Opening Properties goes from
   one key to two. Mitigate with the `--`-closes-Properties fast path
   and by keeping the palette/Command Mode "Toggle card properties"
   command for Reading view (no Vim binding change needed there).
2. **`-0` must work with zero or one extras.** Today `-` with zero
   extras falls back to the details fold and with one extra toggles at
   once — there is no armed state, so there is nowhere to type `0`.
   Do not make `-0` armed-only. Define: `-` with fewer than two extras
   still acts immediately (as today) *and* shows a transient
   suggestion for what a fast second key (`-` or `0`) would do during
   the existing ~350 ms window (see "Preview" below). A fast `0` in
   that window toggles Properties instead of being swallowed; after
   the window, `0` is plain Vim `0`. With two or more extras, `-`
   arms as today and `0` toggles Properties from the armed state.
3. **Bare `0` must stay Vim's `0`.** Only armed `0` (or windowed `0`
   after `-`) toggles Properties. Unarmed `0` keeps column-0 motion;
   counts/registers/operators keep Vim behavior via the existing gate.
4. **Coordinated rename.** Footer regex in `122-walker-footer-host.js`
   (`_ Properties`), `propertyCardCabinetPaintPick` (`"_"` for
   Properties), `aria-keyshortcuts`, keycap `data-cabinet-rest-key`,
   docs (`cabinets.md`, `property-editor.md`, `record-card.md`,
   `area-and-project-cards.md`, `albums.md`, `prose-card.md`), and the
   generated `bob-navigation-hotkeys.md` facts all change `_` → `0`.
   Keep the palette command name ("Toggle card properties"); change
   only the Vim binding. Consider one release with `_` as a deprecated
   alias plus a Notice ("`_` is now `-0`") before removing it — cheap,
   kind, and removes the cliff for muscle memory.

### `--` collapses Properties first: yes, do it

Uncontroversial. Properties-open → `--` closes Properties is exactly
"just like `-0` would," gives a fast close without aiming at `0`, and
has no ambiguity because Properties state is always known
(`propertyCardFootIsOpen`). It also makes `--` useful on every card
(every card has Properties last, even with zero extras). Implement by
checking Properties first in the armed `-` handler, routing through
`propertyCardToggleProperties` (not the content toggle), and keeping
the snapshot/staleness guard ("Cabinets changed — press - again").

### `--` expansion ladder as specified: fix the direction bug

The request as written is a pure-state rule:

- Properties closed, all extras open → close highest open (top-down).
- Properties closed, any extra collapsed → open lowest collapsed
  (bottom-up).

Repeated `--` under this rule **oscillates and strands states**.
Example with two extras (bottom `1`, top `2`):

- `{}` → `--` opens `1` → `{1}` → `--` opens `2` → `{1,2}` (full) →
  `--` closes `2` → `{1}` → `--` opens `2` → `{1,2}` → …

`{1}` ↔ `{1,2}` ping-pongs forever; `--` alone can never return to `{}`
or hold a collapse past the top cabinet. With three extras the same
trap sits at the top (`{1,2}` ↔ `{1,2,3}`). Proof sketch: any
deterministic pure-state single-toggle function on this lattice must
have a 2-cycle or fixed point; it cannot cycle through all-open to
all-closed and back. The request's rule picks "expand" at every partial
state, so the collapse phase never advances past one step.

This is the one load-bearing correction. Three cures, in preference
order:

- **(A) Direction memory + suggestion (recommended).** Store a
  per-note session direction (`opening`/`closing`). `--` continues the
  direction until an extreme, then flips. Manual digit/click toggles
  steer it (an open steers toward opening, a close toward closing).
  The overlay always names the suggestion, so the user never needs to
  model the direction — they read it. This reaches every state,
  matches the Org-`TAB`-cycling mental model (each press reveals one
  more level until full, then folds one level until closed), and keeps
  one-key stepping.
- **(B) Collapse-priority + digits for expansion.** `--` collapses
  whenever anything is open (Properties first, then top-down) and
  only opens `1` from all-closed. Deterministic and stateless, but
  `--` alone can never expand past one cabinet (same ping-pong at the
  bottom); full expansion needs digits. Honest but weaker.
- **(C) Separate expand chord.** Keep `--` collapse-only (today) and
  add `-=` or `-+` for "open lowest collapsed." No mode confusion at
  all, but a second chord to learn and no single-key cycle.

(A) preserves the request (repeated `--` walks the whole ladder both
ways) at the cost of one hidden bit of state per note. Because the
preview names the outcome every time, the hidden bit never surprises.
(B) and (C) are fallback positions if direction state is judged too
clever during review.

Additional `--` edge cases the plan should name explicitly:

- **From all-closed** (extras and Properties closed): `--` opens `1`
  (current behavior, keep). This is also the "flip to opening" point.
- **From full** (all extras open, Properties closed): `--` closes the
  highest open (current behavior, keep). This is the "flip to closing"
  point.
- **Delegated folds** (Outline → prose fold, Schema/Setup config
  cabinets): `--` must route through the same toggle path as digits
  (`propertyCardCabinetToggle`), not bypass providers, so lazy bodies,
  absorption claims, and focus-return behave identically.
- **`--` never opens Properties.** Only `0` (and the palette command)
  opens Properties; `--` only closes it. This keeps `--` a
  non-Properties ladder with one Properties exception, matching the
  existing "Properties never counts as open for this rule."
- **Stale snapshot:** re-check kinds before acting (existing guard);
  on mismatch, announce and stay armed/disarmed as today rather than
  toggling the wrong cabinet.

## Preview: what `--` will do (the hard requirement)

The user presses `-` first and must immediately see what a second `-`
would do. The current overlay shows *states* (`▸`/`▾`) but not the
*suggestion*. Promote the suggestion to first-class UI in two places.

**1. Footer overlay: add an explicit `-- → …` segment.**

Today:

```text
▤ Cabinets   1 Albums ▾ · 2 Areas ▸   0 Properties   esc
```

Proposed (armed, two extras, Areas open on top, suggestion is to close
it):

```text
▤ Cabinets   1 Albums ▸ · 2 Areas ▾   0 Properties   –– closes Areas   esc
```

Rules:

- The `--` segment is always present while armed and always last
  before `esc`. Wording is fixed-template: `–– closes <Noun>` /
  `–– opens <Noun>` / `–– closes Properties`. Never prose, never
  truncated to ambiguity (see narrow below).
- The suggested cabinet's chip also carries emphasis (accent border
  already used for picked keycaps; reuse it, do not invent a new
  color). Screen-reader `aria-label` carries the same sentence
  ("Press - again to close Areas").
- `Notice`/announce text after acting stays as today
  (`Areas closed`), so preview → action → confirmation reads as one
  sentence across two moments.

**2. On-card: mark the suggested header.**

- Keep digit keycaps lit on all headers (existing
  `data-cabinet-picked` style). On the suggested header only, add
  `data-cabinet-suggested="open|close"` and style with the existing
  accent at slightly stronger weight plus a `--` badge beside the
  digit (digit stays for direct access; `--` names the bulk path).
  Do not move layout; the badge occupies the existing keycap row's
  trailing slot.
- Chevron/state glyph already shows `▸`/`▾`; the suggestion must not
  rely on glyph alone (color-blind and forced-colors safe). The
  `-- closes/opens <Noun>` text in the footer is the accessible
  source of truth; the header mark is redundant emphasis.
- Under `forced-colors: active`, suggestion is an outline plus the
  footer text (fills already vanish there by design).

**3. Timing and the zero/one-extra case.**

- Armed case (2+ extras): overlay is already scheduled after 150 ms.
  Compute the suggestion synchronously at arm time so a fast `--`
  (before paint) still acts correctly; the overlay is preview for
  deliberate presses, not a gate for fast ones. This preserves the
  current fast-`--` muscle memory.
- Unarmed case (0–1 extras): today there is no overlay. After the
  immediate first-`-` action, push the same overlay transiently for
  the ~350 ms second-key window, naming what `--`/`0` would do next
  (e.g. `–– closes Properties`, `–– opens Projects`). A fast second
  key acts; expiry pops the overlay with no state change. This gives
  the required "press `-` first, see what `--` does" even where no
  pick arms, without adding latency to the single toggle.
- Do not extend the 150 ms overlay delay for the suggestion; the
  suggestion rides the existing overlay timing. Do not add sounds,
  toasts-on-arm, or cursor moves — all would be noisier than the
  footer + header mark.

**4. Narrow and fallback.**

- Shed order stays: `esc` first, then nouns ellipsize inside chips
  (keycaps and the `--` segment never clip). At 420 px the `--`
  segment keeps its verb (`closes`/`opens`) and noun; shed the
  non-suggested chips' nouns before touching it.
- Status-bar-hidden fallback strip (`bob-walker-footer-fallback`)
  paints the same text; no separate format.
- Mobile/Reading/Source/embeds/hover/canvas/print: no preview (no
  Vim keys there by design); disclosures and the palette command are
  unchanged, and fail-open still shows stored sections.

Why this design: it reuses the two surfaces users already look at
during a pick (headers for digits, footer for legend), adds exactly
one segment and one attribute, meets contrast/forced-colors/narrow
constraints already solved for the overlay, and works for fast
typists (suggestion computed synchronously) and readers (suggestion
painted). Alternatives considered and rejected: pre-arming hint on
hover (invisible to keyboard users), changing `--` to act on key-up
(latency), flashing the target drawer (motion, vestibular risk),
putting the suggestion only on-card (unreadable when the card is
taller than the viewport) or only in the footer (missed when eyes are
on the card) — hence both, with the footer as truth.

## Reliability notes

- Session-only state, never frontmatter/vault/bob-spawn: direction
  bit lives beside `propertyCardCabinetOpenStates` (same keying,
  same rename/delete invalidation, same reset-on-unload).
- Snapshot kinds, never positions; re-check before every toggle;
  announce mismatches instead of toggling wrong (existing pattern).
- Blur/mousedown/workspace-change disarms (existing); transient
  unarmed overlay also disarms on any other key (existing guard
  behavior: any non-`-`/`0`/digit/esc key closes the window without
  consuming).
- Lazy provider bodies build only on open through the existing
  click-routed path; preview never builds bodies, never claims
  absorption, never repaints native callouts.
- Performance: suggestion is O(extras) over already-collected rows;
  no new observers, no new network, no vault reads.

## Implementation sketch

1. `240wa`: no order change. Optionally export a
   `propertyCardCabinetSuggest(collected, direction)` pure helper for
   testability (properties-first, then direction-aware lowest/highest).
2. `240wm`: add per-path direction map + `0`-as-Properties in
   `byNumber`; branch `-` to properties-first; implement
   open-lowest/close-highest with direction flip at extremes; manual
   `propertyCardCabinetPickToggleKind` steers direction; footer text
   gains the `--` segment; snapshot tests cover suggestion strings.
3. `240wk`: `propertyCardCabinetPaintPick` accepts the suggested kind
   and sets `data-cabinet-suggested`; `PaintRestKeys` changes
   `restKey` for Properties headers from `_` to `0` (and `aria-keyshortcuts`).
4. `248m`: remove the `_` arm (fall through to Vim); keep `-` arm;
   extend the minus-guard window to accept a fast `0` (toggle
   Properties) and a fast `-` (ladder step) instead of swallowing the
   second `-`; digits/`0` remain Vim when no window/pick is active.
5. `122`: footer parser regex `_ Properties` → `0 Properties` plus
   the `--` segment (parse-or-plaintext-fallback, never throw).
6. Tests: update `test-ledger-tools-cabinets-keys.cjs` (`_` → `0`,
   `--`-closes-Properties, expansion order, direction flip,
   suggestion strings, stale-snapshot, unarmed-window cases);
   extend `obsidian-cabinets-e2e` (`--` closes highest, opens `1`,
   closes Properties first, expands bottom-up with direction,
   overlay names the suggestion).
7. Docs in the same change (never a second change): `cabinets.md`
   (pick, keys, `--` ladder with direction note, `0` endpoint),
   `property-editor.md` (key family), `record-card.md` and
   `area-and-project-cards.md`/`albums.md`/`prose-card.md` `_` rows,
   `architecture.md` bare-arm paragraph. Regenerate hotkeys facts.

Roll out in three landings, not one big bang: (i) `-0` alias +
preview surfaces with `_` deprecated-but-working; (ii) `--`
Properties-priority; (iii) expansion ladder + direction memory with
the e2e gate green each time (`scripts/test-obsidian-cabinets-e2e.cjs`
scope, then `just check`-equivalent per repo docs). Removing `_`
entirely is the last step after one daily train with the deprecation
Notice in the vault.

## Alternatives weighed

| Option | Upside | Downside | Standing |
| --- | --- | --- | --- |
| Pure-state expand-anytime (as asked) | Simplest code, no memory | Ping-pongs; strands states (proved above) | Reject |
| Direction-memory `--` + suggestion (recommended) | Full ladder, preview explains it | One hidden bit per note | Adopt |
| `--` collapse-only, `-=` expands | Stateless, obvious | Second chord; `--` can't explore | Fallback |
| Keep `_`, add `-0` alias forever | Zero breakage | Two prefixes forever; `_` stays hijacked | Reject (deprecate, then remove) |
| `-p` for Properties | One key, mnemonic | `p` is Vim put; worse conflict than `_` | Reject |

## Open questions for the implementer

- Should manual header clicks steer direction, or only keyboard
  digits? Keyboard-only is simpler; clicks are already visible without
  a suggestion. Recommend keyboard-only first, clicks leave direction
  alone.
- Should direction survive a config `cabinets:` edit that re-resolves
  untouched cabinets? Recommend no — config edits reset direction for
  that path (same as threshold-latch invalidation).
- Exact `--` segment wording (`–– closes Areas` vs `– – closes Areas`
  vs `-- closes Areas`): use the ASCII `--` in text (matches keys)
  with an en-dash only if the design review prefers it; keep the
  template `–– <verb> <Noun>` either way and cover it by test.

## Recommendation

Approve with the two adjustments called out above: migrate `_` → `-0`
(including the zero/one-extra window design and a one-train `_`
deprecation), give `--` Properties-close priority, and implement the
expansion ladder as direction-memory stepping with the dual-surface
suggestion preview — not as the pure-state rule. Land in three gated
steps with docs and key/e2e tests each time. The result keeps one Vim
prefix, restores `_`, reaches every cabinet state from `--` plus
digits, and tells the user what `--` will do before they commit to it.
