# The `--` Cabinet Ladder and `-0` Properties: Design Research (cld)

> **Request.** Move the Properties-cabinet key from `_` to `-0`. Make `--` always close
> an open Properties cabinet. Keep `--`'s collapse ladder (top first), and add an
> expansion ladder that opens collapsed cabinets one at a time, bottom first. Make it
> obvious, right after the first `-`, what `--` will do. Bryan asked me to lead the
> design: it should be intuitive, reliable, and beautiful. He also asked for a critique,
> any justified changes to the requirements (called out clearly), and a recommended
> solution.

Researcher: `cld` (one of five independent researchers). Date: 2026-11-30.
Sources: the `bob-plugins` checkout at `34945683` (`bob-ledger-tools/src/240w*`,
`248m`, `122`, `styles.css`, `scripts/test-ledger-tools-cabinets-keys.cjs`), the docs
pages `docs/cabinets.md` and the card-family pages, the `glossary:cabinet` and
`glossary:property-card` strands, the decision
`decisions:cabinets-absorb-catalogs-at-render-time`, the decision
`decisions:q-and-ctrl-bracket-mirror-esc`, and the earlier canonical report
`research:202611/property_card_cabinets/property_card_cabinets.md`, whose
decisions A3, A6, and A7 set the current pick.

---

## Bottom line

1. **The idea is good, and `-0` is the right key.** One prefix (`-`) for the whole
   stack, with Properties as rung `0` at the bottom of a numbered ladder, is a cleaner
   grammar than today's split between `_` and `-`. It also gives `_` back to Vim.
2. **As written, the two ladders cancel each other out.** "Expand when anything is
   collapsed" and "collapse when everything is expanded" are both rules about the
   current state, and together they get stuck. Once everything is open, `--`
   alternates forever between closing the top cabinet and reopening it, so the
   collapse ladder Bryan wants to keep never gets past its first step. I simulated
   this (see the trace table below). A ladder that runs both ways must **remember which
   way it is heading**. That is the one adjustment the feature cannot work without.
3. **`-0` has knock-on effects the request doesn't mention.** For `-0` to be
   reliable, `-` has to arm the pick on *every* card. Today, cards with one extra
   cabinet act on the first `-`, and cards with no extras fold their details on it.
   Under the change, those cards move to `--`. Day, week, quarter, and year notes lose
   Vim's `-` motion and get Vim's `_` motion back.
4. **Recommended design: a "bouncing ladder" with a promise-keeping preview.**
   - `--` closes Properties first if it is open.
   - Otherwise it keeps heading in the direction the stack last moved, turning around
     when every cabinet is open or every one is closed.
   - The first `-` previews exactly what `--` will do, on two surfaces timed by one
     clock:
     - At 0 ms, the target cabinet's chevron leans halfway toward its next state.
     - At 150 ms, a dashed accent ring and a `- open` / `- close` keycap appear on
       that cabinet, and the footer leads with the full sentence: `- open Albums`.
   - `--` then does exactly what the preview showed, or refuses with a short message.
     It never does something else.

---

## 1. What exists today

| Piece | Where | Behaviour |
| --- | --- | --- |
| `-` routing | `240wm-plugin-cabinet-pick.js:603` `propertyCardCabinetRoute` | 0 extras → toggles the details fold at once. 1 extra → toggles it at once. 2 or more → arms the pick. |
| Armed `--` | `240wm…:557` | Closes the highest-numbered open extra. If none is open, opens cabinet `1`. Properties is ignored. Disarms after acting. |
| Armed `_` | `240wm…:575` | Toggles Properties. |
| Armed digit | `240wm…:535` | Toggles that cabinet. `0` currently has no target ("Choose 1–N" nudge). |
| Bare `_` | `248m-plugin-schema-double-equals.js:602` | Toggles Properties on any card with a mounted foot. |
| Minus guard | `248m…:498`, `:629` | After an immediate `-` action, swallows one fast second `-` (within 350 ms), so the `--` habit changes state only once. |
| Numbering | `240wa-plugin-cabinet-model.js:56` | Numbers extras bottom-up starting just above Properties, at most 9. |
| Header keycaps | `240wk-plugin-cabinet-chrome.js:206`, `:234`, `:301` | Hidden at rest and shown on hover: extras show `-N`, Properties shows `_`. While armed, digits light up in the accent colour. |
| Footer overlay | `240wm…:77`, `122-walker-footer-host.js:28` | `▤ Cabinets 1 Prose ▸ · 2 Albums ▸ _ Properties esc`. The host **re-parses this text with a regex** that hard-codes `_ Properties`. |
| Overlay delay | `240wm…:30` | 150 ms, so a fast `--` never flashes the footer. |
| State owners | `240wb` (content cabinets), fold registrations (Outline/Schema/Setup/details), `240p` (Properties) | Three separate session-only state owners. |

Which cards have what (from the fold registrations and the DOM builders):

| Card | Extras above Properties | Details fold | Today `-` | Today `_` |
| --- | --- | --- | --- | --- |
| Area or project with 2+ catalogs | Areas…Prose | yes (click-only) | arms pick | Properties |
| Area or project with 1 catalog, Prose card (Outline), Bank (Setup), empty album (Schema) | 1 | — | toggles it at once | Properties |
| Leaf area/project, record, notebook, ref | 0 | yes | folds details at once | Properties |
| Day / week / quarter / year | 0 | **no** | **Vim's `-` motion** | Properties |

The history matters. Yesterday's commit `6f0a0751` ("swap property and cabinet keys")
moved the pick from `_` to `-` and Properties from `-` to `_`. This request would be the
**third change to the card's key grammar in about three days**. I support it, but this
version should be recorded as a decision so the grammar stops changing (§7).

---

## 2. Critique: is this a good idea?

### What is right about it

- **`-0` completes the numbering instead of adding a special case.** Cabinets already
  count up from `1` just above Properties, so Properties is naturally rung `0`. The
  rest keycaps become one family (`-0 -1 -2 -3`). The footer becomes one ordered row,
  left to right matching bottom to top, instead of a chip list plus a separate
  `_ Properties` tail.
- **It frees `_`,** a real Vim motion (first non-blank character), on every card note.
- **One `--` that means "more / less" is a good control.** Today's `--` is half a
  control. From an empty stack it can only ever open cabinet 1, then close it again
  (see the trace below).
- **Closing Properties first is a good rule.** Properties is something you open
  briefly to check or edit a field. It is not reading material. Clearing it first
  matches what people expect from Esc-like keys.

### Flaw 1: the literal rules get stuck (they need hysteresis)

I simulated ten presses of `--` on a four-cabinet area card (Prose = 1, Albums = 2,
Notebooks = 3, Projects = 4), starting with everything closed:

| Rule | Sequence of open sets |
| --- | --- |
| **Today** | `{}` → `{1}` → `{}` → `{1}` → `{}` … (expansion never gets past Prose) |
| **Request, read literally** ("expand if any collapsed, collapse if all expanded") | `{}` → `{1}` → `{1,2}` → `{1,2,3}` → `{1,2,3,4}` → `{1,2,3}` → **`{1,2,3,4}` → `{1,2,3}` → …** (collapse never gets past Projects) |
| **Recommended** (direction is remembered) | `{}` → `{1}` → `{1,2}` → `{1,2,3}` → `{1,2,3,4}` → `{1,2,3}` → `{1,2}` → `{1}` → `{}` → `{1}` → … |

The literal rules get stuck because the state alone cannot tell you which way to go.
The middle state `{1,2}` comes up both on the way up (next step: open 3) and on the
way down (next step: close 2). So any rule that only looks at the current state fails
for some state.

The only way to keep *both* ladders without remembering anything is to have them pass
through different states. For example, a first-in-first-out "conveyor" would collapse
from the bottom, so the down ladder visits `{2,3}` rather than `{1,2}`. Bryan has said
top-first collapse is correct, so that option is out. **The ladder has to remember a
direction.**

Remembered state that the user can't see is exactly what makes a key feel
unpredictable. That is why the preview requirement is not optional polish. It is what
makes the hidden direction visible at the moment it matters (§4.3).

### Flaw 2: `-0` quietly redefines `-` on every card

`-0` only works if the first `-` *waits* for a second key. Today it doesn't on most
cards:

- **Cards with one extra** (Bank, Prose, single-catalog areas, empty albums) toggle on
  the first `-`. `-0` there would toggle the extra and then send `0` to Vim, moving the
  cursor to column 0. That is a silent wrong action, which is the worst kind of
  failure.
- **Cards with a details fold** fold on the first `-`. Same problem.
- **Day through year cards** don't route `-` at all today. `-0` needs `-` to become a
  prefix there, so Vim's `-` motion goes away on daily notes.

So "move `_` to `-0`" really means "**`-` always arms the pick on any card with a
mounted Properties foot**". The cost is small because the old habit is already `--`:
the minus guard exists precisely because the habit on single-action cards is to type
`--`. Under the new grammar, the `--` that the guard currently fakes becomes the real
command, and the guard can be deleted.

### Flaw 3 (minor): the bottom-first expansion order follows the stack, not importance

On an area card, the first `--` opens **Prose**, because it is the lowest cabinet.
Projects is fourth. That is consistent and symmetric: the ladder behaves like a stack,
last opened, first closed. If Bryan finds he always wants Projects first, the fix is
the `cabinets:` defaults or `-4`, not a smarter order. A ladder you can predict beats
one that tries to be clever. I would keep the order as requested.

---

## 3. Requirement adjustments (clearly called out)

| # | Adjustment | Why | Status |
| --- | --- | --- | --- |
| **ADJ-1** | **The ladder remembers which way it is heading.** `--` keeps going in that direction and turns around when every rung is open (head down) or every rung is closed (head up). With no history, it heads up, as requested. | Without this, the literal rules get stuck (Flaw 1). | **Required** |
| **ADJ-2** | **The heading follows your last move, not just the last `--`.** If you close a cabinet with a digit or a click, the next `--` keeps closing. If you open one, it keeps opening. | Without this, `-2` (close Albums) followed by `--` would reopen Albums and undo what you just did. Vim's `;` works the same way: it repeats the last motion in the same direction. | Proposed |
| **ADJ-3** | **`-` always arms the pick on every card with a mounted Properties foot.** One-extra cards and details-fold cards move their action from `-` to `--`. The minus guard is deleted. | `-0` cannot be reliable otherwise (Flaw 2). The `--` habit already exists. | **Required by `-0`** |
| **ADJ-4** | **Define the ladder's "rungs" for every card.** Rungs are the numbered extras. If a card has none, its details fold is the single rung. If it has no details fold either (day through year cards), Properties is the single rung, so `--` toggles Properties there. | `--` then works on every card and is never a dead key. The details fold stays unnumbered, which respects prior decision A6 ("details are not cabinets"). | Proposed |
| **ADJ-5** | **`_` goes back to Vim everywhere.** For one transition period, the first bare `_` per session on a mounted card *also* shows a footer hint, `Properties moved to -0`. The hint does not swallow the key, so the cursor still moves. | Unlearning muscle memory is the real cost of the migration. A hint that doesn't swallow the key costs nothing and is deleted later (with a follow-up bead). | Proposed (optional) |
| **ADJ-6** | **The preview is a promise.** `--` recomputes its plan when it runs, and acts only if the plan matches what was shown. Otherwise it refuses with `Cabinets changed — press - again`, the existing pattern. | "Reliable" means the preview and the action can never disagree. | Proposed |
| **ADJ-7** | **The footer overlay gets a structured payload** instead of text that is re-parsed with a regex. | The regex in `122:28` hard-codes `_ Properties`, so it breaks with this change anyway. The new lead segment and the target highlight need structure. | Engineering |

Nothing else in the request changes. `--` still closes Properties first, the collapse
ladder still runs top first, and the expansion ladder still runs bottom first.

---

## 4. Design

### 4.1 The grammar

In Live Preview Vim normal mode, on any card with a mounted foot (the same bare-key
gate as today):

| Keys | Action |
| --- | --- |
| `-` | Arms the pick and toggles nothing. Shows the preview (§4.3). |
| `-0` | Toggles Properties. |
| `-1` … `-9` | Toggles that cabinet. Numbers are unchanged: bottom-up, starting just above Properties. |
| `--` | Takes one ladder step (§4.2). |
| `-` then Esc / `q` / Ctrl+`[` | Cancels. Unchanged; see `decisions:q-and-ctrl-bracket-mirror-esc`. |
| `-` then any other key | Disarms and passes the key through. Unchanged. `-_` now just passes `_` to Vim. |
| bare `_` | Vim's `_` motion again (plus the one-time hint from ADJ-5). |

The palette and Command Mode commands stay. **Toggle card properties** keeps working.
**Toggle card details** keeps running the `-` dispatch, so you can still arm the pick in
Reading view. I suggest adding one command, **Step cabinet ladder**, with the same
logic as `--`, so the ladder is reachable without Vim.

### 4.2 The ladder rule

```mermaid
---
title: "What does -- do on this card?"
accTitle: "Recommended -- cabinet ladder rule"
accDescr: "Properties closes first; otherwise a full stack collapses from the top, an empty stack expands from the bottom, and a mixed stack keeps heading the way it last moved."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 18
    wrappingWidth: 260
---
flowchart TD
  Q1{{"`**Properties open?**`"}}
  Q2{{"`**Every rung open?**`"}}
  Q3{{"`**Every rung closed?**`"}}
  Q4{{"`**Which way did it last move?**`"}}
  CLOSEP["`**Close Properties**<br/>heading unchanged`"]
  DOWN["`**Heading down**<br/>close the highest open rung`"]
  UP["`**Heading up**<br/>open the lowest closed rung`"]
  Q1 ==>|No| Q2
  Q1 -->|Yes| CLOSEP
  Q2 -->|"Yes: turn around"| DOWN
  Q2 -->|No| Q3
  Q3 -->|"Yes: turn around"| UP
  Q3 -->|"No: mixed"| Q4
  Q4 -->|"closed something"| DOWN
  Q4 -->|"opened something,<br/>or no history"| UP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  class Q1,Q2,Q3,Q4 decision
  class DOWN,UP outcome
  class CLOSEP focus
```

*Figure 1. `--` closes Properties first. Otherwise it fills the stack from the bottom
and empties it from the top, turning around only when every rung is open or every
rung is closed. In between, it keeps going the way the stack last moved. "Rungs" are
the numbered extras; on a card with none, the details fold; on a card with neither,
Properties itself (ADJ-4). (Rendered with mermaid-cli 12.0.0 at 685 × 958 px, 93 %
fit.)*

In one sentence: **`--` raises or lowers the "water level" of the stack, one drawer at
a time, and only reverses at full or empty.** "Water level" is the metaphor to use in
the docs.

**A worked trace on an area card** (1 Prose, 2 Albums, 3 Notebooks, 4 Projects), with
everything closed at the start:

| # | Keys | Preview shown on the first `-` | Result | Heading |
| --- | --- | --- | --- | --- |
| 1 | `--` | open Prose | `{1}` | up (no history) |
| 2 | `--` | open Albums | `{1,2}` | up |
| 3 | `-0` | — | Properties open | up (Properties is outside the ladder) |
| 4 | `--` | **close Properties** | Properties closed | up (unchanged) |
| 5 | `--` | open Notebooks | `{1,2,3}` | up |
| 6 | `-2` | — | `{1,3}` (you closed Albums) | **down** (ADJ-2: your last move was a close) |
| 7 | `--` | close Notebooks | `{1}` | down |
| 8 | `--` | close Prose | `{}` | down, then turns around |
| 9 | `--` | open Prose | `{1}` | up |

Read literally, the request would have **reopened Albums** at step 7, undoing what you
did at step 6.

**How the heading is remembered (session-only, per note).** Store a small memory per
note path: `{ heading: "up" | "down", seen: Set<kind> }`.

- After each successful ladder step, set `heading` to the step's direction and `seen`
  to the set of open rungs.
- On each arm, compare `seen` with the current open rungs. Only new opens → `up`. Only
  new closes → `down`. Both or neither → keep the stored heading. Then refresh `seen`.
- A digit toggled inside the pick sets the heading directly.

This comparison catches clicks, digits, Outline reveals, and heading-link reveals from
every state owner (content cabinets, fold registrations, Properties), without wiring
hooks into all three.

- Properties changes never affect the heading.
- Keys are semantic kinds, never numbers.
- The memory moves and is released through the existing `propertyCardCabinetRenamePath`
  / `ReleasePath` hooks.
- It is never written to frontmatter or the vault, and never spawns bob, consistent
  with "open or closed is session-only view state" in `glossary:cabinet`.

**How it applies to each kind of card:**

| Card | Rungs | `--` behaviour |
| --- | --- | --- |
| 2+ extras | extras 1..N | the full bouncing ladder |
| 1 extra | that extra | toggles it (a ladder of one), Properties first |
| Details-fold cards | the details fold | folds or unfolds details, Properties first |
| Day through year | Properties | toggles Properties (the same as `-0`) |

### 4.3 Making `--` obvious on the first `-`

I treat this as the heart of the request. Because the ladder now carries a hidden
heading, the preview is what keeps it honest.

**Where the eye is.** When you press `-`, you are looking at the card, usually near the
cursor or the cabinets. The footer is the fallback for when the stack is scrolled out
of view. The earlier cabinets report (A3) used the same reasoning to put hints in two
places. I keep that and add **one clear "next" target** on top of the digits.

**Options I considered for the preview:**

| Option | Verdict |
| --- | --- |
| A footer sentence only | Not enough on its own: it is in peripheral vision and appears after a 150 ms delay. Kept as the second surface. |
| A Notice toast when arming | Rejected: noisy, covers content, and fires on every `-`. |
| A permanent "next" marker even when not armed | Rejected: clutters a calm card and repaints on every state change, and it only matters when you are about to press `-`. |
| Ghost-tray peek (actually opening a few pixels) | Rejected: shifts layout under the cursor, jank, and needs the cabinet body mounted early. |
| A translucent preview of the opened tray | Rejected: same layout and mount costs. |
| A which-key style help popup | Rejected: overkill; the footer already does this job. |
| **Marking the target in place + an anticipation lean + a footer sentence** | **Chosen.** It names the target, the action, and the key, in the place you are looking, with no layout shift. |

**The chosen preview, on one clock with two speeds:**

1. **At 0 ms, an anticipation lean.** The target's chevron rotates to 45°, halfway
   toward its next state: a closed `▸` tips down, an open `▾` tips back. It uses the
   chevron's existing 160 ms transition. Anticipation before an action is a classic
   animation principle. If you type `--` quickly, the lean flows straight into the
   real rotation as one continuous motion, so even fast typists get a small cue and
   never see a flash. If you press a digit instead, the lean relaxes back.
2. **At 150 ms, the full preview.** The existing overlay timer (`240wm…:30`) also sets
   `data-cabinet-preview="shown"` on the stack, so both surfaces appear in the same
   frame:
   - **On the card:**
     - The target's drawer front gets a **dashed accent ring**. Dashed is the usual way
       to say "pending" or "ghost", and it is the same dash language the research
       figures use for "proposed".
     - A verb tag appears beside its digit: a keycap `-` filled like the lit digits,
       then the word `open` or `close`.
     - For a close, the target's open tray dims to about 60 % opacity, previewing that
       it is about to go away. Opacity causes no reflow.
   - **In the footer:** the overlay leads with the answer, then shows the ladder (see
     below).

The footer at 150 ms:

```
▤ Cabinets  [-] open Albums   0 Properties ▸ · 1 Prose ▾ · ⟨2 Albums ▸⟩ · 3 Notebooks ▸ · 4 Projects ▸   esc
```

The chips run left to right in ladder order, which is the stack's bottom-to-top
order, with `0 Properties` first. Open chips get a light accent fill, closed chips an
outline, and the target chip the same dashed ring. **The chip row doubles as a level
gauge**: the filled run shows how full the stack is, and the dashed chip shows where
`--` goes next. The `▸`/`▾` glyphs stay so the meaning doesn't depend on colour alone.

**A mockup of the armed card** (Prose open, heading up, after a 150 ms pause):

```
╭──────────────────────────────────────────────────────────────╮
│  ▸ Projects    4 open · 4 closed                        [4]  │
│  ▸ Notebooks   2 notebooks                              [3]  │
┊  ◢ Albums      3 albums                   [-] open     [2]  ┊  ← dashed accent ring;
│  ▾ Prose       3 prose notes                            [1]  │     chevron leaning 45°
│     ├ Essay on review — why walks matter                     │
│     └ Notes on decay — ＋ Add summary                         │
│  ▸ Properties  12 · created 2026-11-02                  [0]  │
╰──────────────────────────────────────────────────────────────╯
```

If Properties is open, the ring, the `[-] close` tag, and the dimmed tray move to the
Properties front, and the footer reads `[-] close Properties`.

**Accessibility and edge cases:**

- **Screen readers.** The overlay's live region reads `Cabinets. Dash opens Albums. 0
  Properties, closed. 1 Prose, open. 2 Albums, closed…`.
- **`prefers-reduced-motion`.** No lean. The ring and tag still appear at 150 ms.
- **Forced colours.** The ring becomes a `Highlight` outline, the tag uses
  `CanvasText`, and fills are dropped, matching the existing forced-colours rules.
- **Narrow cards** (`@container` under 24em). The word drops and the `[-]` keycap
  stays. The footer sheds `esc` first, then truncates chip nouns, but **never
  truncates the leading `[-] open Albums`**.
- **When not armed.** On hover, the rest keycaps read `-0`, `-1`, …. Tooltips read
  `Toggle Albums (-2)` and `Toggle properties (-0)`. The calm card stays calm.

### 4.4 Reliability guarantees

1. **What you see is what happens (ADJ-6).** At arm time, store the plan
   `{kind, action, reason}`. When `--` runs, recompute the plan from fresh state. If it
   differs, act on nothing, disarm, and show `Cabinets changed — press - again`.
2. **Kinds, not positions.** This is already how the snapshot works. The ladder plan is
   keyed by kind too.
3. **Every key still has a defined result.** Holding `-` (key repeat) is swallowed and
   never runs the ladder. IME composition, modifiers, mouse, blur, and leaf changes
   still disarm. A digit never becomes a Vim count.
4. **No time-based behaviour.** The heading is memory, not a timeout. The 150 ms delay
   only affects how the preview appears, never what happens.
5. **Fail-open stays total.** Source mode, Reading view without the pick, embeds, and
   mobile keep their current behaviour, since the ladder only exists where the pick
   exists.
6. **The heading never changes on failure.** If a toggle returns `false`, the memory
   stays as it was and the footer nudges.

---

## 5. Alternatives considered and rejected

| Alternative | Why not |
| --- | --- |
| **Read the request literally (no memory)** | Gets stuck between the last two states and breaks the collapse ladder (Flaw 1). |
| **Remember only `--` steps** (ignore digits and clicks) | Simpler, but `--` would undo your manual closes (trace step 7). Kept as a fallback if ADJ-2 turns out costly; the preview would still make it honest. |
| **Separate keys for each direction** (`--` collapse, `-+` expand) | Needs no memory, but Bryan asked for one key. It also collides with `+` (Property Editor), whose muscle memory says "open the editor". |
| **A first-in-first-out "conveyor"** (expand from the bottom, collapse from the bottom) | Needs no memory, but contradicts the requested top-first collapse, and "fill and drain" is the more natural metaphor. |
| **A time-window memory** (heading resets after N seconds) | Time-based behaviour is unreliable by definition. |
| **Sticky ladder mode** (after `--`, each bare `-` takes another step) | Saves a few keystrokes on a full sweep, but adds an invisible mode. It also turns `--` then `-3` into two ladder steps plus a Vim count of `3`. |
| **Keep `-` acting at once on one-extra and details cards** | Makes `-0` misfire on exactly those cards (Flaw 2). |
| **Number the details fold** | Overturns prior decision A6, and details are part of the card's face, not a compartment. |
| **Replay Vim's `-` motion when the pick disarms on a non-pick key** | Would bring back Vim's `-` on daily notes, but means injecting synthetic keys into CodeMirror's Vim, and it doesn't fit the existing pick design. Deferred; worth revisiting only if losing Vim's `-` on day notes actually hurts. |
| **Make `-_` "step the other way"** (Shift reverses, like `n`/`N` and `f`/`F`) | A nice Vim-style idea, but ADJ-2 already lets one manual move reverse the ladder, and `-_` was the old "toggle Properties" path during the transition. Kept as a future extension if Bryan ever fights the heading. |

---

## 6. Implementation sketch (bob-plugins, `bob-ledger-tools`)

**Code** (fragments; run `npm run build`; never hand-edit `main.js`):

- **`240wm-plugin-cabinet-pick.js`**
  - Add a pure function, `propertyCardCabinetLadderPlan(collected, memory)` →
    `{ kind, action: "open"|"close", heading, reason }`, covering
    properties-first / turn-down / turn-up / last-move / default-up. This is the
    unit-test target.
  - Add a per-path `propertyCardCabinetLadderMemory` Map with `observe` (the
    comparison at arm time) and `record` (after a step).
  - The router always arms when the card has a foot, extras, or a details fold. The
    snapshot gains `{ kind: "properties", number: 0 }`.
  - Armed `0` toggles Properties. Armed `-` runs the plan and checks it against the
    preview. Armed `_` is removed (falls through to "any other key").
  - Digits update the heading.
- **`240wk-plugin-cabinet-chrome.js`**
  - `propertyCardCabinetPaintPick(stack, numbering, plan)` writes `0` on Properties and
    `data-cabinet-next="open|close"` on the target panel, and inserts the `[-] verb`
    tag.
  - `propertyCardCabinetPaintRestKeys` always writes `-N` (including `-1` on
    one-extra cards).
  - The Properties `restKey` becomes `-0`, with tooltip `(-0)`.
- **`122-walker-footer-host.js`**: replace `walkerFooterCabinetOverlayParts`'s regex
  with a structured payload `{ label, next: { key, verb, noun }, chips: [{ key, noun,
  state, next }], cancel }`. Keep a plain-text rendering for `aria-label` and the
  fallback strip.
- **`248m-plugin-schema-double-equals.js`**: delete the `_` arm and the minus guard.
  The `-` arm can act whenever a foot, extras, or a details fold is mounted. Add the
  optional `_` hint from ADJ-5, which never swallows the key. Add the
  **Step cabinet ladder** command.
- **`styles.css`**: `[data-cabinet-next]` chevron lean (45°), `[data-cabinet-preview=
  "shown"]` dashed ring + tag + tray dim, footer chip fill/outline/dashed target, plus
  reduced-motion, forced-colours, and narrow-container rules next to the existing
  cabinet rules (around `styles.css:15354–15460`).
- **Tooltips in the card DOM files** that `6f0a0751` touched (`241x`, `242j`, `248b`,
  `249c`, `249h`, `249m`, `249r`): change `(_)` to `(-0)`, and `(-)` details tooltips
  to `(--)`.

**Tests:**

- Rewrite `scripts/test-ledger-tools-cabinets-keys.cjs`: the cases at lines 162 (0/1/2
  routing → always arm), 208 (`_` → `0`), 267 (`--` → bouncing ladder), and 427
  (prose pick).
- Add cases for:
  - a full cycle up and down with N = 1, 2, and 5
  - Properties first in both directions
  - the trace in §4.2, including a digit flipping the heading
  - a click flipping the heading through the comparison
  - a plan mismatch cancelling
  - `--` on a day card toggling Properties
  - `--` on a details card folding details
  - bare `_` falling through to Vim
  - key repeat being swallowed
  - footer structure and announce text
  - the target's preview attributes before and after 150 ms
- Extend `scripts/obsidian-cabinets-e2e.cjs` with one live arm → preview → `--` check
  per card family.

**Docs and memory:**

- Update `docs/cabinets.md`: the "`-` pick" section becomes "The `-` pick and the `--`
  ladder", with the water-level explanation and Figure 1.
- Update the card pages that mention `_`: `area-and-project-cards`, `record-card`,
  `ref-card`, `intention-card`, `notebook-card`, `prose-card`, `albums`,
  `bob-ledger-tools`, `property-editor`, `bob-navigation-hotkeys`, `develop/
  architecture`, `develop/validation`. Run `npm run docs:check`.
- Update the bob-cli memory strands `glossary:cabinet` and `glossary:property-card`.
  Both spell out `_` and the old `--` rule. Use `/sase_memory_write` for this.
- Write a **new decision record**, e.g. `decisions:cabinet-dash-ladder-bounces`,
  covering:
  - `-0` is Properties
  - `-` always arms
  - `--` closes Properties first, then bounces, following the last move
  - the preview is a promise

  Its "reopens when" should say "the grammar changes again". It ends the key churn.
- Then run `bob plugins sync`.

**Size:** one medium plan. The work is mostly `240wm` plus chrome, CSS, and footer,
with tests and docs as about half the effort. It could split into two phases: (1)
grammar and ladder, (2) preview and footer. Keep them in one release so the hidden
heading never ships without its preview.

---

## 7. Risks and open questions for Bryan

1. **Daily notes lose Vim's `-` motion and get `_` back** (ADJ-3 and ADJ-4). I think
   that trade is neutral to slightly positive, but you use daily notes the most. Does
   anything you do there rely on bare `-`?
2. **One-extra cards (Bank Setup, Prose Outline) need `--` instead of `-`.** Your hands
   already type `--` there (that is why the minus guard exists), so I expect no
   friction. Please confirm.
3. **Should `--` on day through year cards toggle Properties** (ADJ-4), or do nothing
   unless Properties is open? I recommend toggling: a key that does nothing is a key
   you stop trusting.
4. **Is the one-time `_` hint wanted** (ADJ-5), or should `_` go straight back to Vim?
5. **Key churn.** This would be the third grammar change in about three days. The
   decision record in §6 is how to make this the last one.

---

## 8. Recommended solution

**Ship `-0` and the bouncing `--` ladder together, with a preview that keeps its
promise.**

- **Grammar.**
  - On every card with a mounted Properties foot, `-` arms the pick.
  - `-0` toggles Properties. `-1`…`-9` toggle numbered cabinets.
  - `--` takes one ladder step.
  - Esc, `q`, or Ctrl+`[` cancels.
  - Bare `_` is Vim's again, with an optional one-time hint per session.
  - The minus guard is deleted.
- **Ladder.**
  - If Properties is open, `--` closes it.
  - Otherwise `--` opens the lowest closed rung while heading up, or closes the highest
    open rung while heading down.
  - It turns around only when every rung is open or every rung is closed.
  - In a mixed state it follows the direction of your last move, whether that was
    `--`, a digit, or a click. With no history it heads up.
  - Rungs are the numbered extras; otherwise the details fold; otherwise Properties.
  - The heading is session-only memory per note, keyed by kind, released on rename or
    delete, and never written anywhere.
- **Preview.**
  - At 0 ms after the first `-`, the target's chevron leans 45° toward its next state.
  - At 150 ms, on the same clock as the existing footer delay:
    - the target's drawer front shows a dashed accent ring and a `[-] open` /
      `[-] close` tag
    - a closing target's tray dims
    - the footer leads with `[-] open Albums`, followed by a ladder-ordered chip row
      (`0 Properties` first) that doubles as a level gauge
    - the live region announces the same sentence
  - Reduced-motion, forced-colours, and narrow layouts are handled, and the lead
    sentence never truncates.
- **Reliability.** `--` recomputes its plan and acts only if it matches the preview;
  otherwise it says `Cabinets changed — press - again`. Nothing depends on timing,
  nothing reflows the layout before you act, and nothing writes the vault.
- **Record it.** Write a new decision record for the grammar, update the two glossary
  strands and the thirteen doc pages, and run `bob plugins sync`.

The result is one key that always does the next sensible thing, shows you exactly what
that is before you commit, and moves in a way you can see coming.
