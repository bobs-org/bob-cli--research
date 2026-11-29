# Untracked time: ledger coverage without a productivity score

Independent research by **cdx**, 29 November 2026. This report was developed without reading, requesting, or consulting any other report or findings from the research.6u swarm. It contains a design recommendation and a visual concept, not a shipped implementation or an approved SASE implementation plan.

## Recommendation at a glance

Build **Untracked Time** as the gaps in the union of recorded Pomodoro intervals, with **Time coverage** as its companion ratio. Count both Worked and Off-clock sessions as recorded. Give daily notes a compact chronological timeline, period notes an aggregation of daily coverage, Stats a dedicated Coverage view, and the empty capture panel a small live summary with an easy way to record a gap.

Keep two boundaries explicit: the settled span from the first recorded session’s start to the last recorded session’s end, and today’s provisional extension to now. The trailing interval after the latest session is useful feedback, but it cannot yet be known to fall between the day’s first and last sessions. Never silently include that tail in historical totals.

This is a good idea if its purpose is **a more complete and useful record of the day**. It is a poor objective if it becomes “eliminate all time that is not productive.” Logging lunch or a walk should improve coverage without increasing Worked. Starting a timer now must not erase a previous gap. No-session days should show unavailable, not 100% coverage.

![Concept showing daily, capture, period, and Stats treatments](untracked_time_ledger_coverage_design__cdx.svg)

*Figure 1. Proposed visual language, using synthetic data. The daily example has 30 minutes of bounded gaps and a separate 18-minute live tail. The capture bar is a compact composition summary; the daily rail is chronological. The week and trend use separate illustrative datasets. This is a vector concept, not a screenshot of implemented functionality.*

## 1. Is the underlying idea sound?

There is evidence for feedback, but not for optimizing this particular metric at all costs. Harkin and colleagues’ meta-analysis of 138 randomized studies, involving 19,951 participants, found that interventions increasing progress monitoring also improved goal attainment, with a pooled effect of approximately d = 0.40. This supports making the chosen behavior visible. It does not establish an ideal tracking percentage or show that more recorded minutes cause more valuable work. [Harkin et al., 2016](https://pubmed.ncbi.nlm.nih.gov/26479070/)

There is also a plausible cost. Etkin’s six experiments found that measuring activities could increase their quantity while reducing enjoyment; those experiments concerned activities such as walking and reading, not Bob. My design inference is to use neutral language, easy dismissal, and descriptive trends rather than streaks, escalating red counters, or a daily perfection target. [Etkin, 2016](https://doi.org/10.1093/jcr/ucv095)

Breaks deserve representation, not automatic condemnation. A meta-analysis of 22 independent samples found small improvements in vigor and fatigue from micro-breaks, while the overall performance effect was not statistically significant. This supports preserving off-clock time and avoiding a UI that implicitly treats every break as a failure. It does not justify automatically declaring all gaps to be restorative breaks. [Albulescu et al., 2022](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0272460)

Personal-informatics research also describes lapsing and resuming as ordinary parts of tracking. Epstein and colleagues studied past and present trackers across physical activity, finances, and location. My inference for Bob is that repairing a missed session and returning after an incomplete day should be easy, with no accumulating “time debt.” [Epstein et al., 2015](https://depstein.net/assets/pubs/depstein_ubi15.pdf)

The metric has three limitations that the product should state plainly:

1. A small first-to-last span can achieve excellent coverage while omitting most of the day. A single recorded session yields zero interior gaps by definition. Always show the span and measured-day count alongside the ratio.
2. Coverage can improve through more complete logging, longer timer spans, or fewer omitted activities. It cannot distinguish these explanations on its own. Keep Worked and task outcomes separate.
3. Backfilling changes the historical record. A falling gap trend does not prove that behavior changed at the time; it may show that the record improved afterward. That is useful for the requested goal, but it is a different claim.

I would retain the user’s first-to-last boundary as the default because it is automatic and avoids a new start/end-of-day ritual. I would not default to 24-hour tracking, a fixed nine-to-five schedule, or machine idle time. These answer different questions and are less suitable for a day containing both work and personal sessions.

## 2. What Bob already provides

The inspected baseline was bob-cli `4757d5084eaed3845e1986939c58c34f35203364`, bob-plugins `7276afb2f276ed67fc4eab824249611efa7586af`, and bob-mac-capture `cce38f8f06f86a2bb72fe11ea4ff86391ee67a54`. The repositories were opened through `sase repo open`; no vault contents or unrelated research artifacts were needed.

| Existing capability | Consequence for this feature |
| --- | --- |
| Pomodoros are ledger rows with ranges; recorded credit is stored separately as `[t:: Nm]` or `[off:: Nm]`. | Coverage must use positions on the timeline, not credited minutes. |
| Stats Total explicitly sums session minutes, including overlapping sessions. | `last_end − first_start − Total` is incorrect. A union of intervals is required. |
| Off-clock time is already recorded, with a separate clock lens and dashed visual treatment. | Off-clock sessions close gaps; they are never the new Untracked Time. |
| `StatsIndex` currently retains closed sessions; the agenda scanner retains open entries. | Live coverage needs shared session facts beyond the existing closed-only Stats index. |
| A unique timed open row gets `is_current` without checking whether its start is in the future. | `is_current` alone is insufficient to claim that the user has begun tracking. |
| The past-Pomodoro engine already exposes numbered closed segments, gaps, a head, and a tail. | Reuse its correction workflow and interval primitives, while preserving the separate semantics of the new metric. |
| Day and period strips already paint Bob-owned data; Stats already has quality and provisional fields. | Add a coverage family to the established reporting path instead of storing derived counters in notes. |
| Capture’s empty draft already shows a cached agenda, calendar rail, and walk marks. | Add a compact coverage band; preserve the fixed editor eye line and existing fold priorities. |

The old word **untracked** is already overloaded. The Off-Clock Pomodoro glossary retains “untracked pomodoro/session” as aliases; Stats accepts a hidden `untracked` clock alias for Off-clock; `PomodoroSession.untracked` is an internal boolean for off-clock classification. Do not repurpose any of those fields or aliases. Use a new object such as `time_coverage` and fields such as `gap_minutes`. Preserve old CLI behavior permanently, in line with `cli_rules.md`.

Governing decisions read for this research:

- `decisions:off-clock-pomodoros-count-apart` and `decisions:off-clock-follows-tag-then-note-default`: recorded clock choice is history; Worked remains distinct.
- `decisions:ended-off-clock-events-settle`: ended off-clock events can become closed sessions automatically. Therefore coverage measures the ledger, not verified attendance.
- `decisions:mac-capture-is-a-thin-client`: Rust owns facts, grammar, previews, and writes; Swift presents them.
- `decisions:idle-capture-shows-ledger-agenda`: cached same-day facts, stale markers, and fixed-eye-line fitting remain constraints. Adding repair actions to the idle agenda expands its existing interaction scope and warrants an explicit follow-on decision.
- `decisions:idle-capture-mirrors-walk-attention`: independent refresh work must not delay the agenda. A whole-vault Stats fetch should not be added to the capture hot path.

## 3. Adjustments to the requested requirements

| Original intent | Recommended adjustment | Reason |
| --- | --- | --- |
| Increase tracked time / decrease untracked time. | Optimize accurate coverage and lower recording friction, while keeping Worked and intentional off-clock time distinct. | Avoid rewarding inflated timers or discouraging breaks. |
| Track everything between the first and last Pomodoro. | Specify first **start** through last **end**, based on valid elapsed sessions from both clocks. Future plans do not establish boundaries. | “First and last” is otherwise ambiguous. |
| Visualize it throughout the day. | Show settled gaps plus a clearly separate live tail, and mark open-session projections as provisional. | The final boundary is unknowable during the day. |
| Show it in all four surfaces. | Share semantics, labels, and visual grammar; give each surface a different density. | Four copies of a large dashboard would crowd daily work. |
| Add an excellent glossary term. | Publish **Untracked Time**, with “ledger gap” and “time gap” as search aliases, once the behavior exists. | Clear terminology is more useful than a poetic name such as “drift,” “leakage,” or “lost time.” |
| Implement any objectively useful additions. | Include safe gap recording, correction links, and data-quality handling in the first useful release; defer passive surveillance, automatic categorization, and unsolicited reminders. | No feature is useful independent of its cost. This turn’s deliverable is research, so production implementation should follow the selected design. |

These changes preserve the core request. The main restriction is that **Untracked Time is absence of a session record, not evidence of inactivity, distraction, or wasted time**.

## 4. Exact metric semantics

### 4.1 Settled daily coverage

Normalize valid closed sessions into half-open intervals `[start, end)`. A session ending exactly when another starts has no overlap and no gap. Include on-clock and off-clock rows, including legacy bare closed timed rows under their existing interpretation. Use range endpoints, regardless of whether `[t::]` or `[off::]` credit differs from the range duration.

For a calendar day D, collect intervals that intersect it, including carry-in from the previous note, and clip them to D. Let their sorted, merged union be C. If C is empty, the day’s measure is unavailable.

For nonempty C:

```text
span_start       = earliest start in C
span_end         = latest end in C
span_minutes     = span_end - span_start
recorded_minutes = measure(C)
untracked_minutes = span_minutes - recorded_minutes
Time coverage     = recorded_minutes / span_minutes
Gaps              = [span_start, span_end) minus C
```

Call the numerator **Recorded time** in the UI and explain it as unique occupied ledger minutes. It is not Stats Total. Use integer minute arithmetic; format ratios at the end, for example integer basis points in the report. Do not round each gap to five minutes or discard short gaps. A display threshold may collapse tiny rows without changing the total.

Sorting and merging costs O(n log n), followed by a linear gap pass. The aggregate remains exact even if the UI limits the number of displayed gaps. Do not use source-file ordering as chronology.

The daily identity is the vault’s canonical note date and the existing local civil clock. Current ledger ranges do not encode a historical timezone or UTC offset, so this is **ledger wall-clock coverage**, not exact physical elapsed time across daylight-saving changes. State this limitation. Do not silently invent an offset from the viewing machine. An eventual precise-timestamp upgrade would be a distinct ledger-contract change.

### 4.2 A worked example

| Interval | Meaning | Occupied minutes |
| --- | --- | ---: |
| 09:00–09:50 | Worked | 50 |
| 09:50–10:00 | Gap | 0 |
| 10:00–10:30 | Off-clock | 30 |
| 10:30–11:20 | Worked | 50 |
| 11:20–11:40 | Gap | 0 |
| 11:40–12:20 | Worked | 40 |

The settled span is 200 minutes; recorded occupancy is 170 minutes; Untracked Time is 30 minutes; Time coverage is 85%. At 12:38, show **“30m untracked · +18m since last session.”** The additional 18 minutes is outside the settled denominator. If another session starts at 12:38, that gap enters the live projection, and becomes settled history when the later session closes. If no later session happens, historical Untracked Time stays 30 minutes.

For overlapping sessions 09:00–10:00 and 09:30–10:30, coverage is 90/90 = 100%, while Stats Total can remain 120 credited minutes. Do not rewrite Stats Total to make the numbers agree.

### 4.3 Live state is a projection, not a new ledger writer

The engine should return two explicit views: `settled`, computed from closed intervals, and `live`, computed against the current clock with a state describing what is known. Suggested states:

| Situation | Presentation and counting |
| --- | --- |
| No elapsed session today | “Coverage starts with your first session.” No zero score and no growing timer from midnight. |
| A future open timed row | Planned. It occupies no elapsed time and does not start the day. |
| Exactly one current timed row, start ≤ now < scheduled end | Show elapsed occupancy to now as provisional. Future minutes do not count. Any gap before it is provisional until the row closes. |
| No running session after a closed one | Show the settled total and the separate live tail since the last recorded end. |
| Current row is past its scheduled end | Show “Session needs closing” and the overdue duration. Do not confidently classify the overrun as either work or a gap. Keep settled totals visible; withhold a single live coverage percentage until resolved. |
| Multiple open timed rows | Show an ambiguity diagnostic and correction links. Do not choose one arbitrarily. |
| Refresh failed or date changed | Freeze/mark the same-day snapshot stale, or remove a wrong-day snapshot. Never keep an apparently live number advancing from invalid state. |

A provisional started row is still only a ledger claim, not proof of human activity. The expiry/overrun treatment prevents a forgotten open session from creating a convincing 100%-covered day. It also avoids the opposite error of declaring a person untracked merely because their planned timer duration expired while they were still working.

A user may **hide the live tail for today**. This is display state, date-scoped and automatically cleared by the next session; it changes no historical total or denominator. A dismissible tail is sufficient for the first release. An authored “finish day” boundary would introduce another source of truth and is unnecessary for the requested first-to-last metric.

### 4.4 Overnight, invalid, and sparse data

- Overnight ranges normalize into the next date, then split at the canonical day boundary for coverage. Read at least the neighboring daily file needed for carry-in; period reports need a one-day boundary halo. Reconcile overlapping carry-in and same-day records once. Existing credited Stats totals may remain attached to their owning note: coverage and credit must not be silently substituted for one another.
- This civil-day rule can count sleep between an early carry-in session and a later session on the same date. That follows the requested first-to-last rule. Show the endpoints so it is explainable. If this is common in actual use, a configurable waking-day or explicit multi-window model deserves a separate decision; do not hide long gaps using an arbitrary cap.
- Equal endpoints represent zero duration, not a 24-hour session. Zero-length rows do not establish an envelope.
- A missing day, missing Pomodoros section, malformed timed row, or unresolved historical open row is not evidence of a fully covered day. Preserve `missing`, `partial`, and `not_tracked` distinctions where applicable.
- For malformed or unresolved intervals capable of changing the result, the headline exact total/ratio should be unavailable with a diagnostic. A valid-subset timeline may remain inspectable as partial; do not call its apparent gaps exact, or even a guaranteed lower bound, because an invalid row may cover them or extend the envelope.
- A single valid closed session has zero interior gaps and 100% coverage within its displayed span. Label the one-session scope and never celebrate it as a perfect day. Empty days have a null ratio.
- For today, clip all occupancy to now. Ignore wholly future closed rows as temporal anomalies. A close can legitimately round a few minutes ahead under existing capture behavior; clipping avoids claiming those minutes before they pass. Surface larger anomalies without silently repairing history.
- Preserve a row’s recorded clock. Renaming tasks or changing an area’s off-clock default cannot rewrite historical coverage classification.
- Closed calendar-created sessions count because they are in the ledger. Raw calendar events, event buffers without an actual session record, canceled plans, task completion timestamps, and keyboard activity do not independently fill gaps.

## 5. Aggregation and longitudinal interpretation

Period Untracked Time is the **sum of the daily gaps**, never the interval between the first session of Monday and the last session of Sunday. Overnight hours between separate days are outside the measurement.

Aggregate Time coverage as `sum(recorded_minutes) / sum(span_minutes)` over eligible days. Do not average daily percentages. A one-hour fully covered day and a nine-hour half-covered day produce 55% coverage, not 75%.

Return the numerator, denominator, number of eligible days, number of unavailable/partial days, and whether today contributes provisional information. Exclude unresolved days from the exact pooled ratio and state the exclusion. A report with no eligible span returns null. Period plots should carry blank or explicit missing markers rather than treating missing days as 0% or 100%.

For the default completed-day trend, exclude today. In the current period display, show today’s **settled** contribution with a “so far” label; keep its live extension separate. This avoids an evening tail appearing as a permanent change to a weekly score.

There are two unrelated meanings of coverage: time occupancy and Stats data availability. Use the complete label **Time coverage** and keep the existing data-quality terminology separate.

Historical reconstruction is useful immediately, but may mostly reveal an earlier logging convention. Show historical values as derived from recorded sessions; do not infer unlogged off-clock activity. For behavior-change comparisons, initially use the first two weeks after adoption as a personal baseline, and compare comparable completed days afterward. This is a proposed evaluation approach, not a scientifically established optimal interval. A new tracking-adoption boundary should affect comparisons, not erase queryable historical gaps.

Worked/Off-clock/Total lens switches and home/type filters must not change the base coverage denominator. Otherwise selecting a type would turn every other recorded activity into a gap. Keep the Coverage view explicitly whole-day and both-clock. Drilldowns can identify neighboring sessions; do not allocate gap minutes to their roots or themes without evidence.

## 6. Visual design for each requested surface

### Daily files: a chronological rail with a repair list

Add a Time coverage band inside the existing Day Strip area of `bob-plan`, after the compact facts and before or adjacent to the existing root/type lanes. It should render in Live Preview and Reading view and remain read-only. Do not write derived gap rows into the Pomodoro ledger or periodically update frontmatter counters.

The header carries **“30m untracked”**, with **“85% time coverage · 09:00–12:20”** below. The chronological rail shows exact gap positions. It has a stable hourly scale while today is visible and a now hairline, with future space visually empty. Discrete endpoint labels prevent readers from confusing a three-hour day and a twelve-hour day. On narrow screens, retain the numeric summary and an accessible gap list rather than packing illegible ticks together.

Expand to a chronological list of gaps containing start/end, duration, neighboring sessions, and **Record…**. Show the largest gap as a secondary detail, not as another large KPI. Link recorded segments back to their source row; expose malformed and overlapping records through the same inspector.

Do not pretend this rail decomposes the existing Worked-credit bars: their widths can differ because of credit adjustments and overlaps. A tooltip can say “Unique minutes covered by session ranges.”

### Period notes: coverage at the child-period scale

Add a compact coverage band alongside the existing Stats Strip and a coverage column/detail in the period’s parts table. Use one small stacked bar per child: recorded occupancy plus dotted untracked remainder, with the pooled ratio and absolute gap total above. On weeks, these are daily bars; on quarters and years, aggregate the actual child periods defined by Bob’s ISO hierarchy. Keep all-time views aggregated and fetch day details only on drilldown.

A normalized bar compares proportions, so its hover/focus detail must show the span and absolute minutes. This prevents a short day’s full bar from appearing equivalent to a long day. The user can click a child to open its note. Missing children are blank with an explanation. Current children use an outline/provisional annotation. The root and type charts retain their existing meanings and controls.

### Stats Dash: a Coverage view with an explanation path

Add Untracked Time and Time coverage as a coherent view, not another clock lens. Its main chart toggles between absolute gap minutes and ratio. A selected day reveals the chronological rail and repair list. Show a light rolling reference over completed days and keep today visually distinct; do not compare “so far” against a completed-day median as if the difference were a result.

The accompanying facts should be sparse: total untracked minutes, pooled coverage with its denominator, measured days, and largest gap for the selected day. A period can expose typical gap minutes on measured days. Avoid a dense second dashboard full of gap counts, percentile ranks, badges, and targets.

### Capture panel: a glance below Today, with minimal vertical cost

Add a compact two-line band beneath the existing Today/intention summary, above Now/Next content. Example: **“30m untracked · +18m since 12:20”**, with a slim composition or timeline rail beneath. When a session is running, replace the tail copy with its live/provisional state. The existing Now countdown and walk marks keep their jobs.

Do not merge this measure with the existing calendar “free time” rail. Calendar free time asks whether a scheduled event occupies the future; Untracked Time asks what the ledger recorded in the past. A shared visual frame can be considered later, but the lanes and legends must remain distinct.

Under space pressure, retain one short textual summary and fold the rail and repair action before removing current-session detail. The editor’s eye line must not move. An older Bob response without `time_coverage` omits the band. An error should not replace the agenda with a spinner or a zero.

An action on a gap opens a draft or inspector; it never silently commits a record. Clicking Start uses Bob’s returned start action and affects only the current moment. Typing capture input removes the idle band with the other idle content, preserving the familiar interaction.

### One visual grammar, with accessible redundancy

Use the existing subdued material and typography. Recorded work uses a calm solid fill; Off-clock keeps its established dashed outline. Untracked intervals use fine **dots**, paired with a text label. Avoid reusing the diagonal hatch already used for unattributed or untyped time. The live tail uses the same dots with a warm outline and explicit “since” wording. Reserve warning treatment for invalid/stale data, not merely a long gap.

Give tiny gaps larger invisible hit targets without exaggerating their drawn width. All details must be reachable through keyboard focus and a chronological text list; screen readers should announce intervals, duration, status, and available action. Color alone carries no distinction. Use tabular numerals and minute-level updates, with no pulsing shame counter or per-second animation. Check both themes, narrow widths, high contrast, zoom, and reduced motion.

## 7. Useful additions worth implementing

| Addition | Recommendation |
| --- | --- |
| Record a selected gap | Include. Prefill its exact interval, let Bryan choose the activity and resolve its existing clock policy, preview the result, then use Bob’s transaction engine. A subset may be recorded; the remaining gap stays visible. |
| Fast access to existing past-session capture | Include immediately. Today’s gap picker already supports this path; ask Bob for the canonical action rather than constructing grammar in Swift or JavaScript. |
| Exact arbitrary-minute and past-day repair | Include as a deliberate backend extension. The current numbered past-segment path is today-oriented and uses block sizing. Do not claim it can already record every seven-minute historical gap. Reuse its overlap/transaction machinery and add the needed date, bounds, and source-revision contract. |
| Intentional break recording | Include through existing off-clock semantics. A label such as BREAK alone does not currently make an unlinked session off-clock. Reuse an appropriate linked off-clock activity; if a taskless break action is desired, explicitly design its writer rule rather than silently changing clock inference. |
| Inspect and fix questionable records | Include. Open stale timers, overlaps, malformed ranges, and credit/span differences from the affected timeline. Never auto-trim them to improve coverage. |
| Hide today’s live tail | Include as reversible presentation state. It changes no metric. |
| Optional gap reminder | Defer. Consider one quiet, user-enabled reminder after evidence shows it helps; no default repeated notifications or alerts during an overdue ambiguous session. |
| “What usually happens in this gap?” suggestions | Defer. The data does not establish an activity. A recent activity picker is useful; an asserted inferred activity is misleading. |
| Automatic break/meeting/gap creation | Reject as a default. It makes the score better by inventing records. Existing explicit calendar settlement remains the existing ledger policy. |
| OS/browser/app activity surveillance | Exclude from the first implementation. It adds permissions, storage, privacy, and inference costs, and still misses offline work and breaks. |
| Gap streaks, zero-gap rewards, mandatory end-of-day reconciliation | Exclude. They add pressure and recording chores beyond the actual goal. |

Toggl’s Timeline provides a useful interaction precedent: activity traces can help people fill gaps in time entries. Borrow the inspect-and-record flow without requiring computer surveillance. ActivityWatch’s heartbeat model is useful for continuous sensor observations, but ledger gaps are already derivable from Bob’s stored intervals; an additional heartbeat daemon is unnecessary here. [Toggl Timeline](https://support.toggl.com/en-us/article/the-timeline-feature-1txzwm1/), [ActivityWatch data model](https://docs.activitywatch.net/en/latest/buckets-and-events.html)

The gap-recording mutation must revalidate the exact source snapshot at submission. A numbered `~2` selector is not durable identity: a new session can renumber it. Carry an expected note digest and absolute interval/source refs, recompute under the existing writer lock, and refuse with refreshed preview if the intended gap changed. Revalidate adjacent-day occupancy too for a cross-midnight repair. Preserve all-or-nothing behavior and the project’s existing recovery mechanism; support immediate undo/revert of the explicit write.

## 8. Recommended implementation architecture

Keep the new domain logic in bob-cli as a pure interval module, tentatively `src/native/time_coverage.rs`. It should accept normalized session facts, day/window policy, data diagnostics, and an injected clock. It should return the same facts to Stats, period reports, and the capture agenda. No browser, Swift, or Obsidian code should independently decide which intervals count.

Use the existing scanner but extend the shared input representation to retain open rows and parse failures. `stats/index.rs` currently drops open rows when building `closed_pomodoros`, so changing only `stats/metrics.rs` cannot supply a correct live state. Extract/reuse the validated range primitive from existing timeline/overlap logic; do not copy another slightly different midnight parser into a fourth place.

The existing past-session `Timeline` is valuable but is not itself the new metric: it includes head/tail selection, treats open rows as walls, and clips its world to today. Preserve that writer behavior while sharing the lower-level interval code and conformance vectors.

Proposed report shape, illustrative rather than a finalized schema:

```json
{
  "time_coverage": {
    "version": 1,
    "day": "2026-11-29",
    "as_of": "2026-11-29T12:38:00-05:00",
    "basis": "ledger_wall_clock",
    "source_revision": "opaque",
    "quality": "ok",
    "settled": {
      "start_minute": 540,
      "end_minute": 740,
      "span_minutes": 200,
      "recorded_minutes": 170,
      "gap_minutes": 30,
      "ratio_basis_points": 8500,
      "gap_count": 2
    },
    "live": {
      "state": "tail",
      "provisional": true,
      "tail_start_minute": 740,
      "tail_minutes": 18
    },
    "gaps": [
      {"start_minute": 590, "end_minute": 600, "minutes": 10},
      {"start_minute": 680, "end_minute": 700, "minutes": 20}
    ],
    "warnings": []
  }
}
```

`as_of` is the evaluation clock, not proof that the historical ledger ranges carried offsets. The real schema also needs source locators for inspect/repair, explicit unavailable reasons, aggregate eligibility counts, display strings, and bounded detail pagination. Avoid constructing a JSON fingerprint from the incrementing display clock: source revision should identify the data/policy snapshot.

- **Stats:** add a domain metric kind or equivalent evaluator for `untracked` and `time_coverage`, with `num`/`den` for ratios. Do not use a formula over Worked/Total. Add optional timeline detail to the report; do not make all-time JSON ship every gap by default.
- **Periods:** carry the same additive metrics into the existing period summary/parts contract. Sum already-partitioned daily coverage values; preserve ISO week/quarter/year boundaries.
- **Capture:** add an optional `time_coverage` block to `capture-pomodoros --tasks`. Compute it from the daily ledger and necessary neighbor, independently of the response’s open-only entry filter. Do not require a whole-vault Stats pass just to show the band.
- **Obsidian:** extend the existing Stats fetch/cache service and Day/Period Strip renderers. Keep changed source fragments under the repository’s size limit, rebuild generated `main.js`, and deploy through `bob plugins sync` when production implementation is ready.
- **Mac:** decode the optional block with tolerant older-server behavior, render it through CaptureCore presentation/fit models, and use the existing agenda store lifecycle. Preserve ordinary capture submission and error retention.

For live updates, begin with a lightweight Bob refresh at minute boundaries **only while a live coverage surface is visible**, with single-flight coalescing and ordinary file/config invalidation. Refresh immediately on show, successful capture, wake, clock change, and day rollover. Period/history reports do not need minute polling. A full Stats vault scan every minute is not justified; use the lightweight daily path for the live band and invalidate the normal Stats cache on actual source changes.

Local ticking is a possible measured optimization later, but only from an engine-supplied projection and expiry boundary. The client must not independently infer running/overdue state or continue a stale projection through sleep. No new daemon, durable gap log, or per-minute note write is needed.

Keep JSON additions optional and retain schema-1 compatibility where the existing contract allows additive fields. Do not add an `untracked` clock value, remove the existing hidden alias, or introduce `bob capture <subcommand>`; capture’s free-text argument makes that structure inappropriate. If a public repair command is chosen, follow `cli_rules.md` for grouping, help, short options, and completion.

## 9. Verification and rollout criteria

The high-value tests are the accounting invariants and cross-surface agreement, not snapshots of every decorative detail.

1. Union tests: adjacency, duplicates, nesting, triple overlaps, reordered rows, and multiple clocks. `recorded + gaps = span`, all nonnegative, ratio bounded by 0–100%, and segmentation invariant to splitting a session at an adjacent endpoint.
2. Scope tests: no rows, placeholders only, one session, future planned rows, future closed rows, bare legacy closed rows, zero-length and malformed ranges, missing sections, missing notes, and stale open history.
3. Live tests: injected `BOB_NOW`, before start, exactly at start/end, running, overrun, no running session, multiple open rows, clock moving backward, sleep/wake, and date rollover. Increasing now in a tail changes only the provisional tail until new evidence arrives.
4. Midnight tests: carry-in, carry-out, overlap between neighboring notes, interval crossing the report boundary, ISO week-year rollover, and explicit civil-clock behavior on daylight-saving dates.
5. Credit tests: `[t:: 25m]` on a 30-minute interval covers 30 ledger minutes; overlapping 60-minute sessions cover their union while existing credit totals remain unchanged.
6. Aggregation tests: pooled ratios, omitted invalid denominators with visible counts, today excluded from completed-day comparisons, and all-time detail bounded in size.
7. Mutation tests: exact seven-minute gap, partial fill, clock-policy choice, expired revision, renumbered selector, concurrent capture, neighbor-day collision, refusal without writes, and undo/revert. Opening an inspector or starting now must never fill earlier gaps.
8. Shared vectors: Rust report fixtures consumed by plugin and Swift tests, including older JSON with no coverage block. On the same day and `as_of`, all surfaces display the same settled total and state.
9. Presentation checks: light/dark, keyboard and VoiceOver/screen-reader text, small widths, zoom, long labels, many small gaps, stale data, missing states, and fixed capture eye line under fold pressure.

Use existing repository checks when implementing: bob-cli’s normal formatting/check suite, bob-plugins build/test/validation and sync, and the Mac repository’s portable and macOS compilation/test gates. Changes to macOS UI targets require actual macOS verification and an exact-SHA green CI run; portable checks alone do not type-check those targets. This research did not change or test production Rust, plugin, or Swift code. An independent Python interval model verified the worked examples and 10,000 deterministic randomized cases for union bounds, duplicate/order invariance, adjacent splitting, and gap-sum conservation; this checks the proposed arithmetic, not Bob’s implementation.

A sensible first release includes the correct engine, all four requested displays, safe navigation into the existing today repair path, and the precise repair capability needed for arbitrary historical gaps. Keep optional reminders and passive observation outside that release. Evaluate whether recording omissions decline without increasing correction effort or unwanted pressure. A personal comparison over a few weeks is informative, not a causal experiment.

## 10. Proposed glossary entry

**Untracked Time**

*Aliases: ledger gap, time gap.*

Time inside a day’s recorded span that no Pomodoro interval covers. The span runs from the first session’s start to the last session’s end; both Worked and Off-Clock Pomodoros cover time, and overlapping sessions cover each minute once. Untracked Time is derived from the ledger’s ranges, not stored as sessions or subtracted from credited Worked minutes. It means the ledger does not say what happened, not that the time was idle or wasted. While today is in progress, Bob shows a separate provisional tail since the latest session and marks open-session estimates as provisional. Time coverage is the recorded share of the same span. A day with no measurable span has no coverage score. Not an Off-Clock Pomodoro, an unnamed or unattributed session, planned future time, or time before the first and after the last recorded session.

Publish this entry only with the selected implementation; until then it is a proposed definition in this report. Link the actual memory entry to Pomodoro, Off-Clock Pomodoro, Day Strip, Stats Strip, Stats Dash, and Capture Panel through the memory-writing workflow. The user explicitly requested the new term. Keep older off-clock aliases working and explain the distinction rather than renaming existing command behavior.

## 11. Evidence and limits

Primary external research is cited beside the claims it supports. The specific interface, metric boundaries, styling, and rollout are my design recommendations, not conclusions proved by those papers. Product documentation supplies interaction precedents, not effectiveness evidence. I did not inspect the user’s personal ledger distribution, measure real Mac latency, or run a user study; gap frequency, late-night usage, and desired reminder timing remain empirical questions.

Checkable repository evidence at the inspected commits:

| Source | What was verified |
| --- | --- |
| [bob-cli: docs/stats.md](https://github.com/bobs-org/bob-cli/blob/4757d5084eaed3845e1986939c58c34f35203364/docs/stats.md) | Read-only metric engine, clock lenses, credit totals, historical adoption/data quality. |
| [bob-cli: stats/index.rs](https://github.com/bobs-org/bob-cli/blob/4757d5084eaed3845e1986939c58c34f35203364/src/native/stats/index.rs#L671) | Closed-only input extraction, separate range/recorded minutes, legacy internal `untracked` boolean. |
| [bob-cli: stats/homes.rs](https://github.com/bobs-org/bob-cli/blob/4757d5084eaed3845e1986939c58c34f35203364/src/native/stats/homes.rs#L900) | Half-open interval normalization and cross-note overlap machinery. |
| [bob-cli: capture_pomodoros.rs](https://github.com/bobs-org/bob-cli/blob/4757d5084eaed3845e1986939c58c34f35203364/src/native/capture_pomodoros.rs#L906) | Column-0 ledger scanning, line/digest refs, unique timed-open current selection. |
| [bob-cli: pomodoro_timeline.rs](https://github.com/bobs-org/bob-cli/blob/4757d5084eaed3845e1986939c58c34f35203364/src/native/capture/pomodoro_timeline.rs) | Existing gap/head/tail selection engine and today-bounded writer semantics. |
| [bob-cli: docs/capture.md](https://github.com/bobs-org/bob-cli/blob/4757d5084eaed3845e1986939c58c34f35203364/docs/capture.md#L6088) | Existing past-segment correction syntax, rounding and overlap limitations. |
| [bob-cli: stats/report.rs](https://github.com/bobs-org/bob-cli/blob/4757d5084eaed3845e1986939c58c34f35203364/src/native/stats/report.rs), [stats/value.rs](https://github.com/bobs-org/bob-cli/blob/4757d5084eaed3845e1986939c58c34f35203364/src/native/stats/value.rs) | Additive report fields, quality, ratio numerator/denominator, provisional values. |
| [bob-cli: periods/charts.rs](https://github.com/bobs-org/bob-cli/blob/4757d5084eaed3845e1986939c58c34f35203364/src/native/periods/charts.rs) | Backend-owned chart grouping and unattributed/type categories. |
| [bob-plugins: Day Strip host](https://github.com/bobs-org/bob-plugins/blob/7276afb2f276ed67fc4eab824249611efa7586af/plugins/bob-ledger-tools/src/239-plugin-day-strip-plan-host.js), [Period Strip model](https://github.com/bobs-org/bob-plugins/blob/7276afb2f276ed67fc4eab824249611efa7586af/plugins/bob-ledger-tools/src/239-plugin-period-strip-model.js) | Existing daily mount and five-fact period presentation. |
| [bob-plugins: Stats cache](https://github.com/bobs-org/bob-plugins/blob/7276afb2f276ed67fc4eab824249611efa7586af/plugins/bob-ledger-tools/src/236-plugin-stats-cache.js) | Existing cache, generation invalidation, and single-flight queue. |
| [bob-mac-capture: idle agenda](https://github.com/bobs-org/bob-mac-capture/blob/cce38f8f06f86a2bb72fe11ea4ff86391ee67a54/docs/idle-agenda.md), [agenda models](https://github.com/bobs-org/bob-mac-capture/blob/cce38f8f06f86a2bb72fe11ea4ff86391ee67a54/Sources/CaptureCore/CaptureAgendaModels.swift) | Existing composition, off-clock treatment, thin-client optional fields, calendar rail, refresh/fold rules. |
| [bob-mac-capture: boundary refresh](https://github.com/bobs-org/bob-mac-capture/blob/cce38f8f06f86a2bb72fe11ea4ff86391ee67a54/Sources/CaptureCore/CaptureAgendaBoundaryRefresh.swift) | Existing one-shot boundary scheduling that can incorporate coverage validity boundaries. |

The source checkout documentation and generated screenshots can lag individual recent UI changes. This recommendation relies on the semantic contracts and inspected implementation points, not on assuming every pixel in the existing screenshot is current.

## 12. Recommended solution

Implement **Untracked Time + Time coverage** as one Rust-owned, read-only interval calculation over both recorded clocks. Preserve first-start to last-end historical scope, expose a separate live tail, and make stale/ambiguous sessions visibly uncertain. Carry those same facts into a restrained daily timeline, child-period coverage bars, a Stats Coverage view, and a compact empty-capture band. Pair the display with safe, exact gap recording and easy correction of bad session data.

Keep the feature about knowing where the day went. Count intentional breaks as recorded off-clock time, preserve the existing Worked signal, and avoid automatic gap filling or a zero-gap target. This approach directly serves the user’s goal while remaining explainable, compatible with Bob’s architecture, and useful in the middle of the day.
