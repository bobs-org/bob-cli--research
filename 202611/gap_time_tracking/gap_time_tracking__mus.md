# Untracked time between the first and last Pomodoro: research and recommended design

Researcher: `mus` · 2026-11-29 · scope: bob-cli (+ bob-ledger-tools / bob-plugins renderers, Bob Mac Capture thin client)

Request: track all "untracked" time between the day's first and last Pomodoro; show it
beautifully in daily files, period notes, stats dash, and the capture panel's idle view;
visualize it live during the day; add a glossary term; invent supporting features.

## TL;DR recommendation

Do it — but rename it. Ship **Gap time** (aliases: ledger gaps; user-facing "Open time")
as a derived, read-only, span-minus-union measure, not a new ledger row type and not a
new clock. Compute once in bob-cli, serve through the existing JSON contracts
(`bob stats`, `bob periods show`, `bob capture-pomodoros --tasks`), and let every
renderer (Day strip, stats strip, stats dash, Mac capture idle agenda) paint the same
facts. Frame it as curiosity ("what was open?"), never as a grade, and do not auto-create
sessions to close it.

The single most load-bearing finding: **`untracked` already means three different things**,
so the requested name cannot ship verbatim. See §2.

## 1. What "untracked time" means today (evidence, not inference)

There is currently **no measure of time between sessions**. What exists is adjacent:

- **Off-Clock Pomodoro** (`glossary:off-clock-pomodoro`): a timed ledger row with
  `[off:: Nm]` — lunch, gym, pickup. Explicitly lists `untracked session, untracked
  pomodoro` as aliases. Writers stamp the clock at start/close/sync/settle; closed rows
  are frozen history; later tag edits surface as drift, never rewrite the key. Off-clock
  adoption date gates `not_tracked` for Off-clock/Total lenses (`docs/stats.md` § Clocks,
  Coverage). This is *tracked* time on a different clock — the opposite of the request.
- **Deprecated `#untracked` tag**: `src/native/clock_tags.rs:6` —
  `&["#offclock", "#off-clock", "#untracked"]` — a trailing alias for `#off`. Vault text
  (`docs/reference/vault-format.md` § Events; `docs/capture.md:775`) still documents it.
  Any new "untracked time" feature that also writes or reads `#untracked` collides.
- **Hidden CLI aliases**: `src/native/stats/clock.rs:54-58` — `off`/`untracked` parse to
  `off-clock`, `all` to `total`. `src/native/stats/cli.rs:389` repeats it. JSON and help
  only name canonical `worked|off-clock|total`. A fourth meaning of "untracked" would
  collide with `-k untracked` (which today means the off-clock lens).
- **`not_tracked` quality**: "before tracking began. Never a silent zero"
  (`docs/stats.md` § Data model and quality). Stats already distinguishes "no value"
  (`missing`) from "predates adoption" (`not_tracked`). The requested gaps are `ok`
  zeros on real days, not `not_tracked`.
- **Overlap health already exists**: `overlap_minutes` + `overlaps[]` computed from real
  time ranges, triple overlaps never inflated (`docs/stats.md` § Quality of the ledger;
  `src/native/stats/report.rs:417-424`; `src/native/stats/compute.rs:2045-2048`). Gap
  time is its complement (free time inside the span) and should reuse the same
  date-aware coordinates, including overnight sessions.
- **Gaps already exist in the capture grammar**: `docs/capture.md` § "Placing it on
  today's timeline" — `~` (tail), `~n` (start at segment n), `~n+` (end at segment n),
  `~~` (head); `x=~2` = "CHORE 0800–0825 (default fits the 30-minute gap)". The engine
  to *fill* gaps exists; what is missing is a first-class *display* of them.
- **Ownership rule**: bob owns every stats value and never writes the note
  (`docs/stats.md` § Day strip; `docs/periods.md` § Ownership — strip and parts table
  belong to bob-ledger-tools, rendered live). "Show in daily files / period notes" must
  therefore mean **render-time strips**, not Markdown writes. Any plan that writes gap
  rows into `## Pomodoros` violates the engine principle ("derives every number at read
  time … and never writes", `docs/stats.md` § Engine principle).
- **Thin-client rule**: Bob Mac Capture never parses, computes, or writes the vault; it
  renders spans/candidates/previews bob returns (`decisions:mac-capture-is-a-thin-client`;
  `glossary:capture-panel`). "Show in the capture panel idle view" must therefore mean
  **extend `bob capture-pomodoros --tasks` JSON**, not Swift logic. The idle agenda
  contract (`decisions:idle-capture-shows-ledger-agenda`,
  `decisions:idle-capture-mirrors-walk-attention`; `docs/reference/mac-capture/idle-agenda.md`)
  already supports agenda + walk marks; gap facts ride the same payload.
- **Five-fact strip**: the Day strip holds exactly five facts (`worked, reviewed, done,
  created, review_closed`) with a `typical` line each, then root-parent and type lanes
  (`docs/stats.md` § Day strip). There is already one sanctioned sub-hint precedent: the
  quiet `◌ +<off-clock display> off-clock` hint below WORKED. Gap display should follow
  that precedent, not add a sixth fact.

Verified commands during this research (read-only):

- `sase memory read roster:decisions` — 85 records; governing ones cited inline.
- `sase memory read glossary:off-clock-pomodoro glossary:pomodoro glossary:merged-pomodoro
  glossary:day-strip glossary:stats-dash glossary:period-note glossary:capture-panel`.
- `grep -rn "untracked" src/ crates/ docs/ -i`; `cat docs/stats.md`; `sed -n '1450,1600p'
  docs/stats.md`; `sed -n '551,640p' docs/reference/vault-format.md`; capture `~`-suffix
  tables; `bob capture-pomodoros --help` / `bob pomodoro status --help` reference pages.

## 2. Terminology: do not ship "untracked time"

The request's name is the biggest risk in the whole proposal. Count the current owners:

| Spelling | Meaning today | Where |
|---|---|---|
| `untracked session / untracked pomodoro` | alias of Off-Clock Pomodoro (tracked, off work clock) | glossary:off-clock-pomodoro |
| `#untracked` | deprecated alias of `#off` | `src/native/clock_tags.rs:6`, vault-format, capture docs |
| `-k untracked` | hidden alias of `--clock off-clock` | `src/native/stats/clock.rs:58` |
| `untracked_counts = exclude` | legacy Worked governor | `decisions:off-clock-pomodoros-count-apart` |
| `not_tracked` | quality: before tracking began | stats data model |

Adding "untracked time = gaps between sessions" as a sixth meaning guarantees exactly the
confusion the glossary exists to prevent: Bryan types `#untracked` meaning "this gap
doesn't count" and gets an off-clock session; Bryan runs `-k untracked` expecting gaps
and gets the off-clock lens; readers meet "untracked sessions" (recorded rows) next to
"untracked time" (absence of rows) on the same screen.

**Recommended glossary term: Gap time** (primary), with:

- user-facing short label: **Open time** (mirrors the existing "so far · HH:MM" and
  "Open Pomodoros are plans and never count" vocabulary);
- indexed aliases: `ledger gap`, `gap time`, `open time`;
- explicitly **not** aliases: `untracked time`, `untracked session`, `#untracked`,
  `not_tracked`. The glossary body should carry a one-line disambiguation hatnote
  pointing at `glossary:off-clock-pomodoro`.

Draft body (to be filed via `/sase_memory_write` + `sase memory` process, not written here):

> **Gap time** (aka open time, ledger gap). The time inside a day's tracked span covered
> by no closed session — e.g. 0830–0900 between two closed Pomodoros. Span is
> first-start → last-end (today: first-start → now); occupied is the union of closed
> timed spans (worked, off-clock, and bare legacy rows alike); gap = span minus union.
> Placeholders `()` never occupy; overlaps never inflate the span. A gap is absence of a
> row, not a row: nothing is written, and filling one is an explicit capture (`x=~n`).
> Not an off-clock session (recorded time off the work clock), not `#untracked` (a
> deprecated `#off` spelling), not `-k untracked` (the off-clock lens), not
> `not_tracked` (predates adoption).

If Bryan insists on keeping his "untracked time" words, keep them strictly as a
*descriptive sentence* ("how much of the day went untracked") while the term, keys, and
CLI spell `gap` / `open`. Never add `untracked` as a key, lens, metric id, or tag.

## 3. Definition (the part to get exactly right)

Proposed canonical definition — span-minus-union, clock-blind, read-only:

- **Span(D)**: `min(start)` → `max(end)` over D's closed timed rows (any clock,
  including bare legacy rows counted by span). Rows with both keys use `[t::]` (existing
  rule). Cancelled rows and `()` placeholders excluded. Midnight-crossing rows use the
  existing date-aware coordinates (same machinery as `overlap_minutes`).
- **Occupied(D)**: union (not sum) of those spans. Union matters: two overlapping 30m
  sessions occupy 30–45m, not 60m; Total's double-counting rule explicitly does not
  apply ("Total … is neither occupied nor free time", `docs/stats.md`).
- **Gap(D) = Span(D) minus Occupied(D)**, as a minute count plus an ordered list of
  spans `{start, end, minutes}`. Zero-plus gaps on an empty/placeholder-only day is 0
  with `spans: []` and quality `ok` ("no span yet"), never `missing`/`not_tracked`
  confusion: `not_tracked` stays reserved for pre-adoption Off-clock/Total lenses.
- **Today (live)**: span end = `min(now, …)`; a running open session occupies
  `[start, now)`; future placeholders excluded. The Day strip's existing `so far`
  semantics already work this way; gap inherits them. Stale handling follows the strip
  (live, non-stale repaint of the same day).
- **Clocks**: gap is clock-blind by default — an off-clock lunch *occupies* time (you
  know where it went). Optionally expose `gap.worked_only` later; do not default to it,
  or every lunch becomes "untracked" and the metric punishes recording off-clock time.

Edge cases decided:

- Single session day: gap 0 (span = that session). Do not report "whole day open".
- Day with one session + leading/trailing free time (before first / after last): **excluded**.
  The request is explicit ("in-between the first and last"), and including head/tail
  turns every early-riser/late-finisher comparison into noise. Head/tail can be an
  opt-in lens later.
- Overlaps: union absorbs them; `overlap_minutes` stays the separate diagnostic.
- Bare legacy rows: occupy by span (consistent with Off-clock lens counting them).
- `()` placeholders, cancelled rows, open future rows: never occupy, never extend span.
- DST gaps/folds: reuse ledger wall-clock rules (`docs/capture.md:695`); spans are wall
  minutes, matching `[t:: Nm]` semantics.

Worked example: PLAN 0730–0800, BUILD 0830–0900 closed, now 0915 → span 0730–0900
(90m), occupied 60m, **gap 30m** (`0800–0830`). This is exactly the `x=6~2` "filling
the gap" row in the capture docs — the display and the fill grammar finally agree.

## 4. Where it shows (per requested surface)

All four surfaces render the **same bob-computed object**; no surface recomputes.

Suggested JSON shape (additive, all parents keep working):

```json
"gap": {
  "minutes": 30, "display": "30m",
  "spans": [{"start": "0800", "end": "0830", "minutes": 30}],
  "span": {"start": "0730", "end": "0900", "minutes": 90},
  "occupied": 60, "so_far": true
}
```

### 4a. Daily files — Day strip (render-time, no writes)

Follow the off-clock hint precedent, do not add a sixth fact:

- Below WORKED, beside the existing `◌ +15m off-clock` hint, add a quiet second hint:
  `○ 30m open · 0800–0830` (hollow-circle glyph distinct from off-clock's `◌`; exact
  glyph to be settled with the plugin, but the two must never share one).
- The hint is its own keyboard stop; Enter opens Stats with D pinned and a new
  **Gap lens/section** selected (see §4c). Tooltip: `Open time 30m of 1h 30m span ·
  0800–0830 · 60m logged`.
- Optional later: paint gaps as hatched segments on a slim span bar under the lanes
  (span = full width; worked solid, off-clock dashed per existing rule, gaps hatched
  page-background). Keep v1 to the hint line + tooltip; the bar is the beauty upgrade
  once the numbers are trusted.
- Zero-gap days show nothing (like zero off-clock today: "missing, zero, invalid, and
  older reports show no hint"). Short-history/skeleton rules mirror the off-clock hint.

Why not a sixth fact: five facts share the line in columns split by hairlines and fold
at ~34em; a sixth breaks the grid, the aria-label/table contract, and every period
strip that reuses the same five. The hint path is additive and back-compatible.

### 4b. Period notes — stats strip + parts table (render-time)

- Strip facts keep their five; the Worked fact gains `offclock` (exists) **and** `gap`
  (`{value, display}`) when positive — mirroring `periods.md` § Period reports
  ("Worked adds `offclock: {value, display}` only when … positive").
- Week columns/children: add per-day `gap` minutes + `display_short` beside Worked, and
  include gap spans in the narrow-width `stacks` fallback as a third stack (`roots`,
  `types`, `gaps`) so the fallback stays Σ-consistent. Charts themselves stay
  Worked-charts; gap is a parallel annotation, not a root/type series — it answers a
  different question ("how much of the span is unaccounted?") than "where did logged
  time go?".
- Coverage line stays as-is; a closed week with big gaps reads
  `5 of 5 days logged · 3h 10m open` rather than changing the logged-days count.

### 4c. Stats dash (`dash_stats.md` / `bob stats`)

- Report: every Worked-lens minutes metric already carries `off_clock` (the amount the
  lens left out). Add the symmetric **`gap` companion** on day points: minutes of span
  with no session under the metric's filters. Omit when zero (same rule as `off_clock`).
- Dash rendering: a quiet `○ <display> open` line under the Total sentence, reusing the
  existing sentence machinery (`docs/stats.md` § render: "1h 05m Total · 50m worked ·
  15m off-clock" → append `· ○ 30m open (0800–0830)`); focus-chart draws gap segments
  hatched; Off-clock window keeps "No off-clock time" semantics untouched.
- New built-in-adjacent metric: recommend a **configurable `gap` metric kind** (or v1:
  a `gap` field on the existing `worked`/`sessions` metrics) with `typical` support, so
  "decrease open time over time" — the request's actual goal — is chartable with the
  same median-of-prior-days machinery as every other metric. Direction: down (less open
  is better), color: gray/blue (never red; see §6).
- CLI: `bob stats -k worked` shows gap companions; do **not** add `-k gap` as a lens in
  v1 (a lens selects rows; gap selects absence of rows). If a lens ever ships, spell it
  `gap`, never `untracked`.

### 4d. Capture panel idle view (thin client; bob owns the facts)

Extend `bob capture-pomodoros --tasks` top level (additive keys, older Mac builds ignore
them) with:

```json
"gap": {"minutes": 30, "display": "30m",
        "spans": [{"start": "0800", "end": "0830", "minutes": 30}],
        "suggestion": "x=6~2"}
```

- Idle agenda (empty draft) shows one quiet line under the header, e.g.
  `○ 30m open · 0800–0830 — fill with x=6~2`, where the `x=…` text is pre-filled draft
  text on tap (the panel already turns agenda rows into drafts; this is the same gesture
  pointed at the existing `~` grammar). No new grammar, no Swift time math.
- The existing `~`-suffix engine is the fill path — surface it, don't duplicate it.
  The suggestion string must be generated by the same resolver that will execute it
  (staged-snapshot semantics), so the hint never proposes a run the guard would refuse.
- s/w/b attention marks (`decisions:idle-capture-mirrors-walk-attention`,
  `decisions:review-attention-follows-the-walk`, `decisions:w-count-reads-lane-excess`)
  are untouched; gap is a fourth, typographically distinct element, never a fifth mark.

### 4e. Live visualization during the day (the "not just past files" requirement)

This falls out of the above if gap is computed on the **provisional** day:

- `bob pomodoro status --worked` / `tmux` line: append `○ 30m open` when positive
  (same additive rule as `[WORKED <minutes>m]` / `[LAST …]`); tmux keeps its
  `plan L/Lc` meter untouched.
- Day strip on today's note already repaints live ("so far · HH:MM … not the wall
  clock"); the gap hint rides those repaints.
- Capture idle agenda already refreshes on show/wake/unlock/day-change with a 60s
  floor; gap facts ride that lane, no new refresh machinery.
- No background daemon, no polling, no file watch beyond what exists. If Bryan wants a
  mid-day nudge ("open time crossed 90m"), that is a **new opt-in notification** built
  on `bob pomodoro notify` semantics, not a renderer change — propose, don't ship, in v1.

## 5. Supporting features worth adding (and ones to refuse)

Objective additions, in ship order:

1. **Gap spans list** (the core): per-day `spans[]` with start/end/minutes everywhere
   the total appears. Without spans the number is anxiety without agency.
2. **One-tap fill suggestion** (`suggestion: "x=6~2"`): reuses the tested `~` grammar;
   the highest-value line in the whole proposal. Explicitly refuse auto-fill: an
   invented session to shrink a number is falsified history, and closed rows are history
   (`decisions:off-clock-…` frozen-history rule generalizes).
3. **`gap` metric with `typical`**: the request's goal ("decrease untracked time over
   time") needs a chartable series with medians, not just a daily hint. Direction down,
   neutral color.
4. **"Mark as rest" path**: gaps include lunch-without-tag, thinking walks, deliberate
   breaks. The honest fix is recording them as off-clock sessions (existing `[off::]`
   machinery + `offclock:` area defaults), not a new row kind. Consider a `BREAK`/`REST`
   type-label convenience (a capture alias that starts an off-clock placeholder), but do
   not invent a third clock.
5. **Day closeout sentence** (dash + `bob stats` human): "Logged 6h10m of 9h span ·
   1h20m open (3 gaps)". Pulls the day's story into one line; cheap once `gap` exists.
6. **Weekly open-time total** in period columns (see §4b). Enables the "am I improving?"
   read without opening every day.
7. **Health interplay**: keep `overlap_minutes`/`overlaps[]`, `clock_drift`,
   `unstamped_sessions`, `clock_conflicts` exactly as-is; gap computation consumes the
   same resolved spans but never subtracts overlaps from totals (existing invariant:
   "clock totals never subtract it").

Explicitly refuse:

- Writing gap rows/placeholders into `## Pomodoros` (violates never-write + frozen
  history; creates fake sessions).
- A new `[gap:: Nm]` key, a fourth clock, or a `gap` lens in v1 (splits the two-clock
  model that `docs/stats.md`, `pomodoro-homes.md`, and every renderer depend on).
- Auto-settling gaps the way ended off-clock events settle
  (`decisions:ended-off-clock-events-settle`): that decision works because the calendar
  supplies the span; gaps have no independent attendance source, so settling would
  invent presence.
- Gamified streaks/badges for "zero-gap days" (shame dynamics; see §6).
- Including pre-first/post-last wall time in v1 (scope creep + early/late noise).

## 6. Critique: is this a good idea?

**Yes, with the framing above.** The goal (see more of the day you lived; shrink the
unaccounted share over time) is a genuine hole: today the only visibility into
between-time is manually eyeballing `## Pomodoros` or discovering the `~n` segment table
by accident. A span-minus-union number with spans + fill hints turns dead time into
answerable questions ("oh, 0800–0830 — that was the school run I forgot to log") and
directly serves the stated goal.

Risks and required mitigations:

- **Shame/pressure instrument.** A big red "UNTRACKED 3H" banner on every surface
  teaches Bryan to dread opening Stats. Mitigate: quiet typography (the off-clock
  hint's treatment, not a sixth red fact), neutral color, `○ open` language, zero-gap
  silence, direction-down metric without alarms. The copy should read like a ledger,
  not a report card.
- **Gaps are not sins.** Thinking, hallway chats, bio breaks, and staring out the
  window are work; a metric that demands every minute be ledgered incentivizes
  fabrication. Mitigate: document that rest gaps are legitimately closed by off-clock
  `BREAK` sessions *or left open*; never set a "0 open" target; keep `typical`
  comparisons descriptive, not prescriptive.
- **Goodhart/backfill.** Once gap is charted, the easiest way to improve it is
  inventing sessions. Mitigate: no auto-fill, fill suggestions only through the real
  `~` guard (which refuses when there is no room), and keep closed-row history frozen.
- **Accuracy ceiling.** Wall spans ≠ attention; two overlapping sessions ≠ 2× presence.
  The union rule + "Total is neither occupied nor free" disclaimer already handle the
  math; the copy must not claim "you were idle for Xm", only "Xm of the span has no
  session".
- **Scope discipline.** The request touches four surfaces plus live views plus glossary
  plus "any other useful features" — a classic train-sized bundle (and this repo ships
  one version per NY day after full CI on the exact SHA:
  `decisions:bob-cli-releases-ride-a-daily-train`; never edit `Cargo.toml`/`CHANGELOG.md`).
  Mitigate with the phased rollout in §7: JSON first, one renderer at a time, each phase
  independently shippable.

Adjusted requirements (calling out the deviations explicitly):

1. **Rename** "untracked time" → **Gap time / Open time** everywhere user-visible
   (§2). Non-negotiable; the current name collides with four shipped meanings.
2. **Daily files and period notes are render targets, not write targets.** No Markdown
   in `## Pomodoros` or period bodies changes; Day strip / stats strip / parts table
   paint it live. (Follows the engine principle + ownership rules.)
3. **Capture panel work lands in `bob capture-pomodoros --tasks` JSON**, not in Swift.
   (Follows the thin-client decision; macOS-only targets gate on exact-SHA runs.)
4. **Defer**: pre-first/post-last tracking, push nudges, gap-as-lens (`-k gap`), and any
   new row kind/key. Ship span-minus-union + spans + fill hint + metric first.

## 7. Recommended solution (phased, each phase shippable by train)

**Phase 0 — decisions + glossary.** Read the decisions roster (done in this report);
  file the Gap-time term through the memory process; record the span-minus-union rule
  and the four refusals (§5) as a decision so later phases can't silently widen scope.

**Phase 1 — computation + JSON (bob-cli only).** Implement `gap()` on the stats index
  beside `overlap_minutes` (same date-aware spans): `bob stats -f json` gains per-day
  `gap{minutes,display,spans,span,occupied,so_far}` + metric companions; `bob periods
  show -f json` gains fact/column/child gap fields; `bob capture-pomodoros --tasks -f
  json` gains top-level `gap` + `suggestion` generated by the `~` resolver. Unit +
  vector coverage: union-vs-sum, overnight, bare rows, placeholders, DST fold, live
  (running session, `BOB_NOW` pinned), empty day, single-session day. No renderer
  changes; verify with `just check`-gated JSON goldens.

**Phase 2 — Day strip + stats dash.** Paint the quiet `○ … open` hint (strip) and the
  Total-sentence tail + hatched focus segments (dash); wire both to pin D + Gap section.
  Add the chartable gap series with `typical`, direction down. Screenshot/golden review
  for the beauty bar ("visually appealing" is a requirement — treat the strip hint's
  typography, hatching, and dark/light Canvas text with the same care as the off-clock
  dashed rule in `docs/stats.md` § rendering).

**Phase 3 — period strips/columns + capture idle line.** Week/day gap columns,
  narrow-width gap stacks, closeout sentence; idle-agenda `○ … — fill with x=…` line.
  Coordinate the Mac side through the versioned JSON only; macOS gate stays exact-SHA.

**Phase 4 (proposed, not committed) — rest ergonomics + opt-in nudge.** `BREAK`
  capture alias → off-clock placeholder; optional `pomodoro notify`-style open-time
  threshold. Revisit head/tail lens only with usage evidence.

Acceptance sketch: a day with PLAN 0730–0800 + BUILD 0830–0900 shows `○ 30m open ·
0800–0830` in the strip, the dash, and the empty-draft capture panel; tapping the
capture hint drafts `x=6~2`; closing it zeroes the gap; `bob stats` weekly shows the
gap series with a typical line; no note bytes changed (`git status` clean after pure
reads); full CI green on the exact SHA.

## 8. Open questions for Bryan (answering these unblocks Phase 1)

1. Name: **Gap time** with user label **Open time** — acceptable, or do you want a
   different primary (e.g. `Between time`, `Unlogged time`)? (Keeping "untracked" as
   the term is the one option I advise against — §2.)
2. Off-clock occupies: agree lunch/gym *recorded* off-clock shrinks the gap (gap =
   "time with no session of any clock")? Or should recorded off-clock still read as
   open?
3. Fill ergonomics: is the `x=~n` suggestion-as-draft-text gesture enough, or do you
   want a dedicated capture verb for "log this gap as …"?

---
*Sources: `docs/stats.md` (engine, clocks, coverage, Day strip, rendering);
`docs/periods.md` (ownership, period reports); `docs/dashboard.md`;
`docs/reference/vault-format.md` (ledger, Events); `docs/capture.md` (`~` placement,
clock tags); `docs/concepts/today-and-the-pomodoro-ledger.md`;
`decisions:off-clock-pomodoros-count-apart`, `decisions:off-clock-follows-tag-then-note-default`,
`decisions:off-clock-note-defaults-filter-by-task-type`, `decisions:ended-off-clock-events-settle`,
`decisions:mac-capture-is-a-thin-client`, `decisions:idle-capture-shows-ledger-agenda`,
`decisions:idle-capture-mirrors-walk-attention`, `decisions:bob-cli-releases-ride-a-daily-train`;
`glossary:off-clock-pomodoro`, `glossary:day-strip`, `glossary:stats-dash`,
`glossary:period-note`, `glossary:capture-panel`; `src/native/clock_tags.rs`,
`src/native/stats/{clock,compute,index,render,report}.rs`,
`docs/reference/cli/{capture-pomodoros,pomodoro}.md`.*
