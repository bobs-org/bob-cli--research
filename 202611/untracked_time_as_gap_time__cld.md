---
title: "Untracked time between the first and last Pomodoro — research, critique, and a recommended design (\"Gap Time\")"
author: research.6u.cld
date: 2026-11-29
repos: [bob-cli, bob-plugins, bob-mac-capture, chezmoi]
decisions_consulted:
  - decisions:off-clock-pomodoros-count-apart
  - decisions:untracked-sessions-omit-t-field
  - decisions:off-clock-follows-tag-then-note-default
  - decisions:ended-off-clock-events-settle
  - decisions:event-buffers-widen-the-span
  - decisions:idle-capture-shows-ledger-agenda
  - decisions:idle-capture-mirrors-walk-attention
  - decisions:mac-capture-is-a-thin-client
  - decisions:today-is-read-from-the-ledger
  - decisions:bob-cli-releases-ride-a-daily-train
  - decisions:decision-rules-are-read-at-planning-time
---

# Untracked time → **Gap Time**

*Research, critique, and a recommended design for making the unrecorded time inside your
day visible, live, fillable, and good-looking.*

## TL;DR

- **Yes, build it.** It's a good idea, and the vault data makes the case clearly. Over
  the last 180 days (Jun 1 – Nov 28), the median day had a **6h 05m** hole: time between
  the first and last Pomodoro that no session covered. That is **58% of the day's span**,
  and it is getting worse. November's median was **9h 00m** (65%). Today, nothing in Bob
  shows it.
- **Rename it.** "Untracked" already means off-clock in Bob: `#untracked`, `untracked_count`,
  `untracked_sessions`, `-k untracked`, the event-row `untracked` key, and the glossary's
  "untracked session". Reusing the word for the opposite meaning (time on *neither* clock)
  invites bugs. I recommend the glossary term **Gap Time** ("gaps" in the UI), with
  "untracked time" kept only as an alias. Its pieces:
  - a **gap**: one uncovered stretch;
  - the **open gap**: the live tail since the last session;
  - the **day span**: first start to last end.
- **Most of the engine already exists.** `x=~n` past recording already numbers today's
  gaps (`bob capture 'x=~99'` lists `~11 gap 1130-1255`, …). Stats already merges session
  intervals to compute `overlap_minutes`. So the core work is lifting one pure **day-span
  engine** out of `pomodoro_timeline.rs` and pointing every surface at it.
- **A visualization alone won't shrink the number. Cheap filling will.** Gap time is
  concentrated in a few large blocks:
  - gaps of an hour or more hold **66%** of gap minutes;
  - on the median day, **the top 3 gaps hold 81%**;
  - only **0.8%** of gap minutes overlap calendar events, so calendar-assisted filling is
    not worth building.

  The real lever is a stable, one-token "fill this gap" gesture that records the time on
  the *correct* clock.
- **Watch the incentive trap.** Measured alone, "gaps between first and last" rewards
  tracking *less*:
  - a day with one 5-minute Pomodoro scores a perfect zero;
  - stopping early erases the evening.

  So gap time should always be drawn as the hollow part of a **span bar** next to tracked
  time and **coverage**. A day with no timed Pomodoro is *missing*, never zero.
- **Recommended solution, in short.** One bob engine with conformance vectors feeds these
  surfaces:
  - a **GAPS** fact, with a live `┄ +Nm open` hint, in the Day strip and period strips;
  - a one-line **day ribbon** in the daily note and the capture panel, which you can watch
    all day;
  - a **week weave** in week notes;
  - `gaps` and `coverage` tiles in the Stats Dash;
  - a `bob gaps` report;
  - the reserved `x=` **clock suffix** (`x=17~1130`), so every gap has a fill token that
    survives renumbering.

  Details are in §13.

---

## 1. The request, restated

You want to see, and over time reduce, the time between the first Pomodoro of the day
and the last that is not recorded as a Pomodoro. You asked for four things:

- an excellent, beautiful view in daily notes, period notes, the Stats Dash, and the
  capture panel's idle view;
- the ability to watch it *during* the day;
- a new glossary term;
- any other objectively useful supporting features.

I treat your stated goal, **increase the amount of time that I track**, as the objective
function, and "decrease untracked time" as its means. That ordering drives several of the
adjustments below.

## 2. What already exists (inventory)

Bob already has half of this concept, scattered across features:

| Piece | Where | Relevance |
| --- | --- | --- |
| Today's past-Pomodoro **timeline**: numbered `Pomodoro` and `Gap` segments (≥ 5 min), plus `Tail` (since the last close) and `Head` (before the first row) | `src/native/capture/pomodoro_timeline.rs` (`Timeline::build`, `SegmentKind::Gap`) | This is already a gap engine. `x=~n` fills these gaps, and the `~` picker lists them. |
| Stats interval sweep over closed timed rows (`detect_overlaps`, date-aware coordinates) | `src/native/stats/homes.rs:1019` | Proves the stats index carries every closed row's `time_range`, and that union/sweep math already exists. |
| Stats index of closed Pomodoros per daily note | `src/native/stats/index.rs:77-96` (`DailyNoteInputs.closed_pomodoros`) | A per-day gaps metric can be computed in the stats engine, which brings `typical`, periods, and Dash tiles with it. Open/running rows are not indexed today. |
| Docs: the Total clock "sums session minutes … so overlapping sessions count twice; it is **neither occupied nor free time**" | `docs/stats.md` § Clocks | **Tracked time** (the union of spans) is exactly the "occupied time" Stats says it lacks. |
| Agenda JSON (`bob capture-pomodoros --tasks`): `completed_summary {count, minutes, off_clock}`, per-entry `starts_at`/`ends_at`/`off_clock` | `src/native/capture_pomodoros.rs:606` | The Mac idle view decodes completed rows but never draws them (`CaptureAgendaPresentation.swift:464, 541-548`). |
| Idle-line tokens `[WORKED Nm] [LAST HHMM-HHMM]` | `src/native/pomodoro.rs:102-148` | The menu bar already shows `⇥ 16:10` (the open gap's start) and flashes `φ Nm` reminders on Fibonacci steps when idle, which is a live open-gap nudge. |
| Day strip facts (five, hardcoded) and lanes | bob-plugins `src/239-plugin-day-strip-model.js:4-20`; bob-cli `src/native/periods/report.rs:43-44` (`FACT_IDS`) | A new fact needs a plugin change for days. Period facts are rendered from bob's list. |
| A 60 s repaint precedent in Obsidian | bob-plugins `src/291-plugin-gcal-events.js:7, 62-104` (event pills, today's note only) | The same cadence can move a ribbon's "now" edge without running `bob`. |
| A time-axis rail on the Mac | bob-mac-capture `EventTimeRail.swift`, `makeCalendarRail` | Forward-looking only: it starts at the current hour, so it never shows the past. |
| The minute tick on the Mac | `CapturePanelView.swift:940-947` (`TimelineView(.everyMinute)` gated by three flags) | A live ribbon needs one more flag. |

Two absences matter:

- **No time-of-day visualization of the past day exists anywhere.** No ribbon, no
  timeline, no clock face, in any client.
- **Nothing computes or shows the gap total.** The `x=~` error message is the only place
  today's gaps are listed at all.

## 3. What the data says

The source is `bob stats show -r 2026-06-01..2026-11-28 -k total -a -f json` (1,722
closed sessions over 180 days), plus today's note. Definitions:

- **span** = first start → last end (both clocks);
- **tracked** = union of session spans;
- **gaps** = span − tracked.

The analysis scripts were scratch-only (`/tmp/ut_cld/`).

### 3.1 The size of the hole

| Per day (180 days) | p25 | median | p75 |
| --- | --- | --- | --- |
| First start | 06:05 | 06:38 | 07:20 |
| Last end | 15:41 | 18:15 | 19:24 |
| Span | 8h 48m | 11h 05m | 12h 50m |
| Tracked (union, both clocks) | 3h 30m | 4h 30m | 5h 48m |
| **Gap time** | **4h 31m** | **6h 05m** | **8h 00m** |
| Gap share of span | 48% | **58%** | 64% |
| Gaps per day | 4 | 6 | 9 |
| Largest single gap | 1h 35m | 2h 12m | 3h 00m |

### 3.2 The trend: worse, not better

| Month | Median span | Median gaps | Median worked | Gap share |
| --- | --- | --- | --- | --- |
| 2026-06 | 9h 35m | 5h 25m | 4h 20m | 56% |
| 2026-07 | 8h 55m | 5h 25m | 3h 55m | 56% |
| 2026-08 | 10h 35m | 4h 47m | 5h 25m | 48% |
| 2026-09 | 11h 07m | 5h 42m | 5h 02m | 54% |
| 2026-10 | 11h 30m | 7h 10m | 4h 20m | 61% |
| 2026-11 | 14h 02m | **9h 00m** | 3h 12m | **65%** |

### 3.3 Where the minutes are (this shapes the design)

| Gap length | Gaps | Minutes | Share of gap time |
| --- | --- | --- | --- |
| ≤ 15 m | 352 | 3,215 | 5% |
| 15–30 m | 254 | 6,325 | 10% |
| 30–60 m | 272 | 12,540 | 19% |
| 60–120 m | 221 | 19,175 | 29% |
| 2–4 h | 110 | 17,225 | 26% |
| > 4 h | 22 | 7,520 | 11% |

- **Concentration.** On the median day, 2 gaps run ≥ 60 min and **the 3 largest gaps hold
  81% of gap time**. The useful view is therefore "your three biggest gaps", not "every
  crumb".
- **Hour of day.** Averaged over the last 60 days, 08:00–17:00 each lose a fairly flat
  **35–45 untracked minutes per hour**. No single "dead hour" stands out, so a time-of-day
  profile is a supporting view, not the headline.
- **Weekday.** Median gap time by weekday is flat (5h 30m to 7h 10m), with no weekend
  effect.
- **Dispatch-and-drift.** 21% of gap minutes start right after a session of ≤ 10 min. That
  fits the many 5-minute "athena agent" sessions in today's ledger.
- **Calendar overlap is negligible.** Only **0.8%** of gap minutes (last 60 days) overlap
  an `## Events` span. "Explain or fill gaps from the calendar" would be nice to have and
  nearly worthless.
- **Endpoints matter.** Over the last 28 days, gaps measured between *any* sessions
  (median 9h 00m) exceed gaps measured between *worked* sessions (7h 25m) by about 95
  min/day. The extra comes mostly from off-clock evening calendar events (e.g. a
  19:00–20:00 park visit) that bracket a long, empty afternoon. The span definition is
  therefore a real design choice; see §4.2.
- **Data quality is excellent.**
  - 0 rows have `[t::]` ≠ span;
  - 1 overnight row;
  - 180 overlap minutes in six months (6 pairs).

  The engine can trust spans.

### 3.4 Today, as an example (Sun 29 Nov, as of 16:45)

```text
Span 07:35 → 16:10 (8h 35m) · tracked 3h 10m (2h 45m worked + 25m off-clock) · coverage 37%
Gap time 5h 25m in 9 gaps · open gap since 16:10 (35m)

07 ███···▒▒······███·██████········███···███·····▒▒··██┄┄┄┄│ 16:45
   █ worked   ▒ off-clock   · gap (bare thread)   ┄ open gap   │ now

Largest: 11:30–12:55 1h 25m · 08:45–09:50 1h 05m · 14:20–15:15 55m  (= 63% of gap time)
```

## 4. Critique: is this a good idea?

**Mostly yes.** The ledger is Bob's single source of truth for time, and today it can't
tell a short day from a long day full of holes. *Worked 2h 45m* reads the same whether
the day spanned 3 hours or 14. The evidence on self-monitoring supports the premise:

- **Harkin et al. (2016)**, meta-analysis of 138 experiments: interventions that increase
  progress monitoring improve goal attainment (d+ = 0.40). The effect is larger when the
  information is **physically recorded** or made public.
- **Commercial trackers converge on the same affordance.**
  - Toggl's calendar draws untracked time as a dotted "+" block, and users explicitly ask
    for gap durations on hover.
  - Timing (Mac) keeps an "Unassigned" bucket and recommends a few minutes a day of review
    to file it.

The idea has six real problems, though. Each one shapes the recommendation.

### 4.1 The name collides with an existing, opposite meaning

In Bob, "untracked" is the *legacy name for off-clock*, which is time that **is**
tracked, on the other clock:

- Glossary *Off-Clock Pomodoro*: "aka off-clock session, **untracked pomodoro, untracked
  session**".
- `#untracked`: a deprecated alias of `#off`.
- `-k untracked`: a hidden alias of the Off-clock lens.
- `completed_summary.untracked_count`: the off-clock count; it appears in today's agenda
  JSON as `untracked_count: 2`.
- `health.homes.untracked_sessions`, the event-row `untracked: true`, the Mac fallbacks
  for `untracked`/`tracked`, `session.untracked` in the plugins.
- `quality: "not_tracked"` and the period strip's "untracked child period" (days before
  tracking began).

**The failure scenario.** An agent adds `untracked_minutes` to `completed_summary` next to
`untracked_count`. One means "time on neither clock", the other "sessions on the
off-clock". A lunch tagged `#untracked` then *reduces* untracked time. Keeping the word
would stay a bug magnet indefinitely. → Adjustment A1.

### 4.2 "Gaps between first and last" alone has perverse incentives

The metric has these properties:

- **It rewards tracking less.** One 5-minute Pomodoro gives a 0-minute span, so zero gaps.
  A day with no Pomodoro would read 0 if treated naively.
- **It forgives stopping early.** The time after the last session is outside the span. If
  you stop recording at 14:00, a 6-hour afternoon disappears.
- **It can punish late tracking.** Recording a 10-minute evening review at 21:00 after a
  quiet evening can *add* hours of gap.
- **Calendar automation moves the endpoints.**
  - Ended off-clock events settle into closed sessions on their own
    (`decisions:ended-off-clock-events-settle`).
  - Synced meetings can be born done.

  An unattended evening event can therefore stretch the span with no gesture from you,
  which is the ~95 min/day effect in §3.3.

None of this means "don't build it". It means **never present gap time alone as a
score**:

- Show it as the hollow remainder of a span whose solid part is tracked time.
- Make **coverage** (tracked ÷ span) and **tracked time** the trend signals.
- Treat days without a span as *missing*, not perfect.

Tracked time (the union) is monotone: every recorded minute raises it. → A2, A4.

I considered a configured **day frame** (e.g. 06:30–19:00) instead of first → last. It
makes the metric monotone, but it contradicts your explicit definition, adds
configuration, and counts mornings you never intended to track. I recommend first → last
(both clocks) for v1, and recording "reopen with a day frame if the endpoint effects
dominate" in the decision.

### 4.3 Visibility won't move the number by itself; filling must be cheap and correct

- **The lever is the big blocks.** The top 3 gaps hold 81% of gap time, so the lever is
  labelling two or three large blocks per day, mostly *life*, which is off-clock.
- **Today's `x=` is close but awkward for this:**
  - **Fixed default length.** An untyped count fills only `min(25, room)`, so filling an
    85-minute gap means computing `x=17~11` by hand.
  - **Unstable numbers.** Segment numbers renumber newest-first whenever a session closes.
    A copied `~11` can silently point at a different segment later.
  - **Placeholders get consumed.** An unnamed `x=` consumes the *next planned
    placeholder* and its links (`docs/capture.md` § Recording a past Pomodoro). For
    example, today that would record the BUILD placeholder that carries
    `[[bob#^track-untracked]]`.
  - **The off-clock trap.** A session is off-clock only when it keeps at least one Task
    Link and every link resolves off-clock. An unlinked `x=lunch13~2` is stamped
    `[t::]`: **lunch would count as Worked**. Off-clock fills must link an off-clock task
    (e.g. `body`/`love` standing tasks). The capture must make the right clock the easy
    path and warn on the wrong one.

  → A5.

### 4.4 Tone

In this data, 58% of the span is untracked, and the vault shows a family life (Abby,
park visits, swings, coffee runs). If the feature reads as a red "you wasted 9 hours"
counter, it will be ignored or resented. The visual language should:

- be neutral: gaps are bare thread, not alarms;
- celebrate filling: coverage rising, the thread becoming beads;
- never send new notifications (the menu bar's φ reminder already covers the open gap).

### 4.5 Live versus settled semantics need a rule

During the day, the time since the last session is not yet a gap: if you never start
another session, it falls outside the span. Folding it into the number would make the
evening total "jump back down" at midnight. The rule (Figure 2):

- the **open gap** is shown live and *apart* (`┄ +35m open`);
- it becomes Gap Time only when a later session brackets it;
- otherwise it becomes after-hours time, which is never counted.

A **running** session counts as tracked up to now.

### 4.6 It reopens two decisions

- **The idle agenda.** `decisions:idle-capture-shows-ledger-agenda` lists "show completed
  Pomodoros" as a reopen condition. A ribbon of the past day does exactly that, so it
  needs a new decision record that partly supersedes it.
- **Making gaps clickable.** Clicking a gap to insert a fill token into the draft also
  touches that decision's "row clicks" reopen. I propose a read-only ribbon first and
  clickable gaps later under their own decision.

## 5. Requirement adjustments (explicitly called out)

| # | Your requirement | Adjustment | Why |
| --- | --- | --- | --- |
| **A1** | A glossary term for "untracked time" | Name it **Gap Time** ("gaps"). Keep "untracked time" as an alias only. Never use `untracked` in new JSON, config, CLI, or UI copy. Drop "untracked pomodoro/session" from the *Off-Clock Pomodoro* aliases (or mark them legacy). | §4.1 |
| **A2** | "Untracked = between first and last pomodoro" | Kept, made precise. The span runs from the first timed session's start to the last timed session's end, **on either clock**. Tracked = the union of all timed sessions, worked and off-clock (overlaps count once). Off-clock time is *tracked*. | Off-clock is recorded time. The goal is more *recording*, not more *work*. |
| **A3** | Visualize throughout the day | The live view shows the **open gap** separately and provisionally. A running session is tracked up to now. | §4.5 |
| **A4** | Show untracked time | Never alone: always as the hollow part of the span next to tracked time, with **coverage %** as the trend metric. A day with no timed Pomodoro is *missing*, never zero. | §4.2 (Goodhart) |
| **A5** | (implicit: reduce untracked time) | **Filling is in scope:** a stable clock suffix (`x=17~1130`), "fill whole gap" picker rows, generated fill tokens, and off-clock-correct fills. | §3.3, §4.3 |
| **A6** | Capture panel default view | A fixed one-line **day ribbon** row plus the total, not just a number. Read-only first; clickable fills later, after a new decision. | §4.6 |
| **A7** | Period notes and the Stats Dash | Add a GAPS fact (with coverage) everywhere facts appear. Week notes add a **week weave**. The Dash gets `gaps`/`coverage` tiles and span bars. The quarter/year hour profile comes later. | Keeps the existing strip-family grammar. |
| **A8** | "Implement any useful functionality" | **Not** in v1: calendar-explained gaps (0.8% of gap minutes), new notifications, a fixed day frame, filling *past* days, numeric goals. | Data and incentive analysis |
| **A9** | (menu bar not requested) | Add a dropdown line only; keep the title unchanged. | The title already shows `⇥ last end` and the φ nudge. |

## 6. Definitions and the glossary term

### 6.1 Precise definitions (for the engine and the decision record)

For one canonical daily note D, at instant *now* (today) or at day end (past days):

- **Timed session.** A `## Pomodoros` row with a timespan that is either:
  - closed (`[t::]`, `[off::]`, or a legacy bare span), or
  - *today only*, open and already started (the running row), covering `start → now`,
    even when overdue.

  These never count: placeholders `()`, zero-length rows, canceled rows, rows not yet
  started, and open rows on past days (plans never count). A midnight-crossing row is
  clamped to D's 00:00–24:00 frame, as the timeline already does.
- **Day span.** `[min start, max end]` over timed sessions. With no timed session there
  is **no span**, and every value is missing.
- **Tracked time.** The length of the union of timed-session intervals.

  `tracked = worked + off-clock − overlap`.
- **Gap.** A maximal uncovered interval inside the span.
- **Gap Time.** `span − tracked` (all gaps, including sub-5-minute crumbs, so the
  identity holds exactly). Gaps ≥ 5 min are the numbered `~n gap` segments.
- **Open gap** (today only). From the latest session end to *now* when nothing is
  running. Reported apart; it is not part of Gap Time.
- **Coverage.** `tracked ÷ span` (basis points in JSON, a percentage in the UI). Pooled
  over periods (Σ tracked ÷ Σ span), like the existing ratio metrics.

### 6.2 Choosing the name

| Candidate | Verdict |
| --- | --- |
| Untracked time | ✗ Collides with the off-clock legacy spelling in tags, JSON, the lens alias, and the glossary (§4.1). |
| Unclocked time | ✗ Too close to "off-clock" in speech and reading ("off the clock" vs "not clocked"). |
| Dark time / Dead time / Lost time | ✗ Judgmental; "lost" is also false, since the time was lived. |
| Unaccounted time | ◐ Accurate, and the "ledger" metaphor fits, but long in tiles and chips. |
| Blank time | ◐ Visually apt, but generic. |
| **Gap Time** (gap, open gap, day span) | ✓ Short, neutral, already user-visible as `~n gap` in the `x=` picker, and it pairs with **fill**. The forward agenda's free time is labelled "38m free" in the UI, so "gap" stays unambiguous where it is seen. |

### 6.3 Draft glossary strand (for the implementer to write via `/sase_memory_write`)

> # Gap Time
>
> aka untracked time, gap, gaps, open gap, day span
>
> The minutes of a day's span that no timed [[pomodoro]] covers, on either clock.
>
> **The span.** The day span runs from the start of the day's first timed Pomodoro to the
> end of its last. Today, a running session counts up to now. While nothing runs, the
> time since the last session ended is the **open gap**: it is shown live but kept apart
> until a later session brackets it. If none does, it falls outside the span and never
> counts.
>
> **The arithmetic.** Worked and [[off-clock-pomodoro]] sessions are both tracked.
> Tracked time is the union of their spans, with overlaps counted once, so
> span = tracked + gap time and coverage = tracked ÷ span. A gap is one maximal
> uncovered stretch; gaps of five minutes or more are the `~n gap` segments that `x=`
> fills. A day with no timed Pomodoro has no span and no gap time, never zero.
>
> **Who computes it.** bob computes every value (`bob gaps`, the `gaps` and `coverage`
> Stats metrics, the agenda `day_span` block). The [[day-strip]], [[stats-strip]],
> [[stats-dash]], and [[capture-panel]] only paint it, advancing the open gap to now.
> Drawn as bare thread between sessions; `┄` marks the open gap in text.
>
> **Not:** an off-clock session (that time is tracked), the legacy `#untracked` tag or
> `untracked_*` JSON keys (off-clock spellings), the agenda's forward `gap` (free time
> before the next event, shown as "free"), or a Stats `not_tracked` day.

## 7. Visual design

### 7.1 One visual grammar everywhere: "beads on a thread"

The day is a thread. Sessions are beads on it. Gaps are bare thread. This metaphor has no
texture, no red, and no judgment, and it reuses every existing Bob mark convention.

| Element | Mark | Color | Text form |
| --- | --- | --- | --- |
| Worked session | Filled rounded block, 2 px surface gap between neighbours (house rule) | Root-parent hue; type hue when the bars switch shows types. These are the *same* hues as the lanes below, so the lane legend doubles as the ribbon legend. | `█` |
| Off-clock session | Existing off-clock grammar: dashed outline, light tint of its hue | Same hue | `▒` |
| Gap | **Bare thread**: a 1 px hairline at mid-height, with no fill and no hatch | `--text-faint` | `·` |
| Open gap | Dashed thread from the last end to now (dashed reads as "provisional") | Now accent (the Mac Now-card pink) at low opacity | `┄` |
| Running session | Filled block up to now | Its hue, with a now-accent leading edge | `█` |
| Now | 1 px tick, 1.5× track height | Now accent | `│` |
| Axis | First and last hour as inline end labels (`07 ▕…▏ 16:45`), plus faint hour hairlines | `--text-muted` | — |
| Gap labels | **Only the 3 largest gaps** ≥ 30 min, quiet text under the thread | Text ink, never series color | — |

The design choices follow from the data and the dataviz rules:

- **Top-3 labels** come from the 81% concentration. They also avoid the "number on every
  mark" anti-pattern.
- **No hatch for gaps.** Hatch already means *unattributed tracked time* in the period
  charts. Texture-by-default is also a listed anti-pattern.
- **Hue identity.** Hue follows the entity (root or type), never the rank.
- **Forced colors and print.** Blocks use `CanvasText`, off-clock stays dashed, and the
  thread uses `GrayText`. Every value also lives in text (fact, tooltip, `bob gaps`
  table).

### 7.2 Daily note: the Day strip gains a sixth fact and a ribbon lane

```text
WORKED        REVIEWED   DONE    CREATED   REVIEW CLOSED   GAPS
2h 45m        60         14      9         ✓               5h 25m
typical 4h 10m typical 52 …      …                         typical 6h 05m
◌ +25m off-clock                                          ┄ +35m open
07 ███···▒▒······███·██████········███···███·····▒▒··██┄┄┄┄│ 16:45   37% tracked
     1h 05m                  1h 25m             55m
● bob 1h 15m  ● gtd 50m  ● sase 30m  +2                so far · 16:45   ●■
▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬ roots bar ▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬
■ BUILD 1h 10m  ■ PLAN 50m  ■ FIX 35m  ■ READ 10m
▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬ types bar ▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬
```

*Worked, off-clock, gap, ribbon, and type values are today's real ledger; REVIEWED,
DONE, CREATED, typical lines, and root labels are illustrative.*

**The GAPS fact**

- It follows the existing fact grammar exactly: label, bob's `display`, and a typical
  line (median of the 7 prior days). The ▼ mark is the good direction once the day
  closes.
- `┄ +35m open` sits under it, deliberately mirroring `◌ +25m off-clock` under WORKED.
  It is its own keyboard stop and opens Stats with the gaps metric focused.
- With six facts, the existing 3-column fold below about 34em becomes a neat 2 × 3 grid.

**The ribbon lane** is the strip's first lane, and it is *one line*:

- The inline end-hour labels avoid adding an axis row. That costs about +20 px against
  the 132 px budget at a 16 px base; the docs' budget table needs updating.
- Gap labels show only when there is room (narrow panes drop them to tooltips).
- The right-hand meta `37% tracked` is coverage.

**Interactions**

- **Hover a gap** → tooltip: `Gap 11:30–12:55 · 1h 25m · fill: x=17~1130`.
- **Click a gap** (today only) → copy the fill token, reusing the copy-chip idiom, with a
  Notice "Copied — paste into Capture". The vault is never written.
- **Click a session** → jump to its ledger row.
- **Click the meta** → Stats with the day pinned.
- `mousedown` never steals focus (house rule).

**Live behavior**

- On today's visible note, a 60 s timer moves only the now tick and the open-gap or
  running edge, using bob's `as_of`, with no `bob` call. This is the precedent of the
  gcal pills.
- Data refreshes exactly as the strip already does (vault change, 30 s minimum age).
- **Controls:** a `stats.day_ribbon` config key (default `true`) and a "Toggle day
  ribbon" command, alongside `Toggle Day stats`.

### 7.3 Period notes: fact, coverage, and the week weave

- **Facts.** Add `gaps` to `FACT_IDS` in `src/native/periods/report.rs`. Period facts are
  bob-rendered lists, so the strip picks it up with no plugin logic. The period fact is
  the total gap time, plus a coverage hint (`41% tracked`, pooled). Its typical line is
  the median of prior same-kind periods, as today.
- **Week weave.** Seven day ribbons on one shared hour axis, which shows *when* a week
  went dark. Real W48 data at 20-minute resolution:

```text
           05    08    11    14    17    20
Mon       ████▒··██··██▌···▌█····███··········▒▒▒    8h 40m  33%
Tue      █▌·██·█▒·····█····█··················▒▒▒▒▒  10h 40m  22%
Wed  ▌██▌▌█▌█······█▌▌········██▌····█·█······▒▒▒▒▒  10h 40m  28%
Thu  █·▌███··▒█▌██····██··█▌···█▌                    6h 00m  33%
Fri    █··█▌·▌▒·▌·▌·█····▌█·███                      5h 30m  30%
Sat       ▌███▌·▒··█▌····▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒       3h 20m  72%
Sun        ▌█·▒▌··██▌███···▌█·▌█··▌▌██┄┄             5h 25m  37%  (live)
```

  The weave shows at a glance what no number does. Mon–Wed are long afternoons bracketed
  by evening off-clock events, which is the endpoint effect from §4.2. Saturday's 7-hour
  off-clock block makes it the best-covered day.

  **Placement.** Add **When** as a member of the existing Both/Roots/Types chart switch,
  so it never breaks the 260–282 px height budget. Make it the default view for week
  notes if you like it. Clicking a row opens that day's note; the current day ticks live.

- **Quarter, year, and all time (later).** Use an **hour profile**: one row of 18–24
  small columns, each split into tracked (solid) and gap (bare) minutes per day for that
  hour. Same grammar, about 30 px.

### 7.4 Stats Dash

- **Tiles.** `gaps` (gray, direction down) and `coverage` (green, direction up) appear as
  tiles with sparklines and no plugin code, because new `report.metrics` become tiles
  automatically.
  - **Catalog order.** Append them to the *end* of the built-in catalog, so the default
    first-6 overview doesn't change unexpectedly.
  - **Opting in.** Add them through `stats.overview` (chezmoi config) or the dash fence's
  `metrics`.
- **Focus chart: span bars.** Each day is one bar whose height is the **span**, with a
  solid *tracked* part and a bare *gap* part. This makes the Goodhart trap visible: a
  lazy day is a *short* bar, not a good one. It is implemented like the existing
  Total-clock split (`clock_breakdown`). The plugin needs one new chart variant.
- **Day shape panel.** A context panel for the span kind, with:
  - the pinned day's ribbon;
  - the window's hour profile;
  - the three largest gaps.

  On today, each gap row carries its fill token.

### 7.5 Capture panel idle view: a ribbon you can watch all day

```text
Today · Sun 29 Nov · Nothing running        12 done · 2h 45m  ◌ 25m off-clock   s 3  w 2
07 ███···▒▒······███·██████········███···███·····▒▒··██┄┄┄┄│      gaps 5h 25m · ┄ 35m open
──────────────────────────────────────────────────────────────────────────────────────────
NEXT   BUILD   1 Track untracked time …
```

- **A new fixed row** sits directly under the title and headline rows. It never folds,
  costs about 16–18 pt of the eye-line budget, and follows the Calendar rail's 16 pt
  model. The ribbon covers first start → now; the Calendar rail stays the forward view.
  The day reads left to right: *ribbon behind you, rail ahead of you*.
- **The totals** sit at the right of the row, in the summary's monospaced-digit tertiary
  style. They are not in the title row, which already truncates first.
- **The tick.** Add a fourth `TimelineView(.everyMinute)` flag, `dayRibbonNeedsTick`, set
  when an open gap or a running session exists. Each tick advances the open-gap or
  running edge from bob's `as_of` and `open_gap.since`, the same way the Now countdown
  ticks from bob's `starts_at`. Swift never computes a gap.
- **Data.** An additive `day_span` block in `bob capture-pomodoros --tasks` JSON, decoded
  with `decodeIfPresent`. No `schema_version` bump; an older bob shows no row.
- **Teaching (phase 1).** When the open gap is ≥ 15 min, the right side reads
  `┄ 35m open · x=~ records it` in quaternary text.
- **Hover (phase 1).** `.help` on gap capsules shows span, minutes, and the fill token.
- **Clickable gaps (phase 2).** Click inserts the fill token into the *draft*, never the
  vault, and needs a new decision record (§4.6).

### 7.6 Menu bar (Hammerspoon) and tmux

- **Title: unchanged.** `⇥ 16:10 · 2h45m` already names the open gap's start, and φ
  already nudges.
- **Dropdown and tooltip:** `Gaps today 5h 25m · ┄ 35m open` and
  `Largest 11:30–12:55 (1h 25m)`.
  - **Data source.** Read `bob gaps -f json` on day-note change and menu open; no new
    status-line token grammar is needed.
  - **If a token is preferred,** it must sit behind an opt-in `--gaps` flag with the
    existing exit-2 fallback. Today's parser hides the item on any token between WORKED
    and LAST (`init.lua:208-251`).
- **Small polish.** Anchor the φ minute count to bob's `[LAST]` end, not to the
  app-local re-anchor, so the reminder states the true open gap.
- **tmux.** Optional and later.

### 7.7 Terminal and agents: `bob gaps`

```text
$ bob gaps
Sun 29 Nov · 07:35 → 16:10 · span 8h 35m · tracked 3h 10m (37%) · gaps 5h 25m · ┄ open 35m
07 ███···▒▒······███·██████········███···███·····▒▒··██┄┄┄┄│ 16:45
   11:30–12:55   1h 25m   ~11   x=17~1130
   08:45–09:50   1h 05m   ~20   x=13~0845
   14:20–15:15     55m    ~4    x=11~1420
   … 6 smaller gaps (1h 00m) · -a lists all
```

- **What it is.** A top-level, read-only report in the *Daily workflow* help section,
  alphabetically between `freshness` and `plan` (per `cli_rules.md`: read-only reports
  stay top-level).
- **Options:**
  - `-a/--all`: list every gap;
  - `-d/--date DATE`: any day;
  - `-f/--format human|json`;
  - `-r/--range PERIOD`: weave rows for a week or range;
  - `-b/--bob-dir`.
- **Who reads it.** It is also the JSON source for the Obsidian ribbon and weave, the
  Hammerspoon dropdown, and agents (period drafts).

## 8. Supporting features, ranked

| Rank | Feature | Value | Build? |
| --- | --- | --- | --- |
| 1 | **Clock suffix for `x=`**: `~HHMM` starts at HH:MM, `~HHMM+` ends there. The three-or-more-digit form is already reserved "for a future clock suffix" in `docs/capture.md`. | Fill tokens that stay valid after renumbering (§4.3). Every ribbon and report can hand you `x=17~1130`. | **v1** |
| 2 | **"Fill whole gap" picker rows**: each `~n gap` row in `pomodoro_past_segment` completion gains a variant that inserts `<count>~HHMM` | Fills an 85-minute gap in one accept, instead of the 25-minute default. | **v1** |
| 3 | **Off-clock-correct fills**: let an `x=` item link an existing task (e.g. a standing `body`/`love` task), so the counted-links rule stamps `[off::]`. Warn when a named fill links nothing (`LUNCH stays on the clock: it links no task`), mirroring `pomodoro_clock_mixed`. Planning must check whether `x=` can already carry a link. | Prevents life time from polluting Worked. Uses no new clock rule and no ledger grammar change. | **v1** |
| 4 | **A clock-pinned fill never consumes a planned placeholder** unless it names one | The new form avoids the surprise in §4.3 at no compatibility cost. | **v1** |
| 5 | **Top-3 gaps list** (`bob gaps`, the Dash panel, ribbon labels) | 81% of the opportunity in three rows. | **v1** |
| 6 | Period-draft inputs: give `bob periods draft` the gaps and coverage facts | Weekly summaries can mention the trend. | v1 (small) |
| 7 | Standing "life" tasks (Meals, Family, Errands, Commute, Rest) under off-clock areas | Makes rank 3 a one-token habit. This is user content, not code; it could be a documented recipe. | Recipe |
| 8 | Clickable gaps (Mac draft insert, Obsidian copy) | Lower friction. | Phase 2, with a decision |
| 9 | Hour profile for quarter, year, and Dash | Reveals chronic hours. The data shows them to be flat, so value is moderate. | Later |
| 10 | Filling *yesterday's* gaps (`x=` on another day's note) | Useful in morning review, but `x=` is today-only by design. | Later (own plan) |
| — | Calendar-explained gaps | 0.8% of gap minutes. | **Don't** |
| — | New gap notifications or alarms | Duplicates φ; nag fatigue. | **Don't** |
| — | Numeric gap goals | Typical-line self-benchmarking is enough; goals sharpen gaming. | **Don't (v1)** |

## 9. Architecture and contracts

```mermaid
---
title: "One engine in bob computes gap time; every surface only paints it"
accTitle: "Gap time data flow"
accDescr: "bob's day-span engine reads the daily note and feeds the capture timeline, stats, the capture agenda, a gaps report, and the pomodoro status line; plugins, the Mac app, and Hammerspoon only render."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 10
    wrappingWidth: 170
---
flowchart LR
  ENGINE["`**day_span engine**<br/>reads the ledger`"]
  subgraph BOB["bob-cli owns every fact"]
    direction TB
    TL["`**x=~n timeline**<br/>same gap edges`"]
    STATS["`**bob stats**<br/>gaps, coverage`"]
    AGENDA["`**capture-pomodoros**<br/>agenda JSON`"]
    GAPS["`**bob gaps**<br/>ribbon JSON`"]
    POM["`**bob pomodoro**<br/>gaps token`"]
  end
  STRIP["`**Strips, Stats Dash**`"]
  RIB["`**Ribbon, weave**`"]
  MAC["`**Capture idle view**`"]
  HS["`**Menu bar**`"]
  ENGINE --> TL
  ENGINE --> STATS
  ENGINE --> AGENDA
  ENGINE --> GAPS
  ENGINE -.->|"optional"| POM
  STATS --> STRIP
  GAPS --> RIB
  AGENDA --> MAC
  POM -.-> HS
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ENGINE,TL,STATS,AGENDA,GAPS,POM focus
  class POM proposed
  class STRIP,RIB,MAC,HS outcome
  style BOB fill:none,stroke:#3B78C2
```

*Figure 1. One pure engine produces every gap fact. The `x=` timeline reuses its
boundaries, so the gap you see is always the gap `~n` fills. Clients only move "now".
The dashed status token is optional.*

```mermaid
---
title: "When does time after a Pomodoro become gap time?"
accTitle: "Open gap lifecycle"
accDescr: "Time after a session ends is an open gap. A later session start settles it into gap time; the day ending first turns it into after-hours time, which is never counted. A fill turns gap time into tracked time."
config:
  state:
    nodeSpacing: 30
---
stateDiagram-v2
  state "Open gap<br/>live, provisional, shown apart" as OPEN
  state "Settled gap<br/>counts as gap time" as GAP
  state "After hours<br/>outside the span, never counted" as AFTER
  state "Tracked<br/>worked or off-clock session" as TRACKED
  [*] --> OPEN : a session closes
  OPEN --> TRACKED : x=~ records the tail
  OPEN --> GAP : the next session starts
  OPEN --> AFTER : the day ends first
  GAP --> TRACKED : an x= fill covers it
  TRACKED --> [*]
```

*Figure 2. The open gap is provisional. It becomes Gap Time only when a later session
brackets it, so the live "so far" view never has to retract a number at midnight.*

### 9.1 The engine

- **Where it lives.** A new pure module (e.g. `src/native/day_span/`) with the signature
  `fn day_span(contents: &str, now: Option<NaiveDateTime>) -> DaySpan`. It is fed by
  `capture_pomodoros::scan` and the same `parse_range_minutes` and clamping rules that
  `pomodoro_timeline.rs` uses today.
- **The refactor.** `Timeline::build` consumes the engine's gap list, so `~n` numbering
  and the gaps on display cannot drift apart.
- **Conformance vectors.** `tests/fixtures/day_span/vectors.json` follows the
  `event_buffer/vectors.json` pattern. Rust tests the engine. JS and Swift test only
  "advance to now" (given `as_of`, `open_gap.since`, and a wall clock → minutes).

Edge-case rules the vectors must pin:

| Case | Rule |
| --- | --- |
| Overlapping sessions | Union: tracked counts the overlap once; `overlap` is reported separately. |
| Off-clock and legacy bare closed spans | Tracked (either clock). |
| Placeholder `()`, zero-length, canceled rows | Ignored. |
| Midnight-crossing row | Clamped to D's 00:00–24:00 frame. |
| Running row today, including overdue | Tracked from start to `as_of`. A forgotten running row hides gaps; the menu bar's OVERDUE flash already surfaces that. |
| Open timed row on a *past* day | Not tracked, plus a `stale_open_row` warning (yesterday's note has one: `1025-1050` left open). |
| Open row starting after now (`=+2`) | Ignored until it starts. |
| No timed rows | `state: not_started`; metrics *missing*. |
| One session | Span = that session; gaps = 0 (valid). |
| Gaps < 5 min | Counted in minutes; not numbered or labelled (same ≥ 5 rule as `~n`). |
| Rows out of document order | Sorted by time. Closed rows can follow open ones; yesterday's do. |
| DST change day | Naive local minutes. A known 2-days-a-year limitation; document it. |

### 9.2 The JSON block

The same block is used by `bob gaps -f json`, is added to `capture-pomodoros --tasks`,
and appears per day in weave rows. It is additive and never uses the word `untracked`:

```json
{
  "day_span": {
    "version": 1,
    "date": "2026-11-29",
    "as_of": "2026-11-29T16:45",
    "state": "open_gap",
    "span": { "start": "2026-11-29T07:35", "end": "2026-11-29T16:10", "minutes": 515 },
    "tracked": { "minutes": 190, "worked": 165, "off_clock": 25, "overlap": 0 },
    "gaps": { "minutes": 325, "count": 9 },
    "coverage_bp": 3689,
    "open_gap": { "since": "2026-11-29T16:10", "minutes": 35 },
    "segments": [
      { "kind": "session", "start": "2026-11-29T07:35", "end": "2026-11-29T08:00",
        "clock": "worked", "name": "PLAN", "line": 45,
        "home": { "label": "gtd", "hue": null }, "themes": [] },
      { "kind": "gap", "start": "2026-11-29T11:30", "end": "2026-11-29T12:55",
        "minutes": 85, "rank": 1, "segment": "~11", "fill": "x=17~1130" }
    ],
    "display": { "span": "8h 35m", "tracked": "3h 10m", "gaps": "5h 25m",
                 "coverage": "37%", "open": "35m" },
    "warnings": []
  }
}
```

- `state` is one of `not_started`, `running`, `open_gap`, or `closed`.
- `fill` is present only once the clock suffix ships.

### 9.3 Stats

A new metric kind, `span`, with `measure: gaps | tracked | span | coverage`. Two built-ins
are appended to the catalog:

| Id | Kind | Unit / color / direction | Definition |
| --- | --- | --- | --- |
| `gaps` | span, gaps | minutes / gray / down | Minutes inside D's span that no timed Pomodoro covers, on either clock. Today excludes the open gap, which is carried as an `open_gap` sub-share like `off_clock`. |
| `coverage` | span, coverage | ratio / green / up | Tracked ÷ span, pooled over buckets and periods. |

- **Clock lenses.** The span kind ignores the `-k` lens by definition, because it spans
  both clocks. Say so in `parameters`.
- **Missing versus not tracked.** A day without a span is `missing`. Days before the
  ledger began are `not_tracked`.
- **Typical.** The 7-prior-day median, as usual.
- **The index.** `DailyNoteInputs` must also index today's running row (start only), so
  the stats engine and the agenda agree about the gap just before a running session.

### 9.4 Contracts, releases, and compatibility

- **All bob changes are additive:** new metrics, a new command, a new JSON block, a new
  fact in `periods show`. No `!` is needed under
  `decisions:bob-cli-releases-ride-a-daily-train`.
- **Older clients:**
  - the plugins' Day strip ignores the `gaps` metric (hardcoded list);
  - the Mac ignores `day_span` (`decodeIfPresent`);
  - Hammerspoon is untouched unless opted in.
- **Older bob:** clients show nothing new, with the existing "update bob" note pattern.
- **Performance:** per-day union of fewer than 30 rows, over an already-built index.
  Negligible.

## 10. Decisions, docs, and memory to write

Following `decisions:decision-rules-are-read-at-planning-time`.

**New decision records**

1. **`gap-time-is-read-from-the-ledger`**:
   - the definition (§6.1), with both clocks bracketing the span;
   - the open gap kept apart;
   - no span means missing;
   - bob is the only engine, and clients only advance now;
   - new keys never say `untracked`;
   - reopens with a configured day frame, or if the endpoint effects dominate.
2. **`idle-capture-shows-the-day-ribbon`**: partly supersedes
   `decisions:idle-capture-shows-ledger-agenda`, because the agenda now shows completed
   Pomodoros as a ribbon. Read-only. The tick flag. The thin-client rule stays intact.
3. **(Phase 2) `gap-fill-tokens-pin-the-clock`**:
   - the `~HHMM` / `~HHMM+` semantics;
   - clock-pinned fills never consume placeholders;
   - the click-to-insert-into-draft rule on the Mac.

**Glossary changes**

- A new `glossary:gap-time` (draft in §6.3).
- *Off-Clock Pomodoro*: drop or legacy-mark "untracked pomodoro, untracked session" and
  add "Not [[gap-time]]".
- *Day Strip* and *Stats Strip*: six facts plus the ribbon lane or When view.
- All of these must go through `/sase_memory_write`.

**Docs**

- A new behavior contract, `docs/gaps.md`.
- `docs/stats.md`: catalog, span kind, Day strip spec and height budget.
- `docs/periods.md`: facts, When view.
- `docs/capture.md`: clock suffix, fill rows.
- `docs/reference/json-outputs.md`.
- `capture-pomodoros` help.
- Mac `docs/idle-agenda.md`.
- The chezmoi README "Pomodoro menu bar" section.
- Run `just docs-gen` and `just docs-check`.

## 11. Phased plan

| Phase | Repo | Scope | Size |
| --- | --- | --- | --- |
| 0 | memory | Decision records 1–2, glossary strand, Off-Clock alias cleanup (needs your authorization through `/sase_memory_write`) | S |
| 1 | bob-cli | Engine + vectors; `Timeline` refactor; `bob gaps` (human + JSON, `-a -d -f -r -b`); stats `span` kind + `gaps`/`coverage`; running-row index; `FACT_IDS += gaps`; agenda `day_span` block; period-draft inputs; docs | L |
| 2 | bob-cli | `x=` clock suffix `~HHMM`/`~HHMM+`; "fill whole gap" picker rows; `fill` tokens in `day_span`; off-clock-correct fill (link) + no-link warning; placeholder rule; docs | M |
| 3 | bob-plugins | Day strip GAPS fact + `┄ open` hint + ribbon lane + 60 s now-edge; period When view (week weave); Dash span bars + Day shape panel; preview fixtures (`scripts/preview-*.cjs`) | L |
| 4 | bob-mac-capture | Decode `day_span`; ribbon row; tick flag; hover tokens; height-consistency tests; docs; exact-SHA macOS CI | M |
| 5 | chezmoi | Hammerspoon dropdown lines via `bob gaps -f json`; φ anchored to `[LAST]` | S |
| 6 | all | Clickable fills (decision 3), hour profile for quarter/year, yesterday fills (own plan) | M |

Phases 1 and 2 can run in parallel after phase 0. Phases 3–5 need only phase 1.

**Success measure.** The baseline is a median coverage of 42% (Jun–Nov) and 35% in
November. Review after 4 weeks:

- if coverage hasn't moved, the problem is fill friction (§8 ranks 1–4, 7), not
  visibility;
- if gap time fell but tracked time fell too, the incentive trap (§4.2) is biting.

## 12. Open questions for you

1. **Name.** Do you accept **Gap Time** ("gaps"), or prefer "Unaccounted time"?
2. **Span endpoints.** I recommend that both clocks bracket the span, including
   calendar-settled off-clock events. Do you want a worked-only span, or later a day
   frame, instead?
3. **Sixth fact.** Is GAPS as a sixth fact on *period* strips welcome, or should periods
   lead with coverage?
4. **When view.** Should the week weave be the default chart view on week notes?
5. **Standing life tasks.** Are you willing to keep a few standing off-clock tasks
   (Meals, Family, Errands, Commute, Rest) so off-clock fills are one token?
6. **Clickable gaps.** Do you want gaps in the capture panel to insert a fill into the
   draft (phase 2, new decision)?

## 13. Recommended solution

Build **Gap Time** as one bob-owned concept with a single engine, four painted surfaces,
and a first-class fill gesture.

1. **Concept and name.**
   - **Gap Time** is the minutes inside the day span (first timed Pomodoro start → last
     end, either clock) that no timed session covers.
   - The **open gap** since the last session is live and kept apart.
   - **Tracked** is the union of worked and off-clock sessions; **coverage** is
     tracked ÷ span.
   - A day with no span is missing, not zero.
   - "Untracked time" survives only as a glossary alias; the off-clock legacy spellings
     keep their meaning.
2. **Engine.**
   - A pure `day_span` module in bob-cli with conformance vectors.
   - `pomodoro_timeline` consumes it, so the gaps you see are the gaps `x=~n` fills.
   - It is exposed as:
     - `bob gaps` (human ribbon + JSON);
     - Stats metrics `gaps` and `coverage` (new `span` kind);
     - an additive `day_span` agenda block;
     - a sixth period fact.
3. **Visual language.** "Beads on a thread":
   - sessions are hue-filled blocks (dashed when off-clock);
   - gaps are bare thread;
   - the open gap is a dashed thread to a now tick;
   - only the three largest gaps carry labels;
   - nothing is red and nothing is hatched.
4. **Surfaces.**
   - **Daily note:** a GAPS fact with a typical line and an `┄ +Nm open` hint, plus a
     one-line ribbon lane that ticks live.
   - **Period notes:** the GAPS fact with coverage, plus a **week weave** as a When chart
     view.
   - **Stats Dash:** `gaps` and `coverage` tiles, span bars (tracked solid + gaps bare),
     and a Day shape panel.
   - **Capture panel:** a fixed ribbon row under the title with totals, ticking every
     minute from bob's `as_of`.
   - **Menu bar:** dropdown lines only.
5. **Fill.**
   - Implement the reserved `x=` clock suffix (`x=17~1130`), so fill tokens survive
     renumbering.
   - Add "fill whole gap" picker rows.
   - Make off-clock fills correct by linking an off-clock task, and warn on unlinked
     named fills.
   - Clock-pinned fills never consume planned placeholders.
   - Clickable fills come later, under their own decision.
6. **Don't build (yet):** calendar-explained gaps, new notifications, numeric goals, a
   fixed day frame, past-day fills.

This keeps your definition, makes untracked time visible all day, and puts the effort
where the data says the minutes are: two or three big gaps a day that need a cheap,
clock-correct way to become tracked time.

---

## Sources

**Vault and code (read-only)**

- The vault: `bob stats show -r 2026-06-01..2026-11-28 -k total -a -f json` (1,722
  sessions), `~/bob/2026/20261128.md`, `~/bob/2026/20261129.md`,
  `bob capture-pomodoros --tasks -f json`, `bob pomodoro --show-stale --worked --last`,
  and `bob capture --dry-run 'x=~99'` (the segment list).
- bob-cli: `src/native/capture/pomodoro_timeline.rs`; `src/native/stats/homes.rs`;
  `src/native/stats/index.rs`; `src/native/capture_pomodoros.rs`;
  `src/native/pomodoro.rs`; `src/native/periods/report.rs`; `docs/stats.md` (§ Clocks,
  § Day strip); `docs/capture.md` (§ Recording a past Pomodoro, § Which clock a session
  is on).
- bob-plugins (`plugins/bob-ledger-tools/src/`): `239-plugin-day-strip-*`,
  `239-plugin-period-strip-*`, `236-plugin-stats-data.js`, `238-plugin-stats-block.js`,
  `291-plugin-gcal-events.js`, `styles.css`.
- bob-mac-capture: `Sources/CaptureCore/CaptureAgenda{Models,Presentation,FitPlanner,Layout}.swift`,
  `Sources/BobMacCapture/CaptureAgendaView.swift`, `CapturePanelView.swift`,
  `docs/idle-agenda.md`.
- chezmoi: `home/dot_hammerspoon/init.lua`, `pomodoro_countdown.lua`.

**Memory (via `sase memory read`)**

- `decisions:*` as listed in the front matter.
- `glossary:` Pomodoro, Off-Clock Pomodoro, Day Strip, Stats Strip, Stats Dash, Capture
  Panel, Mac Menu Bar Pomodoro Indicator, Merged Pomodoro, Period Note, Event Task, Task
  Type, Work Log, Daily Headline.
- `cli_rules.md`, `docs.md`.

**External**

- Harkin, B. et al. (2016). *Does Monitoring Goal Progress Promote Goal Attainment? A
  Meta-Analysis of the Experimental Evidence.* Psychological Bulletin 142(2), 198–229.
  [White Rose eprint](https://eprints.whiterose.ac.uk/91437/) ·
  [APA press release](https://www.apa.org/news/press/releases/2015/10/progress-goals)
- Toggl Track: [Timeline feature](https://support.toggl.com/the-timeline-feature?hsLang=en);
  [community request: show duration of empty gaps](https://community.toggl.com/t/show-duration-of-empty-gaps-when-hovering-calendar-tab/4381)
- Timing (Mac): [Reviewing your day](https://timingapp.com/help/2-reviewing-your-day);
  [Activities screen](https://timingapp.com/help/activities)

*Independence note: this report was written without reading any other swarm
researcher's report.*
