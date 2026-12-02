# Gap Notes: design research (`gap-notes-design`)

Researcher: mus · 2026-12-02 · bob-cli workspace `bob-cli_18`

Scope: add optional notes to the gaps that make up a day's Gap Time —
prompt on close, completion from previous gap notes, a home for notes,
visual marking, and a new glossary term. This report critiques the brief
as written, grounds every claim in the current implementation, and ends
with a recommended solution plus explicit adjustments to the requirements.

## 0. TL;DR verdict

Gap notes are a good idea **if** they stay annotations, never geometry.
The brief's instinct — remember what the untracked time *was* — fills the
one hole in an otherwise excellent Gap Time system: today Bob can tell you
*how much* bare thread is in the day but never *what it was*. The most
common gaps are life (meals, family, errands, commute, rest), and
"6h 00m in 12 gaps" without memory is anxiety-producing, exactly what the
visual language tries to avoid ("no red, no hatch, no shame").

But three parts of the brief as written need adjustment:

1. **Do not prompt on every close that creates a gap.** Prompt (offer, not
   modal) only for newly settled gaps at or above a threshold, and never
   block the close. Most closes create no gap, a sliver, or a 5-minute
   stretch nobody wants to annotate. A prompt on every one trains Bryan to
   dismiss it.
2. **`bob capture` cannot prompt.** It is a non-interactive atomic planner
   ("plans against snapshots, then writes all or nothing"). The "prompt"
   must be reframed as (a) an optional grammar slot on the close itself
   plus (b) a follow-up affordance in thin clients (Mac Capture, Obsidian
   plugin) driven by a new `new_gap` hint in close JSON. A CLI modal would
   break scripting, `--dry-run`, chaining, and the Mac thin-client contract.
3. **Do not put `## Gaps` at the bottom of daily files.** Gaps belong with
   the timeline, not in an appendix. The recommended home is a
   ledger-adjacent `## Gaps` annotation section immediately after
   `## Pomodoros` (before `## Snoozed`), or — if the vault team vetoes a
   new H2 — child bullets on the bracketing session row. Bottom-of-file
   buries the notes furthest from every surface that shows them.

With those three adjustments, the recommendation is: vault-native annotated
gaps keyed by start clock, a `gap_note` completion context reusing the
`log_history` ranking pattern, a `new_gap` close hint instead of a CLI
prompt, and note markers on every gap surface that already exists.

Governing decisions consulted (roster read 2026-12-02):
`decisions:gap-time-is-read-from-the-ledger`,
`decisions:gap-fill-tokens-pin-the-clock`,
`decisions:named-clock-pins-record-their-placeholder`,
`decisions:mac-capture-is-a-thin-client`,
`decisions:idle-capture-shows-day-ribbon`,
`decisions:task-log-entries-are-stamped-at-write`,
`decisions:decision-rules-are-read-at-planning-time`.
Glossary read: `Gap Time`, `Pomodoro`, `Off-Clock Pomodoro`, `Capture`.

---

## 1. What Gap Time is today (facts, not vibes)

### 1.1 The contract

`docs/gap-time.md` plus `sase/memory` agree and are unambiguous:

- Gap Time is **computed from the ledger at read time, never written**:
  "Nothing is ever written to the vault: no gap rows, no `gap::` keys, no
  frontmatter counters" (`docs/gap-time.md:3-7`). Decision
  `gap-time-is-read-from-the-ledger` makes this architectural, not
  incidental: one ledger-derived measure so all renderers agree.
- **Timed session** = a `## Pomodoros` column-0 row with a `**HHMM-HHMM**`
  span that is closed (`[x]` with `[t::]`/`[off::]` or legacy bare span);
  today only, a running row counts as `start → now`. Never counted: `()`
  placeholders, zero-length rows, canceled `[-]` rows, not-yet-started
  rows, open rows on past days.
- **Intervals are half-open `[start, end)`**: touching sessions neither
  overlap nor gap. End-before-start wraps (`+1440`) and clamps to the day
  frame. Rows sort by time, never file order. Written range is
  authoritative; `[t::]`/`[off::]` never move geometry.
- **Span** = `[min start, max end]`; no timed session means no span
  (values missing, never zero). **Tracked** = union of intervals
  (overlaps counted once; Worked wins the split). **Gap** = maximal
  uncovered interval inside the span. **Gap Time** = sum of gaps.
- **Numbered/catalog boundary**: gaps ≥ 5 min are numbered (`~n`) and
  ranked by minutes desc (ties → earlier start). Rank ≤ 3 *and* ≥ 30 min
  ⇒ `labelled`. Sub-5-minute slivers count in the total but stay
  unnumbered/unranked. Open gap (today, last end → now) is **reported
  apart, never counted** until a later session brackets it.
- **Quality** `partial` on doubtful data only (open past rows, multiple
  opens, overdue > 10 min, malformed rows). Long gaps never trigger
  warnings — deliberate, and gap notes must preserve it.
- **Periods** sum daily settled values; coverage pools minutes, never
  averages percentages; today's provisional value is marked "so far".

### 1.2 The `day_span` block (schema 1)

One serializer (`src/native/day_span/`) produces the block every surface
consumes: `version`, `date`, `as_of`, `state`, `span`, `tracked`,
`gaps{minutes,count,numbered}`, `coverage_bp`, `live`, chronological
`segments[]` (`session` with `clock/worked|off_clock`, `name`, `line`,
`hue`; `gap` with `start/end/minutes/rank/labelled/segment/fill`), and a
`display` copy deck (`span/tracked/gaps/coverage/open/summary`). Key facts
for gap notes:

- `segment` (`~n`) is informational; `fill` (`x=~HHMM`) is the executable
  clock pin, present today only, on ranked gaps (even with no `~n`) and on
  the open-gap `live`. Gaps already have a stable copy-paste identity for
  *filling*; they have no identity for *annotating*.
- Clients "paint segments and display fields without recalculating
  geometry" — any note design must arrive the same way: **precomputed
  annotation payload on the block, never client-side vault parsing**.
- Coverage display never shows 100% with any gap minute and never 0% with
  any tracked minute; missing values show `–`. Note counts must not disturb
  these rules.

### 1.3 Everywhere gaps are shown today

| Surface | What it shows | Note-marking budget |
|---|---|---|
| Day ribbon (Day Strip, week When weave, Stats Dash day panel, capture-panel idle view, terminal ribbon) | beads + hairline bare thread; only 3 largest ≥ 30 min labelled; open gap dashed accent to now tick | 1 glyph + tooltip; colour already fully allocated (hue/tint/dash/accent) |
| `GAPS` fact + `37% tracked` | `Gaps / 6h 00m`, today `┄ +35m open` | short suffix (`· 2 noted`) + tooltip |
| Stats `gap_time` (`by_hour`, `by_size`, `top_gaps` ≤ 5, `day_spans` ≤ 35) | ranked gaps, buckets, heatmap | `has_note` boolean per gap row; no new rollups |
| `bob capture-pomodoros --tasks` agenda ribbon | live block + text ribbon | same as ribbon |
| `bob pomodoro -g` idle token `[GAPS <m>m <cov>%]` | settled minutes + coverage | unchanged (minutes/coverage must not move) |
| Hammerspoon menu bar | `Gap time today 6h 00m · 37% tracked` line | append `· 1 noted` at most; title unchanged |
| `x=~HHMM` fill hints / `~HHMM gap … · whole …` picker rows | executable tokens | append `· noted` / `✎` when annotated; never change the token |

Copy deck is exact strings shared everywhere (`docs/gap-time.md:181-192`);
any marked-gap copy (`· noted`, `✎`, tooltip line) must be added to that
table, not improvised per surface.

### 1.4 How closes work (why "a new gap being added" needs a definition)

Whole-item `x` (`x[<N>][*<P>][!<M>][~<K>][@<N>]`, plus one inline Work Log
entry `x <text>` or child `- [<n>] <text>` bullets) closes the running
timed row at now (`src/native/capture_pomodoro_close/`,
`docs/capture.md:Closing`). Chained forms (`x =`, `x =bugs`, `x x=3!`)
run left-to-right in one transaction.

A close **settles** the previously live open interval, it does not conjure
a gap from nothing:

- Before close: `… last_end ──open gap (live, uncounted)── running_start → now`.
- After close at `now`: the stretch `last_end → running_start` (if
  positive) becomes a **settled internal gap**; `running_start → now`
  becomes tracked. If `running_start == last_end` (touching, half-open),
  **no gap is added**. If this is the day's first session, there is no
  previous end — closing it extends the span, adds no gap.
- `x=` past fills do the opposite: they *shrink* gaps. A plain `x` close
  while a fill-shaped hole exists elsewhere changes nothing about that
  hole.
- Zero-length closes, `[-]` cancels, `()` placeholders, and future-dated
  rows never create gaps.

So the brief's trigger must be defined as: **the close brackets a
previously live uncovered stretch `last_end → running_start` with positive
length into a settled gap** (equivalently: the close increments settled
`gaps.count`). Everything else — touching sessions, first session of the
day, closes that only extend the span — must not prompt. The design should
also distinguish *newly created* (this close bracketed it) from *newly
visible* (a past gap the user never annotated, surfaced in review);
only the former is a close-time event.

A second subtlety: at close time the gap's final end is known
(`running_start`), but its identity for later storage must survive ledger
edits (trims `!`, carves, re-times). See §3.

### 1.5 How completion works today (the pattern to reuse)

`bob capture-complete` already has the exact machinery a "previous gap
notes" picker needs:

- `work_log` context: after 2 non-space chars, up to 8 matching Work
  phrases from the vault-derived `log_history` catalog (`LogKind::Work`),
  ranked by uses + recency (half-life 7 days), exact-match dropped,
  `[[`-containing summaries excluded, nothing preselected
  (`src/native/capture_complete/engine.rs:work_log_candidates`,
  `src/native/log_history/`).
- `pomodoro_past_segment`: tail/`~1…~N`/head + whole-stretch `~HHMM` clock
  rows after every gap ≥ 5 min, digits prefix-match index and clock,
  accepting inserts suffix only. This is where a gap-note picker would
  dock: the row that *is* the gap.
- Close suffixes (`x…`, `=x…`, `=<X>`) are **never completion fields** —
  a cursor inside returns empty success. So a gap-note field cannot live
  inside the `x` suffix; it needs its own token/line or a post-close
  affordance (see §4).

`bob logs list` (`LogKind::{Schedule,Work,Rotten,Cancel}`) is the read
model for "previous phrases"; gap notes want a fifth kind or a parallel
catalog with the same scan/rank/exclude discipline (machine/blank/too-long
exclusions, `normalize` keys, 30 s cache).

---

## 2. Critique of the brief

### 2.1 "Prompt on every gap-creating close" — too eager

**Problem.** Most gap-creating closes are not note-worthy: a 6-minute
coffee stretch, a 2-minute sliver (counts but unnumbered — should never
prompt), back-to-back deep-work blocks separated by a 1-minute clock
rounding. The brief's literal rule fires on all of them. Prompt fatigue
is the predictable outcome, and a dismissed-every-time prompt is worse
than none: it teaches Bryan the feature is noise.

**Adjustment (required).** Fire the offer only when the newly settled gap
meets a note-worthy bar, and make it an offer, never a modal:

- Offer when `new_gap.minutes >= 15` (tunable, default 15; surfaces may
  show quieter inline affordances at ≥ 5). Never offer for slivers (< 5),
  never for zero-length touches, never when the close creates no gap.
- The close itself always lands first and identically with or without a
  note; the note is a second, separately abandonable step. No failure in
  the note path may roll back or delay the close (the current
  all-or-nothing `CaptureBatchPlanner` transaction must treat them as two
  commits or one commit with a non-failing annotation leg — see §6).
- One offer per gap, not per close: if the user dismisses, do not re-offer
  for the same settled gap on the next close (track `offered` state or
  derive "already offered" from the gap's age vs. last close — simplest:
  offer only in the close response that created it).

### 2.2 "Prompt the user" — in what process?

**Problem.** `bob capture 'x …'` has no TTY prompt anywhere in its
contract: stdin is draft bytes, `--dry-run` previews, chaining runs
token-by-token, and the Mac app is a thin client that "never parses
capture grammar, computes previews, or writes the vault; it runs bob"
(`decisions:mac-capture-is-a-thin-client`). An interactive
`readline("Gap note? ")` inside `bob capture` breaks scripts,
`BOB_CLI_USE_SCRIPT` fallback, tests, and the suspend-and-resume capture
panel. There is also no existing "prompt" primitive in `bob capture` to
extend — closes take inline entries and child bullets, not follow-up
questions.

**Adjustment (required).** Split "prompt" into two mechanisms:

- **Capture-time (synchronous, grammar):** an optional gap-note slot the
  user can fill in the same draft when they already know the note, e.g.
  child bullets or a trailing marker (proposals in §4). No interactivity.
- **Post-close (asynchronous, client-driven):** `pomodoro_close` JSON
  gains `new_gap{start,end,minutes,note_eligible}`; Mac Capture / Obsidian
  plugin decide whether to surface a one-line "Note this 85m gap?"
  affordance with `gap_note` completion. The CLI prints a one-line hint
  (`Gap 1130–1255 · 1h 25m — add a note with …`) and exits 0. Nothing
  blocks.

This preserves the thin-client rule: bob computes and suggests; clients
render and collect.

### 2.3 "Select from previous gap notes" — right, but not Work phrases

**Problem.** Reusing the Work Log catalog verbatim would pollute gap
notes with task-centric phrasing ("wired the lexer") and vice versa.
Gap notes are life-centric ("lunch with Ava", "school pickup", "dentist
waiting room", "walk, no phone"). They deserve their own phrase space
with the same ranking math, not a shared pool.

**Adjustment.** New catalog (either `LogKind::Gap` or a parallel
`gap_history` module reusing `log_history::rank` + `normalize`), sourced
from prior gap-note bodies vault-wide, ranked by uses × recency,
query-filtered, top-8, exact-match dropped. Free text always allowed;
selecting a previous note is a shortcut, never a closed vocabulary.
Sensitive-text handling follows the existing log discipline (vault-local,
never networked; `bob capture --dry-run` previews already stay local).

### 2.4 "Home could be a new H2 Gaps at the bottom" — wrong floor

Four objections to bottom-of-file:

1. **Distance.** Every surface that shows gaps (ribbon, Day Strip, agenda,
   Stats) sits above or beside the ledger. A bottom appendix is the
   furthest point from all of them, in both file order and rendered order.
2. **Ledger adjacency.** The ledger is defined as "`## Pomodoros…` up to
   the next `## ` heading" (`docs/reference/vault-format.md:557`). A new
   H2 *anywhere after* Pomodoros is technically safe for parsing, but
   immediately after Pomodoros keeps the annotation next to its geometry;
   at the bottom it trails Snoozed, record/album sections, and whatever
   the day accumulated — easy to miss, easy to orphan.
3. **Orphan drift.** Gaps are maximal intervals; any ledger edit (trim,
   carve, re-time, fill) renumbers and reshapes them. A far-away list
   keyed by stale `HHMM-HHMM` ranges rots silently. Adjacency at least
   puts the note and its geometry on the same screen during edits.
4. **Precedent.** `## Snoozed` is a trailing ledger-adjacent section with
   exact-row semantics ("writers leave the bytes untouched, except link
   repair"). `## Gaps` should follow that precedent: a managed section
   with exact-row semantics, owned by bob, repaired by reconcile — not a
   free-form diary appendix.

**Adjustment.** Home is `## Gaps` immediately after the `## Pomodoros`
section (before `## Snoozed` where present), one row per annotated gap.
If a new H2 is vetoed (vault-format conservatism), the fallback is
annotating the bracketing session's child bullets (see §3.2). In either
case the notes stay in the daily file (greppable, syncable,
human-editable) — not in `.bob/` JSONL, not in frontmatter.

### 2.5 "Visually marked anywhere gaps are shown" — scope carefully

Showing *something* everywhere is right; showing the *note text*
everywhere is wrong. Terminal ribbons (~48 cells), menu-bar titles, and
`[GAPS …]` idle tokens have no room for prose. The brief should promise
**presence marking everywhere, text on hover/detail only**:

- Every gap surface carries `has_note` (dot/`✎`/`· noted` + count where
  room allows); only spacious surfaces (Stats day panel, week weave
  tooltip, Day Strip tooltip, `top_gaps` detail, capture-panel expanded
  row) render note text, truncated to one line.
- The neutral visual language is non-negotiable: notes explain, they never
  shame. No warning colour, no `◆`, no red — `◆` stays reserved for
  doubtful data (`docs/gap-time.md:194-200`). A noted gap looks calmer
  than an unnoted one, not louder.

### 2.6 "Excellent new glossary term" — agree, with a shape constraint

Agree fully, and the term must follow the existing glossary discipline:
one concept, aliases, what it is / what it is not, links to Gap Time /
Pomodoro / Off-Clock / Work Log / day_span, and a "not X" disambiguation
list (not a Work Log entry, not an off-clock session, not a fill token, not
a Snoozed row). Draft in §5.

---

## 3. Where gap notes live (storage design)

### 3.1 Requirements for any home

1. Notes never affect geometry: span, tracked, gaps, coverage, fills, and
   `~n` numbering are byte-identical with notes present or absent.
2. Notes survive the operations Bryan performs daily: trims, carves,
   fills, placeholder reuse, link repair, archive.
3. Notes are vault-native (plain Markdown in the daily file): they sync,
   diff, and are hand-editable; `bob task archive` link repair treats them
   like any prose.
4. One gap ⇒ at most one note (enforced by writer; hand duplicates
   reported, first wins).
5. Deleting a note is trivial (delete the row/bullet) and never disturbs
   the ledger.
6. Past-day notes are history: editing them never recomputes anything;
   filling a past gap is already refused (fills are today-only).

### 3.2 Options considered

**A. New `## Gaps` section right after `## Pomodoros` (recommended).**

```markdown
## Gaps

- **1130-1255** Lunch with Ava, then errands ^gap-1130
- **1510-1540** School pickup line · no phone
```

- Rows: `- **HHMM-HHMM** <free text>` at column 0; optional trailing
  `^gap-HHMM` block id for linking (never required). One row per settled
  gap; open-gap notes forbidden (the open gap is not a gap yet — see §3.3).
- Writer owns exact-row shape; reconcile owns repair (re-key on trim,
  mark orphaned on split/erase — never silently retarget).
- Ledger parser change is nil: the ledger already ends at the next `## `.
  Writers that splice the ledger (close, past-record, trim) must learn the
  section's position so continuations/inserts do not land inside it —
  same class of work as `## Snoozed` handling.
- Pros: adjacent to geometry; greppable (`rg "## Gaps" -A5`); renders in
  Obsidian without a plugin; per-day locality matches `day_span.date`.
- Cons: a new H2 in the vault format is a contract change (docs, goldens,
  dataview queries that enumerate H2s, themes). Mitigation: section is
  optional and omitted when empty (like `## Snoozed`); readers ignore it
  when absent.

**B. Child bullets on the bracketing session (fallback, also viable).**

```markdown
- [x] (**1255-1320** [t:: 25m]) — BUILD
  - ◌ gap 1130–1255: lunch with Ava
```

- The note rides the session that *ends* the gap (the closer), as a
  non-link note child. No new H2; zero vault-format surface change.
- Pros: smallest possible change; orphan-proof by construction (the note
  dies with its session only if the session is deleted, which is already
  destructive); works even if `## Gaps` is vetoed.
- Cons: invisible when scanning for gaps (notes hide under sessions);
  ambiguous when the bracketing session is trimmed or the gap is later
  filled (does the note stay? — needs the same orphan rules anyway);
  completion must scan session children instead of one section; Stats
  `top_gaps` joining costs more.
- Verdict: acceptable fallback; keep as the migration-tolerant reader
  (read both shapes, write A).

**C. Inline `%%` ledger comments on session rows (rejected).**

` - [x] (**1255-1320** …) — BUILD %% gap 1130-1255: lunch %%` is fragile
(Obsidian comment semantics, dataview leakage), ungreppable for humans,
and invisible in every renderer. Rejected.

**D. Frontmatter counters/keys (rejected).** Violates "never written"
more deeply than A/B (frontmatter is read by many consumers; key
collisions; multiline prose in YAML is hostile). Rejected.

**E. `.bob/gaps/<host>.jsonl` journal à la theme prefs (rejected as
primary).** Pros: no vault-format change; last-writer-wins sync already
solved. Cons: notes leave the vault (backup/sync/export lose them);
unreadable on mobile/Obsidian; conflicts with "vault is source of truth"
for prose. Could serve as the *offered-dismissed* flag store (machine
state), never as the note home.

Recommendation: **write A, read A+B** (B rows render with the same
`has_note` marking during a transition window, then a one-time
`bob gaps migrate` folds them into A — or the reverse if vault review
vetoes the H2; the reader indifference makes the decision reversible).

### 3.3 Identity: what a note attaches to

Gaps have no stable ordinal (`~n` renumbers newest-first; rank re-sorts by
minutes). The only stable key is clock time on that date:

- Primary key: `(date, gap_start_HHMM)`. Start is preferred over end
  because fills and trims most often move the *far* edge; the start pin is
  also the `x=~HHMM` fill spelling, so "noted" and "fillable" share a
  token users already know.
- Writer rule: when the ledger changes under a note, reattach iff exactly
  one surviving settled gap still contains the note's start minute;
  otherwise keep the row but mark it `~~orphaned~~` (struck range +
  `orphaned` flag in JSON) rather than deleting or retargeting. Filling
  the noted gap exactly converts the note's row to history: keep the text,
  strike the range, append `(filled HHMM–HHMM)` — memory preserved,
  geometry honest.
- Open-gap notes are refused at write time ("the open gap is not a gap
  yet — it enters Gap Time only once a later session brackets it").
  Clients must not offer the note affordance on `live.open_gap`; if the
  user insists, park the text as tomorrow's problem: refuse with the
  teaching line and the `x=~HHMM` fill token once the gap settles.

Sub-5-minute slivers: writable (a 4-minute "called mom" matters) but never
prompted, never numbered, shown only in the section and in `top_gaps`
detail when annotated. Do not special-case them out of storage.

### 3.4 Worked example (end state)

```markdown
## Pomodoros

- [x] (**0735-0800** [t:: 25m]) — PLAN
- [x] (**1255-1320** [t:: 25m]) — BUILD
- [ ] () — LATER

## Gaps

- **0800-1255** Lunch with Ava, then errands · dentist call
```

`day_span.segments[]` for `0800–1255` gains
`{"note": "Lunch with Ava, then errands · dentist call", "has_note": true}`
(or a parallel `gap_notes` map — wire detail in §6); the ribbon draws the
same hairline plus a note dot; hovering reads
`Gap 08:00–12:55 · 4h 55m · ✎ Lunch with Ava…`; `GAPS` fact reads
`4h 55m · 1 noted`.

---

## 4. Capture + completion design (no CLI modal)

### 4.1 Grammar: how a note gets written at close time

Constraint recap: close suffixes never complete and the `x` line already
owns one inline entry + child bullets for Work Log. Three compatible
slots (pick one; all three are implementable without grammar-version pain,
but only one should ship):

1. **Dedicated child bullet (recommended):** under a whole-item `x`,
   `- gap: <text>` (or `- ◌ <text>`?) is a gap-note bullet. Numbered
   Work Log bullets and `gap:` bullets coexist; `gap:` bullets never take
   a number, never log to tasks, at most one per close. Example:

   ```text
   x
   - gap: lunch with Ava, errands
   ```

   or inline-first style stays Work-Log-only (`x wired the lexer` keeps
   meaning task 1's entry — do not overload the inline slot with gap
   text; ambiguity with Work Log routing is guaranteed).

2. **Trailing flag:** `x --gap-note "lunch …"` / `x --gap "lunch …"`.
   Shell-quoting burden; clashes with the terse `x1*2!3` aesthetic; but
   self-documenting and trivially completable (`--gap-note` value
   completes as `gap_note`). Worth offering as the scriptable spelling
   even if the child bullet is primary.

3. **Post-close amend:** `bob gaps note --gap 1130-1255 --text "…"`
   (new subcommand; see §6) for annotating any settled gap after the
   fact, including gaps created by earlier closes. This must exist
   regardless — the close-time slot covers at most the just-bracketed gap.

Completion for the note text is the new `gap_note` context: same trigger
discipline as `work_log` (≥ 2 chars, top-8, recency-ranked, exact dropped),
sourced from the gap-note catalog. In the Mac/Obsidian editor the
post-close affordance ("Note this 85m gap? [____]") uses `gap_note`
completion directly, no grammar involved.

### 4.2 When the offer appears (client rules, shared helper)

bob ships one helper (`gap_note_eligible(new_gap)` → bool + reason) so CLI
hint, Mac panel, and Obsidian agree:

- Eligible iff: close bracketed a settled gap AND `gap.minutes >= 15`
  (configurable, `gaps.note_threshold_minutes`, default 15) AND gap has no
  note AND gap is not a sliver AND today (past-day closes never prompt —
  reconcile- or `x=`-created past gaps are annotated via `bob gaps note`,
  not via prompt).
- CLI prints (stderr or human trailer, never stdout-JSON shape break):
  `Gap 11:30–12:55 · 1h 25m — note it: bob gaps note --gap 1130-1255 --text "…"`.
  JSON adds `pomodoro_close.new_gap{start,end,minutes,note_eligible,hint}`.
- Mac/Obsidian: one inline row under the close confirmation, prefocused
  only when eligible; `Esc`/blank skips; selection from previous notes or
  free text commits via `bob gaps note` (thin client — no vault writes).
- Never modal, never blocking, never re-offered for the same gap (the
  close that created it is the single offer event; later closes carry
  `new_gap: null`).

### 4.3 Why not reuse Work Log mechanics verbatim

Work Log entries are stamped (`YYYY-MM-DD HH:MM`, one stamp per gesture),
nested under tasks under `🛠️ **WORK LOG**`, newest-on-top, and counted
toward task history (`decisions:task-log-entries-are-stamped-at-write`).
Gap notes are day-level, not task-level: no stamp prefix needed (the gap
range *is* the timestamp), no task attachment, no `🛠️` marker. Reuse the
*ranging/ranking* code (`normalize`, `rank_phrases`, exclusions), not the
*placement* code. If implementers insist on one catalog, gate by
`LogKind::Gap` with its own `uses/last_used` — never merge Work and Gap
phrases into one suggestion pool.

---

## 5. Glossary term (draft to land verbatim-ish)

> **Gap Note** (gap annotation, noted gap)
>
> A one-line Bryan-authored annotation of a single settled gap in a day's
> Gap Time, stored as a `- **HHMM-HHMM** <text>` row in that day's
> `## Gaps` section (transitional: a `gap:` child bullet on the session
> that ends the gap). The range is history, not geometry: it never changes
> the span, tracked time, Gap Time, coverage, `~n` numbering, or `x=~HHMM`
> fill resolution, and a later ledger edit that leaves no surviving gap
> containing the note's start orphans the row instead of retargeting it.
> A noted gap is marked everywhere gaps are shown (ribbon dot/`✎`,
> `· noted` counts, `has_note` in `day_span`/`top_gaps`) with its text on
> hover/detail only. The open gap can never carry a note — it enters Gap
> Time only once a later session brackets it. Not a Work Log entry (which
> is task-stamped history), not an off-clock session (which occupies time
> and shrinks gaps), not a fill token (which records time into a gap), not
> a Snoozed row.
>
> See `decisions:gap-time-is-read-from-the-ledger`.

Aliases to register: `gap annotation`, `noted gap`. Mentioned-by backlinks
to add: Gap Time, day_span, Work Log, Off-Clock Pomodoro, Snoozed Task.

---

## 6. Recommended solution (phased, reversible)

**Phase 0 — contracts + docs (no behavior change).**
Land the glossary term, the `## Gaps` section spec in `vault-format.md`
(optional, omitted-when-empty, exact-row semantics, orphan rule), the copy
deck additions (`· noted`, tooltips, `has_note`), and the `day_span`
additive fields (`segments[].has_note/note`, `gaps.noted_count`) behind
the existing schema-1 envelope (older clients ignore additive keys —
same compatibility story as `charts.when`). Add `!` CLI/JSON contract
markers per the release-train rule (no version/CHANGELOG edits by hand).

**Phase 1 — storage + reader.**
`## Gaps` parser (strict row shape, tolerant reader: accept B-shape
`gap:` children as `has_note` with `transitional: true`), orphan
detection, and `day_span` enrichment. Goldens: geometry goldens
byte-identical with notes present; new annotation goldens for attach /
trim-rekey / split-orphan / fill-strikes-note / hand-duplicate.

**Phase 2 — write path.**
`bob gaps note --gap HHMM-HHMM|--start HHMM --text … [--overwrite]`
(+ `--dry-run`, JSON `gap_note` result), close-time `gap:` child bullet
and/or `--gap-note` flag, `pomodoro_close.new_gap` hint, teaching errors
(open-gap note refused; sliver note allowed but unprompted; bad-range
refused with nearest executable gaps — mirroring clock-pin errors).
Transaction rule: close lands; note leg never fails the close.

**Phase 3 — completion.**
`gap_note` context in `capture-complete` (top-8, ≥2 chars, gap catalog,
exact dropped), shell-completion wiring, and the `work_log`-parallel
`bob logs list -k gap` read path if a `LogKind::Gap` is chosen over a
separate module. Reuse `normalize`/`rank`/`HALF_LIFE_DAYS = 7.0`.

**Phase 4 — surfaces (thin clients do the painting).**
Ribbon note dot + tooltips, `GAPS · N noted`, Stats `has_note`, agenda
ribbon, capture-panel idle row, Hammerspoon line — each behind its
existing flag (`stats.day_ribbon`, etc.), none recomputing geometry.
Mac Capture implements the post-close inline affordance against the new
JSON hint; bob itself gains no TTY prompt.

**Phase 5 — migrate + polish.**
One-shot fold of B-shape bullets into `## Gaps` (or the reverse if H2 is
vetoed), `just check` + full CI on the exact SHA per the daily train,
`docs/gap-time.md` + `capture.md` + `vault-format.md` + CLI reference
regenerated via `just docs-gen`.

### Explicit adjustments to the brief (summary)

| Brief asked | Recommended instead | Why |
|---|---|---|
| Prompt on every gap-creating close | Offer only when new settled gap ≥ 15 min, once, non-blocking | Fatigue; slivers/touches/first-sessions must stay silent |
| CLI prompt | Grammar slot + `new_gap` JSON hint; clients prompt | `bob capture` is non-interactive; thin-client contract |
| Previous-gap selection (implied shared pool) | Dedicated gap catalog, `gap_note` context | Work phrases pollute life notes and vice versa |
| `## Gaps` at bottom | `## Gaps` right after `## Pomodoros` (read B-shape too) | Adjacency to geometry; bottom rots and hides |
| Marked anywhere gaps shown | Presence everywhere, text on hover/detail only | Terminal/menu-bar have no room for prose; neutral language |
| Glossary term | Ship draft in §5 | Needs not-X list + decision link per glossary discipline |

### Risks + mitigations

- **Dual source of truth creep.** Mitigation: notes are keyed annotations;
  every geometry test runs with and without notes and must be byte-identical.
- **Orphaned notes after ledger surgery.** Mitigation: reattach-by-start
  rule + struck `orphaned` rendering + reconcile report (never silent move,
  never silent delete).
- **Prompt fatigue / shame creep.** Mitigation: threshold + once-per-gap +
  neutral visuals; no `◆`, no red, no score.
- **Vault-format churn.** Mitigation: optional section, additive JSON,
  transitional B-shape reader — reversible H2 decision.
- **Sensitive life text in suggestions.** Mitigation: vault-local catalog
  only, same as Work Log; no new network surface.

### What I would not do

- No `gap::` inline fields, no frontmatter, no `.bob/` prose store.
- No gap-note requirement, no streak, no coverage coupling ("note all gaps
  for 100%") — that converts a neutral measure into homework.
- No backfill automation (LLM-guessed notes for old gaps). History stays
  history; Bryan annotates what he remembers, or not at all.

---

## 7. Evidence + provenance

- `docs/gap-time.md` (definition, numbered catalog, `day_span` schema,
  visual language, surfaces, fills) — read in full.
- `docs/reference/cli/pomodoro.md`, `docs/reference/cli/capture-complete.md`
  (generated contract for completion contexts).
- `docs/capture.md` §§ Placing on timeline / Filling gaps / Chaining /
  Logging while closing (close grammar, `x=` clock pins, Work Log routing).
- `docs/reference/vault-format.md` §§ Day notes + ledger, Events, Snoozed
  (ledger boundary, H2 conventions).
- Code: `src/native/day_span/{mod,catalog,compute,stretch,schema}.rs`,
  `src/native/capture_pomodoro_close/{mod,ledger,linked_tasks,selection}.rs`,
  `src/native/capture_complete/{cli,engine,model,pomodoros,render}.rs`,
  `src/native/log_history/{mod,classify,cli,parse,rank,scan}.rs`,
  `src/native/stats/{span,compute,report}.rs`.
- Memory: `sase/memory/glossary.md` roster + `glossary:Gap Time` strand
  (with Pomodoro / Off-Clock / Capture closure); `roster:decisions` (100
  records) + `decisions:gap-time-is-read-from-the-ledger`,
  `decisions:gap-fill-tokens-pin-the-clock`,
  `decisions:named-clock-pins-record-their-placeholder` strands.

## 8. Open questions for Bryan (need answers before planning)

1. Threshold: is 15 min the right default for the note offer, or do you
   want every numbered gap (≥ 5 min) to offer?
2. H2 placement veto? Is a new `## Gaps` section right after
   `## Pomodoros` acceptable in the vault format, or must notes live as
   session children?
3. Grammar preference: `gap:` child bullet, `--gap-note` flag, or both
   (bullet primary + flag for scripts)?
4. Should `bob logs list` gain a `gap` kind, or should gap phrases stay
   out of the log catalog entirely (separate `bob gaps phrases`)?
5. Orphan policy: keep struck orphaned rows forever, or prune them after
   N days / on fill?
