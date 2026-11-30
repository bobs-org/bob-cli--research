# Cabinet keymaps: `-0` for Properties and a bidirectional `--` ladder

> **Research query:** Should the Obsidian Properties cabinet keymap migrate from `_` to
> `-0`, and how should `--` be improved so it always collapses an expanded Properties
> cabinet, keeps its top-down collapse ladder, gains a matching expansion ladder that
> opens the lowest collapsed cabinet first, and makes clear on the first `-` exactly what
> `--` will do? Critique the plan, call out any justified requirement changes, and
> recommend an intuitive, reliable, and beautiful design.

![Infographic summarizing the cabinet keymap proposal: -0 for Properties and a bidirectional -- ladder previewed on the first minus](cabinet_dash_prefix_ladder_infographic.png)

## Bottom line

**Build it — [all five researchers](#about-this-report) independently reached the same
verdict — with three adjustments the feature cannot ship without.**

1. **`-0` is the right key, and the migration is a clear win.** Extras already number
   bottom-up from `1` just above Properties, so `0` completes the numbering instead of
   adding a special case. It frees `_` — a heavily used native Vim motion (first
   non-blank) — on every card note, and `-0` (two unshifted adjacent keys) types more
   easily than `_` (`Shift+-`). No researcher dissented.
2. **But `-0` forces `-` to always arm.** Today `-` acts immediately on most cards
   (toggles the lone extra, or the details fold) and doesn't route at all on day–year
   cards. A first `-` that already acted can never be the prefix of `-0`. This is the
   [first required adjustment](#requirement-adjustments), and it retires the 350 ms
   minus-guard timer.
3. **The requested ladder rule, read literally, oscillates.** "Expand when any cabinet
   is collapsed, collapse when all are expanded" are both pure functions of the current
   state, and the same mixed state occurs on the way up and on the way down. Four of
   five researchers [proved independently](#why-the-literal-ladder-cannot-work) (by
   simulation or by argument) that the rule closes the top cabinet and immediately
   reopens it forever, so the collapse ladder Bryan wants to keep never gets past its
   first step. The ladder must either remember its direction or split across two keys.
   This report recommends **[direction memory](#the-ladder-rule) with a preview that
   makes it visible** (three of five researchers), with gem's stateless two-key split
   documented as the fallback.
4. **The preview is therefore not polish — it is what keeps the hidden direction
   honest.** One pure resolver computes the next action; the first `-` shows it on the
   card (target ring + verb tag) and in the walker footer (`-- open Albums` leads the
   overlay); `--` re-computes and acts only if the plan still matches, else refuses
   with the existing `Cabinets changed — press - again` pattern (see
   [the preview design](#a-preview-that-is-a-promise)).

The lead also confirmed all [three pre-existing bugs](#three-pre-existing-bugs-to-fix-alongside)
gem found on the touched code paths (stale armed-Properties CSS selector, temporal
cards never passing `keyLive`, a workspace-listener leak on every pick cycle); fix them
alongside.

## What exists today

Verified at HEAD `749e4eee`.

In Live Preview Vim normal mode on a card with a mounted Properties foot
(`propertyCardBareKeyGate` in `248m-plugin-schema-double-equals.js`):

| Input | Behavior (file:function) |
| --- | --- |
| `_` | Toggles Properties (`248m` arm table). |
| `-`, 0 extras | Toggles the compact details fold, else falls through to Vim (`240wm:propertyCardCabinetRoute`). Day–year cards have no details fold, so `-` stays Vim's. |
| `-`, 1 extra | Toggles it at once; a 350 ms guard (`propertyCardMinusGuardUntil`) swallows one fast second `-` so the `--` habit fires once. |
| `-`, 2+ extras | Arms the numbered pick; nothing toggles yet. |
| armed digit `1`–`9` | Toggles that extra; disarms. `0` is an out-of-range nudge (`Choose 1–N`) — the slot is empty. |
| armed `-` (`--`) | Closes the highest-numbered open extra, else opens extra `1`; **skips Properties**; disarms. Already re-validates kinds and refuses with `Cabinets changed — press - again`. |
| armed `_` | Toggles Properties; disarms. |
| armed Esc / `q` / Ctrl+`[` | Cancels (`decisions:q-and-ctrl-bracket-mirror-esc`). |
| armed other key | Disarms and passes through. |

Numbering (`240wa:propertyCardCabinetNumbering`) is bottom-up: `number = length −
index`, capped at the bottom nine, with `1` just above Properties — so "collapse from
the top" is "close the highest number", and `0` sits naturally below `1`. The footer
overlay is a flat string (`▤ Cabinets 1 Albums ▸ · 2 Areas ▸ _ Properties esc`) that
`122-walker-footer-host.js` re-parses with a regex hard-coding `_ Properties`; it
shows cabinet *states*, never what `--` will do, and is delayed 150 ms. A test pins
the old contract (`"Properties is outside the -- search"`,
`scripts/test-ledger-tools-cabinets-keys.cjs:293`) and must intentionally change.

gem's audit of all 12 property-card species (confirmed in shape by the lead against
`propertyCardCabinetRoute` / `propertyCardCabinetCanRoute`) shows why the reachability
gap matters: without universal arming, deleting `_` leaves Properties
keyboard-unreachable on 9 of 12 card shapes — day/week/quarter/year (no routing at
all), record/notebook/ref/leaf area-project (`-` folds details), and bank / lone-prose
/ single-catalog cards (`-` toggles the lone extra).

History note (cld): commit `6f0a0751` swapped `-` and `_` only days ago. This request
is the third change to the card key grammar in about a week — one more reason to ship
the final grammar once, completely, rather than in stages.

## Why the literal ladder cannot work

Trace the request's rule on a three-extra card, `C`=closed `O`=open, written top to
bottom (every researcher who simulated it got the same loop):

```text
C C C → C C O → C O O → O O O → C O O → O O O → C O O → …
        open 1   open 2   open 3   close 3  REOPEN 3!
```

After the first collapse there is a collapsed cabinet, so "any collapsed ⇒ expand"
immediately reverses the close. Formally: every interior arrangement is visited by
both the ascending and the descending pass, so no function of the open/closed
bitvector alone can serve both ladders. (cdx exhaustively machine-checked a sweep
model over 1–9 extras — 49,164 transitions — confirming the stateless rule's 2-cycle
and the stateful rule's full reachability.)

grk alone proposed keeping a stateless rule by *embracing* fill-priority
("fill the lowest hole whenever one exists, peel only from full"). The lead rejects
this: it breaks the collapse ladder symmetrically — after one peel from full, the next
`--` refills the hole, so `--` can never close more than the top cabinet. That
contradicts the request's explicit "keep the collapse ladder" requirement.

Two coherent fixes remain:

- **Direction memory on `--`** (cdx, cld, mus): a session-only per-note heading
  (`up`/`down`) that `--` follows, turning around only at full or empty. Closest to
  the request — one key walks both ladders.
- **Stateless two-key split** (gem): `--` collapses only (Properties → top-down),
  `-=`/`-+` expands only (bottom-up). Fully determined by the visible state,
  idempotent at the endpoints, instant reversal at any depth.

**Resolution: direction memory, for three reasons.** First, it is what Bryan asked
for — one `--` that walks both ways — and three of five researchers independently
chose it. Second, gem's split spends `=`/`+` inside the armed pick, but those keys
already carry card meanings (`=` focuses the title/species editor, `+` opens the
Property Editor; the armed handler at `248m:559` deliberately disarms on `=`/`+` so
they pass through) — reusing them adds a mode-dependent meaning to keys with strong
existing muscle memory, which cld also flagged. Third, the real danger of hidden
state — acting unpredictably — is neutralized by
[the preview contract below](#a-preview-that-is-a-promise): the user never needs to
model the direction, they read it. gem's honest costs (the turnaround tax on a
five-cabinet Area, hidden mode in mixed states) are real; the mitigations are
last-move steering (one manual close flips the heading immediately —
[see below](#the-ladder-rule)), direct digits as the escape hatch, and the
always-visible next-action preview. **Fallback:** if the heading still feels
surprising after a week of real use, gem's split is the clean retreat — the entire
grammar, preview, and reliability contract survive unchanged; only the ladder rule and
one extra chord change.

## The recommended design

### Grammar

On every card with a mounted Properties foot (all 12 species), in the same bare-key
gate as today:

| Keys | Action |
| --- | --- |
| `-` | Arms the pick; toggles **nothing**; shows the preview. |
| `-0` | Toggles Properties. |
| `-1` … `-9` | Toggles that cabinet (numbering unchanged: bottom-up from just above Properties). |
| `--` | Takes one ladder step (rule below); disarms. |
| `-` then Esc / `q` / Ctrl+`[` | Cancels; no state change (`decisions:q-and-ctrl-bracket-mirror-esc`). |
| `-` then any other key | Disarms and passes the key through (so `-_` just types Vim's `_`). |
| bare `_` | **Vim's `_` again** (first non-blank), everywhere. |
| bare `0`, `=`, `+` | Unchanged (Vim `0`; species editor; Property Editor). |

Each `--` chord performs exactly one step: four dashes are two steps, deterministic,
with no timing dependence. The 350 ms minus guard is deleted — the `--` habit it
simulated becomes the real command. grk's stay-armed "hydra" (repeated bare `-` after
one arm) was rejected by the other four: it holds digits `0`–`9` captured so a `5j` or
`0` after a step hijacks Vim counts, and it changes what `----` means. It remains a
compatible later extension if full sweeps prove tedious.

Palette/Command-Mode parity: keep `toggle-card-properties` (direct toggle);
`toggle-card-details` keeps running the `-` dispatch (now arming on every card,
including Reading view); add one new command, **Step cabinet ladder**, with `--`'s
logic so the ladder is reachable without Vim.

### The ladder rule

**The `--` ladder rule.** "Rungs" are the numbered extras — including delegated
Schema, Setup, and Outline. On a card with none, the compact details fold is the
single rung (it loses its immediate `-` toggle, so this keeps it keyboard-reachable;
majority position over grk's click-only). On day–year cards there are no rungs at all.

![What does -- do on this card?](ladder-rule.png)

*Figure 1. `--` closes Properties first, without touching the heading. Otherwise it
fills the stack from the bottom and empties it from the top, turning around only at
full or empty; in a mixed state it continues the way the stack last moved — whether
that move came from `--`, a digit, or a click. Converging arrows mean any path reaches
that outcome. (Rendered with mermaid-cli 12.0.0 at 670 × 958 px, 93.2 % fit.)*

cld's one-sentence docs metaphor: **`--` raises or lowers the stack's water level one
drawer at a time, and only reverses at full or empty.**

Spelled out:

1. **Properties open → close Properties.** Never advances or changes the heading.
   `--` never *opens* Properties — `-0` is the opener — so `--` and `-0` agree
   exactly when Properties is open. On a day–year card with Properties closed, `--`
   is a quiet no-op whose preview says so and points at `0` (three researchers; see
   [open question 2](#open-questions-for-bryan) for cld's dissent).
2. **All rungs closed → head up:** open rung `1`.
3. **All rungs open → head down:** close the highest rung.
4. **Mixed → continue the last move's direction** (cld's ADJ-2, echoing Vim's `;`):
   if the last change to the rungs was a close — by `--`, a digit, *or* a click — keep
   closing; if an open, keep opening; with no history, head up. This is what prevents
   `-2` (close Albums) followed by `--` from undoing the close, and it is the
   first-line mitigation for gem's turnaround tax: one manual close flips the heading.

Worked trace on an area card (`1` Prose … `4` Projects, all closed, Properties
closed):

| # | Keys | Preview on the first `-` | Result | Heading |
| --- | --- | --- | --- | --- |
| 1 | `--` | `-- open Prose` | `{1}` | up (no history) |
| 2 | `--` | `-- open Albums` | `{1,2}` | up |
| 3 | `-0` | — | Properties opens | up (outside the ladder) |
| 4 | `--` | `-- close Properties` | Properties closes | up (unchanged) |
| 5 | `--` | `-- open Notebooks` | `{1,2,3}` | up |
| 6 | `-2` | — | `{1,3}` | **down** (you closed something) |
| 7 | `--` | `-- close Notebooks` | `{1}` | down |
| 8 | `--` | `-- close Prose` | `{}` | down → turns |
| 9 | `--` | `-- open Prose` | `{1}` | up |

Read literally, the request would have reopened Albums at step 7.

**Heading storage (consolidated from cld and cdx).** A session-only per-note map,
`{ heading: "up"|"down", seen: Set<kind> }`, living beside the existing session
cabinet state: same path keying, same rename carry-over and delete pruning, never
written to frontmatter, the vault, or a bob spawn
(`decisions:cabinets-absorb-catalogs-at-render-time` is satisfied — this is pure
session view state). On each arm, compare `seen` with the currently open rungs: only
new opens → `up`; only new closes → `down`; both or neither → keep the stored heading;
then refresh `seen`. This one comparison catches digits, header clicks, Outline
reveals, and other panes across all three state owners (content cabinets, fold
registrations, Properties) without wiring hooks into any of them. Properties changes
never steer. A failed toggle never advances the heading. Membership changes (extras
added/removed, config defaults re-resolved) invalidate the memory; the next `--`
derives direction from the arrangement.
[The heading-observation flowchart](#figure-heading-observation) maps every arm
outcome: changed membership invalidates memory, only new opens steer up, only new
closes steer down, and both or neither keep the heading.

<div id="figure-heading-observation">

```mermaid
---
title: "Proposed: how do changes steer the heading?"
accTitle: "Cabinet heading observation and invalidation"
accDescr: "Changed rung membership invalidates memory. Otherwise newly opened rungs steer up, newly closed rungs steer down, and both or neither keep the stored heading. Properties changes never steer."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 180
---
flowchart TD
  ARM["`**On each arm**<br/>Observe rungs, excluding Properties`"]
  MEMBERS{{"`**Rung membership changed?**`"}}
  RESET["`**Invalidate memory**<br/>Next -- uses arrangement`"]
  DIFF{{"`**Open-state changes since observation?**`"}}
  UP["`**Head up**<br/>Only new opens`"]
  DOWN["`**Head down**<br/>Only new closes`"]
  KEEP["`**Keep heading**<br/>Both or neither`"]
  ARM -.->|Check membership| MEMBERS
  MEMBERS -.->|Yes| RESET
  MEMBERS -.->|No| DIFF
  DIFF -.->|Only opens| UP
  DIFF -.->|Only closes| DOWN
  DIFF -.->|Both or neither| KEEP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ARM focus
  class MEMBERS,DIFF decision
  class RESET,UP,DOWN,KEEP outcome
  class ARM,MEMBERS,DIFF,RESET,UP,DOWN,KEEP proposed
```

_Observed opens steer up, closes steer down, and membership changes invalidate memory; Properties never steers._

</div>

### A preview that is a promise

**The first `-`.** This is the heart of the request, and the researchers converged on
the same architecture: **hint on the object, crib in the footer, one resolver for
both.**

**The resolver.** One pure function computes the next `--` action from a validated
snapshot (semantic kinds, open states, heading): `{ kind, action: "open"|"close",
heading, reason }`. The preview renders it; the `--` handler re-computes it at
execution and acts **only if it matches what was shown** — otherwise it consumes the
key, disarms, and shows the existing `Cabinets changed — press - again` notice. No
mismatched preview ever executes; nothing is silently retargeted. This extends the
staleness guard the code already has.
[The preview-promise sequence diagram](#figure-preview-promise) follows both minus
presses through the resolver, showing where a matching recomputed plan executes and
where a changed one is refused with the change notice.

<div id="figure-preview-promise">

```mermaid
---
title: "Proposed: act as previewed"
accTitle: "Cabinet preview and execution agreement"
accDescr: "The first minus shows a plan. The second minus recomputes it. A match executes the shown action; a mismatch disarms and asks the user to press minus again."
config:
  sequence:
    actorMargin: 18
    diagramMarginX: 12
    diagramMarginY: 12
    messageMargin: 20
    mirrorActors: false
    width: 120
    wrap: true
---
sequenceDiagram
  autonumber
  participant U as User
  participant H as Cabinet pick
  participant R as Pure resolver
  participant P as Card + footer
  U->>H: First minus: arm
  H->>R: Plan from validated snapshot
  R-->>H: Next action
  H-->>P: Show promised action
  U->>H: Second minus: step
  H->>R: Recompute from current snapshot
  R-->>H: Current plan
  alt Plan matches preview
    H-->>H: Execute shown action and disarm
  else Plan differs
    H-->>H: Consume key and disarm
    H-->>U: Cabinets changed —<br/>press - again
  end
```

_Recomputed plans execute only when they match the preview; a mismatch disarms the pick and asks the user to retry._

</div>

**Surface 1 — on the card, at 0 ms** (on-card paint is already synchronous):

- Every cabinet keycap lights its digit: `0` on Properties (replacing `_`), `1`–`N`
  on extras — including `-1` on one-extra cards and `0` alone on Properties-only
  cards (an empty extras list is now a valid armed state).
- The `--` target's drawer front gets a quiet accent treatment (dashed ring on a
  closed target, accent stripe on an open one — shape as well as color) plus a small
  verb tag beside its digit: a `-` keycap and the word **`open`** or **`close`**.
- **Honest chevrons** (unanimous): `▸`/`▾` always show *current* state; plain words
  carry the upcoming action. Never animate a chevron into its future state. (cld's
  45° "anticipation lean" is deferred as optional polish for exactly this reason.)
- No layout shift, no focus move, no scroll at arm time; execution may minimally
  reveal the changed header (`block: "nearest"`, the existing behavior).

**Surface 2 — the walker footer**, keeping the 150 ms anti-flash delay when the stack
is visible, but pushing at **0 ms when the card is scrolled off-screen** (gem's A4 —
today an off-screen `-` gives zero feedback anywhere for 150 ms; the resolver runs
synchronously either way, so a fast `--` before paint still acts correctly):

```text
▤ Cabinets   -- open Albums   0 Properties ▸ · 1 Prose ▾ · ⟨2 Albums ▸⟩ · 3 Notebooks ▸   esc
```

- The overlay **leads with the action sentence** — ASCII `--`, a verb, the noun —
  and it never truncates or sheds. Chips follow in ladder order (bottom-to-top,
  `0 Properties` first, visually separated), each with its digit and current-state
  glyph; the target chip carries the same dashed emphasis. Open chips filled, closed
  chips outlined: the row doubles as a level gauge (cld).
- On a card with no ladder action (day–year, everything closed): `No other cabinets —
  press 0 to open Properties` (cdx's copy), so the no-op teaches instead of
  surprising.
- Replace the regex round-trip in `122-walker-footer-host.js` with a typed payload
  `{ label, next: {key, verb, noun}, chips: [{key, noun, state, target}], cancel }`,
  keeping a plain-text rendering for `aria-label` and the status-bar-hidden fallback
  strip. The regex hard-codes `_ Properties` and breaks under this change anyway
  (unanimous).
- Shed order at narrow widths: `esc` first, then chip nouns ellipsize; keycaps,
  state glyphs, and the lead sentence never clip. `q` stays off the hint row
  (`decisions:q-and-ctrl-bracket-mirror-esc`).
- `aria-live` (polite): `Cabinets. Press minus to open Albums. 0 Properties, closed.
  1 Prose, open. … Escape to cancel.` — no focus move, no duplicate announcements.
- Reduced motion: no transitions, cues still appear. Forced colors: outline the
  target with `Highlight`, let the words carry the meaning. Rest-state hover keycaps
  become `-0` / `-1`…`-N` with matching tooltips — a quiet second teacher for the
  migration.

Rejected preview vehicles (consistent across reports): toasts/Notices on arm (wrong
distance, noisy), a which-key popup (duplicates the footer overlay), rewriting the
header noun (destroys the closed-header summary the docs require), chevron-only cues
(reduced-motion and reversal hazards), ghost-tray peeks and translucent previews
(layout shift, early body mounts), always-on markers (clutter on a calm card).

### The underscore migration

**The `_` migration.** Remove the `_` arm from `248m` entirely; `_` is Vim's again on
every note immediately. **No permanent alias** — three ways to toggle Properties is how
the last swap got muddy, and an alias never frees the key. For one transition period,
the first bare `_` per session on a mounted card may show a non-swallowing footer hint
— `Properties moved to -0` — that costs nothing, still moves the cursor, and is removed
later with a follow-up bead (cld's ADJ-5; preferred over mus's swallowing
deprecation-alias release because it never delays the real migration).

## Requirement adjustments

Clearly called out:

| # | Adjustment | Why | Standing |
| --- | --- | --- | --- |
| **A1** | `-` always arms on every card with a mounted Properties foot; one-extra and details-fold cards move their action from `-` to `--`/`-1`; the 350 ms minus guard is deleted; day–year cards gain the prefix (losing Vim's bare `-` there, gaining `_` back). | `-0` is otherwise unreachable on 9 of 12 species, and timing-window alternatives (mus) keep outcomes dependent on typing speed. | **Required by `-0`.** Unanimous minus mus. |
| **A2** | `--` remembers its heading (session-only, per note) and follows the last move, turning only at full/empty. | The literal stateless rule oscillates (proved independently four times). | **Required** for a one-key bidirectional ladder. gem's `--`/`-=` split is the documented fallback. |
| **A3** | The preview is a promise: one resolver for preview and execution; mismatch refuses rather than retargets. | Hidden direction is only acceptable if the next action is always visible and never lies. | Required with A2. Unanimous. |
| **A4** | `--` never opens Properties; on a fully closed Properties-only card it is a no-op whose preview points at `0`. | Keeps one invariant across all species; `-0` is the opener. | Majority (cdx, grk, gem) over cld's "toggle Properties as the single rung". See open question 2. |
| **A5** | The details fold is the single rung on 0-extra cards that have one. | `-` no longer toggles it immediately (A1); this keeps it keyboard-reachable. | Majority over grk's click-only. |
| **A6** | Footer overlay gets a typed payload; the footer gains a never-shed action sentence; 0 ms push when the stack is off-screen. | The regex breaks anyway; the off-screen blind spot defeats the preview requirement. | Engineering + gem's A4. |
| **A7** | No new decision record. Update `glossary:cabinet` (and the card strands that spell out `_`/`--`) via `/sase_memory_write`, plus the docs pages. | The decisions web descriptor explicitly excludes keymaps ("a record is not a … command contract, or keymap — those live in docs/"). cld's proposed record conflicts with the web's scope; grk is right. | Lead-resolved against the web descriptor. |

## Alternatives considered and rejected

| Alternative | Why not |
| --- | --- |
| Literal stateless rule (as requested) | Oscillates at the top; collapse ladder unreachable (proved four ways). |
| grk's stateless fill-then-peel | Keeps expansion but symmetrically breaks collapse: one peel from full, then `--` refills the hole. Contradicts the request's kept requirement. |
| gem's `--`/`-=` split (stateless LIFO pair) | Strongest alternative; kept as the fallback. Costs: diverges from the one-key request, spends `=`/`+` which already mean species editor / Property Editor on cards, second chord to learn. |
| Stay-armed hydra (grk) | Captured digits hijack Vim counts after a step; changes what `----` means; invisible mode. Compatible later extension at most. |
| mus's 350 ms second-key window on 0–1-extra cards | Preserves one-key toggles but keeps outcomes timing-dependent — the exact unreliability this redesign removes. |
| Keep `_` as a permanent alias | Never frees the Vim motion; three Properties keys is how the last swap got muddy. |
| Properties as rung `0` *inside* the ladder | `--` would open Properties on the way up and close it last — the opposite of "always collapse it first". |
| Toggle-all / timers / viewport heuristics | Remove gradual control, or add variables the user cannot inspect. |

## Three pre-existing bugs to fix alongside

gem found these during its audit; the lead independently confirmed all three at HEAD
`749e4eee`. They sit directly on the touched paths:

1. **Stale armed-Properties CSS selector.** `styles.css` still styles
   `.bob-cabinet-keycap[data-cabinet-rest-key="-"]` in the armed block, but
   `6f0a0751` changed Properties' rest key to `_` (`240wk:301`), so the selector
   matches nothing and every armed keycap wears the same filled pill. The redesign
   replaces this styling anyway; drive it from semantic attributes.
2. **Temporal cards never pass `keyLive`.** `296da-plugin-intention-card-foot.js`
   builds foot specs without `keyLive`, so day–year Properties never shows a hover
   keycap. Must be fixed for those cards to teach `-0`.
3. **Workspace-listener leak per pick cycle.** `240wm:398–415` registers three
   workspace listeners per arm but tears them down via
   `workspace.off(name, _workspaceHandlers?.[name])` where `_workspaceHandlers` is
   always empty — the real handlers are never removed. Replace with
   `workspace.offref(ref)`.

## Implementation sketch

In `bob-plugins`, `plugins/bob-ledger-tools`: edit `src/` fragments, `npm run build`,
never hand-edit `main.js`; deploy with `bob plugins sync`.

| Surface | Change |
| --- | --- |
| `240wm-plugin-cabinet-pick.js` | Always arm (0/1/2+ extras and Properties-only); pure `ladderPlan(collected, memory)` resolver (the unit-test target); per-path heading map with `observe`/`record`; armed `0` → Properties; armed `-` runs the plan and checks it against the preview; `_` arm removed (falls through); viewport-aware overlay push; `offref` leak fix. |
| `240wa` / `240wd` | Snapshot/numbering expose `{ kind: "properties", number: 0 }`; canonical order unchanged. |
| `240wk-plugin-cabinet-chrome.js` | Paint `0` on Properties; target ring + `data-cabinet-next="open"|"close"` + verb tag; rest keys `-0`/`-1`…`-N`; armed state valid with zero extras; delete the stale selector's styling path. |
| `248m-plugin-schema-double-equals.js` | Drop the `_` arm and the minus guard; optional one-time `_` hint; register the **Step cabinet ladder** command. |
| `122-walker-footer-host.js` | Typed overlay payload replacing the regex; lead action sentence; shed rules; `aria` text. |
| `296da-plugin-intention-card-foot.js` | Pass `keyLive` so temporal cards show `-0` on hover. |
| `styles.css` | Target ring/stripe + verb tag, footer chip and lead styles, reduced-motion, forced-colors, narrow-container rules; remove the stale selector. |
| Card DOM tooltips (`241x`, `242j`, `248b`, `249c`, `249h`, `249m`, `249r`, `240s`) | `(_)` → `(-0)`; details tooltips `(-)` → `(--)`. |

**Tests.** Rewrite `scripts/test-ledger-tools-cabinets-keys.cjs` (the
`Properties is outside the -- search` case reverses; always-arm; `0`; full up/down
cycles for N = 1, 2, 5; Properties interrupts in both directions; digit/click flipping
the heading; plan-mismatch refusal; `--` details fallback; day-card no-op; bare `_`
passthrough; four dashes = exactly two steps; key-repeat swallowed), plus
`…-schema-double-equals`, `…-cabinets-chrome`, `…-walker-footer`, the footer preview
templates, and one live arm → preview → `--` check per card family in
`obsidian-cabinets-e2e`. Then `npm run build:check`, `npm test`,
`npm run docs:check`, the real-Obsidian e2e gate, and `bob plugins sync`.

**Docs and memory.** `docs/cabinets.md` ("The `-` pick and the `--` ladder", with the
water-level explanation and Figure 1), plus every card page that documents `_` or
`-` (`area-and-project-cards`, `record-card`, `ref-card`, `intention-card`,
`notebook-card`, `prose-card`, `albums`, `bank`, `property-editor`,
`bob-ledger-tools`, `bob-navigation-hotkeys`, `develop/architecture`,
`develop/validation`). Update `glossary:cabinet` and the card strands that spell out
the old keys through `/sase_memory_write` (A7 — no decision record).

**Ship it as one release.** cld's argument is decisive: the hidden heading must never
ship without its preview, and a staged rollout (mus's three landings) would put the
vault through two more intermediate grammars in a week that has already seen two.
One medium plan; grammar + ladder + preview land together, with the three bug fixes.

## Open questions for Bryan

1. **Day–year cards trade Vim's bare `-` for the prefix** (and get `_` back). You use
   daily notes the most — does anything there rely on bare `-` (it duplicates `k` +
   `_`)? All researchers judged the trade neutral-to-positive.
2. **`--` on a fully closed day–year card: quiet no-op with a teaching preview
   (recommended, A4) or toggle Properties as cld proposed?** cld's counterargument —
   "a key that does nothing is a key you stop trusting" — has merit on your
   most-visited notes; the recommendation prefers the single invariant since the
   preview explains the no-op and `-0` is two keys away.
3. **One-extra cards (Bank Setup, Prose Outline) move from `-` to `--`/`-1`.** Your
   hands likely already type `--` there — the minus guard exists precisely because of
   that habit — but please confirm.
4. **Is the one-time, non-swallowing `_` hint wanted**, or should `_` go back to Vim
   with no transition aid at all?
5. **If the remembered heading ever feels wrong in practice**, the agreed retreat is
   gem's stateless split (`--` collapse-only, `-=` expand) — accepting the `=`/`+`
   mode-meaning cost — rather than adding timers or smarter heuristics. Timing
   windows, inactivity resets, and viewport-based guessing were rejected unanimously.

## About this report

**Consolidated report.** Five independent researchers (`cdx`, `cld`, `grk`, `mus`,
`gem`) studied the request; this report merges their findings with the lead's own
verification pass. Date: 2026-11-30. Code claims were re-verified by the lead against
`bob-plugins` HEAD `749e4eee` (two commits past the `34945683` tree most researchers
examined; neither intervening commit touches cabinets). Governing records read through
the audited memory interface: `decisions:cabinets-absorb-catalogs-at-render-time`,
`decisions:q-and-ctrl-bracket-mirror-esc`, and the decisions roster; vocabulary from
`glossary:cabinet`.

> **Request.** Migrate the `_` Properties keymap to `-0`. Make `--` always collapse an
> open Properties cabinet. Keep `--`'s top-down collapse ladder and add a bottom-up
> expansion ladder on the same key. Make the first `-` show exactly what `--` will do.
> Lead the design: intuitive, reliable, beautiful. Critique the plan and call out any
> justified requirement changes.

### Provenance

All five reports agreed on: migrate to `-0`, Properties-first collapse on `--`,
always-arm (except mus), the oscillation critique (except grk), preview on both the
card and the footer, structured footer payload, semantic-kind snapshots with
re-validation before acting, session-only state, and no vault writes or bob spawns.

- **cdx** — exhaustive sweep-model verification (49k transitions); the "preview says
  the remaining key" copy rule; honest-chevron and no-scroll-at-arm rules; the
  requirement-conflict framing adopted here. Ran the existing key/chrome tests (63
  pass at `34945683`).
- **cld** — last-move steering (ADJ-2), the single-rung fallback family, the
  water-level metaphor, the one-release argument, Figure 1's basis, the `_` hint.
  Its decision-record proposal was overruled by the web descriptor (A7).
- **grk** — the footer-leads-with-the-action layout, 0 ms off-screen reasoning
  precedent (Ctrl+W), the correct call on decision-record scope. Its fill-then-peel
  ladder and stay-armed hydra were rejected.
- **mus** — the suggestion-segment wording, direction-steering via manual toggles,
  the sharpest statement of the `-0` ergonomics case. Its timing-window compromise
  and staged rollout were rejected.
- **gem** — the 12-species audit and the 9-of-12 reachability gap, the three
  confirmed pre-existing bugs, viewport-aware overlay timing (A4), the strongest
  honest critique of direction memory and the canonical fallback design.
- **Lead** — re-verified the contested code claims and all three bugs at HEAD
  `749e4eee`; confirmed `=`/`+` already disarm-and-pass-through while armed
  (`248m:559`), weighing against gem's chord; resolved the decision-record question
  against the decisions web descriptor; resolved ladder semantics, armed lifecycle,
  overlay timing, and the `_` migration as above.
