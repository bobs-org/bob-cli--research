# Gap Notes: consolidated design research

> **Research query:** How should bob support optional notes on the individual gaps that
> make up a duration's gap time — prompted whenever closing a pomodoro would add a new
> gap, with excellent completion from previous gap notes, an easily accessible home
> (perhaps a new `## Gaps` H2 at the bottom of daily files), a visual mark on noted gaps
> anywhere gaps are shown, and a new "gap note" glossary term? Is this a good idea or
> would a different approach be better, which requirement adjustments are justified, and
> what intuitive, reliable, and beautiful solution is recommended?

![Gap Notes infographic: offer a note only after the session write commits, a 15-minute prompt threshold, completion from previously used gap notes, clock-pinned rows in a Gaps section at the bottom of the daily note, a hollow ring marking noted gaps, and note-it versus fill-instead](gap_notes_infographic.png)

## Bottom line

**Build it — all five researchers and the lead agree.** Gap Time already tells Bryan
*how much* of each day is unrecorded (~6–9 h/day median; "Gap time is a big problem!"
in the 2026-12-01 reflection, `<=4 hours of gap time!` as a current intention) but
never *why*. A one-line, reusable **Gap Note** turns that number into something he can
diagnose — and, aggregated by phrase, into "where the gaps went."

**Four parts of the request change**, each verified against the vault and code (see
[the requirement adjustments](#requirement-adjustments)):

1. **Trigger.** "Whenever closing a pomodoro that would result in a new gap" is
   geometrically the wrong instant: a running session counts as tracked through *now*,
   so the gap behind it settled when the session **started**; a close only creates the
   live open tail. Bryan's own vault task agrees — `bob.md:75` reads "Prompt for gap
   note whenever **starting** a pomodoro that would cause a gap!" (verified). The offer
   fires after any gesture that **settles a back-gap** (a start or an `x=` tail
   record) or **leaves an elapsed tail** (a late close), never blocking the write. See
   [the offer rule](#the-offer-rule).
2. **Threshold.** Not every gap: offer only at **≥ 15 minutes** (configurable,
   `off` available). Two independent vault audits agree this keeps ~95 % of gap
   minutes while cutting prompts from ~11/day to ~7–8/day ([prompt-volume
   data](#prompt-volume-by-threshold)).
3. **Storage.** `## Gaps` at the bottom of the daily note stands (Bryan's instinct,
   4 of 5 researchers) — but it holds **only authored notes pinned to a clock
   minute** (`- **1115** lunch`), never ranges, durations, or a generated catalog of
   every gap. The pin is the same stable identity `x=~HHMM` fills already use. See
   [the storage design](#storage-in-a-sparse-pinned-gaps-section).
4. **Later annotation is first-class, not an afterthought.** ~14 % of recent gaps are
   bracketed by background syncs with no interactive gesture, and skipped prompts are
   normal; the ribbon, Stats Dash, and `bob gaps note` must all add/edit notes for any
   day.

Everything else in the request survives intact: optional prompt, completion from
previous notes (a new Log Recall `gap` kind — not a new engine; see
[completion](#completion-through-the-log-recall-gap-kind)), a visual mark on every
surface that draws individual gaps (a quiet ring `◦` on the gap's bare thread; see
[visual marks](#visual-marks)), and a new glossary term **Gap Note** ([draft
below](#concept-and-glossary-term)).

## Critique of the request

**It is a good idea, and the shape Bryan sketched is ~80 % right.** It fills the one
hole in Gap Time — context — without turning a deliberately neutral measure into
homework. Completion that steers toward a small reused vocabulary ("lunch", "school
pickup", "Slack rabbit hole", "nap") is what makes the notes aggregatable, and the
aggregate ("where the gaps went", by phrase, across a week) is the real payoff; the
prompt is just the cheapest collection point.

### Risks and countermeasures

The risks every report converged on, and the designed countermeasures:

- **Prompt fatigue** → 15-minute floor, post-write prompting, one-key skip (Esc or
  blank Enter), once per gap per client-day, threshold configurable to `off`.
- **A judgmental tone** → the card asks *"What filled it?"*, never "why the gap?";
  no red, no warning glyphs, no score, no 🤷 placeholder on skip (skip writes
  nothing — `decisions:rotten-keeps-are-logged`'s blank-reason convention is
  deliberately *not* copied here).
- **The shadow-ledger trap** (grk, gem): if typing "lunch" is easier than recording
  off-clock lunch, Gap Time stays artificially high while feeling "logged". The card
  therefore shows **fill-instead** (`x=~HHMM` chip; `⌘F` on the Mac) beside the note
  field, so recording the time as a real session is always one gesture away. A note
  explains absence; a fill occupies the timeline. This distinction is load-bearing
  for the `<=4 hours of gap time!` intention and goes in the glossary term.
- **A second source of geometry** → notes carry a pin and prose only; every geometry
  test must be byte-identical with and without notes.

### Requirement adjustments

**Requirement adjustments, explicitly called out** (vs. the request as written):

| # | Request said | Recommendation | Why |
| --- | --- | --- | --- |
| A1 | Prompt whenever *closing* adds a gap | Offer after any gesture that **settles** a back-gap (start `=`/`=name`/link starts/Obsidian start snippets, `x=` tail records) or **leaves** an elapsed tail (late close). Fills, resizes, syncs, and hand edits never prompt. | Verified geometry + Bryan's own `^gap-notes` req; close-only misses the biggest gaps ([the rulings](#where-the-researchers-disagreed-and-the-ruling)). |
| A2 | Every new gap | Only ≥ `gaps.note_prompt` (default 15 min, `off` disables); manual notes allowed on any positive stretch. | ~95 % of minutes at ~⅔ the prompts; matches `OPEN_HINT_MINUTES`. |
| A3 | (timing unspecified) | Prompt **after the write lands**; the close/start never waits; Esc/blank Enter skips; asked **once per gap** per client-day (in-memory dismissal keyed `YYYY-MM-DD@HHMM` of the stretch start, re-offered only if the gap later grows by ≥ threshold). | An optional note must never hold the primary gesture hostage; a pre-write card's Esc would cancel the close. |
| A4 | `## Gaps` H2 at the bottom | Accepted — but **sparse** (only authored notes; created on first note, after `## Snoozed`) and **pinned** (`- **HHMM** text`), never a generated catalog with ranges/durations. | A catalog of every computed gap is the rejected alternative of `gap-time-is-read-from-the-ledger` by another name and rots on every ledger edit. |
| A5 | (not asked) | Later annotation is first-class: ribbon Alt+Click/`n` (plain click on past days), Stats Dash Add/Edit chips, ghost rows in `## Gaps`, `bob gaps note -D DAY -a HHMM`. | ~14 % of gaps are bracketed by background `gcal sync`/reconcile; skips happen; pre-feature history exists. |
| A6 | Mark gaps "anywhere gaps are shown" | Mark every surface that draws **individual** gaps; aggregate-only surfaces (menu bar, `[GAPS …]` token, quarter/year bars) get at most a count. Note text on roomy surfaces and tooltips only. | A heatmap cell cannot print prose; decoration on aggregates is noise. |
| A7 | (not asked) | The prompt shows the **fill token** beside the note field; notes never change Gap Time, coverage, Worked, or sessions. | Keeps the governing decision closed and teaches note-vs-fill by placement. |

## Recommended design

### Concept and glossary term

New glossary strand `glossary:gap-note` (write via `/sase_memory_write` at
implementation time). Merged draft:

> **Gap Note** — *aka gap annotation, noted gap, gap reason*
>
> One short line Bryan writes about a gap in a day's [[gap-time]]: what filled an
> uncovered stretch between sessions. It is a column-0 row `- **HHMM** TEXT` in the
> daily note's `## Gaps` section, pinned to a clock minute the way an `x=~HHMM` fill
> is: the pin names the uncovered stretch containing that minute, and bob derives the
> stretch from the ledger at read time. Several notes may pin one long gap; each owns
> the time from its pin to the next. Optional indented child bullets carry detail.
>
> A Gap Note describes time; it never records it. Adding one changes no measure —
> span, tracked, Gap Time, coverage, and Worked are byte-identical with or without
> notes. Recording the time is a fill, usually an [[off-clock-pomodoro]]; the note
> card offers both side by side. A pin that a later session covers is *covered*: kept
> and shown muted, never moved or deleted.
>
> After a start or `x=` record settles an unnoted gap of at least `gaps.note_prompt`
> minutes (default 15), or a late close leaves such a tail, Bob offers one optional
> post-write prompt with USED BEFORE completion from the Log Recall `gap` kind. Esc
> or blank Enter skips and writes nothing. Noted gaps wear a quiet ring (`◦`) on
> every ribbon that draws individual gaps; the mark means context is available, not
> that the time was idle, wasted, or fully explained.
>
> Not a [[work-log]] entry, a Pomodoro note (`%n`), a [[note-bullet]] under a task,
> a private event note, a [[snoozed-task]] row, or a fill token. See
> [[decisions:gap-time-is-read-from-the-ledger]] and
> [[decisions:gap-fill-tokens-pin-the-clock]].

### The offer rule

Bob decides; clients render (`decisions:mac-capture-is-a-thin-client`; clients may
not recompute interval math per `decisions:gap-time-is-read-from-the-ledger`). After
a gesture's write lands, bob builds at most **one** offer from the sessions the
gesture touched, against the post-write `day_span` for today:

- **Started** (`=`, `=name`, link starts, Obsidian start snippets): the uncovered
  stretch ending at the start — the gap just settled.
- **Recorded at the tail** (`x=`, `x=3`, `x=name`): the stretch ending at the
  record's start.
- **Closed** (`x`, `Nx`, Ctrl+Enter) **late**: the elapsed open tail since the
  planned end. An on-time or early close offers nothing — the next start will ask.
- **Never**: clock-pinned fills (`x=~HHMM` — bob instead warns `gap_note_covered`
  if the fill covers a noted pin), `+N`/`-N` resizes, hand edits, `bob gcal sync`,
  reconcile (nobody is at the keyboard).

Keep a candidate only if ≥ `gaps.note_prompt` minutes, unnoted, and undismissed;
offer the one with the latest end. The offer carries a stable key
(`YYYY-MM-DD@HHMM` of the stretch start — the same key whether the gap is open or
settled, so a reset-and-restarted session, or a close following a prompted start,
never re-asks). Dismissals live in client memory for the day; two clients may each
ask once about the same skipped gap, which is acceptable and documented. A client
that never prompted (plain CLI) leaves the gap undismissed, so the next gesture —
often the close of the bracketing session — naturally offers a second chance.

![Flowchart: a session gesture commits first; gestures that settle a back-gap or leave an elapsed late-close tail of fifteen minutes or more, still unnoted and undismissed, open the optional note card; everything else stays silent with later annotation available](gap_notes__final_assets/offer_rule.png)

**Caption:** The write always commits first; only a settled back-gap or an elapsed
late-close tail of 15 minutes or more that is unnoted and undismissed opens the
optional card — everything else stays silent, with later annotation one gesture away.
(Rendered 821 × 1034 px, fit 79.5 %, mermaid-cli 12.0.0 under the PDF config.)

Worked example (2026-12-01, span 07:55–19:30, 7 h 05 m of Gap Time in 13 gaps):
eight gaps ≥ 15 min hold 6 h 35 m, including two 2-hour gaps that sat between an
on-time close and the next start — exactly the gaps a close-only trigger would never
ask about and this rule catches at the start that settles them.

### Storage in a sparse pinned Gaps section

The section is a sparse, pinned `## Gaps`:

```markdown
## Gaps

- **0845** coffee with Sam
- **1115** lunch + school pickup
	- Abby's car was in the shop
- **1555** nap
```

- **Section.** First `## Gaps` H2, fence- and frontmatter-aware, ends at the next
  `## ` or EOF. Created at the end of the note on the first nonblank note (after
  `## Snoozed` when present — which itself inserts right after `## Pomodoros`, so
  Gaps is last either way). Omitted when empty; a managed clear that empties it
  removes the heading; a hand-left empty heading is tolerated. Add `Gaps` to
  `is_structural_h2_key` so a project can't grow a Gaps drawer (grk). Never a
  cabinet, never a generated catalog (`decisions:cabinets-absorb-catalogs-at-render-time`).
- **Rows.** `- **HHMM** TEXT` at column 0; readers also accept `HH:MM`; writers
  normalize. TEXT is one nonblank line of inline Markdown, 200-char cap (Log
  Recall's). Children are authored detail: they travel with the row and are ignored
  by geometry and recall. Writers keep rows sorted by pin; duplicates are reported
  (`duplicate_pin`), writers replace in place. No range, no duration, no rank, no
  stamp, no 🤷 — the file's date and the pin are the when.
- **Join (read time, same snapshot as `day_span`).** A pin inside a gap attaches to
  it; its slice runs pin → next pin in the gap or gap end (first note also takes the
  gap's head). A pin in the live open gap attaches to it and needs no migration when
  it settles. A pin inside a session is **covered** — kept, muted, reported with the
  covering session, excluded from ribbon rings, **never moved**. A pin outside the
  span is **outside** — kept and muted. Nothing joins across days.
- **Why not the alternatives** (full matrix in cld §5.2, gem §4.1, cdx, mus §3.2):
  Pomodoro child bullets break when rows move/merge and have no open-gap home;
  ledger-interleaved rows are the riskiest grammar change possible; frontmatter maps
  fight the periods writers; `.bob/` journals fail "easily accessible" and are for
  preferences, not prose; a stored range is persisted geometry by another name.

### The prompt

One quiet card, shared anatomy on Mac and Obsidian, in the ribbon's own language:

```
╭────────────────────────────────────────────────────────────────╮
│ GAP · 11:15–13:15 · 2h 00m                                     │
│ MEET ▆▆━━━━━━━━━━━ ◦ ━━━━━━━━━━━▆▆ BUILD · now                  │
│ ┌────────────────────────────────────────────────────────────┐ │
│ │ What filled it?                                            │ │
│ └────────────────────────────────────────────────────────────┘ │
│ USED BEFORE  ⌃N ⌃P                                             │
│    lunch + school pickup              14× · yesterday          │
│    Slack rabbit hole                   6× · 2d                 │
│    nap                                 3× · 4d                 │
│ ↵ note it · esc skip            or record it: x=~1115 ⧉        │
╰────────────────────────────────────────────────────────────────╯
```

Kicker (`GAP · … / OPEN GAP · since … · Nm`), mini-ribbon of the neighbouring beads
(bob sends `offer.before`/`offer.after`; the client computes nothing), one-line
field, the standard USED BEFORE band, and a footer pairing *note it* with the fill
chip (today only). Blank Enter or Esc skips; nothing is written. `q` types in the
field; Esc/Ctrl+[ follow `decisions:q-and-ctrl-bracket-mirror-esc`. The displayed
interval is frozen at offer time; the pin is re-resolved at write time and refuses
(`gap_note_pin_covered`, nearest stretches listed, like fills) if the day changed
under the card. [The stale-card save sequence](#figure-stale-card-save) traces what
happens when the ledger changes under an open Mac card: the pin re-resolves at save,
and a covered pin refuses, keeping the draft.

<div id="figure-stale-card-save">

```mermaid
---
title: "Proposed: recheck a gap pin"
accTitle: "Gap note draft revalidation"
accDescr: "The session has already committed. The card keeps its displayed interval, but saving re-resolves the pin. A valid pin saves; a covered pin refuses without a write and preserves the draft."
config:
  sequence:
    mirrorActors: false
    messageMargin: 28
---
sequenceDiagram
  autonumber
  participant CARD as Mac note card
  participant BOB as bob
  Note over CARD,BOB: Original session write already committed
  BOB-->>CARD: Offer a gap and clock pin
  Note over CARD: Display interval frozen at offer time
  Note over CARD,BOB: Ledger may change while card is open
  CARD->>BOB: Save the note draft at its pin
  BOB->>BOB: Re-resolve pin at write time
  alt Pin still valid
    BOB->>BOB: Write note atomically
    BOB-->>CARD: Note saved
  else Pin is now covered by a session
    BOB-->>CARD: Refuse with nearest stretches
    Note over BOB: No note write
    Note over CARD: Inline refusal<br/>Keep draft
  end
```

_Saving rechecks the pin; if a session now covers it, no note is written and the Mac card preserves the draft._

</div>

- **Mac Capture:** a successful `bob capture` whose JSON carries an undismissed
  `gap_note.offer` shows a one-line receipt of what was written above the card
  instead of hiding; Enter runs `bob gaps note`, then hides; Esc/blank/focus-loss
  hides immediately. This is the second stay-open-after-write flow after Event note
  mode and reuses its session pattern; the panel still only ever hides after bob
  reports success, and bob still does every write. `⌘F` / the chip switches to a
  capture draft prefilled `x=~HHMM ` for fill-instead.
- **Obsidian:** `task-status-cycler` after Ctrl+Enter (after `finalizeClosedTasks`
  and successor UI) and the start-snippet path call one helper: `await view.save()`,
  `bob gaps offer -l LINE -f json`, then `GapNoteModal` with the Log Recall band
  (`kind: "gap"`). Writes go through the active editor via a small JS row-writer
  twin pinned to shared vectors (the `## Snoozed` twin precedent), preserving undo
  and avoiding disk-vs-editor races; non-active notes go through `bob gaps note`.
- **Terminal:** `bob capture` stays non-interactive. Human output adds one dim hint
  line (`◦ gap 11:15–13:15 · 2h 00m · note it: bob gaps note -- <text>`); the
  scriptable `-g/--gap-note TEXT` writes the batch's offer in the same
  all-or-nothing commit and refuses `gap_note_unasked` when there is none.

### Completion through the Log Recall gap kind

- New kind `gap` with its **own corpus**: first-line summaries of `## Gaps` rows in
  canonical daily notes (children excluded), `last_used` at minute precision from
  `(day, pin)`, usual normalization/dedup/200-char rules, `bob logs list -l gap`.
  Never mixed with Work phrases — "wired the lexer" must not suggest into a gap, nor
  "lunch" into a Work Log.
- The band follows the existing contract exactly: Ctrl+N/P fill the field, Esc
  restores the draft, Enter writes what is visible, roomy five-row height with
  newest-first on an empty query. **No Tab claim, no ghost text** (contract), and no
  time-of-day boost in v1 — cld's `--at HHMM` affinity (inside bob's `score`, with
  extended vectors) is the designated follow-up if frecency alone mis-ranks.
- Plugins: add `gap` to `LOG_RECALL_KIND_META` / `LOG_HISTORY_KINDS` (an unknown
  kind currently falls back to `work`, so a missed spot shows the wrong history);
  Mac: add `gap` to the kinds `LogRecallCatalog` loads.

### Visual marks

The rule everywhere: the day is a thread, sessions are beads, gaps are bare thread —
**a noted gap wears a quiet ring (`◦`) on its thread**, hollow so it cannot read as a
tiny session bead. No colour signal, no red, no warning glyphs (`◆` stays reserved
for doubtful data), no score; the textual equivalent always exists for assistive
tech. Note text appears only where there is room.

| Surface | Treatment |
| --- | --- |
| Obsidian Day Strip ribbon | ~5 px hollow ring (muted border, background fill) at the note slice's midpoint; noted tooltip (`Gap 11:15–13:15 · 2h 00m · ◦ lunch + school pickup`); forced-colors `CanvasText`/`Canvas`; add `notes` to the ribbon model's field allowlist **and** its dedup key |
| Week When weave | ~3.5 px ring, inherited via the shared ribbon renderer; row label adds `N of M gaps noted` |
| `## Gaps` section (Live Preview/Reading) | Rows painted with ring + right-aligned derived extent pill (`11:15–13:15 · 2h 00m`); heading summary (`4 noted · 4h 55m of 7h 05m gap time`); covered/outside rows muted with their label; quiet `＋ 14:15–14:50 · 35m` ghost rows for unnoted gaps ≥ threshold (decoration only, nothing written) |
| Stats Dash gap family | Note text after the range in ranked/top gap rows; `Add note`/`Edit note` chips beside `Copy fill` for any day |
| Mac idle ribbon | Same ring (~4.5 pt) when the gap is ≥ 6 pt wide; compact text appends `· ◦ N noted`; VoiceOver reads bob's `display.summary`, which gains the noted count; ribbon stays read-only click-wise (`decisions:idle-capture-shows-day-ribbon`) |
| Terminal ribbon | `◦` at the slice midpoint cell (gaps `·`, off-clock `▒`, open `┄`) — shape-distinct even piped |
| `x=~` past-segment picker | `· <note>` suffix on gap candidate rows; the executable token never changes |
| Period briefs / `top_gaps` | `notes` on each top gap plus a noted-gaps line, so agent-drafted summaries can explain the day |
| Aggregate-only surfaces (menu bar, `[GAPS …]`, quarter/year bars) | No per-gap mark; at most a later `· N noted` count |

Interaction: today's plain click keeps copying `x=~HHMM`; Alt+Click or keyboard `n`
on a focused gap opens the note card; on past days (no fill exists) plain click opens
the card.

### Contracts

**CLI** — new top-level group `bob gaps` (membership: a day's Gap Time gaps and their
Gap Notes; implementation must read `sase/memory/cli_rules.md` and `docs.md` first):

```
bob gaps [list]  [-b DIR] [-D DAY] [-f human|json] [-r RANGE] [-u]   # ribbon + table; -u unnoted ≥ threshold
bob gaps note    [-a HHMM] [-b DIR] [-c] [-D DAY] [-d] [-f …] [-- TEXT…]  # write/replace; -c clears; no -a = current offer's pin
bob gaps offer   -l LINE [-b DIR] [-f json]                          # client protocol
bob capture      … [-g, --gap-note TEXT]                             # note this batch's offer in the same commit
```

`bob gaps note` resolves the pin with `resolve_clock_pin(…, Start)`; covered pins
refuse with the nearest stretches (as fills do), outside-span pins refuse
`gap_note_outside_span`, future pins refuse with the existing horizon error; every
refusal writes nothing; writes are atomic under the existing file coordination.

**JSON (all additive — no `!`, rides the daily train, no Cargo.toml/CHANGELOG
edits):** `day_span` gap segments and `live` gain `notes: [{at, text, line,
minutes}]`; top level gains `gap_notes: {noted, noted_minutes, covered, outside,
warnings}` and a `display` suffix; `bob capture` gains top-level `gap_note:
{supported, threshold_minutes, offer: {key, date, pin, start, end, open, minutes,
before, after, fill, display}, written}`; `bob stats` top gaps and `periods brief`
carry notes; the stats per-file cache schema bumps (a note-only edit must invalidate
even though sessions didn't change). Older clients ignore the new fields
(`decodeIfPresent` / field allowlists); older bobs simply never offer.

**Config:** `gaps.note_prompt: 15` (minutes or `off`) in a new `gaps:` namespace —
the floor for offers and ghost rows.

### Reliability

Condensed; full tables in cld §6, cdx, gem §4.3.

Offer stale while the card is open → pin re-resolves at write, refuses inline, draft
preserved. Later fill or edit covers a pin → note kept, `covered`, muted, never
moved; capture warns when its own fill does it. Session deleted, gaps merge → both
pins attach and partition. Fill splits a gap → the pin's piece keeps the note. Open
tail never bracketed → `outside` ("after the day's last session"), correct since it
was never Gap Time. Past days: notes allowed via `-D`; offers today-only. Geometry
invariant: every numeric output byte-identical with and without notes. Malformed and
duplicate rows: reported, never destructively "repaired", never recalled. Vault git
sync: ordinary one-line merges. [The saved-note edits
diagram](#figure-saved-note-edits) branches three ledger edits: a split leaves the
note on its pin's piece, a merge lets both pins partition, a covered pin stays muted.

<div id="figure-saved-note-edits">

```mermaid
---
title: "Proposed: how do saved notes survive ledger edits?"
accTitle: "Saved gap notes after split, merge, and cover"
accDescr: "A saved note follows the piece containing its pin after a split. When two noted gaps merge, both pins partition the merged gap. A covered pin is retained and muted, never moved or deleted."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 16
    wrappingWidth: 200
---
flowchart TD
  SAVED["`**Saved gap notes**<br/>Pins attach to gaps`"]
  SPLIT["`**Gap split**<br/>Pin's piece keeps note`"]
  MERGED["`**Gaps merged**<br/>Both pins partition gap`"]
  COVERED["`**Pin covered**<br/>Keep note; show muted`"]
  SAVED -.->|"Fill splits gap;<br/>pin stays uncovered"| SPLIT
  SAVED -.->|"Session deleted;<br/>noted gaps merge"| MERGED
  SAVED -.->|"Fill or edit<br/>covers pin"| COVERED
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class SAVED focus
  class SPLIT,MERGED outcome
  class COVERED muted
  class SAVED,SPLIT,MERGED,COVERED proposed
```

_Splits keep notes with their pins; merges retain both pins; covered notes stay muted, never moved or deleted._

</div>

Tests that must exist: join exact/contain/covered/outside; 14 m silent / 15 m offer;
on-time close silent; late close offers the tail; start offers the settled back-gap
once (reset start doesn't double-ask); skip writes no heading; `x=~HHMM` never
creates a note; geometry byte-equality; recall vectors for the new kind; older-client
tolerance both directions; Obsidian editor-twin parity vectors; forced-colors and
narrow-width ribbon fixtures.

### Memory and docs

**Memory (via `/sase_memory_write` at implementation time, cited in the plan):**

- New glossary strand `gap-note` ([the glossary draft](#concept-and-glossary-term));
  amend `gap-time` ("never written as gap rows or counters" gains "; Gap Notes
  annotate gaps without storing geometry"), plus `day-strip` and `capture`
  touch-ups.
- Two new decision records: **`gap-notes-are-pin-keyed-annotations`** (pin + phrase
  only; read-time join; covered pins kept, never moved; skip writes nothing; notes
  never change any measure; sparse section; rejected: ranges, catalogs, children,
  frontmatter, journals) and **`gap-notes-are-offered-after-the-gesture`** (settle
  rule, threshold, once-per-gap, post-write prompting, the Mac stay-open exception;
  rejected: close-only, pre-write cards, every-gap prompts, 🤷 bullets). Mark
  `gap-time-is-read-from-the-ledger` partly refined per the immutable-decision
  convention, preserving its body.

**Docs:** new `docs/gap-notes.md` contract page (shaped like `docs/snooze.md`);
updates to `docs/gap-time.md` (copy deck + visual table + the "nothing is written"
paragraph), `docs/log-recall.md`, `docs/capture.md`, `docs/reference/vault-format.md`,
JSON/config references, plugin and Mac docs; `just docs-gen`. Read
`sase/memory/docs.md` before touching any of these.

### Phasing

**Phasing (bob-cli first, per the thin-client rule; each phase ships value alone):**

| Phase | Repo | Scope |
| --- | --- | --- |
| P1 Contract | bob-cli | Grammar/parser/writer/join + vectors; `day_span` notes; `bob gaps`; capture offer + `-g` + hint + `gap_note_covered`; Log Recall `gap`; terminal ring; config; stats cache bump; docs, glossary, decisions |
| P2 Obsidian | bob-plugins | Recall kind, `GapNoteModal` + offer helper after Ctrl+Enter and start snippets, JS row twin, ribbon rings/tooltips/click rules, `## Gaps` paint + ghost rows, Stats Dash; `bob plugins sync` |
| P3 Mac | bob-mac-capture | Post-write card, recall kind, idle-ribbon ring + compact count; exact-SHA macOS CI gate |
| P4 Insight | all | `gap_time.by_note`, "Where the gaps went" Stats panel, brief phrases, optional time-of-day affinity, optional Mac gap-note mode |

## Open questions for Bryan

1. **Trigger scope confirmation.** The request said "closing"; your own `^gap-notes`
   req and the geometry say "starting". The recommendation does both (starts +
   `x=` records + late-close tails) — confirm, or trim to starts-only.
2. **Threshold:** 15 min (~7–8 asks/day, ~95 % of minutes) or 30 min (~5/day,
   ~85 %)? Recommended 15 to start, with the ~70 % skip-rate review condition.
3. **Obsidian start prompts:** a modal right after a start snippet interrupts
   typing flow. Recommended yes (it is the moment you return), but it can be limited
   to Ctrl+Enter closes plus Mac starts.
4. **Daily template:** add an empty `## Gaps` heading so ghost rows appear every
   day, or keep the section strictly lazy (recommended: lazy; ghosts render only
   once the section exists)?
5. **Multiple pins per gap** (`1115 lunch`, `1200 pickup` partitioning one 2-hour
   gap): keep (recommended — it costs little and makes minutes-per-note exact)?

## Evidence behind the design

### Facts the design stands on

These facts were independently verified. The five reports agree on the platform facts;
the lead re-verified the ones that decide the design:

| Fact | Verified at |
| --- | --- |
| Bryan's own task req says prompt "whenever **starting** a pomodoro that would cause a gap" | `~/bob/bob.md:74-75` (`^gap-notes`, In Progress, fresh 2026-12-02) |
| Gap Time is ledger-derived at read time; "no gap rows, no `gap::` keys, no frontmatter counters"; a running row occupies `start → now`; the open tail counts only once bracketed | `docs/gap-time.md` §Definition; `decisions:gap-time-is-read-from-the-ledger` |
| A late close keeps the planned end (`remaining < 5` returns the planned span), so the overrun becomes the elapsed open tail | `src/native/capture_pomodoro_close/ledger.rs:187` (`close_timing`) |
| The clock-pin resolver (`resolve_clock_pin`, `ClockEdge`) already gives a gap one stable identity that survives renumbering | `src/native/day_span/stretch.rs:120`; `decisions:gap-fill-tokens-pin-the-clock` |
| `OPEN_HINT_MINUTES = 15` is the existing "worth mentioning" bar | `src/native/day_span/schema.rs:15` |
| Log Recall is vault-derived, four kinds (Schedule/Work/Rotten/Cancel), frecency with a 7-day half-life, 200-char cap, shared Rust/JS/Swift vectors — and the band **never claims Enter, Tab, or IME** | `docs/log-recall.md` (read in full) |
| Daily notes carry only `## Events`, `## Pomodoros`, and sometimes `## Snoozed` (32/32 recent notes, two independent audits); `## Snoozed` is inserted right after `## Pomodoros` | gem §2.1, grk ADJ-3; `src/native/snooze/plan.rs` |
| Obsidian's Ctrl+Enter close is pure JS text editing with no `bob` call; Mac Capture hides only after `bob` reports success, with Event note mode the one stay-open-after-write precedent | cdx P2, cld §1 (`task-status-cycler/src/170-plugin-pomodoro.js`; `CapturePanelModel.swift`; `GcalNoteSession.swift`) |

### Prompt volume by threshold

Prompt-volume data (two independent audits, consistent):

| Threshold | Prompts/day | Share of gap minutes |
| --- | ---: | ---: |
| ≥ 5 min (every numbered gap) | 10–11 | 100 % |
| **≥ 15 min (recommended)** | **7–8** | **~95–96 %** |
| ≥ 30 min | ~5 | ~85 % |

(cld: 14 closed days, 145 gaps, ~8 h/day; gem: 60 days, 630 gaps, ~7.8 h/day.)

### Where the researchers disagreed and the ruling

| Question | Positions | Ruling and why |
| --- | --- | --- |
| **When to prompt** | close-only (mus, gem via closed-only diff) vs. start/bracketing gesture (cld, grk) vs. newly exposed elapsed intervals at close (cdx) | **Settle-gesture rule** ([the offer rule](#the-offer-rule)): starts and `x=` tail records offer the back-gap they just settled; a late close offers its elapsed open tail. This matches the verified geometry, Bryan's own task wording, and catches the day-deciding multi-hour gaps that on-time closes never see (both 2-hour gaps on 12-01 are start-only catches — cld §2). gem's close-time diff catches the same gaps ~25 minutes later, when the context has gone cold; its "35 reset starts/week" objection is neutralized by prompting *after* the write and keying dismissals per gap, so a reset start costs nothing. |
| **Pin or range in the row** | minute pin (cld `**1115**`, grk `~HHMM`) vs. stored range `**HHMM-HHMM**` (cdx, mus, gem) | **Pin.** A stored range is wrong the moment an open gap grows, a fill splits it, or an edge moves — all three range reports needed a new interval-match/orphan engine (exact/partial/covered/outside) to compensate. A pin reuses the one identity the system already made stable for exactly this reason (`decisions:gap-fill-tokens-pin-the-clock`), resolves through the existing `resolve_clock_pin`, stores zero geometry (keeping `gap-time-is-read-from-the-ledger` honest in spirit and letter), and lets several pins partition one long gap, which makes "minutes per note" well defined for later aggregation. Bold-time rows (`- **1115** text`) mirror the proven `## Snoozed` grammar, which already has a JS twin and shared vectors. |
| **Section placement** | bottom of file (cdx, cld, grk, gem; Bryan's instinct) vs. right after `## Pomodoros` (mus) | **Bottom.** The audit shows daily notes end at Events/Pomodoros/(Snoozed) — so "after Snoozed at EOF" and "ledger-adjacent" are nearly the same place, and mus's real worries (distance, rot) are answered by the pin join (notes can't rot) and by ribbon marks + ghost rows (notes are one click from every surface). The section is reflective, not operational; last is right. |
| **Threshold** | 5 (cdx) / 15 (cld, mus, gem) / 30 (grk) | **15, configurable** (`gaps.note_prompt`, `off` supported). Matches `OPEN_HINT_MINUTES`; grk's fatigue worry becomes the review condition: if skip rate exceeds ~70 % after a few weeks, raise the default to 30. |
| **Mac flow** | post-write card that keeps the panel open (cld, gem; Event-note-mode precedent) vs. in-draft composer (grk, defending hide-on-success) | **Post-write card.** It never delays the close/start, works for fast captures that would never pause on a preview composer, and Event note mode is an accepted stay-open-after-write precedent; the new decision record names this as the second exception. grk's atomicity point survives as the scriptable path: `bob capture -g/--gap-note TEXT` writes the note in the same all-or-nothing commit. |
| **Completion extras** | Tab-completion + ghost text (gem) vs. strict band contract (cdx); time-of-day affinity (cld) vs. deterministic frecency (gem) | **Reject Tab/ghost** — the verified Log Recall contract says the band never claims Enter, Tab, or IME, and a second completion convention on one surface is exactly what cdx warned against. **Defer time-of-day affinity** to the insight phase: frecency with a 7-day half-life already surfaces daily-repeating phrases, and deterministic muscle memory wins for v1. cld's `--at` boost (inside bob's `score`, vectors extended) is the designated fast-follow if real use shows mis-ranked suggestions. |
| **Ribbon click** | click opens note card (cld) vs. click keeps fill-copy, notes via explicit actions (cdx, grk) | **gem's split**, which is the cleanest of all five: today's click keeps copying `x=~HHMM` (unchanged muscle memory); Alt+Click or keyboard `n` on a focused gap opens the note card; on past days — where no fill token exists — plain click opens the note card. |
| **Open-gap notes** | refuse (mus) vs. allow (cld, cdx) | **Allow.** With pin semantics there is no staleness problem: a pin written in the live tail lands inside the settled gap once bracketed, with no migration and no re-prompt. Refusing would break the late-close offer entirely. |

## Provenance

Lead consolidation · 2026-12-02 · merges five independent reports
(`gap_notes__cdx.md`, `gap_notes__cld.md`, `gap_notes__grk.md`, `gap_notes__mus.md`,
`gap_notes__gem.md`, all in this directory) plus the lead's own verification of every
load-bearing fact the reports disagreed on.

- Five peer reports in this directory (`__cdx`, `__cld`, `__grk`, `__mus`, `__gem`),
  each read in full via `sase artifact read`; grk's figure assets preserved in
  `gap_notes_for_gap_time__grk_assets/`.
- Lead verification on 2026-12-02: `~/bob/bob.md:74-75` (`^gap-notes` task);
  bob-cli `docs/gap-time.md`, `docs/log-recall.md` (full),
  `src/native/capture_pomodoro_close/ledger.rs` (`close_timing`),
  `src/native/day_span/stretch.rs` (`resolve_clock_pin`),
  `src/native/day_span/schema.rs` (`OPEN_HINT_MINUTES`).
- Memory (audited reads): `roster:decisions`; decisions
  `gap-time-is-read-from-the-ledger`, `gap-fill-tokens-pin-the-clock`,
  `named-clock-pins-record-their-placeholder`, `task-log-entries-are-stamped-at-write`,
  `mac-capture-is-a-thin-client`; glossary `Gap Time`, `Pomodoro`, `Work Log`,
  `Day Strip`, `Stats Strip`, `Walker Footer`, `Day and Period Card`, `Schedule Log`
  (with linked strands).
- Figure rendered with mermaid-cli 12.0.0 under the Highlights PDF config
  (DejaVu Sans, `securityLevel: strict`); source, SVG, and PNG in
  `gap_notes__final_assets/`.
