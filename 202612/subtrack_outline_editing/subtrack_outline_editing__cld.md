# Authoring subtracks in the album card editor

*Researcher: cld · 2026-12-06 · bob-cli `b0cf3efb` · bob-plugins `2c386ec2` · bob 0.7.0 ·
deployed Bob Ledger Tools 1.187.8*

## TL;DR

- **The premise is half right.** Since yesterday (bob-plugins `30e550e5`, 2026-12-05,
  bead `bob-cli-uj.11`), the album card editor (formerly the Schema Card) *can*
  re-parent an existing choice: select it, press `p`, and pick a parent from a tree
  picker. bob previews the page moves. The feature is deployed (1.187.8) and
  documented in `docs/albums.md`. What you **cannot** do is *create* a choice as a
  subtrack, *nest or lift* a choice in place, or *see* the structure you are about to
  change. Each of those means building the choice flat first and then reparenting it
  in a second commit.
- **There's a bigger problem than the missing gesture.** On a field that has subtracks,
  the editor's ordering gestures are **silently wrong**. The editor computes positions
  in outline (pre-order) order, but bob applies them in declared YAML order. I
  reproduced this against the live `sase_blog_zettel` schema:
  - `Alt+K` on 🎮 TUI previews it inside "🧱 What is SASE?". bob then saves a move
    that changes nothing visible, and bob's preview still lists rewritten pages (D5).
  - `c` after ⚙️ Config, Plugins, and Services (the last child of What) lands the new
    choice at the top level, *after TUI*.
  - `p` puts TUI under What as the 4th of 10 children, not the last.
- **bob's preview over-reports.** For *any* edit to a field that has subtracks, it
  lists every page as rewritten. A one-word description change on 📜 Prompt language
  (macros) previews "15 pages rewritten". A loud confirmation is only useful if the
  number it shows is true.
- **Recommendation.** Treat this as "make the editor a real outline editor for
  choices", in three phases:
  - **Phase 0, a correctness fix (ship regardless):**
    - Make every editor write outline-aware.
    - Reorders stay among siblings.
    - Each save writes the field's YAML in outline order.
    - Fix bob's `rewrites`.
  - **Phase 1, the feature:**
    - `C` adds a subtrack under the selected choice.
    - `>` nests a choice and `<` lifts it.
    - A **Parent** row in the add and edit stages.
    - Tree rails that show the structure.
    - Loud, previewed confirmation whenever pages would move.
  - **Phase 2, polish:** drag with depth, a `＋ subtrack` ghost on the Track Card, and
    remove-and-lift.
  - **No bob contract change is needed.** bob already accepts
    `choice.add {parent, position}`, `choice.set {parent}`, and `choice.move`.

## 1. What exists today (verified)

| Surface | State | Evidence |
| --- | --- | --- |
| Schema contract | `key: {label, parent, description}`; single-value fields only; depth cap 16; invalid outlines hold that field's tracks | `docs/records.md` §Choice outlines; `decisions:album-subtracks-nest-by-choice-parent` |
| bob writer | `choice.add {parent}`, `choice.set {parent \| null}`, `field.add` choices with `parent`; refusals `choice_parent_invalid`, `choice_has_children`, `choice_parent_list_field`; exact inverses; `tracks` consequence (`choices[]`, `moves[]`, `rewrites[]`) | `src/native/albums/update/protocol.rs:1014-1094`, `ops.rs:1625-1980`, `ops.rs:2955-3096` |
| Capability | `album_subtracks_v1` is reported by the installed bob 0.7.0 | `bob albums list -f json` |
| Editor display | Once a field nests, its choice chips switch from a wrapped cloud to a vertical column, indented `0.85em` per depth | `241w-plugin-album-schema-model.js:93-110`; `styles.css:10928-10943` |
| Editor reparent | `p` opens "Parent of X", a pre-order tree picker with a filter, digit codes, **No parent**, and descendants excluded. It queues one `choice.set {parent}` and paints bob's `tracks` consequence. Esc, `q`, and Ctrl+`[` close it | `241yh-plugin-album-schema-parent.js` (394 lines) |
| Editor add | `c` / `+ choice` → `choice.add {label, emoji, description, position}`. **There is no parent.** | `241y-plugin-album-schema-card.js:435-452` |
| Editor arrange | `Alt+J/K`, `Alt+Shift+J/K`, `m` gap badges, and pointer drag go through one flat `choices:<field>` scope, compiled to `choice.move` | `241xb-plugin-schema-arrange-dom.js:5-17`; `241xa-plugin-schema-arrange-model.js:391-484` |
| Record Card | Breadcrumb chips and an indented tree picker for record values | `30e550e5` |
| Track Card | Ancestor crumbs, a choice tree in the Tracks cabinet, and `=` opens the editor **at the field** | `docs/track-card.md` |
| Live use | `sase_blog_zettel.section`: 9 subtracks under `what`. The YAML declares root `tui` *between* `memory` and `turn`, so declared order ≠ outline order | `~/bob/sase_blog_zettel.md` |

The original epic plan (`plan:202612/album_subtracks.md`) only asked the editor for
"Choices display nested" and a Parent picker. That scope was delivered as written. The
current request is about the parts that plan never asked for.

## 2. Gaps and defects

### 2.1 Feature gaps (what the request is about)

1. **No way to create a subtrack directly.** `c` always creates a top-level choice.
   Creating "🛠️ Tools + Compute under 🧱 What is SASE?" takes two gestures, two
   previews, two commits, and two Undo steps. If a sync runs between them, it also
   writes a top-level page that the second commit then moves.
2. **No in-place structure gestures.** You can't say "nest this under the one above"
   or "pull this back out". The only structural tool is the modal picker.
3. **Parent isn't where you look for it.** Enter on a choice opens Label, Emoji, and
   Description, but not Parent. `p` appears only in the hint strip, only after you
   select a choice, and it never uses the word "subtrack". That probably explains why
   the feature felt missing.
4. **Structure is barely visible.** Plain indentation, with no guides, no sense of
   which rows move together, and no parent count.
5. **No entry point from a track page.** On a Track Card, `=` selects the *field*, so
   adding a subtrack under the page you are reading takes extra navigation.

### 2.2 Defects that make nested fields unreliable today

**D1. Arrangement compiles positions in the wrong order space.**
`schemaArrangeScopesFromAlbumModel` builds the choice scope from `field.choices`.
`albumHeaderPresentField` has already re-sorted that list into outline pre-order
(`241w:93-110`). `compileAlbumArrangement` then emits `choice.move` positions as
indexes into that pre-order list, while bob's `apply_choice_move` (`ops.rs:2000`)
indexes the **declared** YAML list. The plugin's own simulator replays the moves in
pre-order space, so its `compile-mismatch` guard can never catch the mistake. I
reproduced this with the plugin's real `albumChoiceOutline` on the live zettel schema
(script below):

```text
declared : intro what macros the_agent_cli memory tui turn gate plan project automation how_i_use_sase …
pre-order: intro what macros the_agent_cli memory turn gate plan project automation tui how_i_use_sase …

Alt+K on tui → choice.move position 9
  editor paints: … project tui automation how_i_use_sase …   (a root wedged between What's children)
  bob result   : … project automation tui how_i_use_sase …   (no visible change)
```

I sent that exact envelope to the real bob as a dry run
(`bob albums update sase_blog_zettel -d`). It reports `changed: true`, the summary
`move choice "tui" on "section" 5→9`, and a list of page rewrites (D5), for a save the user will
see as doing nothing. The editor then prints "bob saved a different order; showing
bob's."

Nudges also cross parent boundaries. `Alt+K` on 📜 Prompt language (macros), the first
child of What, paints it *above What* at depth 1, which is a picture of an impossible
outline. After saving, it snaps back.

**D2. `c` positions in the wrong space and always at the top level.**
`choice.add.position` is `pre-order index + 1` (`241y:440-443`, `241ye:18-21`). In the
reproduction, `c` after ⚙️ Config, Plugins, and Services lands the new choice at the
top level after 🎮 TUI. The dashed ghost had promised a different slot.

**D3. `p` lands at an arbitrary position among siblings.** `choice.set {parent}`
doesn't move the YAML entry, so where the choice lands among its new siblings depends
on its old declared position. A dry run of `p` → What on 🎮 TUI makes it the 4th of 10
children, between 🧠 Memory and 🔁 Turn. Nothing in the picker says so.

**D4. "Nearby" shows the wrong neighbors.** The Description stage's `Nearby · …`
context exists so you write boundaries against neighboring choices. It uses pre-order
neighbors (`241yi:150`):
- a parent's "next" is its own first child;
- a last child's "next" is the following top-level choice.

It should show siblings, plus the parent for context.

**D5 (bob). `tracks.rewrites` over-reports.** `tracks_for_field` (`ops.rs:2979-3096`)
loops over **every** key and adds each key's parent, ancestors, and siblings
(`ring_and_ancestors`) whether or not that key changed. Any envelope that touches a
field with subtracks therefore lists roughly every page. A dry run of
`choice.set {description}` on `macros` reports `rewrites: 15`. The editor paints that
number in its status rule (`241yh` → `albumChoiceTracksPreviewText`) for ordinary
description edits.

**D6 (minor). Parent gestures don't check the capability.** `p` never checks
`album_subtracks_v1`. Today every host has it, but a future host that lacks it would
reject mapping-form choices and hold the album.

The reproduction script lives outside the repos (`/tmp/cld_subtrack_repro/repro.js`).
It loads `241we-plugin-choice-outline.js` unmodified and applies bob's documented
`choice.move` / `choice.add` semantics. The dry runs wrote nothing.

## 3. Critique: is this a good idea?

**Yes. The editor should be where subtracks are authored, and the case is stronger
than convenience.**

- **Reparenting is consequential.** It moves pages, rewrites chapters, and breaks
  hand-written links to the old path (the cost already accepted in
  `decisions:album-subtracks-nest-by-choice-parent`). The editor is the only authoring
  surface that shows bob's consequence *before* writing, applies the result as one
  guarded commit, and offers exact Undo.
- **The alternative is worse.** Editing raw YAML (`y`) can produce a cycle or an
  unknown parent, which holds the field's tracks until someone repairs it.
- **Structural work should get the safest path, not the least safe one.**

**But I'd change the framing in three ways.**

1. **This is mostly a finish-and-fix job, not a new capability.** The cheapest,
   highest-value change is D1–D5. Today nested fields are the one place where the
   editor's previewed, verified arrangement promise is false. If only one thing
   ships, ship Phase 0.
2. **Authoring is rare, so discoverability matters more than speed.** You'll create
   subtracks a few times per album, not daily. The design has to be *obvious when you
   need it*:
   - a Parent row in the stages you already open;
   - `C · subtrack` in the hint strip;
   - an All-actions entry.

   Speed keys (`>`, `<`) are a bonus for you, not the primary path.
3. **Keep the editor's mental model at one sentence:** *reorders move among siblings;
   structure changes only through gestures that say so.* This mirrors
   `decisions:tree-notes-walk-sibling-rings`, which rejected "`]n` crossing parents"
   because it "leaves the sibling ring". If a single `Alt+J` press could silently
   re-parent a choice (and move pages), the editor would be harder to trust than YAML.

## 4. Requirement adjustments (explicit)

| # | As asked / as built | Adjusted to | Why |
| --- | --- | --- | --- |
| A1 | "Add support for specifying subtracks" | **Finish and harden** what exists: add creation and structure gestures, and fix ordering on nested fields first | The `p` picker exists. The silent-ordering defects are the bigger risk. |
| A2 | *(new)* Phase 0 correctness fix | D1–D4 in bob-plugins and D5 in bob-cli land **before** any new gesture, and land even if Phase 1 is dropped | New gestures built on a broken compile would inherit the bug. |
| A3 | *(new)* Reorder scope | `Alt+J/K`, `Alt+Shift+J/K`, `m`, and the keyboard part of arrange move a choice **among its siblings only** and clamp with the existing bump at the ends. Only `>`, `<`, `p`, `C`, the Parent row, and (Phase 2) depth-aware drag change a parent. | Predictability. A reorder must never move pages. This matches the sibling-ring precedent. |
| A4 | *(new)* YAML order | Every editor write that changes a nested field's structure or order writes that field's declared order **as the outline pre-order**, with children declared under their parents. | `docs/records.md` already says "Declare each child under its parent". This makes that rule true by construction and removes the whole declared-vs-outline bug class for later readers and agents. Cost: the first save on an out-of-order field (the zettel's `tui`) also moves those entries. The preview says so, and no page changes. |
| A5 | `p` lands wherever the YAML puts it | A reparent lands as the **last child** of the new parent. Then `Alt+J/K` places it among its new siblings. | Deterministic and matches outliners. Today's 4th-of-10 is accidental. |
| A6 | *(new)* Loudness | Any arrangement or stage that changes a parent is **loud**: amber, bob's consequence, second Enter. Sibling reorders follow today's rules. | Moves break links. The confirmation has to show the moved paths. |
| A7 | *(new)* Remove a parent | `Ctrl+D` on a choice with children teaches instead of only echoing bob's refusal: "🧱 What is SASE? has 9 subtracks — lift them (`<`) or move them (`p`) first." **Remove and lift subtracks** is Phase 2. | bob refuses `choice_has_children` by design. The editor should point to the way forward. |
| A8 | *(new)* Initial choices in **Add field** | No nesting in v1: create the field flat, then nest | Rare. It would double the stage's complexity. bob's `field.add` already accepts `parent` if this is ever wanted. |
| A9 | Track Card `=` opens at the *field* | `=` opens at the track's **choice** (the field stays in view), so `C` adds a subtrack in one key | The track page is where you notice a missing subsection. |
| A10 | *(new, bob-cli)* Preview truthfulness | `tracks.rewrites` lists only pages whose bytes change | A loud confirmation with an inflated number teaches you to ignore it. |

## 5. Design

### 5.1 Principles

- **Intuitive.** The model is an outline you already know. The vocabulary is the
  album's own words: *subtrack* and *parent*. "Subtrack" is the glossary term for the
  choice itself, so the editor uses it even on fields with `tracks: false`. Every
  gesture has a visible button and an All-actions row. Keys follow the outliner
  idioms you already use: Vim's `>>`/`<<` become `>`/`<`. "Nest" makes a choice the
  last child of the previous sibling, and "lift" puts it right after its parent.
- **Reliable.**
  - One compile pipeline turns any tree edit into bob ops.
  - The pipeline proves its result by replaying bob's real semantics before sending
    anything.
  - bob's dry run is the confirmation.
  - One envelope, one commit, one Undo.
  - It fails closed on held outlines, a missing capability, list fields, and the depth
    cap.
- **Beautiful.**
  - Hierarchy stays quiet: hairline rails, one album hue, no per-depth colors, no
    nested boxes.
  - Labels are human-readable and keys appear only in tooltips.
  - The parts that move together are visible *before* you move them.

### 5.2 Gestures (choice selected in a single-value Choices field)

| Key | Button / All actions | Effect | Pipeline | Shown when |
| --- | --- | --- | --- | --- |
| `c` | **Add choice** | New **sibling** right after the selection (same parent). Fixes D2. | stage | choices field |
| `C` | **Add subtrack** | New **last child** of the selection | stage | single-value, `album_subtracks_v1`, held = no |
| `>` | **Nest under ‹prev sibling›** | Selection and its subtree become the last child of the previous sibling | arrangement | a previous sibling exists |
| `<` | **Lift out of ‹parent›** | Selection and its subtree land right after the parent. Later siblings stay under the parent. | arrangement | it has a parent |
| `p` | **Parent…** | Existing tree picker. Now lands as last child (A5). | stage | single-value |
| `Alt+J/K`, `Alt+↑/↓/←/→` | Move up/down | Among siblings only, subtree moves as a block, clamp + bump at ends (A3) | arrangement | as today |
| `Alt+Shift+J/K` | First/last | Among siblings | arrangement | as today |
| `m` | Move to… | Gap badges between siblings only | arrangement | as today |

Inside the add stage, focus stays in the label input, so typed `>` and `<` would land
in the text. The stage therefore takes:

- `Alt+J/K`, already used today, to slide the ghost among siblings;
- `Alt+>` / `Alt+<`, matched by `event.code` (`Period` / `Comma`), to deepen or
  shallow the ghost.

The rule is "`>`/`<` change depth; add Alt inside a text field". That is the same Alt
convention the stage already uses for `Alt+J/K`.

Rejected key choices:

- **`Tab` / `Shift+Tab`.** The Emoji Slot already uses Tab ("Tab to it and type to
  search; Tab leaves without picking"), and the modal relies on Tab for focus
  traversal.
- **`Alt+H` / `Alt+L`.** `Alt+←/→` are already documented nudge aliases, and a Vim
  user reads `Alt+H` as `Alt+←`.

### 5.3 The two stages gain a Parent row

The **add stage** (`c` / `C` / `+ choice`) and the **choice edit stage** (Enter on a
choice) both get one read-only line with a picker behind it:

```text
┌ New subtrack ───────────────────────────────────────────────────────┐
│ Parent   🧱 What is SASE? › · last of 10                  Change… p │
│ ☻  Label        [ Tools + Compute                               ]  │
│    Description  [ What SASE runs on: models, machines, and CI.  ]  │
│                                                            48/100   │
│    Siblings · ⚙️ Config, Plugins, and Services — How SASE is conf…  │
│    Under    · 🧱 What is SASE? — SASE as a whole: a meta-harness…   │
│                                              Save ⏎    Cancel esc   │
└─────────────────────────────────────────────────────────────────────┘
  New page · section/what/tools.md · N pages rewritten      (illustrative)
```

- **Parent.** The breadcrumb of the destination, plus where the choice lands among its
  siblings. `p` or **Change…** opens the existing tree picker *inside* the stage, using
  the same `albumSchemaParentPaintPicker`. A top-level choice reads `Parent  — top
  level`.
- **Description context (fixes D4).**
  - `Siblings ·` shows the previous and next *siblings*.
  - `Under ·` shows the parent's own description, so a subtrack's sentence is written
    as a boundary *inside* its parent.
  - The description stays required for new choices
    (`decisions:album-choices-carry-descriptions`).
- **Edit stage.** Changing Parent in the edit stage sends `choice.set {label?, emoji?,
  description?, parent}`, plus the placement moves, as one envelope. That makes the
  stage loud.
- **Status rule.** The status line is bob's `tracks` consequence, which becomes
  truthful after D5: new page path, moved paths, and the rewritten count.

### 5.4 Visual design of a nested field

```text
 3  Section    choices · required · walks records · groups index · subtracks
    🪝 Intro
    🧱 What is SASE?                                         ·9
    │  📜 Prompt language (macros)
    │  🤖 Agent CLIs
    ┃  🧠 Memory              ◀ selected — its rail segment takes the album accent
    │  🔁 Turn < Session < Clan < Tribe
    │  …
    │  ⚙️ Config, Plugins, and Services
    🎮 TUI
    🔍 How I use SASE
    + choice

 ⏎ edit · c add · C subtrack · > nest · < lift · p parent… · ⌥J/K move · ⋯
```

- **Rails.** A 1px rail in `--background-modifier-border` hangs from the parent's
  emoji center, like Obsidian's own list indentation guides. Indent steps align to the
  label axis (roughly 1.1em) rather than an arbitrary 0.85em. The selected choice's
  subtree turns its rail the album accent (`--bob-album-accent`) at about 40% mix:
  "these move together". There is no per-depth color.
- **Parents.** A parent row carries a quiet `·9` child count in `--text-muted`. Its
  tooltip reads "9 subtracks".
- **Field pill.** The field row gains a `subtracks` pill beside `walks records` and
  `groups index`, so the outline is visible even while the field is folded out of
  view.
- **Flat fields keep the compact chip cloud.** The first `>` in a flat field animates
  the cloud into an outline with the existing 140 ms FLIP. `prefers-reduced-motion`
  turns that off.
- **Pending moves.** A moved row keeps the accent ring. Its delta badge says what
  changed structurally: `↳ What` for nested and `↰ top` / `↰ What` for lifted, in
  place of `↑4`. The pending bar reads:

  ```text
  ↳ 1 nest · ↕ 1 move · ⏎ save · esc revert · u step back
  ```

- **Loud confirmation.** It paints bob's own words:

  ```text
  🎮 TUI: Section › → Section › 🧱 What is SASE? · 1 page moves · 3 rewritten
  ⏎ confirm save · esc revert · u step back
  ```

- **Ghost.** The add ghost is a dashed row at the landing depth. A muted `in 🧱 What
  is SASE?` crumb shows only when the ghost sits more than one row from its parent.
- **Accessibility.** Nested clouds expose `role="tree"` and `treeitem` with
  `aria-level`, `aria-setsize`, and `aria-posinset`. The polite live region announces
  "Tools + Compute, under What is SASE?, 10 of 10" and "TUI nested under What is
  SASE?". Forced-colors mode keeps the rails as `CanvasText` borders.

### 5.5 The compile pipeline (the reliability core)

The arrangement for a Choices field becomes a **tree projection**: a parent map plus
the sibling order under each parent. It is painted in pre-order. Every structural
gesture (`>`, `<`, sibling nudges, `m`, drag, and the stages' Parent placement) edits
that projection. Then, on Enter:

1. **Target declared order** = pre-order of the projected tree (A4).
2. **Parent ops.** Emit `choice.set {parent}` for every choice whose parent changed.
   Emit them **top-down in target pre-order**, so a parent is always final before its
   children are assigned and no intermediate state forms a cycle. A choice is routed
   through a transient `parent: null` only when its new parent is *currently* its
   descendant.
3. **Order ops.** Run the existing `schemaArrangeAbsoluteOrderOps(savedDeclared,
   targetDeclared)` over the **declared** order. This is the fix for D1 and D2: the
   saved scope is the YAML order bob indexes, not the painted order.
4. **Prove it locally.** Replay those ops with bob's semantics on (declared order,
   parents). bob removes an entry before re-inserting it, and positions are
   zero-based. Run the plugin's `albumChoiceOutline` on the result and require it to
   equal the projection exactly: same parents and same sibling order. Any difference
   means `compile-mismatch` and nothing is sent. This is today's guard, moved into the
   right space.
5. **Validate locally before asking bob.** Depth must be ≤ 16, the field must be
   single-value, and the outline must not be held. Each failure teaches rather than
   sending.
6. **Ask bob for the dry run.** It previews the envelope and returns its `tracks`
   consequence. Loudness follows A6.
7. **Apply and check.** One envelope is applied under the guarded session, which makes
   one commit with one inverse. `schemaArrangeCheckPredicted` then compares
   **outlines**, not raw orders.

`c` and `C` reuse steps 1–4 for their single `choice.add`:

- `position` is computed in declared space from the landing sibling slot;
- `parent` comes from the stage;
- when the field's YAML is out of outline order (A4), the same envelope also carries
  the tidy moves.

`p` becomes `choice.set {parent}` plus the moves that put the choice last among its
new siblings.

**Why not a new bob op?** I considered a bob-side
`choice.place {field, value, parent, index}`, where `index` counts siblings and bob
moves the subtree contiguously and returns an order-restoring inverse. It would put
outline semantics in one owner and help CLI and agent authors. But:

- every editor gesture already maps onto ops bob accepts today;
- the local replay makes the plugin self-verifying;
- a new op couples Phase 0 to the release train and a capability gate.

Reopen this if agents start editing outlines through `bob albums update` often. At
minimum, the `docs/records.md` op table should say `position` indexes the
**declared** list, with a pointer to the outline.

### 5.6 Entry points

- **Album card editor:** the `C` / `>` / `<` / `p` keys, the hint strip, and All
  actions ("Add subtrack under 🧠 Memory", "Nest under 🤖 Agent CLIs", "Lift out of
  🧱 What is SASE?").
- **Track Card:** `=` and **⊞ Schema** open the editor with the track's **choice**
  selected (A9).
- **Track Card Tracks cabinet (Phase 2):** a faint `＋ subtrack` ghost row under the
  current choice's branch opens the editor in the add stage with Parent preset. It
  follows the existing `＋ Add description` / `＋ Add summary` ghost precedent. It is
  render-time only (`decisions:cabinets-absorb-catalogs-at-render-time`) and never
  writes on paint.
- **Not added:** Record Card inline creation of new choices, or Mac Capture creation.
  Mac Capture stays a thin client (`decisions:mac-capture-is-a-thin-client`), and
  capture never touches tracks
  (`decisions:album-tracks-are-stored-projections`).

### 5.7 Edge cases and fail-closed behavior

| Situation | Behavior |
| --- | --- |
| `list: true` field | `C`, `>`, `<`, and `p` are absent from the strip. All actions shows them disabled with "Subtracks need a single-value field" (bob would refuse `choice_parent_list_field`). |
| Held outline (`album_choice_parent_invalid`) | Structural gestures are disabled with "Fix the outline first — y jumps to the lint line". Reorders run in declared order, exactly as for a flat field. |
| Report lacks `album_subtracks_v1` | Structural gestures are hidden. This also fixes D6. |
| Depth would exceed 16 | `>` bumps and announces "Already 16 levels deep". Docs recommend 2–3. |
| `>` on a first sibling / `<` on a root | Bump plus an announcement. No-op. |
| Moved page was hand-edited | bob's existing guard keeps it as `album_track_orphan`. The loud preview names it. |
| Two panes or a stale fingerprint | Unchanged: refuse and repaint, never rebase silently. |
| Close during save | Unchanged: finish and show a Notice. |
| Mobile | Read-only, unchanged. |

## 6. Alternatives considered

| Alternative | Verdict |
| --- | --- |
| **Status quo + YAML (`y`)** | Rejected. No consequence preview, it can hold a field, and reparenting moves pages blind. |
| **Picker only (today) + a Parent row** | This is Phase 1's minimum, but on its own it leaves D1–D5 and no in-place nesting. |
| **A dedicated "Outline" modal per field** | Rejected. It would be a second editor with a second selection model, would duplicate the arrangement engine, and would break the "one card editor per species" idiom. |
| **Drag only (Notion-style)** | Rejected as the primary path because the editor is keyboard-first. Kept as Phase 2: horizontal offset picks depth among the valid depths at that gap, and the caret shows the target crumb. |
| **Reorder crosses parents (Workflowy-style)** | Rejected (A3). Silent reparenting moves pages. |
| **bob `choice.place` op** | Deferred (§5.5). |
| **Nesting by label or path-like keys** | Already rejected by `decisions:album-subtracks-nest-by-choice-parent`. |

## 7. bob-cli change (D5)

In `tracks_for_field` (`src/native/albums/update/ops.rs:2979`), seed `rewrite_keys`
only from keys whose breadcrumb, path, label, sibling position, or own projected
content changed. Then add *those* keys' rings and ancestors. Better still, compute
`rewrites` the way the epic plan defined it: "the other track pages whose bytes
change". Diff the planned page bytes before and after, since the track planner already
renders both. Add a test where a description-only `choice.set` on a nested leaf
reports at most that leaf's page and the pages that embed its label, and a test where
an outline-neutral `choice.move` reports no rewrites.

This is a JSON *value* fix, not a contract change, so it gets no `!`
(`decisions:bob-cli-releases-ride-a-daily-train`). Update `docs/records.md` if the
exact definition of `rewrites` changes.

## 8. Phasing and verification

**Phase 0: correctness (bob-plugins `bob-ledger-tools`, plus D5 in bob-cli)**

- Add a tree projection and declared-order compile in a new DOM-free fragment, for
  example `241xd-plugin-schema-outline-model.js`. Fragments must stay ≤ 1000 lines.
- Make reorders sibling-scoped, fix `c` positioning, make `p` land last, show sibling
  "Nearby", and gate on the capability.
- Tests:
  - unit fixtures with *out-of-convention* YAML (the zettel shape);
  - a property test: random trees × random gestures → compile → replay with bob
    semantics → the outline equals the projection;
  - a real-bob writer e2e (`scripts/obsidian-album-schema-writer-e2e.cjs`) for nudge,
    add-after-child, and reparent-lands-last, with Undo round-tripping to the original
    bytes.

**Phase 1: authoring**

- `C`, `>`, `<`, the Parent row in both stages, rails and accent subtree, delta
  badges, the loud confirmation, Track Card `=` selecting the choice, and the
  remove-a-parent teaching line.
- Docs: `docs/albums.md` (bob-plugins) and its key table, plus the bob-cli docs mirror.
- A real-Obsidian CDP walkthrough with light/dark screenshots at about 375 px:
  - create "Tools + Compute" under What;
  - nest TUI;
  - lift it back;
  - Undo;
  - confirm one commit per save.

**Phase 2: polish**

- Depth-aware pointer drag.
- The Tracks-cabinet `＋ subtrack` ghost.
- **Remove and lift subtracks**: lift the children to the grandparent, then
  `choice.remove`, in one envelope with one Undo.

Each phase ends with `npm run build`, `npm test`, `npm run docs:check`, and
`bob plugins sync`, and with `just check` for bob-cli.

## 9. Governing decisions and a proposed record

- **Cited:**
  - `decisions:album-subtracks-nest-by-choice-parent` (the schema shape; reparenting
    moves pages);
  - `decisions:album-tracks-are-stored-projections` (the editor never writes tracks;
    `bob albums sync` does);
  - `decisions:tree-notes-walk-sibling-rings` (sibling scope);
  - `decisions:album-choices-carry-descriptions` and
    `decisions:album-fields-carry-descriptions` (a new subtrack still needs its
    sentence);
  - `decisions:q-and-ctrl-bracket-mirror-esc` (the picker and stages);
  - `decisions:cabinets-absorb-catalogs-at-render-time` (the Tracks ghost);
  - `decisions:bob-cli-releases-ride-a-daily-train` (D5 is additive).
- **Proposed new record** (for the planner to mint through `/sase_memory_write`):
  **"Album editor reorders stay among siblings; structure changes are explicit"**:
  - `Alt+J/K`, `m`, and keyboard arrange never change a parent;
  - only `>`, `<`, `p`, `C`, the Parent row, and depth-aware drag do;
  - editor writes keep the declared YAML in outline pre-order.
  - Rejected: parent-crossing reorders and arbitrary-slot reparents.
  - Reopens if Bryan prefers Workflowy-style crossing moves.

## 10. Open questions for Bryan

1. **A4 tidy-on-write.** Is it acceptable that the first structural save on
   `sase_blog_zettel.section` also moves `tui` below `automation` in the YAML? It has
   no page effect and the preview shows it. If not, the compile can emit the minimal
   anchor-based moves instead, at the cost of keeping declared and outline order
   apart.
2. **Keys.** `>` / `<` (Vim) with Alt inside text fields. Or would you rather have
   them only as buttons and All-actions rows?
3. **Word choice.** Should the button and hint read "subtrack" even on fields with
   `tracks: false`? (I recommend yes; the glossary defines the choice itself as the
   subtrack.)

## Recommended solution

Ship it, in the order that makes the editor **trustworthy before more capable**.

1. **Phase 0 now (bob-plugins + one bob-cli fix):**
   - Fix D1–D4: arrangement on nested fields compiles in declared order through a
     tree projection. Reorders stay among siblings. `c` adds a sibling in the right
     slot. `p` lands the choice as the last child. "Nearby" shows siblings and the
     parent.
   - Every editor write that changes a nested field's structure or order writes the
     YAML in outline pre-order.
   - Gate parent gestures on `album_subtracks_v1`.
   - In bob-cli, fix the `tracks.rewrites` over-report (D5) so the previewed
     consequence is true.
2. **Phase 1, the feature you asked for:**
   - `C` **Add subtrack** under the selected choice.
   - `>` **nest** and `<` **lift**, as previewed arrangement moves that are always
     loud when pages move.
   - A **Parent** row in the add and edit stages, with Siblings / Under description
     context.
   - Quiet hairline tree rails, plus an accent on the subtree that moves with the
     selection.
   - `↳`/`↰` delta badges and bob's own consequence text as the confirmation.
   - Track Card `=` selects the track's choice, so adding a subtrack while reading
     its parent is `=` `C`, type the label, type the sentence, Enter.
3. **Phase 2:** depth-aware drag, the Tracks-cabinet `＋ subtrack` ghost, and
   remove-and-lift.

No bob contract change is needed for the feature itself. All of it maps onto
`choice.add {parent, position}`, `choice.set {parent}`, and `choice.move`, which bob
0.7.0 already accepts and previews. The plugin proves each envelope locally by
replaying bob's semantics before bob ever sees it.
