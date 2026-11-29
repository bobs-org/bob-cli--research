# Gap Time: tracking the untracked time between the first and last Pomodoro

> **Research query:** How should Bob start tracking the "untracked" time between the
> first and last Pomodoro of each day, so that untracked time shrinks over time, with an
> intuitive, reliable, and beautiful representation in daily files, period notes, the
> stats dash, and the capture panel's default (no-input) view that is visible throughout
> the day, plus a new glossary term for "untracked time" and any other objectively useful
> supporting features? Is this a good idea, would a different approach be better, which
> requirement adjustments are justified, and what is the recommended solution?

![Gap Time infographic: roughly six hours of median daily gap and nine hours in November, with 81% of gap time in the three largest gaps; Gap Time equals day span minus tracked time and coverage equals tracked time over day span, with the open gap counted separately; one visual language across daily notes, period notes, the Stats Dash, and the capture idle view; and the recommendation to build Gap Time](gap_time_tracking_infographic.png)

## Bottom line

**Build it.** All five researchers independently reached the same core verdict: the
request is a genuine hole in Bob, the data to fill it is already authored in the
ledger, and the feature is ~80% a view over machinery that already shipped. Two
independent full-vault audits agree on the size of the problem: **the median day has
about a six-hour hole** between the first and last Pomodoro that no session covers
(~58% of the day's span), and it is getting worse — November's median was **9h 00m**
(~65% of span, ~35% coverage). Nothing in Bob shows this today; the only place gaps
are listed at all is the `x=~99` error message.

Equally unanimous: the request cannot ship as written. Four load-bearing adjustments
are required ([requirement adjustments](#requirement-adjustments-explicitly-called-out)),
the biggest being [a rename](#the-name) — "untracked" already means *off-clock*
throughout Bob, which is the **opposite** of what this feature measures.

**The recommended solution in one paragraph:** Ship **Gap Time** as a derived,
read-only, span-minus-union measure computed by one pure engine in bob-cli, shared
with the `x=~n` past-recording timeline so the gaps you see are always the gaps you
can fill. The day span runs from the first timed session's start to the last timed
session's end, on either clock; tracked time is the union of worked and off-clock
spans; coverage (tracked ÷ span) is the trend metric. The time since the last session
is a live **open gap**, shown apart and never counted until a later session brackets
it. Every surface — Day Strip, period notes, Stats Dash, capture panel idle view, menu
bar — paints the same bob-computed facts as a calm chronological ribbon with no red
and no shame. [The follow-up phase](#phased-rollout) makes *filling* gaps cheap and
clock-correct, because the data shows visibility alone will not move the number.

## What all five researchers agree on

These points appeared independently in all (or all-but-one) reports and are settled:

1. **It's a good idea with guardrails.** The self-monitoring evidence supports it
   (Harkin et al. 2016, meta-analysis of 138 experiments, d ≈ 0.40 for progress
   monitoring improving goal attainment), and commercial trackers (Toggl Timeline,
   Timing) converge on the same "see the hole, fill the hole" affordance. The
   counter-evidence (Etkin 2016: measurement can reduce enjoyment) shapes the tone,
   not the verdict.
2. **Rename it.** "Untracked" is taken, in code and in the glossary — verified at
   `src/native/clock_tags.rs:6` (`#untracked` as a deprecated `#off` alias),
   `src/native/stats/clock.rs:58` (`-k untracked` → the Off-clock lens),
   `src/native/stats/report.rs:399` (`untracked_sessions` = off-clock count), the
   *Off-Clock Pomodoro* glossary aliases ("untracked pomodoro/session"), plus
   `not_tracked` data quality and the superseded
   `decisions:untracked-sessions-omit-t-field`. A new feature where `#untracked`
   *reduces* untracked time is a permanent bug magnet.
3. **Derive, never write.** Gap Time is computed at read time from the ledger, per
   the Stats engine principle and `decisions:today-is-read-from-the-ledger`. No gap
   rows, no `[gap::]` key, no third clock, no frontmatter counters.
4. **Off-clock occupies.** Recording lunch, gym, or a park visit as an Off-Clock
   Pomodoro is a *success* for this feature: it raises tracked time without inflating
   Worked (`decisions:off-clock-pomodoros-count-apart`). Gap Time is clock-blind and
   clock-lens-independent.
5. **Union, not subtraction.** Tracked time is the union of session intervals. gem's
   audit found 8 real days with overlapping closed spans, 2 where
   `sum(recorded) > span` — naive `span − sum` goes **negative** on real data. Stats
   Total ("overlapping sessions count twice; neither occupied nor free time",
   `docs/stats.md`) is the wrong inverse.
6. **No-session days are missing, never zero.** `0m` on a zero-Pomodoro day would make
   a fully untracked day "beat" a disciplined one and corrupt `typical` medians.
7. **The live tail is kept apart.** Four of five converged on the same rule
   ([live-tail counting](#live-tail-counting)): time since the last session is a
   provisional **open gap**, shown live but counted as Gap Time only when a later
   session brackets it. Otherwise the number would grow all evening and retract at
   midnight.
8. **One engine, thin clients.** bob-cli computes everything; Obsidian plugins, the
   Mac capture panel, and Hammerspoon only paint and advance "now"
   (`decisions:mac-capture-is-a-thin-client`). All JSON additions are additive within
   schema 1, so nothing needs a `!` under
   `decisions:bob-cli-releases-ride-a-daily-train`.
9. **Fill via `x=`.** The `x=~n` past-recording grammar already numbers today's gaps
   from the same `Timeline::build` engine (`src/native/capture/pomodoro_timeline.rs`,
   ≥5-minute rule verified at line 252). The display and the fill must share one
   engine so they can never disagree.
10. **No shame, no surveillance, no gaming.** Unanimously rejected: red alarms,
    streaks/badges, numeric gap goals, auto-created sessions, and OS/window activity
    tracking (RescueTime/Toggl-style). Gaps are bare thread, not sins; the vault shows
    a family life, and a "you wasted 9 hours" counter would be resented and ignored.

## What the vault actually shows

Two independent audits (cld: 180 days via `bob stats … -f json`, 1,722 sessions; gem:
184 days via direct note scan, 1,242 gaps) cross-validate within minutes of each
other, and grk's 21-day recent window matches the November-era numbers:

| Quantity | cld (Jun–Nov, 180d) | gem (full history, 184d) |
| --- | --- | --- |
| Median daily gap time | **6h 05m** | **5h 58m** |
| Median gap share of span | 58% | 57.2% |
| Pooled coverage | 42% | 42.8% |
| Nov 2026 median gap | **9h 00m** (65%) | **9h 02m** (64.7%, 35.3% pooled coverage) |
| Nov median span | 14h 02m | 14h 05m |

Findings that directly shape the design:

- **The minutes live in big blocks.** Gaps over an hour hold 60–66% of all gap time;
  gaps over 30 minutes hold ~80%; on the median day **the three largest gaps hold
  81%** of gap time. Micro-gaps (≤15m) are ~39% of gaps by count but only ~8% by
  minutes. The useful view is "your three biggest gaps," not every crumb, and the
  lever is labelling two or three large blocks per day — mostly *life*, which belongs
  off-clock.
- **The endpoint effect is real and large.** 19 of 28 November days end on an
  auto-settled evening off-clock event (`decisions:ended-off-clock-events-settle` — a
  19:00–20:00 park visit or family event), stretching the span past a workday that
  ended at ~13:00. Measured either way, spans bounded by *any* session exceed spans
  bounded by *worked* sessions by ~95 min/day of extra gap. Identical workdays can
  differ 2× in gap time depending on whether a calendar event sat in the evening.
- **Calendar-assisted filling is worthless here.** Only **0.8%** of gap minutes
  overlap a calendar `## Events` span. Don't build "explain gaps from the calendar."
- **Real edge cases exist in the vault today** and must be handled: 8 overlap days,
  7 days with out-of-order rows, 1 overnight row, 2 zero-length rows, and **15 days
  with a forgotten open timed row** (e.g. `20261128` line 61) that silently turns real
  work into phantom gap time — motivating a dedicated health lint.
- **Spans are trustworthy.** Zero rows across the whole vault have `[t::]`/`[off::]`
  credit differing from the written span, so wall-clock interval math can be
  authoritative (while credit totals stay untouched).

## Requirement adjustments explicitly called out

| # | Request | Adjustment | Why |
| --- | --- | --- | --- |
| A1 | A glossary term for "untracked time" | Name it **Gap Time**; "untracked time" survives only as a search alias, never in code, JSON, CLI, or UI copy | [Agreement item 2](#what-all-five-researchers-agree-on); [the name](#the-name) |
| A2 | "Between the first pomodoro and the last" | Made precise: span = first timed session **start** → last timed session **end**, **either clock**; tracked = union of both clocks; off-clock is tracked | Off-clock is recorded time; the goal is more *recording*, not more *work* |
| A3 | "Decrease untracked time" | Optimize **coverage** (tracked ÷ span, direction up) with gap minutes (direction down) always beside tracked time, never alone; no-span days are *missing* | Raw gap minutes rewards tracking *less* (one 5-minute Pomodoro scores a perfect zero; stopping at 14:00 erases the afternoon; a late evening session *adds* hours of gap) |
| A4 | Visualize throughout the day | The live view shows the **open gap** separately and provisionally; a running session is tracked up to now, never a gap; overdue open rows surface as "needs closing," not as confident coverage | The day's final boundary is unknowable mid-day; avoids the midnight retraction bug |
| A5 | "Implement any objectively useful functionality" | **Filling is in scope** (phase 2: stable fill tokens, whole-gap fills, off-clock-correct fills); **excluded**: auto-fill, calendar gap-filling, OS surveillance, new notifications, numeric goals, streaks | The data says visibility alone won't move the number; the exclusions make the number lie or the feature hated |

These preserve the core request. The one-sentence constraint every researcher landed
on: **Gap Time is absence of a session record, not evidence of idleness, distraction,
or waste.**

## Where the researchers disagreed and the resolutions

### The name

Resolved: **Gap Time**.

- cdx kept "Untracked Time" as the user-facing term (with collision-free code names);
  cld and grk chose **Gap Time**; mus chose "Gap time" with user label "Open time";
  gem chose "Unaccounted Time" and objected that bare "gap" collides with the capture
  agenda's forward free-window field (verified: `events.gap` at
  `src/native/capture_pomodoros.rs:1447`) and `journal_gap`.

**Resolution: Gap Time**, for three reasons. First, the engine already speaks it: the
`x=` picker labels segments `~2 gap 0800-0830`, so the glossary would name what the UI
already says. Second, it is short enough for facts, chips, and tiles. Third, gem's
collision is weak in practice: the forward agenda window renders as "38m free" in
every UI, and the glossary's "Not" list handles the rest. "Unaccounted Time" is the
strongest runner-up (zero collisions, ledger vocabulary) if Bryan dislikes Gap Time;
"Open time" is rejected because "open" already means open Pomodoros/tasks. Keep
"untracked time" as a **glossary search alias only** (cld's position, over grk/mus's
no-alias stance): Bryan will keep saying it, and search should find the strand — but
no key, lens, tag, metric id, or UI string ever spells `untracked`, and the
*Off-Clock Pomodoro* strand's "untracked pomodoro/session" aliases get legacy-marked
with a "Not [[gap-time]]" cross-reference.

### The headline score

Resolved: coverage + gap minutes, with gap-size diagnostics.

grk alone argued the score should be **short-gap minutes only** (5–30m = forgotten
starts), with long gaps shown but unscored, reasoning that a 14-hour envelope at 33%
coverage can't honestly be driven to zero. The other four paired total gap minutes
with coverage.

**Resolution: coverage is the trend metric; total gap time is the companion; gap-size
is a breakdown dimension, not a second headline.** Bryan's stated goal is to *increase
tracked time*, and the data shows the big blocks are precisely the opportunity — they
are life that should become cheap off-clock records, which raises coverage without
touching Worked. grk's legitimate concern (evening air scored like six forgotten
sessions) is fully absorbed by three other guardrails: coverage-first framing, the
`gap_size` parts dimension (transitions / breaks / blocks / multi-hour voids, so the
dash can distinguish friction from missing blocks), and no numeric goals. A
`short_gap` series can be added later if the breakdown proves insufficient.

### Span bounds

Resolved: all-session envelope, no config knob in v1.

gem proposed `stats.unaccounted.bounds: all | worked` to neutralize the evening
auto-settled-event effect; cdx and cld rejected a configured day frame or second
boundary source as new sources of truth.

**Resolution: all-session (both clocks) envelope, no knob.** It matches the literal
request, keeps 1:1 parity with `pomodoro_timeline.rs` (so ribbon gaps and `~n` fill
numbers never diverge), and treats Off-Clock Pomodoros as first-class. The endpoint
effect is made *legible* instead of configured away: the ribbon draws off-clock blocks
dashed, so a long bare stretch ending at a dashed evening block is visually
self-explanatory. The decision record names "worked-bounded or a configured day frame"
as the explicit reopen condition if endpoint effects dominate in practice.

### Live-tail counting

Resolved: apart until bracketed.

grk had the envelope extend to `now` while today is open (making the tail live Gap
Time); cdx, cld, mus, and gem all kept the tail apart. **Resolution: apart.** grk's
rule makes the number grow every evening and retract at midnight — exactly the
paradox the others documented. The tail is shown live (`┄ +35m open`), becomes Gap
Time only when a later session brackets it, and otherwise becomes after-hours time
that never counts. A running session (including overdue) is tracked up to now;
multiple open rows or a long-overdue row yield a diagnostic state, not a confident
percentage.

### Day Strip sixth fact or hint

Resolved: GAPS fact + ribbon, with a fallback.

Split 2–2 (cld, gem: add a GAPS/UNACCOUNTED fact; grk, mus: five facts are a tuned
budget, use the off-clock-hint precedent instead). **Resolution: add the GAPS fact**,
because it buys the `typical` line, direction marks, and trend machinery for free, and
appending `gaps` to the 5-entry `FACT_IDS` (verified `src/native/periods/report.rs:43`)
gives **period** strips the fact with no plugin logic. Six facts fold into a clean
2×3/3×2 grid at narrow widths. The ribbon lane — the actual hero — is one line with a
`┄ +Nm open` hint mirroring the existing `◌ +Nm off-clock` hint. If implementation
shows the height budget (132 px one-line) genuinely breaking, mus's fallback (quiet
hint line under WORKED, no sixth fact) is the sanctioned retreat; update the
documented budget table either way.

### New CLI surface

Resolved: no `bob gaps` command in v1.

cld proposed a top-level read-only `bob gaps` report; grk explicitly rejected it (the
data belongs on `stats` and `capture-pomodoros`, which the surfaces already spawn).
**Resolution: defer.** Every renderer need is covered by the stats JSON (per-day
`day_span` blocks) and the agenda JSON (today). The menu bar gets an additive
opt-in token on `bob pomodoro`'s idle line (e.g. `[GAP Nm]` behind a flag, since the
existing Hammerspoon parser hides the item on unknown tokens between `[WORKED]` and
`[LAST]`); the Hammerspoon dropdown can read the stats JSON. If a human terminal
report proves wanted, `bob gaps` is a legal later addition under `cli_rules.md`; it is
not needed to ship the four requested surfaces.

### Smaller calls

- **Inline gap dividers inside `## Pomodoros`** (gem only; read-only CM6 widgets
  between rows): genuinely clever, but it's a fifth surface with Vim-navigation and
  noise risks. **Defer to a later phase**, behind its own toggle, after the ribbon
  proves itself.
- **Clickable gaps** (insert a fill token into the capture draft / copy a chip in
  Obsidian): phase 2, read-only ribbon first — cld and grk agree a click-to-insert
  idle agenda reopens `decisions:idle-capture-shows-ledger-agenda` ("row clicks" and
  "shows completed Pomodoros" are listed reopen conditions) and needs its own decision
  record. Even the read-only ribbon partly reopens that decision and must be recorded.
- **`settle.rs` buffer alignment** (gem): ended off-clock events settle on the bare
  `event.span`, ignoring `[buffer:: -30m]`, leaving 10–30m phantom gaps before
  settled events — misaligned with `decisions:event-buffers-widen-the-span`. Worth a
  phase-2 fix with its own small decision.
- **Fibonacci idle reminder anchor** (cld): the menu bar's φ nudge re-anchors
  app-locally; anchoring it to bob's `[LAST]` end makes it state the true open gap.
  Small chezmoi polish, phase 5.

## Canonical semantics for the decision record

For canonical daily note D, at instant *now* (today) or day end (past days):

- **Timed session**: a `## Pomodoros` row with a timespan that is closed (`[t::]`,
  `[off::]`, or legacy bare span) — or, today only, open and already started (running,
  including overdue), occupying `start → now`. Never counted: placeholders `()`,
  zero-length rows, canceled rows, not-yet-started rows, and open rows on *past* days
  (those get a `stale_open_row` warning and the
  [health lint](#supporting-features-ranked)).
- **Day span**: `[min start, max end]` over timed sessions, both clocks. No timed
  session → no span → every value *missing*.
- **Tracked**: measure of the union of timed-session intervals, half-open
  `[start, end)` (adjacent sessions neither overlap nor gap). Overlaps count once;
  `overlap_minutes` stays a separate diagnostic; credit fields (`[t:: Nm]`) are
  ignored for position — the written range is authoritative.
- **Gap**: a maximal uncovered interval inside the span. **Gap Time** = span −
  tracked, exact to the minute (sub-5-minute slivers count in the total but stay
  unnumbered/unlabelled, matching the `~n` rule).
- **Open gap** (today only): latest session end → now while nothing runs. Live,
  provisional, reported apart (see Figure 1).
- **Coverage**: tracked ÷ span, basis points in JSON. **Pooled** over periods
  (Σ tracked ÷ Σ span, like existing ratio metrics — never an average of daily
  percentages). Period gap time is the sum of daily gaps, never Monday-first to
  Sunday-last.
- Overnight rows normalize `end + 1440` and clamp to D's civil-day frame (existing
  `homes.rs` rule); rows sort by time, never file order; wall-clock ("ledger
  wall-clock") semantics with DST documented as a 2-days-a-year limitation; malformed
  or unresolved rows degrade the day to a diagnostic partial state rather than a
  confident number; today excluded from completed-day trend comparisons, shown as
  "so far."

![Open gap lifecycle](open-gap-lifecycle.png)

*Figure 1. The open gap is provisional: a later session settles it into Gap Time, the
day ending first turns it into after-hours time that never counts, and an `x=` fill
turns either into tracked time — so the live "so far" view never retracts a number at
midnight.* (Rendered 537.7 × 762 px, fit 100.0%, Mermaid CLI 12.0.0, PDF config.)

```mermaid
---
title: "When does time after a Pomodoro become Gap Time?"
accTitle: "Open gap lifecycle"
accDescr: "Time after a session ends is an open gap. A later session start settles it into gap time; the day ending first turns it into after-hours time, which is never counted. A fill turns gap time into tracked time."
config:
  state:
    nodeSpacing: 30
---
stateDiagram-v2
  state "Open gap<br/>live, provisional, shown apart" as OPEN
  state "Settled gap<br/>counts as Gap Time" as GAP
  state "After hours<br/>outside the span, never counted" as AFTER
  state "Tracked<br/>worked or off-clock session" as TRACKED
  [*] --> OPEN : a session closes
  OPEN --> TRACKED : x=~ records the tail
  OPEN --> GAP : the next session starts
  OPEN --> AFTER : the day ends first
  GAP --> TRACKED : an x= fill covers it
  TRACKED --> [*]
```

## Visual design

One grammar, four surfaces. **The metaphor (cld): beads on a thread.** The day is a
thread; sessions are beads; gaps are bare thread. No texture-by-default, no red, no
judgment:

| Element | Mark | Text form |
| --- | --- | --- |
| Worked session | Solid rounded block in root/type hue (hues shared with the lanes below, so the lane legend doubles as ribbon legend) | `█` |
| Off-clock session | Existing dashed-outline treatment, light tint | `▒` |
| Gap | **Bare thread** — hairline track showing through, `--text-faint`; **no hatch** (hatch already means *unattributed tracked time* in period charts) | `·` |
| Open gap | Dashed thread to the now tick, low-opacity now-accent | `┄` |
| Running session | Filled to now with a now-accent leading edge | `█` |
| Now | 1 px hairline tick | `│` |
| Gap labels | Only the ~3 largest gaps ≥ 30m get quiet text labels (the 81% concentration) | — |

Warning treatment is reserved for invalid/stale data, never for a long gap. Everything
color-borne is also text-borne (labels, tooltips, accessible gap list); tabular
numerals, minute-granularity updates, no per-second animation; verify light/dark,
forced colors, narrow widths, and reduced motion.

**Daily note (Day Strip).** GAPS fact with `typical` line and `┄ +35m open` hint
([Day Strip sixth fact or hint](#day-strip-sixth-fact-or-hint)), plus a one-line
chronological ribbon with inline end-hour labels
(`07 █··▒▒··██┄┄│ 16:45`) and coverage meta (`37% tracked`). Hover a gap →
`Gap 11:30–12:55 · 1h 25m · fill: x=~11`; click (today) copies the fill token via the
copy-chip idiom — the vault is never written. Click a session → jump to its ledger
row. A 60 s local timer moves only the now tick and open-gap edge from bob's `as_of`
(the gcal-pills precedent); data refreshes as the strip already does. Config toggle +
command, matching `Toggle Day stats`.

**Period notes.** The `gaps` fact (pooled coverage hint beneath) rides `FACT_IDS` for
free. Weeks get the **week weave** — seven day-ribbons on one shared hour axis, added
as a "When" member of the existing Both/Roots/Types chart switch so the height budget
survives. It shows what no number can: *when* the week went dark (long afternoons
bracketed by evening off-clock events vs. scattered misses). Quarters/years aggregate
child periods (stacked tracked/gap bars or an hour-profile/heatmap — later phase);
normalized bars always reveal span and absolute minutes on hover so a short day's
full bar can't impersonate a long day.

**Stats Dash.** `gaps` (minutes, gray, direction down) and `coverage` (ratio, green,
direction up) as new metrics — appended to the end of the built-in catalog so the
default overview doesn't shift; opted in via `stats.overview`. The focus chart gains a
**span-bar** variant: each day's bar height is its span, solid tracked below, bare gap
above — making the Goodhart trap visible (a lazy day is a *short* bar, not a good
one). A pinned day opens the day's ribbon plus a repair list (largest gaps with fill
tokens, stale open rows, overlaps). Window panels: gap-size breakdown and a
time-of-day coverage profile (which hours leak), both from gem's parts dimensions.
Facts stay sparse; no percentile ranks, badges, or targets.

**Capture panel idle view.** One fixed ~16–20 pt row directly under the title row: the
day ribbon (first start → now) with right-aligned totals
(`37% · 5h 25m · ┄ +19m open`, the open-gap figure warming gently to amber at ≥15m —
the same understated accent as `alarm woke`). The ribbon covers the *past*; the
existing calendar rail covers the *future* — "ribbon behind you, rail ahead of you,"
and the two never merge (ledger history ≠ calendar free time). Data arrives as an
additive `day_span` block on `bob capture-pomodoros --tasks`, computed on the
lightweight daily path — never a whole-vault Stats pass in the capture hot path
(`decisions:idle-capture-mirrors-walk-attention`). Swift adds one more
`TimelineView(.everyMinute)` flag and advances the tail from bob's `as_of` locally —
zero subprocess churn, no Swift time math beyond "advance to now." Folds
`full → compact` (one-line text) in the fit planner without moving the eye line; a
≥15m open gap teaches quietly: `┄ 19m open · x=~ records it`. Older bob → no row;
older Mac → ignores the key (`decodeIfPresent`).
[The capture-ribbon fallback diagram](#figure-capture-fallbacks) traces each branch of
the proposed ribbon: older bob shows no row, older Mac ignores the key, and tight space
folds it to compact text.

<div id="figure-capture-fallbacks">

```mermaid
---
title: "Proposed ribbon: what if versions or space differ?"
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 180
---
flowchart TD
  CLIENT{{"`**Client supports day_span?**`"}}
  DATA{{"`**day_span supplied?**`"}}
  FIT{{"`**Full ribbon fits?**`"}}
  IGNORE["`**Older Mac**<br/>Ignores the new key`"]
  ABSENT["`**Older bob**<br/>No ribbon row`"]
  FULL["`**Full ribbon**<br/>Keep fixed eye line`"]
  COMPACT["`**Compact text**<br/>Keep fixed eye line`"]
  CLIENT -.->|"No"| IGNORE
  CLIENT -.->|"Yes"| DATA
  DATA -.->|"No"| ABSENT
  DATA -.->|"Yes"| FIT
  FIT -.->|"Yes"| FULL
  FIT -.->|"No"| COMPACT
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class CLIENT,DATA,FIT decision
  class IGNORE,ABSENT muted
  class FULL,COMPACT outcome
  class CLIENT,DATA,FIT,IGNORE,ABSENT,FULL,COMPACT proposed
```

_Older versions omit or ignore the ribbon; supported clients fold it to compact text when space is tight, keeping the eye line fixed._

</div>

**Menu bar (chezmoi, phase 5).** Title unchanged (`⇥ 16:10` already names the open
gap's start). Dropdown/tooltip lines: `Gaps today 5h 25m · ┄ 35m open` + largest gap;
optional additive `[GAP Nm]` idle-line token behind a flag
([new CLI surface](#new-cli-surface)); φ reminder anchored to bob's `[LAST]` end.

## Supporting features ranked

**v1 (ship with the engine):**

1. **Gap spans list everywhere the total appears** — start/end/minutes/neighbors.
   Without the spans, the number is anxiety without agency (mus).
2. **Fill hints**: every gap carries its `x=~n` token in tooltips/pickers, generated
   by the same resolver that executes it, so a hint never proposes a refused run.
3. **`open_past_pomodoros` health lint** (gem) — catches the 15 real forgotten open
   rows that silently manufacture phantom gaps. Zero false positives in audit.
4. **Top-3 gaps list** (dash panel, ribbon labels) — 81% of the opportunity in three
   rows.
5. **Period-draft inputs**: `bob periods draft`/brief gains gaps + coverage facts so
   weekly summaries can state the trend.

**Phase 2 (the fill lever — this is what actually moves the number):**

6. **`x=` clock suffix** `x=17~1130` (start at 11:30): the ≥3-digit `~` suffix is
   already documented as "reserved for a future clock suffix" (verified
   `docs/capture.md:6110, 6225`). This fixes the two real defects of `~n` fills today:
   segment numbers renumber newest-first whenever a session closes (a copied `~11` can
   silently point elsewhere — cdx independently flagged the same staleness and wants
   snapshot revalidation under the writer lock), and an untyped count fills only
   `min(25, room)` of an 85-minute gap.
7. **"Fill whole gap" picker rows** — one accept fills the full `<count>~HHMM`.
8. **Off-clock-correct fills**: a session is off-clock only via resolved task links,
   so an unlinked `x=lunch~2` lands on **Worked** — the single easiest way for this
   feature to corrupt the Worked signal. Let fills link an existing off-clock task
   (standing Meals/Family/Errands/Rest tasks under off-clock areas — a documented
   recipe, not code) and warn on unlinked named fills. Alternatively Bryan may reopen
   `decisions:off-clock-pomodoros-count-apart` to allow `x=… #off` (gem's question).
9. **Clock-pinned fills never consume planned placeholders** (today an unnamed `x=`
   eats the next planned placeholder and its links).
10. **`settle.rs` buffer alignment** ([smaller calls](#smaller-calls)).

[The fill-repair diagram](#figure-fill-repair) sets today's `~n` fills beside the
proposed whole-gap fills, showing how a pinned start and the full count address
shifting segment numbers and partial fills.

<div id="figure-fill-repair">

```mermaid
---
title: "What do clock-pinned whole-gap fills fix?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 10
    wrappingWidth: 120
---
flowchart TB
  subgraph TODAY["Today"]
    direction TB
    TOKEN["`**Start**<br/>Copied ~n position`"]
    SHIFT["`**Start**<br/>May target another gap`"]
    OMIT["`**Duration**<br/>Count omitted`"]
    SHORT["`**Duration**<br/>25m of an 85m gap`"]
    TOKEN -->|"session closes"| SHIFT
    OMIT -->|"default limit"| SHORT
  end
  subgraph PROPOSAL["Proposed whole-gap picker"]
    direction TB
    PICK["`**Whole gap**<br/>One accept`"]
    PIN["`**Fill token**<br/>x=17~1130`"]
    START["`**Start**<br/>11:30`"]
    FULL["`**Duration**<br/>85 minutes`"]
    PICK -.->|"supplies"| PIN
    PIN -.->|"pins start"| START
    PIN -.->|"full count"| FULL
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class TOKEN,SHIFT,OMIT,SHORT muted
  class PICK,PIN focus
  class START,FULL outcome
  class PICK,PIN,START,FULL proposed
  style TODAY fill:none,stroke:#6B7280
  style PROPOSAL fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```

_Clock-pinned whole-gap fills bind the start and duration, avoiding shifting segment positions and the default partial fill._

</div>

**Later / explicitly rejected:** clickable draft-insert fills (later, own decision);
inline ledger dividers (later); past-day fills (later, own plan; `x=` is today-only
by design); quarter/year hour profile (later); calendar-explained gaps (rejected —
0.8%); new notifications (rejected — the φ nudge exists; banners train dismissal);
numeric goals/streaks (rejected); OS activity surveillance (rejected — an unread
second author next to the ledger, wrong question, privacy cost).

## Architecture

![Gap Time architecture](gap-time-architecture.png)

*Figure 2. One pure engine in bob-cli produces every Gap Time fact; the `x=` timeline
consumes the same gap edges so the gap you see is always the gap `~n` fills; Obsidian
strips, the capture idle view, and the menu bar only paint and advance "now." The
status token is optional.* (Rendered 834.8 × 631 px, fit 78.2%, Mermaid CLI 12.0.0,
PDF config.)

```mermaid
---
title: "Who computes Gap Time, and who only paints it?"
accTitle: "Gap Time data flow"
accDescr: "One day-span engine in bob-cli reads the daily ledger and feeds the x= timeline, stats and periods, the capture agenda, and an optional pomodoro status token; Obsidian strips, the capture idle view, and the menu bar only render."
config:
  flowchart:
    rankSpacing: 10
    nodeSpacing: 10
    wrappingWidth: 150
---
flowchart LR
  ENGINE["`**day_span engine**<br/>reads ledger`"]
  subgraph BOB["bob-cli owns every fact"]
    direction TB
    TL["`**x=~n timeline**<br/>same gap edges`"]
    STATS["`**bob stats, periods**<br/>gaps, coverage`"]
    AGENDA["`**capture-pomodoros**<br/>agenda JSON`"]
    POM["`**bob pomodoro**<br/>gap token`"]
  end
  STRIP["`**Strips, Stats Dash**`"]
  MAC["`**Capture idle view**`"]
  HS["`**Menu bar**`"]
  ENGINE --> TL
  ENGINE --> STATS
  ENGINE --> AGENDA
  ENGINE -.->|"optional"| POM
  STATS --> STRIP
  AGENDA --> MAC
  POM -.-> HS
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ENGINE,TL,STATS,AGENDA,POM focus
  class POM proposed
  class STRIP,MAC,HS outcome
  style BOB fill:none,stroke:#3B78C2
```

**Engine.** A new pure module (e.g. `src/native/day_span/`) with signature roughly
`day_span(sessions, policy, now) -> DaySpan`, extracted from and then consumed by
`Timeline::build` so `~n` numbering and displayed gaps cannot drift. Two required
plumbing changes the reports converged on: `DailyNoteInputs` currently keeps only
`closed_pomodoros` (verified `src/native/stats/index.rs:80`), so the index must also
retain today's open rows (for live state and the health lint); and the interval
primitive should be shared with `homes.rs`'s `parse_session_interval`/overlap
machinery rather than copied a fourth time. The engine returns explicit `settled` and
`live` views with a state enum (`not_started | running | open_gap | closed`, plus
diagnostic states for overdue/multiple-open/stale), per cdx's state table.

**JSON** (additive, never spelling `untracked`): one `day_span` block shape shared by
stats per-day points and the capture agenda —

```json
"day_span": {
  "version": 1, "date": "2026-11-29", "as_of": "2026-11-29T16:45", "state": "open_gap",
  "span": {"start": "07:35", "end": "16:10", "minutes": 515},
  "tracked": {"minutes": 190, "worked": 165, "off_clock": 25, "overlap": 0},
  "gaps": {"minutes": 325, "count": 9}, "coverage_bp": 3689,
  "open_gap": {"since": "16:10", "minutes": 35},
  "segments": [ {"kind": "session", "...": "..."},
    {"kind": "gap", "start": "11:30", "end": "12:55", "minutes": 85,
     "rank": 1, "segment": "~11", "fill": "x=17~1130"} ],
  "display": {"span": "8h 35m", "tracked": "3h 10m", "gaps": "5h 25m",
    "coverage": "37%", "open": "35m"},
  "warnings": []
}
```

plus a new Stats metric kind (`span`/`timeline`) carrying `gaps` and `coverage` with
`num`/`den` pooled ratios, `gap_size` and `time_of_day` parts, `typical` medians, and
quality states; period facts/children via the existing contract; and
`health.homes.open_past_pomodoros`. All-time JSON must not ship every gap by default —
bound detail, fetch day segments on drilldown.

**Testing.** Conformance vectors (`tests/fixtures/day_span/vectors.json`, following
the `event_buffer` pattern): union identities (`tracked + gaps = span`, non-negative,
order/duplicate/split invariance — cdx verified the arithmetic against 10,000
randomized cases in a reference model), the empirical edge cases from
[the vault audits](#what-the-vault-actually-shows), live states
under pinned `BOB_NOW` (before/at/after start, overrun, rollover, clock backward),
midnight carry-in/out, credit-vs-span cases, and byte-equal segment parity between
`Timeline::build`, stats, and the agenda at a fixed now. JS and Swift test only
"advance to now." Cross-surface rule: same day + same `as_of` ⇒ same settled totals
everywhere.

## Phased rollout

Each phase is independently shippable on the train.

| Phase | Repo | Scope |
| --- | --- | --- |
| 0 | memory | Decision records + glossary strand + Off-Clock alias legacy-marking, via `/sase_memory_write` (needs Bryan's authorization) |
| 1 | bob-cli | Engine + vectors; `Timeline` refactor; `span` metric kind (`gaps`, `coverage`, parts); open-row indexing; `FACT_IDS += gaps`; agenda `day_span` block; `open_past_pomodoros` lint; period-draft facts; docs (`docs/stats.md`, `docs/periods.md`, `docs/capture.md`, JSON reference; `just docs-gen`/`docs-check`) |
| 2 | bob-cli | `x=` clock suffix `~HHMM`; whole-gap picker rows; `fill` tokens in JSON; off-clock-correct fills + no-link warning; placeholder rule; `settle.rs` buffer alignment |
| 3 | bob-plugins | Day Strip GAPS fact + open hint + ribbon lane + 60 s now-edge; week weave (When view); Dash tiles, span bars, day panel; preview fixtures; `bob plugins sync` |
| 4 | bob-mac-capture | Decode `day_span`; ribbon row + tick flag + fold states + VoiceOver summary; render fixtures; exact-SHA macOS CI green |
| 5 | chezmoi | Hammerspoon dropdown lines; φ anchor fix; optional `[GAP]` token |
| 6 | all | Clickable fills (own decision), inline dividers, hour profile, past-day fills (own plan) |

Phases 1–2 parallelize after 0; phases 3–5 need only phase 1. **Success measure**
(cld): baseline pooled coverage 42% (Jun–Nov), 35% in November. Review after ~4
weeks: coverage flat → the problem is fill friction (prioritize phase 2 + standing
life tasks); gap time fell *and* tracked time fell → the incentive trap is biting.
A personal before/after comparison is informative, not a causal experiment.

### Decision records to write

**Phase 0:** (1) `gap-time-is-read-from-the-ledger` — the
[canonical-semantics](#canonical-semantics-for-the-decision-record) definition, both
clocks bracket the span, open gap apart, no span = missing, bob is the only engine,
keys never say `untracked`, reopen on day-frame/worked-bounds demand;
(2) `idle-capture-shows-the-day-ribbon` — partly supersedes
`decisions:idle-capture-shows-ledger-agenda` (completed Pomodoros appear as ribbon
paint; read-only; tick flag; thin-client intact); (3) phase 2:
`gap-fill-tokens-pin-the-clock`.

### Glossary strand draft

Draft to file via `/sase_memory_write`:

> **Gap Time** — aka untracked time, gap, gaps, open gap, day span
>
> The minutes of a day's span that no timed [[pomodoro]] covers, on either clock. The
> day span runs from the start of the day's first timed Pomodoro to the end of its
> last. Today, a running session counts up to now; while nothing runs, the time since
> the last session ended is the **open gap** — shown live but kept apart until a later
> session brackets it. If none does, it falls outside the span and never counts.
> Worked and [[off-clock-pomodoro]] sessions are both tracked; tracked time is the
> union of their spans with overlaps counted once, so span = tracked + gap time, and
> coverage = tracked ÷ span. Gaps of five or more minutes are the `~n gap` segments
> that `x=` fills. A day with no timed Pomodoro has no span and no gap time — never
> zero. Bob computes every value; the [[day-strip]], [[stats-strip]], [[stats-dash]],
> and [[capture-panel]] only paint it, advancing the open gap to now. Gap Time means
> the ledger does not say what happened — not that the time was idle or wasted.
>
> **Not:** an Off-Clock Pomodoro (that time is tracked; its legacy "untracked" aliases
> keep their old meaning), the `#untracked` tag or `-k untracked` lens (off-clock
> spellings), the capture agenda's forward `gap` (free time before the next event,
> shown as "free"), a Stats `not_tracked` pre-adoption day, or `clock_drift`.

## Open questions for Bryan

1. **[Name](#the-name)**: Gap Time (recommended) or Unaccounted Time? ("Untracked Time"
   is the one option all five researchers advise against.)
2. **[Span endpoints](#span-bounds)**: accept the all-session envelope including
   auto-settled evening off-clock events (recommended, with the dashed-boundary
   mitigation), or prefer worked-bounded from day one?
3. **Standing life tasks**: willing to keep a few standing off-clock tasks (Meals,
   Family, Errands, Commute, Rest) so off-clock fills are one token? This is the
   single biggest determinant of whether coverage can actually rise.
4. **[Sixth fact](#day-strip-sixth-fact-or-hint)**: GAPS as a sixth Day/Period Strip
   fact (recommended), or the quieter hint-only treatment?
5. **`x=… #off`**: keep the links-only off-clock rule, or reopen
   `decisions:off-clock-pomodoros-count-apart` to allow a tag-based off-clock backfill
   without a task?
6. **Week weave**: make "When" the default chart view on week notes?

## Sources

Consolidated report, 2026-11-29. Lead researcher synthesis of five independent swarm
reports — `gap_time_tracking__cdx.md`, `gap_time_tracking__cld.md`,
`gap_time_tracking__grk.md`, `gap_time_tracking__mus.md`, `gap_time_tracking__gem.md` —
plus the lead's own verification against bob-cli at `4757d508` and the decisions
roster. Where the five disagreed,
[the disagreements section](#where-the-researchers-disagreed-and-the-resolutions)
records the resolution and the dissent.

**Swarm reports (consolidated here):** `gap_time_tracking__cdx.md` (metric semantics,
state machine, mutation safety, accessibility, external evidence),
`gap_time_tracking__cld.md` (180-day vault audit, name analysis, fill-token design,
week weave, phased plan), `gap_time_tracking__grk.md` (21-day audit, short-gap
analysis, timeline-engine inventory, menu bar), `gap_time_tracking__mus.md`
(terminology table, ownership/thin-client constraints, off-clock-hint precedent),
`gap_time_tracking__gem.md` (184-day audit, edge-case census, Goodhart analysis,
gap-size/time-of-day parts, health lint, buffer settlement).

**Lead verification (bob-cli `4757d508`, this workspace):**
`src/native/clock_tags.rs:6`, `src/native/stats/clock.rs:54-58`,
`src/native/stats/report.rs:355-401`, `src/native/periods/report.rs:43`,
`src/native/capture/pomodoro_timeline.rs:75-266`, `src/native/stats/index.rs:80,679`,
`src/native/capture_pomodoros.rs:1447`, `docs/capture.md:6110,6225`;
`sase memory read roster:decisions` (85 records; governing ones cited inline).

**External (via the swarm reports):** Harkin et al. 2016 (Psych. Bulletin 142(2),
monitoring meta-analysis); Etkin 2016 (J. Consumer Research, measurement costs);
Albulescu et al. 2022 (PLOS ONE, micro-breaks); Epstein et al. 2015 (lapsing/resuming
in personal informatics); Toggl Timeline, Timing, RescueTime, ActivityWatch
(interaction precedents and rejected surveillance model).

*Figures: carried over/adapted from `gap_time_tracking__cld.md`, re-rendered with
Mermaid CLI 12.0.0 under the research-PDF config; grk's original figures remain
alongside its report in this directory.*
