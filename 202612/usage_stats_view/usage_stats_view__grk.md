# Usage view for Statistics: what to chart, and what to leave alone

> **Research query:** What is the best way to implement `^usage-stats-view` in `~/bob/sase.md` so the feature is intuitive, reliable, and beautiful? Is the plan a good idea, or would a different approach serve better? Critique the plan, call out justified requirement changes, and recommend a solution.

![Telemetry series and the latest window snapshot feed different parts of Usage](usage_stats_view_sources.png)

## Bottom line

**Build the view. Chart output-token burn. Show current allowance beside it. Drill into one provider only far enough to see disagreeing windows and token composition.**

The task is a good idea, and it is unblocked. `^stats-fuzzy-views` closed on 2026-12-18, and the picker already assigns digits `1`–`9`, leaving `0` free (`statistics_view_picker_model.py`, `STATISTICS_VIEW_DIGIT_MAP`). `sase stats` already has the right shape for a second view: one loader shared by the Admin Center pane and the CLI, with no stubs (`parser_stats.py` says bare `sase stats` lists implemented views only).

The one-line plan does not say which "usage" to draw. Three different usages already exist, and only one of them is a time series:

| Surface today | Question it answers | History? |
| --- | --- | --- |
| Statistics → Providers | Which provider, model, and effort ran, and how often those runs succeeded | Run counts over the selected range. No tokens. |
| Providers · Usage (`u`, `sase usage`) | How full is each allowance window right now | Latest observation only. The docs say so: details "are current state, not a history of every sample." |
| Perf, provider grouping | Was that provider slow, and what did its counters total | Range totals of `sase_llm_*_tokens_total`. No trend, and the tokens sit inside a latency table. |

A trend over the Statistics range has to come from telemetry counters. A quota curve does not have a corpus yet. Drawing one would invent history. `decisions:corpus-before-mechanism` is the reason to wait: keep the sampler out of this task, and add it only after retained points exist.

Live check on this machine, telemetry enabled, allowance collection enabled, range ending the morning of 2026-12-18. Allowance figures are the latest snapshot. Token and call figures are the last seven elapsed days from `telemetry_query_range` (`kind=counter`, `aggregation=sum`), resolution `mixed`.

| Provider | Allowance, as % left | Output tokens | Calls |
| --- | --- | ---: | ---: |
| agy | Gemini weekly about 79% left (21% used). Four windows; the 3p windows report an unknown reset. | 7.2M | 85 |
| claude | All-models weekly **0% left**. Fable weekly (`weekly:claude-fable-5`) about **89% left**. | 24.1M | 387 |
| codex | Weekly about 66% left. | none recorded | 203 |
| grok | Included weekly about 99% left. | 4.9M | 94 |
| muse | Weekly about 85% left. Session about 98% left. | 3.7M | 107 |

That table is the product. Claude did the most output and its general weekly window is exhausted, while Fable still has room. Grok's allowance is almost untouched. Codex did hundreds of calls and reported no tokens. An overview that shows only one of those columns lies. An overview that averages Claude's two weeklies into "about half left" also lies. The glossary term Usage Window forbids merging windows: their percentages are independent.

<div id="figure-sources">

```mermaid
---
title: "Which store may feed the Usage view?"
accTitle: "Usage view data sources"
accDescr: "Telemetry series feed the overview sparkline and call count. The latest window snapshot feeds the meter. Drilldown adds input and cache totals plus every window."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 200
---
flowchart TB
  subgraph TEL["Telemetry counters"]
    direction LR
    OUT["`**Output tokens**<br/>Time series`"]
    CALLS["`**Invocations**<br/>Time series`"]
    COMP["`**Input, cache**<br/>Range totals`"]
  end
  WIN["`**Latest percents**<br/>Window snapshot`"]
  ROW["`**Overview row**<br/>Sparkline and meter`"]
  DRILL["`**Drilldown**<br/>Composition and windows`"]
  OUT ==> ROW
  CALLS --> ROW
  WIN --> ROW
  COMP --> DRILL
  WIN --> DRILL
  ROW -->|"Enter"| DRILL
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class OUT,CALLS,COMP,WIN focus
  class ROW,DRILL outcome
  style TEL fill:none,stroke:#3B78C2
```

</div>

The figure above is the routing rule. Solid arrows feed the view. Output tokens are the shared sparkline. Invocations are the call count, which is what keeps Codex visible. The latest window snapshot feeds the meter, and Enter opens composition plus every window. Input and cache-read totals stay off the overview because they are a different magnitude (Claude recorded about 50K uncached input and about 3.9B cache-read tokens in the same week).

Rendered with Mermaid CLI 12.0.0. Measured size 842.7 × 555.9 px, fit 77.5%.

## What the task asks

From `~/bob/sase.md`, task `^usage-stats-view` (`sase__usage-stats-view`), created 2026-12-17, in progress, depending on `^stats-fuzzy-views`:

- Add a Usage view to the Statistics sub-tab.
- Add `sase stats usage`, sharing the tab's logic.
- Support drilling into one provider, and drop drilldown if no detail is actually useful.
- Give an overview of the usage trend for enabled providers, with a graph over the specified time range.

The dependency's research note (`ref/chat/statistics_fuzzy_view_selector`) reserved empty-query digit `0` and the keywords quota, limits, windows, depletion, and burn for this view. Those keywords describe allowance. The task's "trend over the specified time range" describes a series. Both belong on the screen. They are not the same series.

## Critique

The destination is right: a Statistics view, plus a CLI twin, now that the picker can hold a tenth entry without a tab strip. The fuzzy-view work already rejected stuffing `10 Usage` into `PanelTabStrip`.

The plan is too thin in four places.

**"Usage" is already a crowded word.** Macros has a grouping whose id is `usage`. Providers' description says "usage". Footprint is a usage census. A picker probe against the live catalog plus a hypothetical Usage spec ranked the query `usage` as Usage, then Macros, Providers, and Footprint. The query `limits` ranked Runners first, because Runners' keywords already include `limits`. The query `quota` ranked only Usage. The view needs a precise title sentence, or the picker and the legend will fight the neighboring views.

**A trend of allowance percents has nothing honest to plot.** `usage_windows_report()` projects the current cache. Each window is one `used_percent`, one freshness, one reset. There is no sample log. Claude's weekly window being at 0% left this morning does not say when it filled. Building a depletion chart first would either be empty or would store a new series as a side effect of opening a tab. That second path is the mechanism-before-corpus mistake.

**The useful drilldown is narrow, and it is real.** It is justified. Claude's two weeklies disagree by almost the whole scale (0% left versus 89% left). Agy has four windows, and two of them have `reset_state=unknown`, so a green "100% left" on those rows would be a costume. Codex has a healthy weekly meter and 203 calls and zero token counters, which matches the provider docs: Codex does not emit `usage.json`. Grok's meter says 99% left while the output series shows several million tokens. None of that fits in one overview number. It does fit in one provider page: composition, every window, and the call series. It does not need model-level tokens, project-level tokens, or a copy of the Providers table.

**The global project chip will lie if Usage ignores it quietly.** Token counters are labeled only by `provider` (`telemetry/metrics.py`: `sase_llm_input_tokens_total`, `sase_llm_output_tokens_total`, `sase_llm_cache_read_tokens_total`). Perf already keeps the project chip visible and adds "not applied" for the same reason. Usage should do that too.

I would not fold this into Providers. That view is a provider × model × effort run table (`statistics_pane_views.py`, `_providers_renderable`). A shared-scale trend does not fit in a column, and mixing "which model ran" with "how full is the weekly window" makes both harder to read. I would not retarget Providers · Usage either. That modal is a cache browser with a refresh action. Statistics is a range report and must not probe on paint. The usage modal's own contract is "never probes on first paint."

## Requirement adjustments

These replace or narrow the task's open points. Each one is a change from a literal reading.

1. **ADJUSTMENT — The graphed trend is output tokens, on a shared scale.** The series is `sase_llm_output_tokens_total` grouped by `provider`. Output is the only token counter that stays in one readable magnitude across these five providers. Uncached input runs from about 50K (Claude) to about 1.5B (Muse) in the same week. Cache read is billions for everyone. Either series on a shared axis flattens the others. Call counts stay on the row as a number, because they are the series Codex can fill.
2. **ADJUSTMENT — Allowance is a current meter, fed by `usage_windows_report()`, never a historical line.** The meter uses the existing remaining-percent wording and attention styles (`provider_usage_format_remaining_text`, the usage modal's attention colors). Alarm colors stay on the meter. The sparkline keeps the provider's categorical color from `sase.telemetry.render.palette.categorical_color`, so a provider does not change hue between Perf and Usage, and a tall bar does not turn red just because the weekly window is full.
3. **ADJUSTMENT — One primary window on the overview, every window in the drilldown, and no averages.** Primary window: among windows whose reset is in the future, prefer `period == weekly`, then the highest `used_percent`. If another weekly differs by 25 or more used-percentage points, show it as a second chip on the same row. Claude therefore shows both weeklies. Agy's overview chip is the Gemini weekly; the 3p windows, whose reset is unknown, appear only in the drilldown and keep the unknown state. They do not paint as a healthy full meter.
4. **ADJUSTMENT — Drilldown is Enter on one provider. It shows composition, all windows, and the call series. It does not show models or projects.** Composition columns: output, uncached input, cache read, cache create, calls. Cache create is not a telemetry counter today, so the cell is "not recorded", not zero. Model and effort remain on Statistics → Providers. Putting them here without per-model tokens would imply they explain the burn.
5. **ADJUSTMENT — The Statistics project filter is visible and marked "not applied", matching Perf.** Do not accept `-p` on `sase stats usage`. A project flag that filtered only a future run-mix section would be a trap. Provider identity is a positional argument, `sase stats usage claude`, so it cannot be confused with `sase stats project -p`.
6. **ADJUSTMENT — Drop `limits` from the picker's keywords.** A probe ranked `limits` as Runners, then Usage. Keep `quota`, `windows`, `depletion`, `burn`, `tokens`, `allowance`. Those five concept queries ranked Usage alone. `usage` itself is not unique; Enter stays required, which is already the picker rule.
7. **ADJUSTMENT — Do not sample allowance history in this task.** A depletion curve is a later feature. Its first change is a bounded append-only sampler in the usage store. The chart waits until that corpus has points. `decisions:corpus-before-mechanism`. `decisions:rust-core-required` puts that sampler in sase-core when it is built. This task adds no core binding: `telemetry_query_range` and `usage_windows_report()` already exist, and the day grid is presentation.
8. **ADJUSTMENT — The view never probes and never scans `usage.json`.** `r` reloads the telemetry store and the usage cache. Refreshing allowances stays on `sase usage refresh` and on Providers · Usage. Scanning run directories would miss Codex anyway, duplicate telemetry for everyone else, and do I/O on the statistics worker that the range query already avoided.
9. **ADJUSTMENT — Zeros and gaps are drawn on a calendar grid, not on whatever points the store returned.** The probe's daily buckets came back at 07:12 because the step was `now - n days`, and Claude's idle day was simply absent (6 points versus Grok's 7). Plotting returned points only would slide providers off a shared axis and hide quiet days. Build the grid from `parse_stats_range` in the SASE timezone. Ranges of 25 hours or less use hourly buckets, the same threshold Projects uses before it shows Pace. Longer ranges use local midnights. Cap the chart at 42 columns; past that, sum into ISO weeks and then months. Sums, unlike Pace, which averages. A missing point inside the grid is zero. Trim leading and trailing columns that are zero for every provider, and keep interior zeros, the way Overview treats run buckets. Footer states the bucket width, the telemetry resolution (`raw`, `5m`, `1h`, or `mixed`), and that the sparkline is output tokens.
10. **ADJUSTMENT — A zero day is a dim `·`, not the bottom sparkline block.** `commit_sparkline` maps zero to `▁`, which is also the lowest positive level's neighbor. On a shared scale that makes a quiet provider look like a short version of a busy one. Usage uses `·` for zero and the eight-level ramp only for positive values. Do not call `commit_sparkline` once per row: it normalizes to that row's own max, which would draw Codex's nothing and Claude's 9.5M peak as the same full block. Pass one maximum, the max output cell on the grid.

## Recommended screen

Append one spec. Digits `1`–`9` stay where they are. Usage takes `0`.

```text
id: usage
label: Usage
glyph: ▲          (cell width 1; measured)
cli_name: usage
keywords: quota, windows, depletion, burn, tokens, allowance
groupings: none
```

Description, full: "Compare output-token burn across enabled providers, with each provider's current allowance." Compact: "Compare token burn and current allowances."

Legend terms:

| Term | Meaning |
| --- | --- |
| Output | Output tokens recorded for that provider in the range. The sparkline is this series. |
| Calls | LLM invocations in the range. Present even when token counters are empty. |
| Left | Remaining allowance on the primary weekly window, from the latest cache, not from the chart. |
| Second window | Shown on the row only when another weekly window differs by 25 or more used points. |
| Not recorded | The provider or counter has no samples. Distinct from a real zero. |
| Resolution | `raw`, `5m`, `1h`, or `mixed`, the tier the telemetry store served. Same words as Perf. |
| Project | The Statistics project filter is not applied. These counters have no project label. |

Wide layout, one row per provider. Order is `configured_providers` from the usage report (alphabetical today: agy, claude, codex, grok, muse), then any telemetry provider that is not in that set, dimmed, with the label "not in the allowance set".

```text
▲ Usage · output tokens · Last 7 days
resolution mixed · calendar days · project filter not applied

Claude   weekly 0% left   Fable 89% left     24.1M out · 387 calls
         ▁▂▃██▂·
Codex    weekly 66% left                     tokens not reported · 203 calls
         ·······
Grok     weekly 99% left                      4.9M out · 94 calls
         ▂▁▂▁▁▃▁
```

The sketch uses Claude's real shape from the probe (a climb through Dec 15, then a quiet day) and invents nothing about the other glyphs beyond "shared scale, `·` for a missing day." The meter text is remaining percent, so Claude's exhausted window reads "0% left" in the attention style the header already uses for `very_low`, and Grok reads "99% left" in the calm style. The sparkline does not inherit that red.

`j` and `k` move the row cursor only while Usage is the active view and the custom-range field is unfocused. Enter and a click open the drilldown. Backspace returns. Statistics does not bind `j`/`k` today (`statistics_pane.py` ships an empty `BINDINGS` list; the documented scroll keys are Ctrl+D and Ctrl+U). Keep these bindings pane-local.

Drilldown, top to bottom:

- A six-row block chart of that provider's output, in the runner-chart family (axis, shared vertical scale, baseline, footer with the first and last bucket). When output is entirely "not recorded", this panel is one sentence: "This provider reports calls and an allowance, and does not report tokens." The call chart then takes the tall slot.
- A short call sparkline under it, dim, on its own scale, labeled "calls". Different unit, so it is not overlaid on the token chart.
- A composition line: output, uncached input, cache read, cache create, calls. Cache create says "not recorded".
- The window table already defined for `sase usage list`: Window, Remaining, Scope, Reset, Age, State. Reuse `sase.llm_provider.usage.presentation` so the CLI and the modal cannot drift. Unknown resets stay unknown.

No `g` grouping. The Group chip stays hidden. The project chip stays, with "not applied".

Empty and off states, each with its own sentence:

- Telemetry disabled: meters render, and the chart says "Token history is off (`telemetry.enabled` is false)."
- Allowance collection disabled: the chart renders, and the meter says "Allowance collection is off."
- No eligible providers and no series: "No enabled providers to report."
- A configured provider with calls and no token series: the row is still there. Codex is the test case.

## CLI

Follow `sase stats project`: same loader, rich by default, `-f` / `--format` with `json|markdown|rich`, `-j` / `--json` as the json shorthand, `-r` / `--range` parsed by `parse_stats_range`. SASE CLI rules (`sase/memory/cli_rules.md`) require excellent help, alphabetical options, a short alias on every public long option, and color where it helps. The option list above is already alphabetical, and each long option has its short alias. There is no `list` child, so bare `sase stats` keeps listing views. It does not grow a default-list delegation.

```text
sase stats usage [-h] [-f {json,markdown,rich}] [-j] [-r RANGE] [PROVIDER]
```

`PROVIDER` is optional and positional. Help says it is a provider key from `sase usage list`, and that `-p` is not accepted. Epilog carries the legend, in the same style as the project command. Rich output is the row layout. Markdown is a table plus a fenced sparkline. JSON is the grid, not a second rendering of the rich text.

JSON sketch:

```json
{
  "range": {"label": "Last 7 days"},
  "resolution": "mixed",
  "series": "output_tokens",
  "grid": ["2026-12-11", "2026-12-12"],
  "project_filter": "not_applied",
  "providers": [
    {
      "provider": "claude",
      "output_tokens": [417000, 2680000],
      "invocations": [11, 60],
      "primary_window": {
        "key": "weekly",
        "remaining_percent": 0,
        "freshness": "fresh"
      },
      "secondary_window": {
        "key": "weekly:claude-fable-5",
        "remaining_percent": 89
      }
    }
  ]
}
```

A drilldown adds `input_tokens`, `cache_read_tokens`, and `cache_creation_tokens: null` with `absent_reason: "not_recorded"`, plus the full `windows` array. Unknown provider: non-zero exit, and the error lists the configured keys. A known provider with no tokens: exit 0.

The loader lives in `sase.stats.usage` and imports neither Textual nor Rich. `load_usage_report(range, provider=None)` is the only entry the pane and `handle_stats_command` call. Sparkline and meter text can be shared from `sase.stats.render`; the pane and the CLI should not each invent a ramp.

Docs that describe the nine views have to grow a tenth row when this ships: `docs/reference/tui/admin-center.md`, the Statistics section of `docs/contribute/telemetry.md`, and the generated `docs/reference/cli/stats.md`. The help modal reads `VIEW_ORDER`, so it picks the new spec up once the registry and the digit map agree.

## Tests that lock the rules

- Grid: a provider with a missing interior day becomes zero while the others keep their timestamps. Leading and trailing all-zero columns drop. The shared maximum is the grid max, so a 9.5M cell is taller than a 1.7M cell in the same column.
- Primary window: Claude yields weekly first and Fable as the second chip. Agy's unknown-reset 3p windows stay off the overview row. No test averages two percents.
- Codex-shaped fixture: invocations present, all three token counters absent, one weekly window. The row renders, the sparkline is `·`, the copy says tokens are not recorded, and the JSON uses null plus `absent_reason` rather than `0` for the missing counters. Real zeros stay `0`.
- Picker: empty query `0` selects Usage. `1` still selects Overview. Query `limits` still offers Runners. Query `quota` offers Usage. Query `usage` offers Usage first and does not auto-accept.
- Paint path: constructing the view does not call `request_usage_windows_refresh` or any probe.
- Project chip text includes "not applied" while a project is selected.
- Telemetry disabled and collection disabled produce the two sentences above, not an exception and not a zero that looks measured.

## What this leaves for later

A depletion curve, once a sampler has retained window samples. Model-level or project-level burn, once a counter label exists; if project labels ever appear on a chart, `decisions:project-labels-never-keys` already says the visible name comes from the display snapshot. Dollar cost, which these subscription windows do not meter. None of those belong in the first Usage view. The first view is the comparison the current stores can already support: who produced the output, who placed the calls, and how much of each weekly window is left right now.
