# Migrating `_` to `-0` and Redesigning the `--` Cabinet Ladder Keymap

**Date:** 2026-11-30  
**Scope:** `bob-plugins` (`bob-ledger-tools`, cabinet stack, bare-key Vim gate, walker-footer overlay, and property-card docs)  
**Governing decisions consulted:** `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:q-and-ctrl-bracket-mirror-esc`, `decisions:tree-notes-walk-sibling-rings`

---

## Executive Summary & Verdict

Migrating `_` to `-0` and making `--` collapse an expanded Properties cabinet first are both **strong improvements** that tighten Bob's Vim ergonomics and unify every cabinet into one unshifted `0..N` numeric space. However, auditing all 12 property-card species and tracing the proposed `--` ladder uncovered **two structural problems** that must be solved before implementation:

1. **The 9-of-12 Card Reachability Gap (`_ → -0` cannot work unless `-` arms universally).** Today `-` only arms the cabinet picker when a card has **two or more** extra cabinets above Properties (3 of 12 card shapes). On Day/Week/Quarter/Year cards, `-` falls through to Vim; on Record/Notebook/Ref/Leaf Area-Project cards, `-` immediately toggles the compact details fold; on Bank/lone-Prose/single-catalog cards, `-` immediately toggles that single extra. Deleting bare `_` without making `-` arm on **every** card with a mounted cabinet stack would leave Properties keyboard-unreachable on 9 of 12 card shapes.
2. **The Stateless `--` Oscillation Trap.** A stateless rule that collapses from the top when all non-properties cabinets are expanded and expands from the bottom when *any* non-properties cabinet is collapsed **cannot traverse the collapse ladder on any card with two or more extras**: collapsing the top cabinet `N` immediately puts the stack into a state where cabinet `N` is collapsed, so the very next `--` immediately re-expands `N` forever.

### Recommended Solution (Summary)

1. **Adopt `-0` for Properties and return bare `_` to Vim** (`first non-blank character on current line`), making `-` a **universal, always-arming cabinet prefix** across all 12 property-card species (`0` = Properties, `1..N` = extras bottom-up).
2. **Replace the single-key bounce ladder with a stateless directional LIFO pair on the same unshifted keyboard row (`0`, `-`, `=/+`):**
   - **`--` (Collapse one / POP):** Collapse `Properties` if expanded; else collapse the topmost (highest-numbered) open extra (`N → 1`); else on 0-extra cards with a compact details fold, collapse card details; else calm no-op (idempotent).
   - **`-=` / `-+` (Expand one / PUSH):** Expand the lowest (lowest-numbered) collapsed extra (`1 → N`); else on 0-extra cards with a compact details fold, expand card details; else calm no-op (never auto-opens `Properties`).
   - *(A fully specified **Alternative A: Stateful Bounce-Wave on `--`** is also provided below in case single-key cycling is preferred over two-key direction.)*
3. **Make the armed state unmistakable and beautiful across two synchronized, zero-obstruction surfaces:**
   - **On-card drawer fronts (0 ms):** Replace today's uniform keycap glow with a **3-tier visual hierarchy** — quiet outlined digits `0..N` on every cabinet, an illuminated drawer front + paired `<kbd>-</kbd> close` cue on the exact `--` target, and a distinct illuminated drawer front + paired `<kbd>=</kbd> open` cue on the exact `-=` target.
   - **Structured walker-footer overlay (150 ms when card is visible; 0 ms when scrolled off-screen):** Replace the brittle regex parser with a typed view model showing monotonic bottom-up chips (`0 Properties ▸/▾ │ 1 Albums ▸ · …`) that carry the **same** paired `- close` / `= open` badges on the target chips, styled as real miniature keycaps with progressive narrow-width shedding down to `420 px`.

---

## 1. Verified Current State (Codebase Audit)

All facts below were verified directly against `bob-plugins` `master` (HEAD `1c01e1a8`, right after `6f0a0751` swapped `-` and `_` and `1c01e1a8` introduced filled drawer fronts).

### 1.1 Current Routing Across All 12 Property-Card Species

Every property card in `240f-plugin-property-card-species.js` mounts a **Properties** cabinet at the bottom of `.bob-property-card-cabinets` (`rank: 100`), with optional extra cabinets stacked above it in canonical top-to-bottom rank order (`240wa-plugin-cabinet-model.js:4-15`) and numbered **bottom-up** starting at `1` (`propertyCardCabinetNumbering`, `240wa:53-58`).

| Card shape (all 12 species) | Extras above Properties | Compact `details` fold? | Today's bare `-` (`240wm:603-630`) | Today's bare `_` (`248m:602-609`) |
| --- | --- | --- | --- | --- |
| **Day, Week, Quarter, Year** | `0` | No | Falls through to Vim `-` (`propertyCardCabinetCanRoute` returns `false`) | Toggles Properties |
| **Record, Notebook, Ref** | `0` | Yes (`foldDefault: true`) | Immediately toggles compact details fold (+ 350 ms `--` habit guard) | Toggles Properties |
| **Leaf Area / Leaf Project** (no child catalogs or prose children) | `0` | Yes (`foldDefault: true`) | Immediately toggles compact details fold (+ 350 ms `--` habit guard) | Toggles Properties |
| **Bank** (`bank.md`) | `1` (`Setup`) | No | Immediately toggles `Setup` (+ 350 ms `--` habit guard) | Toggles Properties |
| **Prose** (no child prose notes) | `1` (`Outline`) | No | Immediately toggles `Outline` (+ 350 ms `--` habit guard) | Toggles Properties |
| **Single-catalog Area / Project** | `1` (e.g. `Projects` or `Prose`) | Yes (keycap stripped at `240wl:367`) | Immediately toggles that 1 extra (+ 350 ms `--` habit guard) | Toggles Properties |
| **Album** (after report arrives) | `2` (`Schema`=1, `Records`=2) | No | **Arms picker** (`1`, `2`, `-`, `_`) | Toggles Properties |
| **Prose** (with child prose notes) | `2` (`Outline`=1, `Prose`=2) | No | **Arms picker** (`1`, `2`, `-`, `_`) | Toggles Properties |
| **Multi-catalog Area / Project** | `2–5` (`Prose`, `Albums`, `Notebooks`, `Projects`, `Areas`) | Yes (keycap stripped at `240wl:367`) | **Arms picker** (`1..N`, `-`, `_`) | Toggles Properties |

### 1.2 Today's Armed `--` Logic & Overlay Chrome

- **Armed `--` dispatch (`240wm-plugin-cabinet-pick.js:557-574`):** Looks only at `extras` (never `Properties`). Closes the highest-numbered open extra; if *no* extra is open, opens cabinet `1` (even when `Properties` is open). Pressing `--` a second time from all-closed immediately closes cabinet `1` again.
- **On-card armed visuals (`240wk-plugin-cabinet-chrome.js:206-232`, `styles.css:15354-15387`):** Stamps `data-cabinet-pick="armed"` on `.bob-property-card-cabinets` and lights every cabinet keycap uniformly (`1..N`, `_`). Nothing on the card indicates what `--` will do.
- **Walker-footer overlay (`240wm:77-88`, `122-walker-footer-host.js:28-110`):** Pushed after `150 ms` as a flat formatted string (`▤ Cabinets   1 Albums ▸ · 2 Notebooks ▸   _ Properties   esc`) that `122-walker-footer-host.js` parses back with a hardcoded regex. Notably:
  1. `_ Properties` does not even display its open/closed state (`▸`/`▾`).
  2. Nothing in the overlay explains what `--` will do.
  3. `.bob-walker-footer-overlay-key` has no pill/border/tint keycap CSS (`styles.css:380-405`).
  4. When the card is scrolled off the top of the viewport, pressing `-` produces **zero visual feedback anywhere on screen for 150 ms**.

### 1.3 Three Pre-Existing Bugs Discovered During Audit

These existing defects sit directly on the code paths this feature touches and should be fixed alongside it:

1. **Stale armed-Properties CSS selector (`styles.css:15382`).** Before commit `6f0a0751` swapped `-` and `_`, Properties carried `data-cabinet-rest-key="-"`, so `.bob-cabinet-keycap[data-cabinet-rest-key="-"]` gave Properties an outlined style while armed. After `6f0a0751` changed Properties to `restKey: "_"`, that selector stopped matching Properties and left every cabinet wearing the same filled accent pill.
2. **Temporal cards omit `keyLive` (`296da-plugin-intention-card-foot.js:103-111`).** Day, Week, Quarter, and Year cards call `propertyCardFootAdapterAppend` without `keyLive`, so hovering Properties on temporal cards never shows a rest keycap (and `propertyCardCabinetCanRoute` currently returns `false` on them).
3. **Workspace-event listener leak on every arm/disarm (`240wm-plugin-cabinet-pick.js:398-415`).** `propertyCardCabinetPickRegisterWorkspaceDisarm` registers anonymous callbacks with `workspace.on(name, () => ...)` and later tries to remove them with `workspace.off(name, propertyCardCabinetPickState._workspaceHandlers?.[name])`, where `_workspaceHandlers` is always empty — leaking three workspace listeners per pick cycle. Switching to `workspace.offref(ref)` fixes the leak cleanly.

---

## 2. Critique of the Proposed Plan

### 2.1 What Is Genuinely Great About This Idea

- **Migrating `_` → `-0` is an unequivocal win.** Bare `_` is a high-value native Vim normal-mode motion (jump to the first non-blank character on the current line — far more used than bare `-`, which duplicates `k` + `_`). Moving Properties to `-0` gives native `_` back on every card note in the vault while placing `0` immediately to the left of `-` on the unshifted top-right row of a US keyboard. It is literally easier to type `-0` (two adjacent unshifted taps) than `_` (`Shift+-`), and it completes a unified `0..N` bottom-up numbering where `0` is always the foot (`Properties`) and `1..N` are the extras stacked above it.
- **Collapsing an expanded Properties cabinet first on `--` feels completely natural.** Properties is a meta/plumbing drawer that stays closed until explicitly opened with `-0`. When it is open, making `--` put it away first aligns with user intent ("tuck away the meta panel before touching content cabinets") and ensures `--` never opens content cabinets underneath an already-open Properties drawer.
- **Bottom-up expansion + top-down collapse has genuine LIFO spatial symmetry.** Expanding from the bottom (`1 → 2 → 3 → 4`) opens each new cabinet directly *above* the already-open group so newly expanded content is never pushed off the bottom of the viewport by earlier open bodies. Collapsing from the top (`4 → 3 → 2 → 1`) closes the topmost open body first, pulling the remaining open cabinets cleanly up into view.

### 2.2 Critical Flaw 1: Why `_ → -0` Forces `-` to Arm Universally

Under today's routing (`240wm:608-622`), pressing `-` toggles immediately (without arming) on **0-extra** and **1-extra** cards, and does not fire at all on **temporal** cards. Look at what breaks if `_` is removed while keeping today's `extras.length >= 2` arming gate:

- **Day / Week / Quarter / Year:** `-` falls through to Vim `-` (cursor moves up a line), then `0` jumps to column 0. Properties has **no keyboard binding at all**.
- **Record / Notebook / Ref / Leaf Area / Leaf Project:** `-` immediately collapses the card body, then `0` jumps to column 0 in Vim. Properties is **unreachable**.
- **Bank (`Setup`) / lone Prose (`Outline`) / single-catalog Area-Project:** `-` immediately opens `Setup`/`Outline`, then `0` jumps to column 0 in Vim. Properties is **unreachable**.

Even ignoring `-0`, today's count-dependent `-` rule already fractures muscle memory **within the same note species**: an Area with 0 catalogs folds the card face on `-`, an Area with 1 catalog immediately opens that catalog on `-`, and an Area with 2 catalogs arms a picker on `-`. A Prose note flips behavior the moment it gains its first child prose note.

**Fix (Adjustment A1):** Make `-` **always arm** the cabinet picker whenever the active view mounts a cabinet stack (i.e., on **all 12 property-card species**, regardless of whether `extras.length` is `0`, `1`, or `2–5`). Only non-card notes (and a degraded fallback card with a compact details fold but no mounted Properties foot) skip arming.

- **Exact trade-off:** Toggling the sole extra on a 1-extra card (Bank `Setup`, lone Prose `Outline`) or toggling card details on a 0-extra card (Record, Notebook, Ref, Leaf Area/Project) changes from **1 key (`-`)** to **2 unshifted keys (`-1` / `--` / `-=`)**.
- **Payoff:** Universal `-0` on all 12 card species; universal `-1..-N` across every note regardless of catalog count; zero surprise immediate toggles; retirement of the 350 ms `propertyCardMinusGuardUntil` timer hack (`248m:498-524`); and full return of bare `_` to Vim.

### 2.3 Critical Flaw 2: Why a Stateless `--` Expansion + Collapse Ladder Is Impossible

Re-read the proposed `--` ladder rule carefully:

> - When all (non-properties) cabinets are expanded, `--` collapses one at a time starting from the top (`N, N-1, …, 1`).
> - When *any* (non-properties) cabinets are collapsed, `--` expands one at a time starting with the lowest collapsed cabinet (`1, 2, …, N`).

Trace this literally on a 3-extra card (`3` Areas, `2` Projects, `1` Albums; Properties closed):

1. `(▸ 3, ▸ 2, ▸ 1)` — any collapsed → `--` expands `1` → `(▸ 3, ▸ 2, ▾ 1)`
2. `(▸ 3, ▸ 2, ▾ 1)` — any collapsed → `--` expands `2` → `(▸ 3, ▾ 2, ▾ 1)`
3. `(▸ 3, ▾ 2, ▾ 1)` — any collapsed → `--` expands `3` → `(▾ 3, ▾ 2, ▾ 1)`
4. `(▾ 3, ▾ 2, ▾ 1)` — **all expanded** → `--` collapses `3` → `(▸ 3, ▾ 2, ▾ 1)`
5. `(▸ 3, ▾ 2, ▾ 1)` — **cabinet `3` is now collapsed!** Under the stateless rule, `--` immediately **re-expands `3`** → `(▾ 3, ▾ 2, ▾ 1)`!

**Why this happens mathematically:** Every interior state along the ladder (`1` open, `1–2` open, …, `1..(N-1)` open) is visited in **both** the ascending expansion pass and the descending collapse pass. No stateless function of the open/closed bitvector can map the identical state `(▸ 3, ▾ 2, ▾ 1)` to `(▾ 3, ▾ 2, ▾ 1)` on the way up and to `(▸ 3, ▸ 2, ▾ 1)` on the way down. It is the exact mirror image of today's `--` rule (which climbs *down* `3 → 2 → 1 → 0` cleanly, then oscillates `0 ↔ 1` at the bottom).

```mermaid
---
title: "Why stateless -- loops at the top while -- / -= stays reversible"
accTitle: "Stateless double-dash trap versus directional LIFO ladder"
accDescr: "On a 3-cabinet stack, a stateless double-dash rule loops between all open and cabinet 3 closed, whereas pairing double-dash collapse with dash-equals expand steps cleanly in both directions."
config:
  layout: dagre
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TD
  subgraph BROKEN["Stateless -- (loops on cabinet 3)"]
    direction TB
    B0["`**All closed**<br/>▸ 3 · ▸ 2 · ▸ 1`"]
    B1["`**1 open**<br/>▸ 3 · ▸ 2 · ▾ 1`"]
    B2["`**1–2 open**<br/>▸ 3 · ▾ 2 · ▾ 1`"]
    B3["`**All open**<br/>▾ 3 · ▾ 2 · ▾ 1`"]
    B0 -->|"-- open 1"| B1
    B1 -->|"-- open 2"| B2
    B2 -->|"-- re-opens 3!"| B3
    B3 -->|"-- close 3"| B2
  end
  subgraph LIFO["Recommended -- / -= (LIFO stack)"]
    direction TB
    L0["`**All closed**<br/>▸ 3 · ▸ 2 · ▸ 1`"]
    L1["`**1 open**<br/>▸ 3 · ▸ 2 · ▾ 1`"]
    L2["`**1–2 open**<br/>▸ 3 · ▾ 2 · ▾ 1`"]
    L3["`**All open**<br/>▾ 3 · ▾ 2 · ▾ 1`"]
    L0 -->|"-= open 1"| L1
    L1 -->|"-= open 2"| L2
    L2 -->|"-= open 3"| L3
    L3 -->|"-- close 3"| L2
    L2 -->|"-- close 2"| L1
    L1 -->|"-- close 1"| L0
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class B0,B1 focus
  class B2,B3 risk
  class L0,L1,L2,L3 outcome
  style BROKEN fill:none,stroke:#C0392B
  style LIFO fill:none,stroke:#2E7D4F
```

*Figure 1: A stateless single-key `--` rule cannot distinguish climbing up from climbing down at interior states like `(▸ 3, ▾ 2, ▾ 1)` and loops on the top cabinet, whereas pairing `--` (collapse top-down) with `-=` (expand bottom-up) turns the stack into a reversible, stateless LIFO ladder. When `Properties` (`0`) is open, `--` always collapses `Properties` first before touching `3..1`.*

### 2.4 Comparing the Two Valid Ways to Fix the Ladder

Because a stateless single-key ladder is impossible for $N \ge 2$, the design space splits into exactly **two** coherent architectures:

#### Alternative A: Stateful Bounce-Wave on `--` (Closest to Prompt Premise)

Keep `--` as the sole ladder key and store one session-only per-path direction bit (`ladderDir ∈ { "expand", "collapse" }`, defaulting to `"expand"`):

- If `Properties` is open → collapse `Properties` (do not change `ladderDir`).
- If all extras are closed → set `ladderDir = "expand"`, expand `1`.
- If all extras are open → set `ladderDir = "collapse"`, collapse `N`.
- Otherwise (mixed state) → act in `ladderDir` (expand lowest closed or collapse highest open).

**Why Alternative A still creates real daily friction:**

1. **The 5-Cabinet Turnaround Tax.** On a full Area note (`Areas`, `Projects`, `Notebooks`, `Albums`, `Prose`), if you expand `1` (`Prose`) and `2` (`Albums`) via `--` and then want to close them with `--`, you are trapped in `"expand"` mode: `--` forces you to expand `3` (`Notebooks`), `4` (`Projects` — up to 64 rows), and `5` (`Areas`), triggering three unwanted lazy catalog builds before `ladderDir` finally flips to `"collapse"`, and then press `--` five more times (16 keystrokes to undo 2 opens).
2. **Hidden Mode State in Mixed Cards.** With `cabinets:` config defaults (`notebooks: { open_up_to: 5 }`, `schema: open`) or after manual `-<digit>` / mouse clicks, two notes with the exact same visible `(▸, ▾, ▸)` state behave oppositely depending on past `--` history. Fast muscle memory (`--` typed in <150 ms) will routinely surprise you.
3. **Non-Idempotent Cleanup.** Spamming `--` to tidy a card bounces off the bottom endpoint and unexpectedly re-opens cabinet `1`.

#### Option B (Recommended — Adjustment A2): Stateless Directional LIFO Pair (`--` Collapse + `-=`/`-+` Expand)

Look at the top-right row of a US QWERTY keyboard right beside `-`:

```text
[ 1 ] [ 2 ] … [ 9 ]   [ 0 ]         [ - ]                  [ = / + ]
Toggle cabinet 1..9   Properties    Collapse one (POP)     Expand one (PUSH)
                                    Props → top-down       bottom-up extras
```

Every single cabinet action sits on **one unshifted top row** after pressing `-`:

- **`--` (minus = less = collapse / POP):**
  1. If `Properties` is open → collapse `Properties`.
  2. Else if any extra cabinet is open → collapse the **highest-numbered (topmost)** open extra (`N → … → 1`).
  3. Else if `extras.length === 0` and the card has an expanded compact `details` fold (Record, Notebook, Ref, Leaf Area/Project) → collapse card details.
  4. Else → calm no-op (idempotent — spamming `--` never re-opens a cabinet!).
- **`-=` (and `-+`, same physical key shifted or unshifted — plus/equals = more = expand / PUSH):**
  1. If any extra cabinet is collapsed → expand the **lowest-numbered (bottommost)** collapsed extra (`1 → … → N`).
  2. Else if `extras.length === 0` and the card has a collapsed compact `details` fold → expand card details.
  3. Else → calm no-op (idempotent — spamming `-=` never auto-opens `Properties`!).

| Evaluation Axis | Alternative A: Stateful `--` Bounce-Wave | Option B (Recommended): Stateless `--` + `-=`/`-+` |
| --- | --- | --- |
| **Determinism from screen alone** | Hidden `ladderDir` bit in mixed states | **100% stateless** — visible state fully determines both keys |
| **Turnaround on 5-cabinet Area** | Must expand `3, 4, 5` first (3 lazy loads) | **Instant reversal** at any depth (`-=`, `-=`, `--`, `--`) |
| **`cabinets:` mixed defaults & clicks** | Ambiguous initial/post-click direction | **Zero ambiguity** (`--` always closes, `-=` always opens) |
| **Idempotent tidy-up (`--` spam)** | Bounces at bottom and re-opens cabinet `1` | **Safe & idempotent** at both endpoints |
| **Mnemonic fit with Vim & Bob** | Custom stateful cycle | Mirrors Vim `zm`/`zr`, GUI zoom `-`/`+`, Bob image zoom `-`/`+` |
| **Ergonomics (US QWERTY)** | Same-finger `--` only | Adjacent unshifted row (`0`, `-`, `=`), zero Shift |
| **Trade-off / cost** | Hidden state + turnaround trap | Consumes `=`/`+` while `-` is armed (bare `=`/`+` unchanged); 1-extra cards use `-=`/`-1` to open and `--`/`-1` to close |

**Why we also reject "Stay Armed (Hydra)" mode:** Keeping the picker armed after `--` or `-=` would save keystrokes on multi-step ladders (`-===`), but because digits `0..9` stay captured while armed, immediately typing `5j` or `0` after collapsing a cabinet would hijack Vim counts/line-start and toggle cabinet `5` or `Properties`. Disarming cleanly after every chord (`-0`, `-1..N`, `--`, `-=`) preserves Vim's single-chord contract.

---

## 3. Summary of Justified Requirement Adjustments

| ID | Prompt Requirement | Adjustment | Why It Is Justified |
| --- | --- | --- | --- |
| **A1** | Migrate `_` to `-0` | **`-` always arms** on every card with a mounted cabinet stack (0-extra, 1-extra, and 2+-extra cards alike), replacing immediate-toggle `-` and retiring `propertyCardMinusGuardUntil`. | Without universal arming, `-0` is unreachable on 9 of 12 card species (temporal, Record, Notebook, Ref, Bank, lone Prose, leaf/single-catalog Area-Project). Also unifies cross-note muscle memory within the same species. |
| **A2** | Support both expansion and collapse ladders on `--` | **Split into stateless `--` (collapse: Properties → top-down extras) and `-=` / `-+` (expand: bottom-up extras).** | A stateless single-key rule is mathematically impossible (loops on cabinet `N`), and a stateful bounce-wave incurs hidden-state errors and a 5-cabinet turnaround tax. *(If Bryan strongly prefers single-key cycling, Alternative A in Section 6.2 provides the exact stateful fallback.)* |
| **A3** | Clarify `--` on 0-extra cards | On 0-extra cards **with** compact details (Record, Notebook, Ref, Leaf Area/Project), `--` collapses Properties if open, else collapses details (and `-=` expands details). On 0-extra temporal cards (Day–Year), `-0` toggles Properties and `--` collapses Properties when open. | Preserves keyboard access to compact card folding while honoring Properties-first collapse on `--` across all 12 species. |
| **A4** | Show what `--` will do when `-` is pressed | **Make footer overlay delay viewport-aware:** keep `150 ms` when the cabinet stack is visible (card chrome cues at `0 ms`, fast chords never flash the bar), but push at **`0 ms`** when the card is scrolled off-screen. | Eliminates the 150 ms blind spot when a user presses `-` while their cursor is deep in `## Tasks`. |

---

## 4. Designing an Intuitive, Reliable, and Beautiful Armed-Pick Experience

The key insight is **not** to spawn a floating modal HUD (like `Ctrl+W`, which serves a workspace-wide 2D split layout) that would obscure the very card or tasks the user is reading. Bob already owns two native, zero-obstruction surfaces that together cover 100% of scroll positions:

1. **Surface 1: In-situ on-card drawer fronts** (instant at `0 ms` when the card is in view).
2. **Surface 2: The walker-footer status-bar overlay** (`150 ms` when the card is visible; `0 ms` when scrolled out of view; plus the existing view-local `.bob-walker-footer-fallback` strip when the status bar is hidden).

Giving both surfaces **one shared visual grammar** makes the preview immediately intuitive, impossible to misread, and visually cohesive with the drawer-front redesign (`1c01e1a8`).

### 4.1 Surface 1 — On-Card Drawer Fronts (0 ms)

Today, arming paints identical heavy accent pills on every cabinet (`[4]`, `[3]`, `[2]`, `[1]`, `[_]`), giving the eye zero focal point. Replace that flat treatment with a **3-tier visual hierarchy** using only Bob's existing `--bob-property-card-accent` and neutral tokens (zero new palette hues):

1. **Tier 1 — Direct digit keycaps (`0..N`) on every cabinet (quiet, crisp, legible):**
   - Every cabinet keeps its true digit (`0` on Properties, `1..N` on extras) — **never** replace a cabinet's digit with `-` or `=`, because digits remain active and predictable.
   - Non-target digits render in a clean outlined keycap (`background: transparent`, `border: 1px solid var(--background-modifier-border-hover)`, `color: var(--text-muted)`, `opacity: 1`), so they read effortlessly without competing visually with the active ladder targets.
2. **Tier 2 — The `--` Collapse Target (at most ONE open cabinet):**
   - Its drawer front illuminates with `--bob-cabinet-front-hover-mix` fill and a crisp **`2.5px` inset left accent stripe** (`box-shadow: inset 2.5px 0 0 var(--bob-property-card-accent)`), so the eye snaps to the exact row in <50 ms before reading a single letter.
   - Directly to the left of its digit keycap inside `.bob-cabinet-trail`, mount a compact **paired action cue pill** (`.bob-cabinet-pick-cue.is-collapse`): `<kbd>-</kbd> close`.
   - Its digit keycap upgrades to full `--text-normal` contrast alongside the cue.
3. **Tier 3 — The `-=` Expand Target (at most ONE closed extra cabinet; or `--` when expanding in Alternative A):**
   - Its closed drawer front illuminates with a lighter accent wash and a **dashed `1px` accent outline** (`color-mix(in srgb, var(--bob-property-card-accent) 45%, transparent)`), visually distinct from the solid left-striped open front even without relying on color alone.
   - Directly to the left of its digit keycap, mount `.bob-cabinet-pick-cue.is-expand`: `<kbd>=</kbd> open` (in Alternative A: `<kbd>-</kbd> open`).
   - Because a cabinet cannot be both open and closed, the collapse target and expand target can **never collide** on the same row.

**Honest chevrons rule:** Never repurpose `▸` / `▾` to mean "will open" / "will close". Left chevrons always report **current state** (`▸` closed, `▾` open); plain English words **`close`** / **`open`** (matching Bob's existing Notice wording `"${noun} closed"` / `"${noun} opened"` at `240wm:270`) always report **upcoming action**.

#### Visual Mockup — On-Card Armed State (Scenario: `Properties` open, `Albums` open, others closed)

```text
  AREA · Work
  Engineering projects, notes, and areas.
  Ready 3/5 · Today 2

  ╭──────────────────────────────────────────────────────────────────────────╮
  │ ▸ Areas        3 · 2 nested                                          [4] │
  ╰──────────────────────────────────────────────────────────────────────────╯
  ╭──────────────────────────────────────────────────────────────────────────╮
  │ ▸ Projects     4 open · 4 closed                           ↻ Sync    [3] │
  ╰──────────────────────────────────────────────────────────────────────────╯
  ╭┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄╮
  ┆ ▸ Notebooks    3                                        [= open]     [2] ┆  ← expand target (-=)
  ╰┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄╯
  ╭──────────────────────────────────────────────────────────────────────────╮
  │ ▾ Albums       2 · 41 records                                        [1] │
  ├──────────────────────────────────────────────────────────────────────────┤
  │   … open Albums tray …                                                   │
  ╰──────────────────────────────────────────────────────────────────────────╯
                                  (0.8em role gap)
  ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
  ┃ ▾ Properties   7                     created Nov 12     [- close]    [0] ┃  ← collapse target (--)
  ┣──────────────────────────────────────────────────────────────────────────┫
  │   … open Properties tray …                                               │
  ╰──────────────────────────────────────────────────────────────────────────╯
```

#### Visual Mockup — 0-Extra Card With Compact Details (`Record`, `Notebook`, `Ref`, `Leaf Area/Project`)

When `Properties` is closed and card details are expanded:
- The top-right compact collapse chevron on the card header lights a subtle `- close` badge (and `= open` when collapsed) so the user sees immediately on the card face that `--` folds the card while `0` opens Properties.
- When `Properties` is open, `Properties` takes the `[- close] [0]` highlight instead, making Properties-first priority visually unmistakable.

#### CSS Polish, Reflow, Motion, and Accessibility

- **Zero left-text jump:** Because `.bob-cabinet-toggle` is `flex: 1 1 auto` and `.bob-cabinet-trail` is right-aligned, the chevron, noun, and summary start position never shift a single pixel when `.bob-cabinet-pick-cue` mounts.
- **Narrow cards (`@container (max-width: 24em)`):** Existing rules already hide `.bob-cabinet-meta` and `.bob-cabinet-attention-word`; keep `.bob-cabinet-pick-cue` visible (~5.5 em total with digit) while `.bob-cabinet-summary` ellipsizes.
- **Forced colors (`@media (forced-colors: active)`):** Use `2px solid Highlight` on the collapse/expand target front, `CanvasText` / `ButtonText` borders on cues and digits; words `close`/`open` carry full meaning without color.
- **Reduced motion (`@media (prefers-reduced-motion: reduce)`):** Disable cue fade-in and front-highlight transitions alongside existing drawer transitions (`styles.css:15436-15441`).
- **Fix stale CSS bug (`styles.css:15382`):** Delete the broken `[data-cabinet-rest-key="-"]` selector and drive all armed styling from semantic attributes (`data-cabinet-pick="armed"` on stack, `data-cabinet-pick-action="collapse" | "expand"` on panel, `data-cabinet-picked="true"` on keycap).

### 4.2 Surface 2 — Structured Walker-Footer Overlay (150 ms Visible / 0 ms Off-Screen)

Upgrade `walkerFooterOverlayPush(plugin, text, { view, model })` in `122-walker-footer-host.js` so it renders directly from a typed `model` object (retaining `text` for `aria-label` and fallback callers) rather than regex-parsing a string.

#### Layout & Monotonic `0 │ 1..N` Order (Zero Noun Duplication)

Rather than duplicating target nouns in a separate prefix, embed the exact same `- close` / `= open` badge **inside the target chip itself** and order chips monotonically bottom-up from `0` to `N` with a subtle hairline role divider between `0 Properties` and `1..N`:

- **Properties open + Albums open, Notebooks/Projects/Areas closed:**
  ```text
  ▤ Cabinets   [0][- close] Properties ▾  │  [1] Albums ▾ · [2][= open] Notebooks ▸ · [3] Projects ▸ · [4] Areas ▸   esc
  ```
- **Properties closed + all extras closed (4 extras):**
  ```text
  ▤ Cabinets   [0] Properties ▸  │  [1][= open] Albums ▸ · [2] Notebooks ▸ · [3] Projects ▸ · [4] Areas ▸   esc
  ```
- **Properties closed + all extras open (4 extras):**
  ```text
  ▤ Cabinets   [0] Properties ▸  │  [1] Albums ▾ · [2] Notebooks ▾ · [3] Projects ▾ · [4][- close] Areas ▾   esc
  ```
- **1-extra card (`Bank`, `Setup` closed, `Properties` closed):**
  ```text
  ▤ Cabinets   [0] Properties ▸  │  [1][= open] Setup ▸   esc
  ```
- **0-extra details card (`Record`, details open, `Properties` closed):**
  ```text
  ▤ Cabinets   [0] Properties ▸  │  [- close] Details ▾   esc
  ```
- **0-extra temporal card (`Day`, `Properties` open):**
  ```text
  ▤ Cabinets   [0][- close] Properties ▾   esc
  ```

#### Styling & Narrow-Width Shedding (`420 px` Guarantee)

- **Real keycap styling in `.bob-walker-footer-overlay`:** Give `.bob-walker-footer-overlay-key` a crisp miniature `<kbd>` pill (`padding: 0 0.3em`, `border-radius: 3px`, `border: 1px solid var(--background-modifier-border)`, `font-weight: 600`), and highlight target chips (`.is-collapse-target` / `.is-expand-target`) with a subtle card-accent wash matching the on-card drawer fronts.
- **3-stage progressive shedding in `walkerFooterOverlayFit`:**
  1. **Stage 1 (cramped):** Shed `esc` (already implemented as `.bob-walker-footer-overlay-shed`).
  2. **Stage 2 (still cramped, e.g., 5-cabinet Area at `420 px`):** Shed the word `Cabinets` (keep the `▤` glyph) and shed the `close` / `open` words inside the footer cue pills (leaving compact `[-]` on the `▾` chip and `[=]` on the `▸` chip — still unambiguous because the chip's own `▾`/`▸` glyph sits right beside it!).
  3. **Stage 3 (extreme narrow):** Ellipsize nouns (`.bob-walker-footer-overlay-noun`) while keeping `0..N`, `-`, `=`, and `▸`/`▾` whole and never clipped.
- **Scroll-aware timing:** Before scheduling the `150 ms` timer in `propertyCardCabinetPickScheduleOverlay`, check whether `stack.getBoundingClientRect()` intersects `[0, window.innerHeight]`. When visible, preserve the `150 ms` anti-flash delay (keeping `fast-minus-one-no-overlay-flash` green); when scrolled off-screen, push at `0 ms` so the user gets immediate confirmation of what `--` and `-=` will do.
- **Upgraded `aria-live="polite"` speech text:**
  > `"Cabinets: 0 Properties open, 1 Albums open, 2 Notebooks closed, 3 Projects closed, 4 Areas closed. Press minus to close Properties, equals to open Notebooks, a number to toggle, or Escape to cancel."`

### 4.3 Rest-State Hover Teaching

When `keyLive` is true (desktop Live Preview with Vim enabled), hovering or focusing any cabinet head reveals its exact chord:
- `Properties` on **all 12 card species** (including Day–Year after fixing `296da`): **`-0`**, tooltip `Toggle properties (-0)`.
- Every extra cabinet (even on 1-extra cards like Bank `Setup` and lone Prose `Outline`): **`-1`** .. **`-N`**, tooltip `Toggle <Noun> cabinet (-N)`.
- Compact details chevron on 0-extra cards (`Record`, `Notebook`, `Ref`, `Leaf Area/Project`): **`--`**, tooltip `Collapse/expand card details (-- / -=)`.

### 4.4 Reliability & Mid-Pick Safety

1. **Snapshot the planned target + expected state at arm time:** Record not only `snapshot` (`0..N` semantic kinds) but also `collapsePlan = { targetType, kind, expectedOpen: true }` and `expandPlan = { targetType, kind, expectedOpen: false }`.
2. **Verify live DOM before acting:** When `-` or `=` arrives, re-query `propertyCardCabinetPickFreshExtras(view, path)` and verify that the planned target is still mounted **and** still has `open === expectedOpen`. If another split pane or background report flipped it mid-pick, disarm cleanly and show `Notice("Cabinets changed — press - again")` rather than toggling the wrong cabinet or going in the wrong direction.
3. **Fix the workspace listener leak:** Replace `workspace.off(name, propertyCardCabinetPickState._workspaceHandlers?.[name])` with `workspace.offref(ref)` (`240wm:398-415`) so repeated arm/disarm cycles leak zero handlers.
4. **Preserve 100% passive guarantees:** Arming, painting cues, pushing the overlay, cancelling, and toggling never write the vault or spawn `bob`.
5. **Palette & Reading-view parity:** Keep `toggle-card-properties` (direct Properties toggle, disarms any active pick) and `toggle-card-details` (calls `propertyCardCabinetRoute`, arming the full `0..N` / `-` / `=` picker in Reading view as well as Live Preview).

---

## 5. Complete Keymap Specification

```mermaid
---
title: "How the unified - cabinet prefix routes on every card"
accTitle: "Unified minus cabinet prefix dispatch"
accDescr: "Pressing minus in Live Preview Vim normal mode arms the cabinet picker on every property card and dispatches 0 to Properties, 1 through N to extras, minus to collapse, equals or plus to expand, and other keys to cancel."
config:
  layout: dagre
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TD
  Q1{{"`**Mounted cabinet stack?**`"}}
  VIM["`**Keep Vim -**<br/>Non-card or denied view`"]
  ARM["`**Arm cabinet picker**<br/>Light 0..N & cue target`"]
  Q2{{"`**Digit 0–9?**`"}}
  Q3{{"`**- or = / +?**`"}}
  KD["`**Toggle cabinet**<br/>0 Props · 1..N · bad nudges`"]
  KM["`**Collapse one**<br/>Props, top extra, details`"]
  KE["`**Expand one**<br/>Lowest extra or details`"]
  KX["`**Cancel picker**<br/>Esc/q consume · else pass`"]
  Q1 -->|"No"| VIM
  Q1 ==>|"Yes (all 12 species)"| ARM
  ARM --> Q2
  Q2 -->|"Digit"| KD
  Q2 -->|"No"| Q3
  Q3 -->|"-"| KM
  Q3 -->|"= or +"| KE
  Q3 -->|"Other key"| KX
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class Q1,Q2,Q3 decision
  class ARM focus
  class KD,KM,KE outcome
```

*Figure 2: Pressing `-` in Live Preview Vim normal mode arms the cabinet picker uniformly on every property card with a mounted cabinet stack and routes every second key without leaking digits into Vim.*

### 5.1 Exhaustive Dispatch Table (Recommended Option B)

| Context / Input | Outcome |
| --- | --- |
| Bare `_` anywhere | **Unclaimed — native Vim `_`** (first non-blank on current line). |
| Bare `=` / `+` (unarmed) | Unchanged: species editor / Property Editor. |
| Bare `-` on non-card note, Source mode, insert/visual/replace, counted/register/operator-pending, or outside editor content | **Unclaimed — native Vim `-`**. |
| Bare `-` on any card with a mounted cabinet stack (all 12 species) | **Arms picker** (`0 ms` on-card badges & target cues; `150 ms` footer overlay if stack visible, `0 ms` if scrolled off-screen). |
| Bare `-` on a degraded card with no Properties foot and only a compact details fold | Toggles details fold directly (fail-safe fallback). |
| Armed `0` (`-0`) | Toggles `Properties`, disarms, shows Notice (`Properties opened` / `Properties closed`). |
| Armed `1..N` (`-1`..`-N`) | Toggles extra cabinet `k`, disarms, scrolls into view if opened off-screen, shows Notice. |
| Armed out-of-range digit (e.g. `9`, or `1` on a 0-extra card) | Consumed; stays armed; nudges footer (`Choose 0–N`, or `Press 0 for Properties` when `N = 0`). Never leaks into Vim counts. |
| Armed `-` (`--`) | 1. If `Properties` open → collapse `Properties`.<br>2. Else if any extra open → collapse highest-numbered open extra.<br>3. Else if `extras.length === 0` and compact `details` expanded → collapse details.<br>4. Else → disarm quietly (all collapsed; idempotent no-op). |
| Armed `=` or `+` (`-=` / `-+`) | 1. If any extra collapsed → expand lowest-numbered collapsed extra (scroll into view if off-screen).<br>2. Else if `extras.length === 0` and compact `details` collapsed → expand details.<br>3. Else → disarm quietly (all extras expanded; never auto-opens `Properties`). |
| Armed `Esc`, `q`, `Q`, `Ctrl+[` | Cancel via `bobCardCloseKey` (`decisions:q-and-ctrl-bracket-mirror-esc`), consume key, disarm. |
| Armed modified combo (`Ctrl`/`Alt`/`Meta`, except `Ctrl+[`) or any other unmodified key (`j`, `k`, `_`, …) | Disarm silently and pass key through untouched. |
| Blur, tab hidden, mousedown, leaf/layout/file/mode change, card unmount, plugin unload | Disarm silently, pop Scope and overlay, release all listeners. |

---

## 6. Recommended Solution & Fallback Delta

### 6.1 Lead Recommendation

Implement **Option B (Universal `-` Prefix + `-0` Properties + Stateless `--` Collapse / `-=` Expand + Two-Surface Synchronized Preview)** together with adjustments **A1–A4** and the three pre-existing reliability/CSS fixes.

Why this is the strongest overall design:
- **Intuitive:** Every cabinet gesture starts with `-` and stays on one unshifted top row (`1..9`, `0`, `-`, `=`), with zero hidden state to remember and plain-English `- close` / `= open` cues in both the card and footer.
- **Reliable:** Zero oscillation bugs, zero 5-cabinet turnaround traps, idempotent endpoints, live-state verification against mid-pick concurrent repaints, and clean listener teardown.
- **Beautiful:** A calm 3-tier drawer-front hierarchy (`0..N` quiet digits, illuminated left-striped collapse front, dashed expand front) paired with real miniature keycaps in a structured, scroll-aware walker-footer overlay that holds together down to `420 px`.

### 6.2 Clean Delta If Single-Key `--` Cycling (Alternative A) Is Preferred

If Bryan strongly prefers keeping `=`/`+` as cancel-and-passthrough while armed and cycling both ladders with `--` alone, **the entire visual design, universal `-` arming (A1), `-0` migration, scroll-aware overlay (A4), and reliability contract stay 100% unchanged**. Only three localized rules change:

1. Add a session-only `propertyCardCabinetLadderDir` `Map<normalizedPath, "expand" | "collapse">` in `240wb-plugin-cabinet-state.js` (with rename carry-over and delete pruning alongside cabinet open state).
2. Remove the armed `=`/`+` branch; resolve `--` as: `Properties` open → close `Properties` (keep `ladderDir`); else all extras closed → set `"expand"` and open `1`; else all extras open → set `"collapse"` and close `N`; else step in `ladderDir` (with 0-extra details cards toggling details when `Properties` is closed).
3. Paint only **one** target cue at a time — `[- close]` when `--` will close, or `[- open]` when `--` will expand — making the hidden `ladderDir` state immediately legible the instant `-` is pressed.

---

## 7. Implementation Scope (`bob-plugins`)

When moving to planning/implementation, the work is cleanly bounded inside `bob-plugins` (plus a follow-up glossary/decision memory update through `/sase_memory_write`):

| File (`bob-plugins`) | Role in Implementation |
| --- | --- |
| `plugins/bob-ledger-tools/src/248m-plugin-schema-double-equals.js` | Remove `"_"` from `propertyCardBareKeyGate` and `handleSchemaDoubleEqualsKeydown`; stop disarming on `=`/`+` when armed (if Option B); retire/narrow `propertyCardMinusGuardUntil`. |
| `plugins/bob-ledger-tools/src/240wm-plugin-cabinet-pick.js` | Arm for all mounted cabinet stacks (0, 1, 2+ extras); map `0` to `"properties"`; snapshot `collapsePlan` / `expandPlan` with expected open state; implement `--` and `-=`/`-+` (or Alternative A); viewport-aware overlay delay (`0 ms` when off-screen, `150 ms` when visible); structured overlay model + upgraded `aria-live` speech; fix `workspace.offref(ref)` leak. |
| `plugins/bob-ledger-tools/src/240wk-plugin-cabinet-chrome.js` | Change Properties `restKey` to `"-0"` and tooltip to `"Toggle properties (-0)"`; paint `-1..-N` rest keys even for 1-extra cards; upgrade `propertyCardCabinetPaintPick` to stamp `data-cabinet-pick-action="collapse"\|"expand"`, render/cleanup `.bob-cabinet-pick-cue` pills, and light the compact details chevron cue on 0-extra cards. |
| `plugins/bob-ledger-tools/src/240s-plugin-property-card-fold.js` | Update 0-extra compact details rest keycap/tooltip to `"--"` (`Collapse/expand card details (-- / -=)`). |
| `plugins/bob-ledger-tools/src/122-walker-footer-host.js` | Accept optional `options.model` in `walkerFooterOverlayPush`; render structured `0 │ 1..N` chips with real keycap spans, `▸`/`▾` on Properties, and inline `- close` / `= open` badges; add 3-stage shedding in `walkerFooterOverlayFit`. |
| `plugins/bob-ledger-tools/src/296da-plugin-intention-card-foot.js` | Pass `keyLive` (Live Preview + desktop + Vim) so temporal cards teach `-0` on hover like every other card. |
| `plugins/bob-ledger-tools/styles.css` | Delete stale `[data-cabinet-rest-key="-"]` selector (`15382`); add 3-tier armed drawer-front & `.bob-cabinet-pick-cue` styles, forced-colors, reduced-motion, and `.bob-walker-footer-overlay-key` / target-chip / 3-stage shed rules. |
| `scripts/test-ledger-tools-{cabinets-keys,cabinets-chrome,schema-double-equals,walker-footer}.cjs`, `scripts/obsidian-cabinets-e2e.cjs`, `scripts/preview-walker-footer.template.html` | Update unit, visual preview (`420 px` + `1400 px` light/dark), and real-Obsidian E2E coverage for `_` passthrough, universal `-` arming across 0/1/2+-extra cards, `-0`, `--`, `-=`, off-screen `0 ms` overlay, and mid-pick repaint guard. |
| `docs/{cabinets,area-and-project-cards,albums,record-card,notebook-card,prose-card,ref-card,intention-card,bob-ledger-tools,property-editor}.md` | Update keymap references from `_` to `-0` and document the new `--` / `-=` ladder and preview cues (`npm run docs:check`). |
