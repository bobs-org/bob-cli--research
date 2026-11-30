---
title: "Cabinets: migrate `_` to `-0`, and make `--` a fill-then-peel hydra"
author: research.6x.grk
date: 2026-11-30
status: independent-swarm-report
topic: property-card-cabinet-keymaps
related:
  - decisions:cabinets-absorb-catalogs-at-render-time
  - decisions:q-and-ctrl-bracket-mirror-esc
  - decisions:decision-rules-are-read-at-planning-time
  - glossary:cabinet
  - glossary:property-card
  - glossary:command-mode
  - plan:202611/swap_cabinet_keymaps.md
  - research:202611/property_card_cabinets/property_card_cabinets__grk.md
  - research:202611/obsidian_ctrl_w_numbered_tab_jump/obsidian_ctrl_w_numbered_tab_jump__grk.md
  - docs/cabinets.md
figures:
  - target-rule
  - ladder-compare
  - first-minus-hud
---

# Cabinets: migrate `_` to `-0`, and make `--` a fill-then-peel hydra

> **Research query.** Migrate the `_` Properties keymap to `-0`. When Properties is
> expanded, `--` should always collapse it. When any extra cabinet is collapsed, `--`
> should expand extras one at a time from the floor; when every extra is expanded, `--`
> should keep peeling from the top. The first `-` must make the `--` target obvious.
> Lead the design so it is intuitive, reliable, and beautiful. Critique the plan. Call
> out justified requirement changes. End with a recommended solution.
>
> Independent swarm report from researcher `grk`. I did not read peer reports from this
> swarm.

**Baselines.** Live bob-plugins cabinet pick in
`plugins/bob-ledger-tools/src/240wm-plugin-cabinet-pick.js`, numbering in `240wa`,
chrome in `240wk`, key routing in `248m-plugin-schema-double-equals.js`, walker-footer
overlay parser in `122-walker-footer-host.js`, unit tests in
`scripts/test-ledger-tools-cabinets-keys.cjs`, reference `docs/cabinets.md`. The swap
plan `plan:202611/swap_cabinet_keymaps.md` has already landed: `_` toggles Properties,
`-` arms extras, `--` peels the highest open extra or opens cabinet `1`, and Properties
is outside that search. Governing records:
`decisions:cabinets-absorb-catalogs-at-render-time` (session-only view state, no vault
write, no bob spawn) and `decisions:q-and-ctrl-bracket-mirror-esc` (`q` is a close alias,
never a hint badge). Keymaps themselves are out of scope for decision records.

**Figures.** Mermaid CLI `@mermaid-js/mermaid-cli@12.0.0`. Target-rule SVG 795.5 × 736 px,
fit 82.1%. Ladder-compare SVG 580.9 × 313 px, fit 100.0%. First-minus HUD SVG 713.1 × 254 px,
fit 91.5%.

## Bottom line

**Build it, as a hydra on the existing `-` pick — with six required adjustments.** The
request is the right family: put Properties on the numbered floor as `0`, teach `--` a
symmetric fill-then-peel ladder, and make the first `-` say what the second `-` will do.
The live pick already has the chrome (on-card keycaps, walker-footer overlay, snapshot
kinds, Esc/`q`/Ctrl+`[` cancel). The work is a target function, a next-ring paint, and
the courage to arm every card.

The request as written would misfire in three places the current code still encodes:

1. **`-0` is impossible unless `-` always arms.** Today one extra toggles at once, zero
   extras fall through to the compact details fold, and a 350 ms minus guard swallows the
   second `-`. A first `-` that already acted cannot be the prefix of `-0`.
2. **`--` that disarms after one step is a chord, not a ladder.** Walking five extras is
   ten keystrokes (`- -` × 5). A ladder wants one arm, then repeated `-`, with the next
   target re-painted each time.
3. **The first `-` never names `--`.** Digits light up. `_ Properties` sits in the
   footer. The `--` target is invisible until you press it. That is the honesty hole.

**Recommended design, in one sentence:** the first `-` enters a stay-armed cabinet hydra
that paints digits `0`–`N` at 0 ms, paints `--` on the next cabinet, and leads the
walker footer with `-- close Properties` or `-- open Prose`; a second `-` runs the
Properties-first fill-then-peel rule without disarming; `-0` toggles Properties; `_`
returns to Vim.

## Verdict: good idea

This is a good idea. I would take this approach, with the adjustments below. I would not
solve it with a which-key popup, a toast, a second prefix key, or by keeping `_` as an
alias.

1. **The `-` family is already one prefix.** `docs/cabinets.md` numbers extras from the
   floor up, so the bottom extra is `1` and the top extra is the largest digit. Properties
   is the floor under `1`. `0` is the number that slot has been waiting for. Digit `0`
   today is an out-of-range nudge (`Choose 1–N` in `240wm`); the slot is empty.
2. **`--` today is only half a ladder.** With extras 1 and 3 open it peels 3. It cannot
   fill hole 2. The request's fill-from-the-floor rule is the missing reverse of the peel
   that already shipped, and it restores a simple invariant: `--` grows a bottom-aligned
   open band, then shrinks it from the ceiling.
3. **The honesty problem is real and already solved elsewhere in Bob.** Ctrl+W paints
   tab numerals at arm, 0 ms, on the object you will pick
   (`research:202611/obsidian_ctrl_w_numbered_tab_jump`, `docs/window-keys.md`). The
   cabinet pick already paints digits on heads. It does not paint the `--` target. That
   is a one-attribute hole, not a new surface.
4. **`_` is the leftover.** The swap plan taught `_` = Properties a few weeks ago.
   Migrating it again has a muscle-memory cost. The payoff is a single prefix (`-`) and
   Vim's `_` (first non-blank) restored. That trade is worth it if the overlay shows `0`
   the first time `-` is pressed.

`decisions:cabinets-absorb-catalogs-at-render-time` is happy: none of this writes the
vault or spawns bob. `decisions:q-and-ctrl-bracket-mirror-esc` is happy: cancel keys stay
Esc / `q` / Ctrl+`[`, and `q` stays off the hint row.

## Critique of the stated plan

The request is four sentences:

1. Move `_` to `-0`.
2. When Properties is open, `--` always closes it, the way `-0` would.
3. `--` already peels extras from the top when they are all open; when any extra is
   closed, expand from the lowest closed extra.
4. Make the first `-` say what `--` will do.

Those are the right *family*. Four implied solutions inside them need a push.

**`-0` without always-arm is a broken chord.** `propertyCardCabinetRoute` in `240wm`
toggles one extra immediately and sends zero extras to `propertyCardToggleDetails`.
`248m` then sets `propertyCardMinusGuardUntil` for 350 ms so a fast `--` on those cards
is swallowed. After that first `-`, `0` is Vim "beginning of line". Properties never
sees it. The only way `-0` exists is: first `-` arms, even on a record card that has
only Properties, even on a bank card that has only Setup.

**`--` that disarms is a hide key, not a ladder.** `propertyCardCabinetPickOnCaptureKey`
disarms before `propertyCardCabinetPickToggleKind`. The overlay pops. The next step
needs another `-` to re-arm. Five extras, fill then peel, is twenty `-` presses if you
count the re-arms. Stay armed until Esc / `q` / Ctrl+`[` / some other key / blur /
mousedown, the way a hydra or the Ctrl+W prefix stays armed through digits.

**"Always collapse Properties" is right, and it is an interrupt, not a ladder member.**
The swap plan asked this and chose *skip*: `--` never counted Properties, and with only
Properties open it opened cabinet `1` (`plan:202611/swap_cabinet_keymaps.md`,
`double_dash_properties = skip`; pinned by
`scripts/test-ledger-tools-cabinets-keys.cjs`, "Properties is outside the -- search").
Reopening that choice is justified. Properties is the foot. `--` should wipe mud off the
shoes before it walks extras. `--` should never *open* Properties: that stays `-0`. So
`--` and `-0` agree when Properties is open (both close it) and disagree when it is
closed (`-0` opens, `--` walks extras). That is a cleaner story than putting Properties
on the extras counter, which would open it on the way up and close it last on the way
down — the opposite of "always collapse it".

**The preview belongs on the cabinet, with a verb in the footer.** A toast is the wrong
distance. A which-key popup duplicates the walker-footer overlay the pick already
pushes. Vim `showcmd` is too small. Rewriting the header noun as "will close" truncates
the summary the closed header is required to keep (`docs/cabinets.md` Defaults). The Bob
pattern is: hint on the object, crib in the footer. Paint `--` on the next head's
keycap, ring that front, and lead the overlay with `-- close Projects ▾`.

**Config defaults change the first `--`.** `cabinets.notebooks: { open_up_to: 5 }` can
leave Notebooks open and Prose closed. Today `--` peels Notebooks (the open thing you
see). Under the new rule `--` opens Prose (the lowest closed extra). That is the cost of
fill-from-the-floor. The preview is the mitigation: the first `-` says `-- open Prose`,
so the "surprise" is named before the second press.

I would not take a different *family*. I would not split expand and collapse onto two
keys, I would not keep `_`, and I would not put Properties at digit `0` of the `--`
ladder itself.

## What the keymap actually does today

Verified against `240wm`, `240wa`, `240wk`, `248m`, `122`, `docs/cabinets.md`, and
`scripts/test-ledger-tools-cabinets-keys.cjs`.

Live Preview Vim normal mode, mounted property card, empty key buffer, no count or
register (`propertyCardBareKeyGate` in `248m`):

| Input | Live behavior |
| --- | --- |
| `_` | Toggle Properties (`properties-toggle` arm). |
| `-`, no extras | Toggle the compact details fold, else Vim `-`. |
| `-`, one extra | Toggle it at once. A 350 ms guard swallows one fast second `-`. |
| `-`, two or more extras | Arm the pick. Nothing toggles yet. |
| armed, digit `1`–`9` | Toggle that extra. Disarm. Out-of-range (including `0`) nudges `Choose 1–N`. |
| armed, `-` (`--`) | Close the highest-numbered *open extra*, else open extra `1`. Properties is skipped even when it is the only open cabinet. Disarm. |
| armed, `_` | Toggle Properties. Disarm. |
| armed, Esc / `q` / Ctrl+`[` | Cancel. |
| armed, any other key | Disarm and pass through. |

Numbering (`propertyCardCabinetNumbering` in `240wa`) orders extras by rank and assigns
`number = length - index`, so **higher number is higher on screen**, and **`1` sits just
above Properties**. Area cards number Areas=5 … Prose=1 when all five extras mount. The
footer sorts chips bottom-up: `1 Albums ▾ · 2 Areas ▸ · _ Properties · esc`. On-card
keycaps light the digits. Properties' armed keycap is `_`. Rest keys on extras are `-`
or `-<n>`. Overlay paint is delayed 150 ms so a lightning `--` does not flash the
footer.

The compact details fold (`data-card-fold-role="details"` in `240s`) is still the zero-extra
fallback. Original cabinets research kept that chevron compact and clickable; catalogs
became cabinets. Period cards have no details fold. Record, notebook, leaf-project, and
ref cards are Properties-only cabinets plus, on some species, that compact chevron.

Painting, toggling, arming, and cancelling still never write the vault or spawn bob.

## The `--` ladder

Give `--` one function, `propertyCardCabinetPickDashTarget(collected)`, that returns
`{ kind, action }` or null.

![Which cabinet does a second minus act on?](target-rule.png)

_Properties-open is an interrupt that closes the foot. Then `--` fills extras from the floor. Then it peels them from the ceiling. A properties-only card whose foot is already closed is a quiet no-op._

Rendered size: 795.5 × 736 px; fit scale: 82.1%. Mermaid CLI 12.0.0.

Worked on an area card numbered `5 Areas / 4 Projects / 3 Notebooks / 2 Albums / 1 Prose / 0 Properties`:

| State | `--` does | Why |
| --- | --- | --- |
| Properties open, anything else | Close Properties | Interrupt, same as `-0` on an open foot |
| All extras closed, Properties closed | Open Prose (`1`) | Lowest closed extra |
| Prose open, rest closed | Open Albums (`2`) | Grow the bottom-aligned band |
| 1 and 3 open, 2 closed | Open Albums (`2`) | Fill the hole, then the band is contiguous |
| All extras open | Close Areas (`5`) | Peel from the top |
| 1–4 open, 5 closed | Open Areas (`5`) | Still a closed extra, so fill, not peel |
| All extras closed again | Open Prose (`1`) | The loop |
| Only Properties, and closed | No-op | Vacuous extras; `-0` is how you open the foot |

That mixed-state row is the behavior change.

![What does double-dash do on a mixed stack?](ladder-compare.png)

_Left, the proposal fills hole 2 so a bottom-aligned open band can exist. Right, today peels cabinet 3 and leaves the hole. Digits still toggle any one cabinet; `--` stops being a hide key and becomes the stack's next step._

Rendered size: 580.9 × 313 px; fit scale: 100.0%. Mermaid CLI 12.0.0.

The invariant `--` is maintaining: extras want to be a contiguous open prefix of length
`k` counted from cabinet `1`. Fill-lowest-closed grows `k` (and repairs holes).
Peel-highest shrinks `k`. Properties sits outside `k`. That is why `--` must never open
Properties and must close it before touching `k`.

Stay armed after `--`. Re-read `propertyCardCabinetsInView`, recompute the next target,
repaint the `--` keycap, rewrite the footer action chip. The 160 ms drawer animation can
run; state flips immediately. Discrete presses, not key-repeat, in v1: `event.repeat` is
already swallowed while armed, and holding `-` through the arming press must not walk.
A later nicety can allow repeat after the first acting `-` with a 160 ms floor; it is
not required to make the ladder feel like a ladder.

Suppress the per-step `X opened` / `X closed` Notice while the overlay is up. Five
notices during a fill is noise. Keep the Notice as the fallback when the overlay cannot
mount, matching today's `propertyCardCabinetPickNudge` path.

Scroll the next target into view on arm and after each `--` (`scrollIntoView({ block:
"nearest" })`, already used after an opening toggle in `propertyCardCabinetPickAfterToggle`).
A `--` whose target is below the fold is a preview that lies.

## Making the first `-` honest

This is the requirement to think hardest about. The first `-` has to answer, before the
second press, **which cabinet** and **open or close**.

I compared eight surfaces against the chrome Bob already owns:

| Surface | Why it loses |
| --- | --- |
| Toast / `Notice` | Window-global, bottom-right, gone in a second. Dual splits. The stack is in the note. |
| New which-key popup | Duplicates the walker-footer overlay the pick already pushes (`122`, `docs/cabinets.md` "The `-` pick"). |
| Vim `showcmd` | Too small, and Obsidian Vim does not give Bob a showcmd of its own. |
| Rewrite the header noun | Truncates the closed-header summary the Defaults section requires. |
| Chevron-only pulse | Reduced-motion has to skip it; open vs close is easy to reverse. |
| Always-on rest keycaps | Fights "zero pixels until the gesture" (Ctrl+W idle numerals are quiet; the pick's keycaps are opacity 0 until hover or arm). |
| Footer chip only | Bryan is looking at the card. The status bar is the crib, not the aim point. |
| **On-card next ring + footer verb** | Hint on the object, crib in the footer. Same family as Ctrl+W numerals and today's digit keycaps. |

Winner: **three paints at 0 ms, no 150 ms overlay delay.**

![What does the first minus paint?](first-minus-hud.png)

_The first minus is the mode switch. Digits name every cabinet, including Properties as 0. The next ring names the double-dash target on the cabinet itself. The footer names the verb so open versus close is not inferred from a chevron._

Rendered size: 713.1 × 254 px; fit scale: 91.5%. Mermaid CLI 12.0.0.

Concretely, after `-` on a card whose Projects extra is the `--` target:

```text
  Areas       ▸   3
  Projects    ▾  --     ← next ring, accent front, keycap reads --
  Notebooks   ▸   1
  Properties  ▸   0

footer:
  ▤  -- close Projects ▾   0 Properties ▸ · 1 Notebooks ▸ · 2 Projects ▾ · 3 Areas ▸   esc
```

Rules for that paint:

- **On-card digits** include Properties as `0`. `propertyCardCabinetPaintPick` today
  writes `_` on Properties; it writes `0` instead. Extras keep `1`–`N`.
- **The next cabinet's keycap reads `--`**, two ASCII hyphens, matching the keys. It
  does not read `--3`. The digit stays in the footer. `data-cabinet-next="true"` on the
  panel; CSS gives that front a stronger accent mix and a 1.5 px inline-start hairline,
  and the keycap the existing picked style plus a hairline. Forced-colors: outline the
  next front. Reduced-motion: no pulse, instant.
- **Footer leads with an action chip** `-- close Projects ▾` (or `-- open Prose ▸`).
  Verb from `action`. Glyph is *current* state, same as the numbered chips, so the verb
  carries the change. Parser in `walkerFooterCabinetOverlayParts` gains an optional
  leading `-- <verb> <noun> <glyph>` group. Class
  `bob-walker-footer-overlay-next`. Font-weight 600.
- **Shed order** keeps the action chip. Today's fit (`walkerFooterOverlayFit`) sheds
  `esc` first, then ellipsizes numbered nouns, and never clips keycaps. Add: never shed
  `--`, the verb, or the action glyph. The action noun may ellipsize last. `q` stays off
  the hint row (`decisions:q-and-ctrl-bracket-mirror-esc`).
- **Announce** becomes `Press - again to close Properties. 0 Properties, 1 Albums, 2
  Areas. Escape to cancel.` Today's announce lists digits only.
- **Drop the 150 ms overlay delay.** It existed so a lightning `--` that disarmed would
  not flash the footer. A stay-armed hydra *wants* the crib at arm. Ctrl+W already paints
  hints at 0 ms. On-card paint is already synchronous (`propertyCardCabinetPaintPick`).
- **Hover rest keys**, when `keyLive`, become `-0` on Properties and `-1`…`-N` on extras.
  That is a second teacher for the migration, and it does not show `--` until the pick
  is armed.

A floating which-key panel would be less beautiful: it is a second legend for a stack
that can legend itself. A toast would be less reliable: it is not on the cabinet. The
next ring fails only if the target is off-screen, which is why `--` and arm both scroll
it nearest.

## Migrating `_` to `-0`

Properties becomes cabinet `0` in the same bottom-up count extras already use.

- Armed `0` toggles Properties through `propertyCardCabinetPickToggleKind(view,
  "properties")`, which already exists.
- Rest key, tooltip, `aria-keyshortcuts`, and the armed keycap all read `0` / `-0` /
  `Toggle properties (-0)`.
- `_` leaves the `248m` arm table. While a pick is armed, `_` disarms and passes
  through, so Vim `_` (first non-blank) works on the next press after Esc, and works
  immediately if the pick was never armed.
- Do **not** keep `_` as an alias. Three ways to toggle Properties (`_`, `-0`, and `--`
  when open) is how the last swap got muddy. One release of overlay-led relearning is
  cheaper than a permanent extra key. Skip a teaching Notice on `_`; the first `-`
  already shows `0 Properties`.

Window-prefix `0` (tab jump) is a different prefix. No collision.

## Justified requirement adjustments

Call these out as changes to the request, not as silent scope.

1. **Always arm.** `-` arms whenever a mounted stack has Properties or any extra. One
   extra arms (`-1` and `--` both toggle it). Properties-only arms (`-0` toggles,
   `--` closes if open). Compact details folds stay clickable and stay out of the pick;
   they are not cabinets (original `property_card_cabinets` research, `240s` role
   `details`). Delete `propertyCardMinusGuardUntil`. Palette / Command Mode
   `toggle-card-details` already runs `propertyCardCabinetRoute`; it becomes "arm the
   cabinet pick" on every card, including Reading view.
2. **Stay armed after `--` and after digits `0`–`N`.** Esc / `q` / Ctrl+`[` / other key
   / blur / mousedown still cancel. `j` after a walk still moves. The hydra is the
   ladder. Digits that stay armed let you mix `-3` then `--` without re-arming.
3. **`--` never opens Properties.** Close-only interrupt when the foot is open. `-0` is
   the opener. Properties-only and already closed: `--` is a no-op (the overlay still
   tells the truth: there is no `--` target, or the action chip is omitted and `0`
   remains).
4. **Drop the 150 ms overlay delay.** Honesty at the first `-` is a 0 ms requirement.
5. **Suppress per-step Notices** while the overlay is showing. Scroll the next target
   nearest.
6. **Retire `_` with no alias.** Restore Vim `_`.
7. **Do not write a decision record.** Keymaps are out of scope for the decisions web
   (`sase/memory/decisions.md`). Cite `cabinets-absorb-catalogs-at-render-time` and
   `q-and-ctrl-bracket-mirror-esc`. Update `glossary:cabinet` and the card strands at
   plan time through `/sase_memory_write`, then `sase memory init` and docs-gen.

The fill-then-peel rule itself stands. I would not soften "any extra closed ⇒ fill" into
"peel if anything is open". That would be today's `--` with extra chrome. The request's
ladder is the feature.

## Rejected alternatives

- **Two keys, one for fill and one for peel.** Burns another letter, splits a loop the
  overlay can name as one next step, and fights the `--` habit that already peels.
- **Properties as extra `0` inside the `--` counter.** Would open Properties on the way
  up and close it last on the way down. Conflicts with "always collapse it".
- **Keep `_` as a silent alias.** Never restores Vim `_`; three Properties keys.
- **Immediate toggle on one extra, arm on two.** Makes `-0` and the `--` preview
  card-shape-dependent. The hydra is simpler if every mounted stack arms.
- **Key-repeat walks the ladder in v1.** The arming press repeats. Discrete `--` is
  enough once stay-armed.
- **Which-key popup / toast / showcmd / noun rewrite.** Covered above.
- **A new decision record for the keys.** The web's own descriptor says keymaps live in
  docs.

## Implementation sketch

All of this is bob-plugins `plugins/bob-ledger-tools/src/`, then bob-cli glossary
strands. `docs/reference/plugins/*` is a mount of bob-plugins `docs/`.

| File | Change |
| --- | --- |
| `240wa-plugin-cabinet-model.js` | Numbering grows `{ kind: "properties", number: 0 }` alongside extras. |
| `240wd-plugin-cabinet-view.js` | `propertyCardCabinetsInView` exposes Properties with `number: 0` so the pick snapshot is one list. |
| `240wm-plugin-cabinet-pick.js` | Always arm; `DashTarget`; stay armed; footer action chip; announce; 0 ms overlay; scroll next; no Notice while overlay lives. |
| `240wk-plugin-cabinet-chrome.js` | Paint `0`; paint `--` + `data-cabinet-next`; rest keys `-0` / `-n`. |
| `248m-plugin-schema-double-equals.js` | Drop `_` arm and minus guard; `-` still early-returns while armed. |
| `122-walker-footer-host.js` | Parse the leading `-- verb noun glyph` chip; Properties key `0`. |
| `styles.css` | Next-ring front and keycap; overlay `.bob-walker-footer-overlay-next`; forced-colors outline. |
| `docs/cabinets.md` plus the card pages | Rewrite Keys / The `-` pick. |
| Glossary strands | `_` → `-0`, `--` rule, hydra. |

Tests to rewrite, not sprinkle: `test-ledger-tools-cabinets-keys.cjs` (the `--` ignores
Properties case *reverses*; digit `0` starts working; always-arm; stay-armed;
footer/announce), `test-ledger-tools-schema-double-equals.cjs` (minus guard gone, `_`
unbound), `test-ledger-tools-walker-footer.cjs`, `test-ledger-tools-cabinets-chrome.cjs`,
`obsidian-cabinets-e2e.cjs` and its lib, plus the grep for `key: "_"` in e2e senders.
Leave `.acceptance/` history.

Verification: `npm run build:check`, `npm test`, `npm run docs:check`, offline
`test-obsidian-cabinets-e2e.cjs`, then the real-Obsidian cabinets e2e on athena from
`docs/develop/validation.md`. Inspect armed screenshots: Properties keycap `0`, next
keycap `--`, footer leading `-- close …`. `bob plugins sync`. bob-cli `just docs-check`
after glossary regen.

## Recommended solution

Ship **one stay-armed `-` hydra** on the existing pick.

**On the first `-`:** arm whenever the card has a cabinet. At 0 ms, light digits `0`–`N`
on the heads, ring the next cabinet with a `--` keycap, and lead the walker footer with
`-- <open\|close> <Noun> <▸\|▾>`. Esc / `q` / Ctrl+`[` cancel. Other keys disarm and
pass through.

**On `--`:** if Properties is open, close it. Else if any extra is closed, open the
lowest-numbered closed extra. Else close the highest-numbered open extra. Else no-op.
Stay armed and repaint the next ring. Never open Properties.

**On `-0`:** toggle Properties. Stay armed. Rest keys and tooltips say `-0`.

**On `_`:** Vim `_` again.

That is intuitive (one prefix, floor is 0, `--` is "the next step the overlay named"),
reliable (snapshot kinds, re-read before act, scroll the target, no vault writes), and
beautiful (the cabinet that will move is the one that lights up, and the footer says
open versus close in words). The request is a good idea. The six adjustments above are
what keep `-0` and `--` from lying.
