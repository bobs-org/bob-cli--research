# Task anatomy marks: only note bullets wear the dot

> **Research query:** Should Bob extend its custom req and drawer bullet icons so that
> only "note bullets" — task sub-bullets that can live in a drawer, top-level only when
> the task has no reqs — keep Obsidian's default dot, while every other sub-bullet
> (reqs, link bullets, drawer headers, log bullets) gets a fitting symbol that makes a
> task's anatomy clear at a glance? Critique the plan, call out justified requirement
> changes, and recommend an intuitive, reliable, and beautiful design, including a new
> "note bullet" glossary term and a decisions strand capturing the most important
> task-anatomy decisions.

![Task anatomy infographic: today only about 14% of dotted rows under tasks are notes; each task-child role gets one quiet stroke mark while note bullets keep the dot; notes live loose, in a Notes drawer, or in the project Notes section depending on the task; the REOPEN LOG and Gmail wire classifier fixes come first; and the display-only change ships in layers](task_anatomy_marks_infographic.png)

## Bottom line

**Build it — all five researchers and the lead say yes.** The request completes a shape
grammar Bob already committed to in `docs/task-requirements.md:420-421`: *"a square for
a task, a ring for a Task Link, a **diamond** for a requirement, a tray for a drawer, a
dot for a note."* Today the last clause is false: cld measured ~4,770 dotted rows under
tasks in live notes and only **~13.6% are notes** — the rest are log entries (~2,795),
log headers (~834), and managed link lines (~494). The dot currently means "some line";
after this change it means "your words".

**[The consolidated design](#the-consolidated-design):** keep the native dot as the note bullet's mark and give
every other sub-bullet a quiet, monochrome stroke glyph in the same 16×16 /
`~0.10em`-stroke language the requirement diamond and drawer tray already speak — a
per-kind translation of each managed line's existing emoji (chain for ⛓️, calendar for
🗓️, wilted stem for 🥀, …), the inline emoji suppressed at rest, and one shared faint
**vertical timeline tick** on every log entry. Display-only: zero bytes change, zero
migration, a toggle restores native Markdown, and the caret line always reveals source.

**[Two classifier bugs](#two-classifier-gaps) are prerequisites**, both now tracked: `bob-cli-rt` (📬 REOPEN LOG
classifies as an authored note, so tidy scoops a managed log into Notes) and new
`bob-cli-sn`, filed from this consolidation after verifying gem's discovery (a direct
link-only Gmail wire bullet is also scooped into Notes, silently unwiring thread watch).
The same pass must fix the [orphan-dot relation row](#defects-in-the-screenshot) visible at the top of the screenshot.

## Is this a good idea

Yes, with high confidence, for four reasons the reports independently converged on:

1. **It finishes a committed design language.** Diamond, tray, and ring each won their
   own research cycle; "a dot for a note" is the only promised clause never enforced.
2. **The dot carries no information today** (86% of dotted rows are not notes). The
   change turns the left gutter into a pre-attentive map: scope (◇), words (•),
   containers (tray), wiring (link glyphs), history (log glyphs + ticks).
3. **Display-only and cheap to reverse.** No bytes, no capture grammar, no migration;
   plugin-off, source mode, GitHub, and mobile read ordinary Markdown.
4. **The storage rule already holds** ([0 tidy repairs](#anatomy-in-code-and-on-disk)), so rendering can trust the
   anatomy; only the 10-minute settle window needs a graceful (do-nothing) story.

The real risks, and the design's answers: **icon confetti** (quiet hierarchy: uniform
muted ink, uniform stroke language, loudness ∝ actionability; notes and reqs stay
loudest); **classifier drift across Rust + four plugin twins** (REOPEN and the wire
bullet prove it: one Rust authority + shared conformance vectors, unrecognized rows keep
the truthful native dot); **two renderers plus the Mac** (reuse the drawer-mark
machinery; Mac later via additive annotation); **per-keystroke cost** (one cached
anatomy scan per document version with a `#task` prefilter, like the existing req and
drawer forests).

**Approaches considered and rejected** across the swarm, unanimously: callout/card
containers or container drawers for zones (rewrites bytes, fights the outliner —
already rejected by the 202611 req-display research); zone background washes, rails, or
brackets (geometry-brittle across Live Preview/Reading/Mac); restyling notes instead of
structure (inverts the request; notes are the 14%); doing it with per-renderer pattern
matching instead of one classifier (drifts, see REOPEN).

## What is already established

*All reports agree; lead-verified.*

### Anatomy in code and on disk

**The anatomy already exists in code and on disk.** `src/native/task_children.rs`
(`TaskChildKind`) and `src/native/task_block_layout.rs` define the species and six
writer zones: 1 Cancel Log → 2 managed links (DEPENDS ON, BLOCKS, MOVED, legacy
SUB-PROJECTS, LINKS, LINKED FROM) → 3 reqs with their subtrees → 4 authored (loose
notes, nested `#task` subtasks) → 5 drawers (NOTES first on a req-owning task) → 6 logs.
Zone order is a writer rule plus `bob task tidy`, never a validity rule. The user's
"top-level only when no reqs" rule is already enforced on disk: a req-owning task files
direct notes into `- **Notes**` (born with the first note), the first-req gesture scoops
existing loose notes, a `^prj` task always uses the project note's `## Notes` section,
and cld's live run of `bob task tidy -f json` found **609 open tasks, 0 repairs
needed**. This request is about *seeing* that order, not creating it.

### Marks already shipped

**Two marks are already shipped** in `bob-ledger-tools` with a battle-tested pattern:
req diamonds (`264-plugin-task-reqs.js`) and drawer trays
(`264-plugin-task-drawer-marks.js` + `styles.css` ~8477-8650): hide
`.cm-formatting-list .list-bullet`, paint an SVG mask in `::before` inside a 0.95em
slot, reveal the native marker on the caret line, mirror via `li::marker` suppression in
Reading view, fade under closed owners, handle forced-colors, and pin geometry with
`scripts/obsidian-task-drawers-look-e2e.cjs`. The Mac already draws reqs and trays from
bob's annotations, never from bytes (`decisions:mac-capture-is-a-thin-client`).

### Defects in the screenshot

**The screenshot's defects** (`~/tmp/screenshots/20261201_101300.png`, re-inspected by
the lead):

1. **Orphan dot above `🪢 linked from`.** Root cause verified in bob-plugins: the
   relation chip widget replaces from after the list marker to line end
   (`278-plugin-relation-model.js`, `Decoration.replace` starting at
   `line.from + marker[0].length`), while `.bob-dep-row` is `inline-flex` with
   `max-width: 100%` and `.bob-relation-row.is-labelled .bob-relation-entry` sets
   `flex-basis: 100%` (`styles.css:1304-1317,1564-1566`) — the widget's intrinsic width
   forces it to wrap onto its own line below a stranded native dot. cld and gem
   diagnosed this independently and identically.
2. **Log headers wear dot + loud emoji + bold caps** — double markers, and archival
   history visually shouts louder than live reqs and notes.
3. **Log entries wear the exact dot notes wear**, so human prose and machine history
   are indistinguishable on the left rail.
4. The req diamond, the req's child note dot, and the Notes tray are already correct.

### Two classifier gaps

**Two classifier gaps** (the reliability story):

- `ManagedLogKind` covers only Cancel/Schedule/Work/Rotten (lead-verified in
  `task_children.rs`), while Gmail writes `📬 **REOPEN LOG**`
  (`gmail/sync/reopen_plan.rs`) and `docs/reference/vault-format.md` lists it in the
  closed registry. cld reproduced `bob task tidy` filing a REOPEN LOG into a new Notes
  drawer. Tracked: **`bob-cli-rt`** (READY, +2).
- A direct link-only `- [[mail/…]]` wire bullet classifies as `Authored`, and
  `task_block_layout.rs` `is_loose_note()` (line 176) plus the scoop condition (line
  566) exclude nothing, while the Gmail watch scan (`gmail/sync/scan.rs`) only matches
  **direct** children — so one tidy on a req-owning Gmail task silently unwires the
  thread watch. gem found this; the lead verified each hop and filed **`bob-cli-sn`**
  (READY, linked to `bob-cli-rt`; same scoop mechanism, coordinate the fix).

[The classifier scoop-failures diagram](#figure-classifier-scoop-failures) shows both rows
falling through `Authored` into Notes, and the proposed registry fix and scoop guard that
keep managed history out and thread watch wired.

<div id="figure-classifier-scoop-failures">

```mermaid
---
title: "Why must the task classifier be fixed first?"
accTitle: "Two classifier gaps and their proposed fixes"
accDescr: "On tasks with requirements, REOPEN LOG and Gmail wire bullets are classified as authored and scooped into Notes. Explicit log recognition and a wire scoop guard would prevent that shared failure; the wire must remain a direct child for Gmail watch."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 20
    wrappingWidth: 220
---
flowchart TD
  subgraph TODAY["Today: on tasks with requirements"]
    direction TB
    LOG0["`**REOPEN LOG**<br/>Managed history header`"]
    WIRE0["`**Gmail wire**<br/>Direct link-only bullet`"]
    NOTES["`**Authored fallback**<br/>Tidy scoops either into Notes`"]
    HISTORY0["`**Managed history misplaced**<br/>Filed as a note`"]
    WATCH0["`**Thread watch disconnected**<br/>Wire no longer direct`"]
    LOG0 -->|classified as authored| NOTES
    WIRE0 -->|classified as authored| NOTES
    NOTES -->|log case| HISTORY0
    NOTES -->|wire case| WATCH0
  end
  subgraph FIX["Proposed: recognize and protect each kind"]
    direction TB
    LOG1["`**REOPEN LOG**<br/>Managed history header`"]
    WIRE1["`**Gmail wire**<br/>Direct link-only bullet`"]
    HISTORY1["`**Managed log recognized**<br/>Kept outside Notes`"]
    WATCH1["`**Thread watch preserved**<br/>Wire stays direct`"]
    LOG1 -.->|explicit log registry| HISTORY1
    WIRE1 -.->|wire scoop guard| WATCH1
  end
  HISTORY0 ~~~ LOG1
  WATCH0 ~~~ WIRE1
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class LOG0,WIRE0,LOG1,WIRE1 focus
  class NOTES,HISTORY0,WATCH0 risk
  class HISTORY1,WATCH1 outcome
  class LOG1,WIRE1,HISTORY1,WATCH1 proposed
  style TODAY fill:none,stroke:#C0392B
  style FIX fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_On tasks with requirements, classification fixes prevent Notes from swallowing managed history or the direct Gmail wire that keeps thread watch connected._

</div>

## The consolidated design

**The invariant: every default dot inside a task block is a note bullet, and every
non-note row wears a purpose-built mark from one stroke family.**

**Reader question:** Which marker does this task child wear?

**Caption:** A nested task keeps its checkbox, a requirement its diamond, a drawer
header its tray (all unchanged); a managed link or log header gets a quiet stroke glyph
in the marker slot; every row inside a log gets one shared timeline tick; and the
remainder — the note bullet — is the only row that keeps Obsidian's default dot. The
classifier is closed, so notes are a remainder, never a heuristic over prose.

![Task-child marker classifier](task_anatomy_marks__final_assets/classifier.svg)

Rendered size: 839 × 1156 px; fit scale: 77.2% (mermaid-cli 12.0.0, Highlights PDF
config; source: `task_anatomy_marks__final_assets/classifier.mmd`).

### The marks

| Role | Example bytes | Mark | Ink |
| --- | --- | --- | --- |
| Task / nested `#task` subtask | `- [ ] … #task` | checkbox (unchanged) | lane styling |
| Requirement | `- [ ] no #task` | ◇ ◆ slashed → (unchanged) | owner hue |
| Drawer header | `- **Notes**` | tray; dashed when empty (unchanged) | owner hue, muted |
| **Note bullet** | plain bullet anywhere eligible | **native dot — the only dot** | native, untinted |
| Managed link, authored input | `- ⛓️ **DEPENDS ON:**`, `- 🪢 **LINKS:**` | per-kind stroke glyph (chain; knot) | `--text-muted`, ~0.85 |
| Managed link, generated/frozen | BLOCKS, LINKED FROM, MOVED, legacy SUB-PROJECTS | same family glyph, fainter | ~0.68, grayscale under MOVED |
| Log header | `- 🗓️ **SCHEDULE LOG**` (+ WORK, ROTTEN, CANCEL, REOPEN) | per-kind stroke glyph (calendar, wrench, wilted stem, circle-slash, reopen loop) | `--text-muted`; label muted semibold |
| Log entry (any log) | `- *2026-11-29 10:11* — …` | one shared vertical timeline tick, ~0.55em | `--text-faint` |
| Gmail wire bullet | direct link-only `- [[mail/…]]` | outline envelope glyph | `--text-muted` |
| Pasted checklist / ordered list under notes | `- [ ]` / `1.` | native checkbox / number (untouched) | native |

### Visual language

- **One stroke family:** every glyph is a 16×16 `viewBox`, `fill="none"`, stroke 1.75,
  round caps/joins, drawn as a CSS mask in the existing 0.95em marker slot → ~0.10em
  rendered stroke; the look-e2e pins each within 5% of the diamond's stroke, exactly as
  the tray is pinned today. Start from gem's path library.
- **Hierarchy = actionability:** task headline > reqs (owner hue) > notes + drawers >
  managed links (muted) > logs (faintest). State rides fill and ink, never shape.
- **The glyph comes from the classified kind, not the line's bytes**, so emoji-less
  legacy headers (`- **ROTTEN LOG**`) still get their mark, and nothing double-icons.
  The inline emoji is suppressed at rest (Live Preview `Decoration.replace` on
  non-caret lines; Reading view span wrap) and restored on the caret line, in source
  mode, on toggle-off, and plugin-off. Chip widgets drop their own label emoji under
  the gate class so the slot glyph is the single identity.
- **Closed owners** fade the whole gutter (`grayscale(1)`, opacity 0.58 — today's tray
  rule). **Folded log headers** append ` · n` in tabular numerals, like folded drawers.
- **Honest everywhere:** caret-line reveal, forced-colors (`CanvasText`/`GrayText`),
  reduced-motion, no new focus stops, labels announced once (glyphs are decorative;
  the text already names the row). Unrecognized or malformed rows keep the truthful
  native dot — "truthful or neutral", the task-link-ring rule.

### Before and after

*The screenshot's task, glyphs shown as stand-ins.*

```text
AFTER — only note bullets wear •; zero Markdown bytes change:
[ ] # Rank each task link with a number starting at 1! … ^ranked-task-links
  ↙ linked from  SUPERSEDES ×…  SUPERSEDES ×…  +     (glyph on the label's line; orphan dot gone)
  ◇ Every next task should be required to have a rank too?!
    • WIP task ranks should be optional (only when rolled)…
  ⊟ Notes
    • This should work well with ⊖ bob#^numbered-capture-refs!
  ▤ SCHEDULE LOG                                      (muted; folds to "SCHEDULE LOG · 2")
    ╷ 2026-11-26 → 2026-11-21 — 🍅 pulled into today's Pomodoro
    ╷ 2026-11-26 — 🎲 P0 → P1 · in 6 (3–8) days
  ⚘ ROTTEN LOG                                        (muted; folds to "ROTTEN LOG · 4")
    ╷ 2026-11-29 10:11 — 🤷 no reason given · kept 1× at P1
    ╷ 2026-11-26 — 🍂 Next → Ready · after 2 keeps
```

`↙ ▤ ⚘ ╷` stand in for the monochrome stroke SVGs. The eye now splits the block into
wiring → scope → words → history without reading a word, and the in-entry emoji
(🍅 🎲 🤷 🍂) regain their job as the only color in the history zone.

### Where a note bullet lives

*Unchanged behavior, now visible.*

**Reader question:** Where does a new note bullet file? **Caption:** A project task
always files notes in the note's `## Notes` section; a req-owning task files them in a
Notes drawer born with the first note; a zero-req task keeps them as top-level note
bullets — implicit Notes members. (Figure carried from the grk report.)

![Note-bullet home](task_anatomy_marks__grk_assets/notes-home.svg)

Rendered size: 682.5 × 562 px; fit scale: 95.6%.

## Adjustments to the request

*Explicit, as asked.*

1. **"Log bullet" covers the header and every row inside the log.** Entries cannot
   live in a drawer, so they are not notes; they are the majority of rows and get the
   single quietest mark. (Unanimous.)
2. **The note-bullet definition is positive and classifier-backed**, not literally
   "can go in a drawer": req-child notes, drawer notes, nested notes, split stubs, and
   zero-req loose notes are all note bullets; a note containing a link is still a note;
   a checkbox or ordered item under note content keeps its native marker and is never a
   req. Drawer eligibility alone misfires both ways (split stubs live in drawers; wire
   bullets must not).
3. **Nested `#task` subtasks are a named non-note kind** that keeps its checkbox and
   may sit top-level even on a req-owning task; the "top-level only without reqs" rule
   applies to notes only.
4. **A misfiled top-level note keeps the plain native dot** — no repair ink, no new
   glyph; tidy files it after the settle window. (Majority call, [the misfiled top-level note](#the-misfiled-top-level-note).)
5. **Direct link-only Gmail wire bullets are structural, not notes** (envelope glyph),
   and the scoop must learn to leave them alone — `bob-cli-sn`, filed from this
   research. (New since the request; gem's discovery, lead-verified.)
6. **Prerequisite bugs first:** `bob-cli-rt` (REOPEN LOG joins the managed-log
   registry in Rust and all four plugin twins) and `bob-cli-sn`, else the new grammar
   draws dots on Bob-owned lines and tidy keeps corrupting them.
7. **Display-only, Obsidian-first.** No bytes, no capture-grammar bump, no vault
   migration; Bob Mac Capture follows in a decoupled phase via an additive per-line
   annotation (thin-client decision). No `!` marker is needed
   (`decisions:bob-cli-releases-ride-a-daily-train`); the Mac-phase JSON field is
   additive.
8. **The decisions strand is one composing record**, not a restatement of its sources
   ([the shape of the decisions strand](#the-shape-of-the-decisions-strand)).
9. **The dot guarantee applies to recognized rows in settled rendering.** Source mode,
   caret lines, disabled marks, and unrecognized syntax show readable native Markdown;
   a truthful fallback beats hiding every unexplained dot. (cdx.)

## Where the reports disagreed

### What goes in the marker slot of managed link lines and log headers

The one substantive design split, a spectrum of four positions:

| Position | Slot content | Champion |
| --- | --- | --- |
| Hide-only | Nothing; the source emoji in the text is the identity | grk |
| Emoji promoted | The line's canonical emoji drawn in the slot, inline emoji hidden | cld |
| Family glyphs | One link glyph + one history glyph, monochrome | cdx (mus as fallback) |
| Per-kind glyphs | A monochrome stroke glyph per kind, inline emoji hidden at rest | gem, mus |

**Call: per-kind monochrome stroke glyphs that translate the existing emoji 1:1, with
the inline emoji suppressed at rest.** Reasoning:

- **Against hide-only (grk):** an emoji-less legacy header (`- **SCHEDULE LOG**`) is
  left with nothing in the gutter, the text column stops aligning with the diamond/tray
  column, and multicolor emoji remain the loudest thing in an archival zone. grk's own
  design still needs one new drawing (the tick), so "zero new glyphs" isn't actually on
  the table.
- **Against emoji-in-the-slot (cld):** cld's design already pays the full cost of the
  suppression machinery (its slot emoji is classification-driven and the inline copy is
  hidden), so the only remaining difference is emoji vs. monochrome in the slot — and
  monochrome wins on cohesion with the diamond/tray stroke language, on hierarchy
  (bright ❌🥀🧱 invert the loud-to-quiet order), on dark/forced-colors adaptation
  (CSS masks tint; color bitmaps don't), and on LINKS vs. LINKED FROM (same 🪢 emoji,
  distinguishable shapes).
- **Per-kind over per-family:** the confetti risk comes from color variety, not shape
  variety; a uniform-ink, uniform-stroke set reads as one quiet system (compare SF
  Symbols sidebars). Today the emoji already give Bryan per-kind recognition at a
  glance; collapsing to one "history" glyph would regress that. Because each glyph is
  the monochrome translation of an emoji Bryan already knows, the new vocabulary is
  effectively zero (cld's own best argument, kept).
- **Named fallbacks, in order**, if real use disagrees: (a) collapse log headers to one
  history glyph and links to one knot (cdx's set); (b) keep glyphs but stop hiding the
  inline emoji (cld's "option A" / mus's zone marks — the fallback if the
  `Decoration.replace` suppression proves fragile; see cld's rendered comparison in
  [task_anatomy_marks__cld_assets/anatomy_mockup.png](task_anatomy_marks__cld_assets/anatomy_mockup.png)).

gem's concrete 16×16 path library (§5.4 of the gem report) is the right starting point
for the glyphs; its directional LINKS ↗ / LINKED FROM ↙ variants are an optional
refinement inside the knot family.

### The log-entry mark

All five agree every row inside a log gets **one shared, quietest mark** (never per-log
icons). Shape split: horizontal dash (cdx, cld), vertical tick (grk), timeline
commit-node `╵◦╷` (gem). **Call: grk's vertical timeline tick** (16×16, `M8 4.6v6.8`,
stroke 1.75, drawn at ~0.55em, `--text-faint`): gem's objection to the horizontal dash
is decisive (it mimics the raw `-` that caret-reveal shows, making rest state look like
edit state), and the commit-node is busier than needed at 4-12 entries per log while
its circle flirts with the depth-2 `◦` and the task-link ring. The commit-node stays on
the table as the ornate alternative if Bryan prefers it visually.

### The misfiled top-level note

*Req-owning task, settle window.*

cld proposed a repair-orange dot; cdx, mus, and gem all keep it a plain native dot.
**Call: plain native dot, 3-1.** It *is* a note; placement is "a writer rule plus
`bob task tidy` … never a validity rule" (`docs/task-requirements.md`), and an orange
nag while typing punishes exactly the moment the contract says to tolerate. A hover
diagnostic could be added later, default off, if drift ever becomes common (it is not:
0 repairs vault-wide).

### Link-containing bullets

cld called the Gmail wire bullet a note (ADJ-5); gem showed it cannot live in a drawer
without breaking watch. The lead verified gem's chain end-to-end (see [two classifier gaps](#two-classifier-gaps)), so **wire
bullets are structural** — they get a muted envelope glyph and a scoop guard
(`bob-cli-sn`) — while **split stubs (`- [[#^id|Alias]]`) and any note that merely
contains a link remain note bullets** (unanimous otherwise): dot plus the existing
inline task-link ring, never a second ring, never a dependency inference.

### The shape of the decisions strand

cdx and gem drafted rich synthesis records; cld warned (ADJ-7) that a restating record
becomes a design doc, which the decisions web forbids, and grk split the difference
with a "composing" record. **Call: one composing decision** — it states the claim (one
anatomy, one classifier, one marker grammar) at full strength, lists the species,
zones, and homes as the claim's content, and cites each prior decision for its own
mechanics instead of re-explaining them. Draft in [memory drafts](#memory-drafts).

### Minor calls

- **Toggle:** one new `Toggle task anatomy marks` (body class
  `bob-task-anatomy-marks`, default on); existing req/drawer toggles unchanged (cdx,
  cld over grk's fold-with-alias — don't silently repurpose a learned command; fold
  later if Bryan wants).
- **Nested-note depth styling:** none; same dot at every depth (grk ADJ-5 —
  depth belongs to indentation, the lesson of the req redesign).
- **No forced Notes headers** for visual uniformity; Notes is born only with content.
- **Don't recognize arbitrary "…LOG" headings**; the managed registry stays closed and
  explicit (cdx).

## Implementation recommendation

### Architecture

*Classify once, draw everywhere.*

1. **bob-cli (authority).** Land `bob-cli-rt` and `bob-cli-sn`. Add a pure
   `task_anatomy` role model mapping every list line under a `#task` to one role —
   `subtask | req | drawer | note | managed_link(kind, generated) | log_header(kind) |
   log_entry | wire | plain_checklist` — composed from `task_children`, `task_reqs`,
   and the drawer recognizer (direct-child classification alone is not enough: the
   display also needs req-local notes, log entries, and stubs — cdx). Ship shared
   **TA conformance vectors** (`tests/fixtures/task_anatomy/`) covering every edge case
   in the acceptance list. No CLI surface.
2. **bob-plugins / bob-ledger-tools (renderer).** One `taskAnatomyForest(doc)` — a
   single WeakMap-cached scan per document version with a `#task` prefilter, composed
   from ledger-tools' *own* twins (cld verified that copying the navigation twin
   collides on 9 global names in the shared fragment scope). The TA vectors run against
   it in unit tests, so the dot-promise is pinned by data, not copied code. Consider
   folding the existing drawer-mark scan into it so the document is walked once.
3. **Live Preview:** line decorations with `data-bob-anatomy`, `-kind`,
   `-owner-state`, `-log-count`; CSS mask glyphs in `.cm-formatting-list::before`
   (the tray pattern); `Decoration.replace` over the leading emoji+space on non-caret
   lines; rebuild selection-dependent ranges only on active-line change.
4. **Reading view:** postprocessor sets the same attributes on `li`; suppress **both**
   `li::marker` and `li > .list-bullet` (gem's hardening for modern Obsidian DOM); wrap
   the leading emoji in a hidden span; restore originals on unload/toggle.
5. **Relation wrap fix in the same pass:** wrap chip-widget label emoji in a hidden
   span under the gate, and bound `.bob-relation-row.is-labelled` width
   (≈ `calc(100% - 1.5em)`, `vertical-align: top`) so the widget shares the marker's
   first line while `SUPERSEDES` entries still stack. Keep every chip action, link,
   tooltip, and keyboard behavior; each row has exactly one marker owner (no second
   ring on stubs, no painting over req states).
6. **Toggle:** `Toggle task anatomy marks`, persisted, default on, popout-synced;
   existing req/drawer/task-link toggles untouched.
7. **Acceptance:** extend the look-e2e pattern (real Obsidian; computed `::before`
   mask geometry + screenshots) across Live Preview × Reading × light/dark × caret
   on/off × open/closed owner × toggle on/off, plus the TA-vector semantics suite and
   a perf comparison against the unchanged baseline (no per-row vault reads, no
   whole-doc rescan on cursor moves). Then `npm run build`, `npm test`,
   `bob plugins sync`.
8. **Mac (optional, decoupled):** additive `anatomy: {role, kind}` on capture-preview
   and idle-agenda lines (older clients `decodeIfPresent`-ignore it); Swift draws the
   same gutter from annotations only; gate on the exact-SHA macOS CI run.

### Phasing

| Phase | Repo | Content |
| --- | --- | --- |
| 0 | bob-cli (+ twins) | `bob-cli-rt` + `bob-cli-sn`: REOPEN LOG and wire bullets classify correctly everywhere |
| 1 | bob-cli | `task_anatomy` role model + TA vectors + `docs/task-anatomy.md` |
| 2 | bob-plugins | Anatomy forest, glyph CSS, emoji suppression, relation wrap fix, toggle, look-e2e, sync |
| 3 | memory | Note Bullet glossary strand, `task-block-anatomy` decision, pointer touch-ups |
| 4 (opt) | bob-cli + Mac | Additive `anatomy` annotation; Mac gutter parity |

A separate idea worth its own bead later, not this epic (cld): logs are ~75% of task
sub-rows, so default-collapsed logs could be the next clarity win — but Obsidian fold
state is per-view UI state and needs its own design.

### Acceptance checklist

*Condensed from cdx §6 and grk.*

- Screenshot task: no default dot on LINKED FROM, either log header, or any entry;
  dots remain exactly on the req-child note and the Notes note; diamond and tray
  unchanged; relation glyph shares the label's first line; no duplicate emoji.
- Zero-req task: loose dots, drawers interleaved, no forced Notes header. Req-owning
  task with hand-typed drift: plain dot; tidy files it; no mark change mid-typing.
- Nested `#task` starts a fresh boundary; its children follow its own anatomy. Last
  req dropped/carried: task still owns a req; note home does not revert.
- REOPEN LOG and a dropped req's Cancel Log classify as logs (header + entries), never
  notes or drawers. Wire bullet: envelope, never scooped (post-`sn`).
- Split stub: dot + one inline ring (no duplicate); unresolved targets keep the
  neutral fallback. `^prj` notes in `## Notes`: untouched (column-zero bullets are not
  task children).
- `__Title__`, ALL-CAPS prose, deep bold bullets: never drawers. Malformed managed
  rows stay visibly raw. Fences, quotes, frontmatter, CRLF: untouched.
- Caret reveal, selection across markers, IME, undo, folding, copy: native. Toggle-off
  and plugin unload restore everything; `done/` archives render faded, unmodified.
- Forced-colors, reduced motion, narrow panes, wrapped relation/log lines: legible;
  wrapped text hangs under text, not under the glyph.

### Docs and memory

- New contract page `docs/task-anatomy.md` (six zones at a glance + the marker
  grammar), pointers from `docs/task-requirements.md` §4 (update the shape-grammar
  sentence to name the glyphs and tick), `docs/task-drawers.md`, and the
  bob-ledger-tools plugin reference (the toggle). Follow `sase/memory/docs.md` first.
- Memory (via `/sase_memory_write`, after Bryan accepts the drafts): the
  `glossary:note-bullet` strand and `decisions:task-block-anatomy` record [below](#memory-drafts), plus
  one-line pointer touch-ups — Task Drawer ("its entries are note bullets"; add REOPEN
  to its managed-lines list when `rt` lands), Task Requirement ("may own child note
  bullets"), Notebook ("a notebook's body is note bullets").
- A plan should cite: `decisions:task-reqs-are-met-with-their-task`,
  `decisions:drawers-keep-their-names`, `decisions:capture-bullets-mirror-the-task-block`,
  `decisions:task-deps-are-depends-on-links`, `decisions:task-log-entries-are-stamped-at-write`,
  `decisions:rotten-keeps-are-logged`, `decisions:existing-task-links-carry-notes`,
  `decisions:notebook-routes-write-notes`, `decisions:consumption-keeps-notes-and-recorded-time`,
  `decisions:gmail-reply-wait-is-a-tagged-hold`, `decisions:mac-capture-is-a-thin-client`,
  `decisions:bob-cli-releases-ride-a-daily-train`.

## Memory drafts

### Note Bullet glossary strand

Strand: `glossary:note-bullet`

```markdown
---
keyword: Note Bullet
aliases:
  - task note
  - loose note
  - drawer note
  - drawer entry
summary:
  "A plain authored list item holding a task's prose — the unmarked remainder of
  the task-child classifier, and the only task sub-bullet that wears Obsidian's
  default dot."
---

# Note Bullet

aka task note, loose note, drawer note, drawer entry

A plain (non-checkbox) list item that holds authored prose under a `#task`: an
observation, explanation, reference, example, or idea. It is the **unmarked
remainder** of the task-child classifier that capture, tidy, split, merge, and
promotion share: every list item under a task that is none of a
[[task-requirement]], a nested `#task` subtask, a [[task-drawer]] header, a
managed link line (DEPENDS ON, BLOCKS, MOVED, LINKS, LINKED FROM, legacy
SUB-PROJECTS), a direct link-only Gmail wire bullet, a managed log header
(Cancel, Schedule, Work, Rotten, Reopen), or a row inside one of those logs.

**Where it lives.** In a [[task-drawer]]; under a [[task-requirement]] (staying
attached to it — a req never gets its own Notes drawer); nested under another
note bullet (one subtree that travels together); or directly under the task
**only while a non-`^prj` task owns no requirement** — there it is an implicit
member of the task's Notes. The first requirement scoops loose direct notes into
a `- **Notes**` drawer born with that first note, and `bob task tidy` files
later drift; a drifted direct note is still a note bullet and still wears the
dot until tidy moves it. On a `^prj` task the home is always the project note's
`## Notes` section.

**What it may carry.** Inline formatting, links, [[task-link]]s (a
[[task-split]] stub `[[#^id|Alias]]` left in a note's place is a note bullet
wearing its inline status ring), chips, a `[created::]` stamp, a trailing `^id`,
and nested note bullets. A checkbox or numbered item beneath note content stays
an ordinary checklist or list, never a requirement. It never carries `#task`.

**Display.** Obsidian's default bullet dot is reserved for note bullets: the dot
is a promise that every Bob writer treats the line as a note. All structural and
managed rows wear stroke marks (checkbox, diamond, tray, link and log glyphs,
timeline tick); unrecognized rows keep the honest native dot. Plugins off, a
note bullet is an ordinary Markdown list item.

Not a [[task-requirement]], [[task-drawer]] header, [[task-relation]] or
Depends-On line, log row ([[schedule-log]], [[work-log]], [[rotten-log]]),
nested `#task` subtask, [[notebook]] body bullet (those live in notebooks, not
tasks), Gmail wire bullet, or Pomodoro [[task-link]] child. See
[[decisions:task-block-anatomy]].
```

### Task block anatomy decision strand

Strand: `decisions:task-block-anatomy`

```markdown
---
keyword: A Task Block Has One Anatomy, And Only Notes Wear The Dot
aliases:
  - task anatomy
  - task block anatomy
  - six zones
  - dot means note
  - task-block-anatomy
summary:
  "Every line under a #task has one classifier-decided role in six writer zones,
  and one display grammar reserves Obsidian's default dot for note bullets."
metadata:
  status: accepted
---

**Applies to.** bob-cli, bob-plugins, Bob Mac Capture, and the Bob vault.

**Claim.** Every list line under a `#task` has exactly one role, decided by one
classifier: Rust `task_children` / `task_block_layout` is the authority, and
every plugin reader is pinned to it by shared conformance vectors. The roles are
closed: nested `#task` subtask; [[glossary:task-requirement]]; drawer header;
managed link line (DEPENDS ON and LINKS authored; BLOCKS and LINKED FROM
generated; MOVED frozen; SUB-PROJECTS legacy); managed log header (Cancel,
Schedule, Work, Rotten, Reopen); log entry; direct link-only Gmail wire bullet;
and [[glossary:note-bullet]] — the remainder.

A task's direct children sit in six zones, in order: Cancel Log; managed links;
requirements, each with its whole subtree; authored (loose notes, wire bullets,
nested subtasks); drawers, Notes first; remaining logs. Zone order is a writer
rule plus `bob task tidy`, never a validity rule; within a zone authored order
survives. Notes home: a zero-req non-project task keeps top-level note bullets
as implicit Notes; a req-owning task files direct notes into `- **Notes**`,
born only with its first note; a `^prj` task always uses the project note's
`## Notes` section. A req's notes stay under the req.

Rendering follows one grammar — identity by shape, state by fill and ink, and
**only note bullets wear Obsidian's default dot**: checkbox for a task, diamond
for a requirement, tray for a drawer, a quiet monochrome stroke glyph (the
line's emoji translated into the diamond/tray stroke language) for each managed
link and log header with the inline emoji suppressed at rest, one shared faint
timeline tick for every log entry, an envelope for a wire bullet, and an inline
ring for a Task Link. Marks are display-only: bytes never change, the caret
line reveals source, unrecognized rows keep the native dot, and plugins-off is
ordinary Markdown.

**Why.** In December 2026 only ~14% of the dotted rows under live tasks were
notes; machine history drowned authored prose, and the shape grammar in
`docs/task-requirements.md` §4 already promised "a dot for a note" without
enforcing it. One classifier exists because split-brain readers corrupt the
vault: REOPEN LOG (bob-cli-rt) and direct Gmail wire bullets (bob-cli-sn) were
both scooped into Notes by readers that did not know them.

**Built on** (each record stays authoritative for its own mechanics):
[[decisions:capture-bullets-mirror-the-task-block]] — a first-level capture
bullet is the child it writes; [[decisions:drawers-keep-their-names]] — a drawer
is a direct whole-bold child, capitalization is not structure;
[[decisions:task-reqs-are-met-with-their-task]] — reqs are checkbox children
met with their owner, and the NOTES-drawer birth rule;
[[decisions:task-deps-are-depends-on-links]] — one Depends-On line is the
dependency source of truth, BLOCKS its mirror;
[[decisions:task-log-entries-are-stamped-at-write]] and
[[decisions:rotten-keeps-are-logged]] — logs are stamped, append-only history;
[[decisions:existing-task-links-carry-notes]] and
[[decisions:notebook-routes-write-notes]] — the note bullet is the shared prose
unit; [[decisions:consumption-keeps-notes-and-recorded-time]] — notes survive
consumption; [[decisions:gmail-reply-wait-is-a-tagged-hold]] — the watch
semantics wire bullets carry; [[decisions:mac-capture-is-a-thin-client]] —
clients draw anatomy from bob's annotations, never from bytes.

**Rejected alternatives.** Leaving default dots on managed rows (the status
quo: a dot meant nothing); promoting the raw emoji into the marker slot
(multicolor bitmaps shout over the stroke marks and cannot adapt to themes or
forced colors); hiding the dot with no replacement (emoji-less legacy headers
go naked and columns misalign); callout/container/card wrappers, zone washes,
rails (rewrite bytes or fight the outliner and caret reveal); per-renderer
pattern matching (drifts — REOPEN proved it); forcing a Notes header onto every
task (breaks nonempty-drawer birth); repair-colored marks on settle-window
drift (placement is a tidy rule, not a typing-time validity nag); unique icons
per log entry kind (headers already name the log; entries need the quietest
mark).

**Cost.** A glyph library and emoji-suppression decorations to maintain across
Live Preview, Reading view, and later the Mac; every new child kind now needs a
registry entry, a conformance vector, and a glyph before any writer emits it;
plugin-off and GitHub views intentionally differ from the enhanced view.

**Reopens when.** A new managed row cannot fit the role model; Bryan wants
notes interleaved beside reqs on the task; Obsidian's list-marker DOM stops
being stylable; or daily use shows the glyphs are too loud or too quiet to
earn their complexity.

**Evidence.** `docs/task-requirements.md` §3–§4 (shape-grammar promise at
lines 420-421); `src/native/task_children.rs`; `src/native/task_block_layout.rs`;
`bob task tidy`; bob-ledger-tools req diamonds and drawer trays; bead
`bob-cli-rt`; bead `bob-cli-sn`; screenshot `20261201_101300.png`;
`research:202612/task_anatomy_marks/task_anatomy_marks.md` (consolidated, with
five sibling swarm reports);
`research:202611/task_reqs_display_redesign/task_reqs_display_redesign.md`.
Add the accepted implementation plan and landing commits when this ships.
```

## Open questions for Bryan

1. **[Log-entry mark](#the-log-entry-mark):** vertical timeline tick (recommended) or gem's ornate
   commit-node `╵◦╷`?
2. **[Glyph granularity](#what-goes-in-the-marker-slot-of-managed-link-lines-and-log-headers):** per-kind emoji translations (recommended) or the two-glyph
   family fallback (one knot, one history mark)?
3. **Reopen Log zone:** after Rotten in zone 6 (recommended) or beside Cancel?
4. **[Toggles](#minor-calls):** keep drawer marks separate (recommended) or fold into the anatomy
   toggle with a command alias?
5. **Approve the glossary and decision drafts** in [memory drafts](#memory-drafts) as the text to publish via
   `/sase_memory_write`?

## Inputs and provenance

**Consolidated report**, 2026-12-01, by the lead researcher (`research.71.final`),
merging five independent swarm reports with the lead's own verification pass:

| Report | Suffix | One-line angle |
| --- | --- | --- |
| [task_anatomy_marks__cdx.md](task_anatomy_marks__cdx.md) | `cdx` | Restraint: small mark vocabulary, rigorous edge-case boundaries, acceptance matrix |
| [task_anatomy_marks__cld.md](task_anatomy_marks__cld.md) | `cld` | Vault measurements, "three voices" framing, emoji-in-the-slot design, REOPEN repro |
| [task_anatomy_marks__grk.md](task_anatomy_marks__grk.md) | `grk` | Minimalism: hide the disc, timeline tick, "unmarked remainder" definition |
| [task_anatomy_marks__mus.md](task_anatomy_marks__mus.md) | `mus` | Seven-kind taxonomy, quiet-hierarchy risk analysis, fallback ladder |
| [task_anatomy_marks__gem.md](task_anatomy_marks__gem.md) | `gem` | Full 16×16 glyph library, relation wrap-bug root cause, Gmail wire-bullet discovery |

All five were written without seeing each other. Everything in this report that carries a
code claim was re-verified by the lead against bob-cli master (`c0f1db2a` tree) and
bob-plugins master unless marked otherwise.

Lead verification on this turn: screenshot re-inspected; decisions roster read (95
records); `ManagedLogKind` gap, the §4 grammar quote (`docs/task-requirements.md:420`),
`is_loose_note` / scoop (`task_block_layout.rs:176,566`), and the Gmail direct-child
watch rule (`gmail/sync/scan.rs`) confirmed in bob-cli; the relation widget replace
range (`278-plugin-relation-model.js`) and wrap CSS (`styles.css:1304-1317,1564-1566`)
confirmed in bob-plugins; beads `bob-cli-rt`/`bob-cli-ry` read; **`bob-cli-sn` filed**
(READY, related-linked to `rt`); glossary strands for Task Drawer, Task Requirement,
Task Relation, Task Link, and Notebook read. Figure rendered with mermaid-cli 12.0.0
under the Highlights PDF config and visually reviewed. Vault statistics are cld's
measurements (proportions, not a census); the 9-name twin collision is cld's
inspection; the Reading-view `.list-bullet` hardening and glyph path library are gem's.
No product code, plugin code, or canonical memory was changed by this research.
