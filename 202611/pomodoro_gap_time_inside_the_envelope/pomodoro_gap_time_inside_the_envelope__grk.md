# Gap Time inside the Pomodoro envelope

> **Research query:** How should Bob track the time between the first Pomodoro of the
> day and the last, so that tracked time grows over weeks, with an excellent visual
> on daily notes, period notes, the Stats dash, and the capture panel's empty view,
> including a live picture of today, a new glossary term, and any other objectively
> useful support? Critique the request, adjust requirements that need it, and
> recommend a design that is intuitive, reliable, and beautiful.

## Bottom line

**Build the visualization and the metric. Do not invent a new ledger row, and do
not name it "untracked time."**

Bob already has the thing you are asking to track. `Timeline::build` in
`src/native/capture/pomodoro_timeline.rs` catalogs today's closed Pomodoros, the
**gaps** of five or more minutes between them, the **head** before the first
session, and the **tail** since the last close. The `x=~n` past-recording grammar
already addresses those gaps. Stats already refuses to pretend that the Total
clock is occupied or free time (`docs/stats.md`: "overlapping sessions count
twice; it is neither occupied nor free time"). The missing work is to *show*
that timeline, to *score* the short holes in it, and to *name* the concept
without colliding with off-clock sessions.

The goal "decrease untracked time" is right as a direction and wrong as a raw
envelope-coverage target. On 21 recent vault days the first-to-last envelope is
about 14 hours and only about a third of it is occupied. Driving that to zero
would mean tracking a fourteen-hour day, or dropping late sessions to shrink the
window. Score **short gaps** (5–30 minutes: forgotten starts) and *show* the
long open stretches so lunch, gym, and evening air can be recorded honestly as
off-clock rather than stuffed with fake FOCUS.

## Is this a good idea

**Yes, with the adjustments below.** Forgetting to start the timer is the normal
way timeboxing fails. That is why `x=` exists
(`research:202611/recording_past_pomodoros/recording_past_pomodoros.md`). A
ribbon of the day's envelope makes those misses visible while the day is still
in play, which a yesterday-only Stats number cannot do.

It is also a good idea because the data is already authored. Every closed
`(HHMM-HHMM)` row is a span. Occupied time is their union. Gap Time is the
envelope minus that union. No OS activity log, no new checkbox family, and no
second clock key are required. Bob's ethic stays an authored ledger
(`decisions:today-is-read-from-the-ledger`; Stats "derives every number at read
time from vault data and never writes").

The idea is a bad idea if it means:

- writing Gap rows into `## Pomodoros` (a second source of truth, merge churn,
  and a new grammar);
- calling the concept "untracked" (that word already means three other things);
- treating envelope coverage as a score to maximize (Goodhart: fake sessions,
  skipped late rows, or burnout);
- auto-capturing window titles the way Toggl Timeline and RescueTime do (a
  surveillance log, not a Bob ledger).

## Requirement adjustments

Each item changes or tightens what you asked for. Everything else is kept: a
first-to-last window, a live picture of today, visuals on the four named
surfaces, a glossary term, and extra support that is actually useful.

### A1 Canonical name is Gap Time, not untracked time

**Call it Gap Time.** "Untracked" is already taken.

| Existing "untracked" | What it means |
| --- | --- |
| Off-Clock Pomodoro aliases | `#untracked` is a deprecated tag for `[off::]`; glossary aliases include "untracked pomodoro" and "untracked session" (`glossary:off-clock-pomodoro`) |
| Superseded untracked sessions | A timed row without `[t::]` used to mean off the clock (`decisions:untracked-sessions-omit-t-field`, superseded by `decisions:off-clock-pomodoros-count-apart`) |
| Stats `not_tracked` | Days before a metric's `since` |
| Period-chart ghosts | "An untracked child period shows only a short dotted ghost" (`docs/stats.md`) |
| Health `untracked_sessions` | Compatibility alias for `off_clock_sessions` |
| Bank / git | Coverage and working-tree state |

A new glossary term named "Untracked Time" would collide with all of those in
docs, JSON, completion, and conversation. The engine already labels the segment
`SegmentKind::Gap` and the picker row `~2 gap 0800-0830`. Keep that word.

### A2 Derive gaps; never write them

**Do not add Gap rows to the daily note.** Stats' engine principle and the
ledger-as-source-of-truth rule both forbid a parallel write path. Filling a gap
is a deliberate `x=~n` (or `x=lunch~2` off-clock) capture, which already writes
an ordinary Pomodoro. The ribbon is a view.

### A3 Off-clock occupies the envelope

**A lunch with `[off::]` is not a gap.** The timeline tests already treat
off-clock rows as occupying spans
(`off_clock_rows_are_timeline_rows_and_midnight_edges_stay_bounded` in
`pomodoro_timeline.rs`). Recording gym, pickup, and meals as Off-Clock
Pomodoros is a success for this feature. It increases *tracked* time without
inflating Worked. The ribbon draws those spans dashed, matching the existing
off-clock visual language (`◌`, dashed pills on the idle agenda).

### A4 The score is short-gap minutes, not envelope coverage

**Keep the first-to-last envelope as the picture. Score the 5–30 minute holes
inside it.**

Measured on the 21 most recent canonical daily notes with closed timed rows
(2026-11-09 through 2026-11-29), using the same ≥5-minute union rule the
timeline engine uses, with off-clock occupying:

| Quantity | Median | Mean |
| --- | ---: | ---: |
| Envelope (first start → last end) | 840 m (14h) | 810 m |
| Occupied | 275 m | — |
| All Gap Time | 555 m | 501 m |
| Envelope coverage | 33.3% | 37.3% |
| Short gaps (5–30 m) | 110 m | 98 m |
| Open stretches (>30 m) | 440 m | 403 m |
| Core coverage (envelope minus open stretches) | 70.4% | 75.3% |

Every one of those 21 days has gaps. There are 242 gap segments; the median
segment is 25 minutes; 113 are ≥30 m and 55 are ≥60 m. Closed session lengths
in the same window (n=541) have median 10 minutes — Bryan's real unit is a
short block, not a classic 25-minute tomato — so a 15–25 minute hole is
exactly one forgotten session.

A late 20:30 row after a 15:00 last-work session creates a multi-hour "gap"
that is evening air, not a missed tomato. Scoring that the same as six
15-minute holes would punish recording the late session. The ribbon still
shows the stretch; the typical-day comparison and the "down" direction attach
to **short-gap minutes**.

30 minutes is one slightly long default Pomodoro (six 5-minute blocks). Make it
a config default (`stats.gap.short_max: 30`), not a buried constant.

### A5 Head stays out; tail is the live gap

**Keep your first-to-last window.** Midnight-to-first (the Head, `~~`) is
sleep, not a tracking miss. Do not put it in the score.

**While today is open, the envelope's end is `max(last end, now)` and a
non-running Tail is live Gap Time.** That is how you see untracked time
*during* the day, not only in yesterday's daily file. Once the day is closed
enough that nothing is running and you are done, the envelope freezes at last
end so evening after the last session does not keep accumulating.

The existing Tail (`~ since BUILD 0900-0915`) is already this live segment. The
menu bar currently shows `[WORKED …m] [LAST HHMM-HHMM]` when idle
(`docs/reference/cli/pomodoro.md`). Add the tail minutes there.

### A6 Sub-five-minute slivers stay unnumbered

Already implemented: `if start - cursor >= 5` before a Gap is pushed, and
touching endpoints never overlap (`parse_session_interval` is half-open;
`short_slivers_are_unnumbered_and_overlaps_keep_each_closed_row`). Adjacent
`0830-0900` then `0900-0930` is zero gap. A 2-minute switch is not a hole to
fill. Keep it.

### A7 Do not add a sixth Day-strip fact

The Day strip already has five facts and a tight height budget (132 px
one-line, 198 px wrapped). A sixth column wraps more often and is a number,
not a picture. The excellent representation is a **6 px envelope ribbon**
between the facts and the root/type lanes, with compact meta
`1h 10m short · 12 gaps` on the right. Facts stay Worked / Reviewed / Done /
Created / Review closed. The off-clock hint under WORKED stays; Gap Time is a
different quantity.

### A8 Capture idle shows a ribbon, not a second agenda

`decisions:idle-capture-shows-ledger-agenda` keeps Now / Next / Later below a
fixed eye line and reopens if the idle view starts listing completed
Pomodoros, writing the vault, or taking keyboard focus off the editor. The
ribbon is display-only, sits in the title block *above* the eye line (with
Worked, the off-clock chip, and walk marks), and does not fold the agenda.
Completed sessions appear only as occupied segments on the ribbon. Clicking a
gap inserts `x=~n` into the empty draft (completion, not a vault write); it
does not submit. `⌘1…9` stays task numbers.

The idle calendar band already draws a local-hour rail with "the first gap
(over buffered spans, so it agrees with bob's gap)" and a "38m free · =7 fits"
row (`docs/reference/mac-capture/idle-agenda.md`). Keep that. It answers "can
a session fit before Standup." The new ribbon answers "where is today's
envelope empty." They are different questions.

### A9 No automatic activity tracking

Toggl Timeline records every window longer than ten seconds so you can
rebuild an afternoon. RescueTime never asks you to press start. That is the
credible alternative for "decrease untracked time," and it is the wrong
product. Bob's sessions are named, linked, and clock-stamped on purpose.
Auto-activity would answer "which app had focus," not "which task I meant,"
and it would put a second, unread author next to the ledger. Fill gaps with
`x=`, including off-clock names, using the picker you already have.

## What already exists

The feature is 80% a view over machinery that already shipped.

**Timeline engine.** `Timeline::build(contents, now_min, t)` reads every timed
row that starts before the 5-minute boundary `T`, merges occupied spans
(open rows occupy through `T` or until a wall), and emits:

- numbered `Pomodoro` and `Gap` segments, newest end first, index `~1…~N`;
- optional `Head` (`~~`, midnight → first start);
- optional `Tail` (`~`, last closed end → `T` or the next open wall).

Picker rows are `tail, ~1…~N, head`. Labels already say `gap`. Off-clock rows
count. Overlaps produce no gap. Empty days, future-only rows, and a tail
covered by a running session are structured errors, not silent zeros.

**Fill path.** `x=~2` records into a gap; `x=6~2` fills it; an untyped count
stops at the far edge; `!` only trims an older closed edge. The segment
picker is `pomodoro_past_segment`. This is the interaction the ribbon should
point at, not a new command.

**Occupied vs Total.** `detect_overlaps` already computes union-covered
overlap minutes for health. Clock totals never subtract it. The docs
repeatedly warn that Total is not occupied or free time. Gap Time is the
free-time half of that sentence.

**Surfaces that almost show it.**

- Day strip: composition bars (where the *worked* minutes went), not when.
- Stats dash: the same "Where the time went" lanes, plus day pinning.
- Period strip: child-period charts with ghost columns for days that have no
  tracking start.
- Capture idle: Worked summary, dashed off-clock chip, calendar rail, first
  calendar gap.
- Menu bar (Hammerspoon): running countdown, or idle `[WORKED] [LAST]`.
- `bob capture-pomodoros --tasks`: `starts_at` / `ends_at`,
  `completed_summary`, `off_clock`, but no `timeline` object.

## Why Total is not Gap Time's inverse

<div id="figure-occupied-versus-total">

![Why Total is not occupied time](occupied-versus-total.png)

Rendered size: 717 × 366 px; fit scale: 91.0%. Mermaid CLI 12.0.0, PDF-mirroring config.

```mermaid
---
title: "Why is Total not occupied time?"
accTitle: "Occupied time versus Total"
accDescr: "Timed sessions union into occupied minutes inside the envelope. Total sums clocks and can double-count overlaps. Gap Time is the envelope minus occupied."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TD
  SESS["`**Timed sessions**<br/>Worked and off-clock spans`"]
  ENV["`**Envelope**<br/>First start to last end`"]
  UNION["`**Occupied**<br/>Union of those spans`"]
  TOTAL["`**Total clock**<br/>Sum of session minutes`"]
  GAP["`**Gap Time**<br/>Envelope minus occupied`"]
  SESS ==> UNION
  SESS --> ENV
  SESS --> TOTAL
  ENV ==> GAP
  UNION ==> GAP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class SESS,ENV focus
  class TOTAL muted
  class UNION,GAP outcome
```

_Timed sessions define the envelope and occupy it by union. The Total clock sums session minutes and can count overlaps twice, so it is the wrong inverse of Gap Time._

</div>

Two closed 30-minute sessions that overlap for 10 minutes contribute 60 m to
Total and 50 m to Occupied. A 30-minute lunch with `[off::]` contributes 0 m
to Worked, 30 m to Occupied, and 0 m to Gap Time. That last case is the whole
point of keeping Off-clock on the ribbon.

## Timeline anatomy

<div id="figure-timeline-anatomy">

![What sits between the first Pomodoro and the last](timeline-anatomy.png)

Rendered size: 816 × 138 px; fit scale: 80.0%. Mermaid CLI 12.0.0, PDF-mirroring config.

```mermaid
---
title: "What sits between the first Pomodoro and the last?"
accTitle: "Today's Pomodoro timeline"
accDescr: "Head and tail sit outside the envelope. Inside it, closed Pomodoros occupy time and numbered gaps of five or more minutes are the unoccupied stretches."
config:
  layout: dagre
  flowchart:
    rankSpacing: 10
    nodeSpacing: 10
    wrappingWidth: 140
---
flowchart LR
  HEAD["`**Head**<br/>To first start`"]
  P1["`**PLAN**<br/>0730-0800`"]
  GAP["`**Gap**<br/>0800-0830`"]
  P2["`**BUILD**<br/>0830-0900`"]
  TAIL["`**Tail**<br/>To now`"]
  HEAD --> P1
  P1 ==> GAP
  GAP ==> P2
  P2 --> TAIL
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class GAP focus
  class P1,P2 outcome
  class HEAD,TAIL muted
```

_This is the catalog `x=~n` already uses: Head and Tail stay related segments; only numbered Gaps sit strictly between the first session and the last._

</div>

The example is the engine's own fixture at 09:13: PLAN 0730–0800, a 30-minute
gap, BUILD 0830–0900, then a tail to 09:15 (`example_catalog_numbers_segments_and_resolves_every_pin`).

## Glossary term

Add **Gap Time** via `/sase_memory_write` at implementation time (project
glossary web). Draft:

```markdown
---
keyword: Gap Time
aliases:
  - gap
  - clock gap
  - envelope gap
---

A stretch of five or more minutes inside a day's **Envelope** that no timed
[[pomodoro]] occupies. The Envelope runs from the first timed Pomodoro start
through the last timed Pomodoro end, and through now while today is still
open and nothing is running. [[off-clock-pomodoro]] spans occupy the Envelope
the same way Worked ones do. Adjacent sessions that only touch do not make a
Gap. Sub-five-minute slivers stay unnumbered. The Head (midnight to the first
session) and the Tail (last closed session to now) are related timeline
segments; only Gaps sit strictly between the first and the last.

Bob derives Gaps at read time from the same Timeline that powers `x=~n` past
recording; it never writes Gap rows to the ledger. A **short gap** is a Gap
of at most 30 minutes (configurable) and is the quantity to shrink. Longer
Gaps are **open stretches**: visible, fillable as off-clock or as honest
work, and excluded from the default score.

Not an Off-Clock Pomodoro, a Stats day before tracking began (`not_tracked`),
a period-chart ghost, a bank or git "untracked", or the superseded "untracked
session" that omitted `[t::]`.
```

Do not add "untracked time" as an alias. Mention it in the body as a rejected
name so search still finds the strand.

A sibling **Envelope** strand is optional; the Gap Time body can carry the
definition, the way Off-Clock Pomodoro carries its clock rule. I would add
Envelope as its own strand only if period barcodes and the Stats dash start
saying the word in chrome. Until then, one excellent term is better than two
mediocre ones.

## Visual design

The picture is a **letterpress rule**, not a progress bar: 6 px, fully
rounded, no card, no shadow. Occupied segments *join* when they touch
(unlike the Day-strip composition bars, whose 2 px page-background gaps would
look like holes at day scale). Empty track *is* the gap.

| Kind | Paint |
| --- | --- |
| Worked occupied | Solid, type hue if a single type owns the span, else the WORKED orange |
| Off-clock occupied | Dashed in the same hue (`bob-stats-lane-off-clock-tail` already does this) |
| Short gap (5–30 m) | Track showing through, slightly present; hatch only if contrast needs it |
| Open stretch (>30 m) | Quieter empty; no alarm red |
| Running | Pink now-sublane, matching the idle calendar rail |
| Now | 1 px hairline |
| Before first session today | No ribbon (no envelope yet), not a 24-hour empty bar |

Do not use red for gaps. Shame is a bad feedback loop and forced-colors
already maps unattributed time to `GrayText`. Colour never carries meaning
alone: the meta text names `1h 10m short · 4 open`.

**Day strip (canonical daily notes, `bob-day-stats`).** Envelope-aligned
ribbon between facts and the root/type lanes. Today gets a now hairline and
`so far` meta; a past day is frozen first→last. Tooltip per segment:
`gap 0800-0830 · 30m · x=~2`. Keyboard: the ribbon is one stop; Enter opens
Stats with D pinned on the When panel. The existing lanes switch is
unchanged.

**Period notes.** Clock-aligned **barcode**: one 6 px ribbon per child day
for a week (shared 05:00–21:00 window, overflow ticks for earlier/later
sessions, ghost stub for days with no envelope). Quarter and year cannot
draw 90–365 ribbons; they get a coverage heatmap, one cell per day, lightness
from short-gap minutes (quiet = few short gaps). That is the GitHub-contributions
move, in Bob's existing period-strip height budget.

**Stats dash.** Pinned day: the same envelope ribbon as the Day strip, above
"Where the time went" (when, then where). Window: the heatmap plus a
short-gap sparkline. A new built-in metric `short_gap` (minutes, direction
down, gray or a dedicated quiet hue) joins overview if you want it on tiles;
default hide it from the five Day-strip facts.

**Capture idle.** A full-envelope ribbon in the title block, under the
headline / TODAY badge and above Now. Live tail grows while nothing runs.
Hovering a gap shows `x=~2 · 30m`; clicking inserts that token into the empty
editor and leaves the caret at the end so you can type a name (`x=~2` →
`x=lunch~2`). The agenda fold ladder is untouched.

**Live throughout the day, even with the panel closed.**

1. Today's Day strip already refreshes on a 5 s cadence while visible.
2. Idle ribbon refreshes with the agenda snapshot (minute tick already
   exists for Now).
3. **Menu bar:** when `bob pomodoro --show-stale --worked --last` would print
   the idle line, also print `[GAP <minutes>m]` for the live tail (0 when a
   session is running or the tail is empty). Hammerspoon already parses
   `[WORKED]` and `[LAST]`; an additive token is ignored by an old script and
   picked up when chezmoi updates `pomodoro_countdown.lua`. Flash policy:
   keep Fibonacci green for worked-total; do not flash the gap (that would
   nag). Show `⇥ HH:MM · 12m gap` in ordinary foreground.

tmux can grow the same token later; it is not required for v1.

## Additional useful functionality

These earn their keep. They are views, tokens, or metrics over the same
Timeline.

1. **Shared `timeline` JSON** on `bob capture-pomodoros --tasks` (today,
   including open rows and now) and on each Stats daily point (past days
   closed-only; today provisional with open rows). One engine, two
   publishers. Additive keys; `schema_version` stays 1; old Mac clients
   `decodeIfPresent`.
2. **Built-in metrics** of a new kind `timeline` (clock-lens independent,
   like tasks/journal): `envelope`, `occupied`, `gap`, `short_gap`,
   `coverage` (occupied/envelope, basis points). Typical-day lines work for
   free. Formulas can say `worked / occupied` if you ever want "how much of
   the occupied envelope was work."
3. **Segment hover copies `x=~n`.** Obsidian tooltip; Mac click-insert.
   The fill path stays capture.
4. **Open-stretch hint.** A gap >30 m with no calendar event under it
   tooltip: `record off-clock: x=lunch~4`. Never auto-submits.
5. **Largest-gap chip** on the idle title row: `gap 1h 45m` pointing at the
   longest current hole, including the tail. One number to act on.
6. **Health.** Reuse overlap minutes. Add `gap_minutes` / `short_gap_minutes`
   / `gap_count` to `health.homes` so `bob stats` human output can say
   `12 short gaps · 1h 10m` next to `overlap 15m`.
7. **`bob pomodoro --gap`.** Native-only, like `--worked`/`--last`, prints
   `[GAP Nm]` on the idle line. Short alias `-g` is taken by nothing on this
   command today; confirm clap help. Do not add `bob capture gaps`
   (`cli_rules.md`: no subcommands under `bob capture`; protocol names grow
   additively).

## What not to build

- Gap checkbox rows, `[gap:: Nm]`, or a third clock key.
- A sixth Day-strip fact.
- RescueTime / Toggl Timeline activity recording.
- Notifications when the tail exceeds N minutes (the menu bar is enough;
  a banner would train dismissal).
- Auto-starting a Pomodoro when a gap appears.
- Counting Head (pre-first) in the score.
- Treating planned future placeholders as occupying the envelope (they have
  no span). An *open timed* future row is a wall and already bounds the tail.
- Click-to-submit from the idle ribbon (vault write; reopens idle-capture).
- A new `bob gaps` top-level command. Nesting a read-only report is legal,
  but the data belongs on stats and capture-pomodoros, which the surfaces
  already spawn.

## Implementation

<div id="figure-shared-timeline-surfaces">

![Who draws the shared timeline](shared-timeline-surfaces.png)

Rendered size: 822 × 495 px; fit scale: 79.4%. Mermaid CLI 12.0.0, PDF-mirroring config.

```mermaid
---
title: "Who draws the shared timeline?"
accTitle: "Shared timeline JSON and its surfaces"
accDescr: "One bob-cli Timeline engine publishes JSON. The day ribbon, period barcode, Stats dash, capture idle view, and menu bar all render that payload."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 200
---
flowchart TD
  ENG["`**Timeline engine**<br/>pomodoro_timeline.rs`"]
  JSON["`**Shared JSON**<br/>stats and capture-pomodoros`"]
  subgraph SURFACES["Surfaces"]
    direction LR
    DAY["`**Day ribbon**<br/>Daily strip`"]
    PER["`**Period / dash**<br/>Barcode`"]
    IDLE["`**Capture idle**<br/>Empty panel`"]
    MENU["`**Menu bar**<br/>Live tail`"]
  end
  ENG ==> JSON
  JSON --> DAY
  JSON --> PER
  JSON --> IDLE
  JSON --> MENU
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class ENG,JSON focus
  class DAY,PER,IDLE,MENU outcome
  style SURFACES fill:none,stroke:#2E7D4F
```

_bob-cli owns every fact. Plugins and Mac Capture render. The menu bar stays a token consumer of `bob pomodoro`._

</div>

### Contract

Lift `pomodoro_timeline` so Stats and `capture-pomodoros` share it. Publish:

```json
"timeline": {
  "envelope": {"start": "0730", "end": "0915", "minutes": 105},
  "occupied_minutes": 75,
  "gap_minutes": 30,
  "short_gap_minutes": 30,
  "coverage_bp": 7143,
  "provisional": true,
  "segments": [
    {"kind": "pomodoro", "index": 3, "start": "0730", "end": "0800",
     "minutes": 30, "name": "PLAN", "clock": "worked", "line": 12},
    {"kind": "gap", "index": 2, "start": "0800", "end": "0830",
     "minutes": 30, "short": true, "suffix": "~2"},
    {"kind": "pomodoro", "index": 1, "start": "0830", "end": "0900",
     "minutes": 30, "name": "BUILD", "clock": "worked", "line": 20},
    {"kind": "tail", "start": "0900", "end": "0915", "minutes": 15,
     "suffix": "~"}
  ]
}
```

Head is present on the object for the picker and omitted from envelope
totals. `short` follows `stats.gap.short_max`. Older clients ignore the key.

This is additive JSON on existing commands, so it is not a `!` contract break
if Mac Capture and ledger-tools decode it optionally
(`decisions:mac-capture-is-a-thin-client`; `decisions:bob-cli-releases-ride-a-daily-train`).
A new `--gap` flag on `bob pomodoro` is a new option with a short alias, help
regenerated by `just docs-gen` (`docs.md`).

### Phases

1. **bob-cli.** Shared Timeline report; `timeline` on
   `capture-pomodoros --tasks` and stats daily points; `timeline` metric
   kind; `bob pomodoro --gap`; vectors from the existing timeline tests plus
   the 21-day occupancy fixtures. Docs: `docs/stats.md` (clocks vs occupied),
   `docs/capture.md` (ribbon points at `x=~n`), glossary/decision via
   `/sase_memory_write`.
2. **bob-plugins.** Day ribbon; week barcode; quarter/year heatmap; Stats
   dash When panel. Browser preview fixtures
   (`docs/stats.md` § Browser preview). Height budgets stay inside the
   published 132/198 (day) and 260–282 (period Both) caps.
3. **bob-mac-capture.** Idle ribbon from the same `timeline` object; click
   inserts `x=~n`; largest-gap chip. Grammar gate unchanged (no new draft
   syntax). CI render fixtures for light/dark.
4. **chezmoi Hammerspoon.** Parse `[GAP Nm]` on the idle line. Coordinate
   with `glossary:mac-menu-bar-pomodoro-indicator`.

Decision record, accepted at the end of phase 1:

> Gap Time is derived from the ledger Timeline. Off-clock occupies. Sub-five
> minute slivers are not gaps. The score is short-gap minutes inside the
> first-to-last envelope, not envelope coverage, and never Head. Writers
> fill gaps by recording ordinary Pomodoros (`x=~n`); nothing writes a Gap
> row.

Cites: `decisions:off-clock-pomodoros-count-apart`,
`decisions:idle-capture-shows-ledger-agenda` (ribbon above the eye line;
completed sessions only as paint), `decisions:mac-capture-is-a-thin-client`,
`decisions:today-is-read-from-the-ledger`,
`decisions:untracked-sessions-omit-t-field` (do not revive absence-of-`[t::]`
as the meaning of a hole).

### Tests to pin first

- Engine identity: `Timeline::build` vs stats `timeline` vs
  `capture-pomodoros --tasks` byte-equal segments at a fixed `BOB_NOW`.
- Occupied union vs Total sum on the overlap fixture (15 m overlap, Total
  60, Occupied 50, Gap 0 inside a 50 m envelope).
- Off-clock lunch in the middle of the day: Worked unchanged, Occupied up,
  Gap down.
- Short vs open split at 30 m, and at a configured 45 m.
- Today before the first session: no envelope, no ribbon, no `[GAP]`.
- Today with a running wall: empty tail, `[GAP 0m]` omitted.
- Today after last close: tail equals now − last end, ribbon end = now.
- Past day: no tail, envelope last closed end, `provisional: false`.
- Adjacent sessions: zero gap. 4-minute sliver: unnumbered. 5-minute hole:
  one short gap.
- Envelope stretched by a 20:30 session: large open stretch, short-gap
  minutes unchanged.
- Additive JSON: an older fixture without `timeline` still paints today's
  Day strip facts.

## Alternatives considered

| Alternative | Verdict |
| --- | --- |
| Name it "untracked time" as requested | Rejected: collisions listed in [A1](#a1-canonical-name-is-gap-time-not-untracked-time) |
| Write Gap rows / `[gap::]` | Rejected: second source of truth; Stats never writes derived metrics |
| Score envelope coverage | Rejected: 14 h days at 33% coverage; Goodhart on late sessions |
| Count Head (midnight → first) | Rejected: sleep is not a miss; `~~` stays a fill pin only |
| RescueTime / Toggl activity timeline | Rejected: unread author next to the ledger; privacy; wrong question |
| Sixth Day-strip fact | Rejected: wrap pressure; a number is a worse picture than the ribbon |
| Replace Worked with Occupied | Rejected: Worked is the work signal (`decisions:off-clock-pomodoros-count-apart`) |
| New `bob gaps` command | Rejected: surfaces already spawn stats and capture-pomodoros |
| Fill only from calendar events | Incomplete: most short gaps have no event; `x=~n` already handles both |
| Auto-start the next Pomodoro when idle | Rejected: surprise writes; the menu bar plus ribbon are the nudge |
| Keep `=N-M x` as the only fill | Already rejected by the past-Pomodoro research; `x=~n` is the fill |

## Would I take a different approach

I would still do first-to-last, still do a ribbon, and still refuse to write
rows. The one approach I would take instead of the request-as-written is
**short-gap minutes as the thing that should fall over weeks**, with the
envelope ribbon as the honest picture. "Decrease untracked time" as total
minutes inside a 14-hour envelope will either fail or make the ledger worse.

I would also ship the menu bar tail in the same epic as the idle ribbon.
Without it, "visualize throughout my day" is only true while Obsidian or the
capture panel is in front.

## Recommended solution

1. **Name.** Glossary **Gap Time**. Envelope in the body. No "untracked"
   alias.
2. **Model.** The existing Timeline. Occupied = union of timed spans
   (worked + off-clock + running-through-now). Envelope = first start → last
   end, or → now while today is open and the tail is empty of a wall. Gap =
   envelope − occupied, ≥5 minutes. Short gap ≤30 minutes.
3. **Writes.** None, except the person filling a hole with `x=~n` /
   `x=lunch~2`.
4. **JSON.** Additive `timeline` on stats daily points and
   `capture-pomodoros --tasks`. New `timeline` metric kind. `bob pomodoro
   --gap`.
5. **Paint.** 6 px envelope ribbon on the Day strip; clock-aligned week
   barcode and longer-range heatmap on period notes and the Stats dash; idle
   ribbon above the capture agenda; `[GAP Nm]` on the idle menu bar.
6. **Goal.** Typical-day comparison on `short_gap`, direction down. Open
   stretches stay visible so off-clock recording has a place to land.

That is intuitive (it is the catalog `~` already speaks), reliable (one
engine, no derived writes, clock-frozen closed rows), and beautiful (empty
track as the story, dashed off-clock, no red shame, now hairline).

## Sources and method

Independent design report, 2026-11-29, against bob-cli `4757d508`. No product
code was changed. Peer swarm reports for this request were not read.

**Memory (audited `sase memory read`).** Glossary: Pomodoro, Off-Clock
Pomodoro, Work Log, Stats Dash, Stats Strip, Capture Panel, Day Strip, Day
and Period Card, Mac Menu Bar Pomodoro Indicator. Decisions:
`idle-capture-shows-ledger-agenda`, `idle-capture-mirrors-walk-attention`,
`pomodoro-theme-is-one-component`, `off-clock-follows-tag-then-note-default`,
`off-clock-note-defaults-filter-by-task-type`,
`off-clock-pomodoros-count-apart`, `untracked-sessions-omit-t-field`,
`today-is-read-from-the-ledger`, `open-pomodoro-names-follow-task-links`,
`mac-capture-is-a-thin-client`. Reference: `sase_artifacts.md`,
`cli_rules.md`, `docs.md`.

**Code and contracts.** `src/native/capture/pomodoro_timeline.rs` (Gap/Head/Tail
catalog, 5-minute sliver rule, off-clock occupancy, walls); `src/native/stats/homes.rs`
(`detect_overlaps`, `parse_session_interval`); `src/native/stats/registry.rs`
(metric kinds); `src/native/capture_complete/pomodoros.rs` (segment picker);
`docs/stats.md` (clocks, Total ≠ occupied/free, Day strip, period ghosts);
`docs/capture.md` (past Pomodoros, `~` timeline); `docs/reference/mac-capture/idle-agenda.md`
(calendar rail, first gap, eye line); `docs/reference/cli/pomodoro.md`
(`--worked`, `--last`).

**Prior research (artifact read).**
`research:202611/recording_past_pomodoros/recording_past_pomodoros.md` (why
`x=` exists and how `~n` addresses gaps). Idle-capture and off-clock
decisions cite their own research; those records were read as decisions.

**Vault measurement.** Read-only scan of `## Pomodoros` on the 21 most recent
canonical daily notes that contain closed timed rows, 2026-11-09 through
2026-11-29. Spans parsed from `(HHMM-HHMM)`; off-clock occupies; gaps ≥5
minutes inside first-start→last-end; open rows omitted (today's envelope
ends at last close, so today is slightly understated). Task titles were not
used.

**External.** Toggl Track Timeline (activity pills to fill timesheet gaps;
calendar click-empty to create an entry; "current time" hairline). Clockify
calendar overlap editing. RescueTime automatic attention tracking versus
timer-based tools. Used as contrasts, not as sources of Bob semantics.

*Figure note:* Three flowcharts, rendered with Mermaid CLI 12.0.0 under the
research-PDF config (`securityLevel: strict`, DejaVu Sans, `useMaxWidth:
false`). Timeline anatomy was tightened once after a 73.8% fit; the surfaces
figure was tightened once after a 72.6% fit. Final fits: 91.0%, 80.0%, 79.4%.
