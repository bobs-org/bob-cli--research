# Usage in SASE Statistics

**Design research for `sase.md#^usage-stats-view` · 18 December 2026 · cdx**

**Build it.** The useful question is *Which allowance came close to running out, when, and what happened next?* A reading of 82% left can conceal a zero just before a reset. A row of agent counts can miss both. Give each allowance its own graph, put exact values beside it, and let Enter explain a dip without losing the time range.

The cost is collecting history. The system already knows how to read allowances, but its cache deliberately replaces older observations. I would ship the recorder first, let it gather real data, and introduce the view and command together. If maintaining bounded local history is out of scope, I would defer the graph. A second current-usage screen adds little.

## What the task means

I read the task and its completed prerequisite `^stats-fuzzy-views` through Bob. The request is a Usage view in Statistics, a shared `sase stats usage` command, a useful graph over the selected range for enabled providers, and provider detail if it earns its place. The prerequisite asks for few keystrokes. It has landed in the checkout I inspected.

**Interpretation and changes to the brief**

| Decision | Why it matters |
| --- | --- |
| Interpret usage as **subscription allowance left**. | This is the meaning of `sase usage`. Statistics → Providers already covers model mix, share of runs, success and runtime. If the actual goal is *which projects account for my tokens?*, extend Providers with metered token coverage instead. These data cannot answer that question. |
| Compare **windows grouped by provider**. | A session, weekly allowance and model-specific budget may all apply to the same request. Adding, averaging, stacking or splicing the most constrained window at each instant invents a quantity. Two 50% readings need not buy comparable work. |
| Define enabled as **eligible for usage collection today**. | Match the existing usage integration. Keep temporarily routing-disabled providers in scope when eligible. Ignore header visibility and low-capacity display preferences. Make explicit provider lookup possible for retained history. |
| Add **machine-local history from rollout**, with 90 days as the proposed initial retention. | No fabricated backfill. “All” means all retained observations. Historic eligibility, cross-machine usage and exact attribution to a login are outside the evidence. |
| Keep **one level of drilldown** on both surfaces. | The overview locates the problem. Detail shows how a low relates to the last reading, reset clock, coverage and scope. No new management actions, forecasts, spend estimates or polling. |

### What is already available

I inspected `sase` at `b672085dd338` and `sase-core` at `8203e7cd424b`. The latter's `crates/sase_core/src/provider_usage/` has no diff from SASE's CI pin `1185cadcd98d`. Source paths below are relative to those checkouts. I also checked the installed CLI help and only the **shape** of `sase usage list -j`, without refreshing providers.

- The cache on this machine showed **five providers and ten independent windows**. Agy had four, split by Gemini and third-party families and by duration. Claude had a product window and a model subset. Codex had one `codex:primary` lasting **seven days**. Grok had one and Muse two. Some durations were null. That rules out hard-coding primary as five hours, assuming every provider has one weekly allowance, or using duration as identity. The roster can change between observations.
- `docs/reference/providers/usage.md`, `src/sase/integrations/usage_windows.py` and `llm_provider/usage/_refresh_eligibility.py` distinguish cache, collection, display and routing. Launch Control → Providers · Usage and `sase usage list` handle current state. `sase usage refresh` requests collection. Statistics can stay read-only even on `r`.
- SASE's `glossary:usage-window` requires independent windows. Rust's `provider_usage/store.rs` stores a last attempt, a map of surviving windows, removal markers and scheduling state. There is no observation series there. Run counts, alias history, token logs and automatic-disable counters are different data. A provider may also reflect activity outside SASE.
- The governing implementation decision is SASE `decisions:rust-core-required`. Shared semantics belong in Rust and the Python layer supplies configuration, presentation and interaction. I found no Bob decision changing this design.

## What I would put on screen

These design mockups use invented values and the mix of windows I observed. I generated the glyphs from numeric fixtures and checked the overview at **73 terminal cells** maximum in a single-width Unicode environment. Actual Textual rendering still needs verification.

```text
Usage    7d    This machine    Dec 11 12:00 – Dec 18 12:00 EST

  Provider Window       Dec 11                Dec 18   Last   Low   Seen
› Agy      Gemini 7d    ████▇▇▇▇▆▆▆▆··▅▅▄▄▄▄▄▃▃▂████    91%   19%  26/28
           Gemini 5h    ▆▅▄▂▆▃▂▇▆▄▃▅··▆▅▅▂█▄▆▅▆▆▅▄▅▃    74%   18%  26/28
           3P 7d        ████▇▇▇▆▆▆▆▆··▅▅▅▄▄▄▄▃▃▃███▇    85%   29%  26/28
           3P 5h        ▇▆▆▅▄▇▆▆▄▃▇▆··▇▆▅▅▄▂▄▆▄▇▆▂×▅    82%    0%  26/28
  Claude   Weekly       ▇▇▇▇▇▆▆▆▅▅▅▄▄▄▄▄▄▄▃▃▃▃▃▂▂▂▂▁    11%   11%  28/28
           Fable 7d     ██████▇▇▇▇▇▇▆▆▆▆▆▆▆▅▅▅▅▅▄▄▄▄    41%   41%  28/28
  Codex    Primary 7d   ▄▄▃▂▂▁███▇▇▆▆▆▆▆▅▅▅▄▄▄▄▃▃▃▃▂    23%    8%  28/28
  Grok     Included 7d  ····················████▇▇▇▆    72%   72%   8/28
  Muse     Weekly       ▆▆▅▅▄▄▃▃▂▂▂▂▁▁█████▇▇▆▆▅▅▄▄▃    32%    8%  28/28
           Session      ▂▂█▅▅▅▆▅▄▆▆▂▆▅▄▅▆▄▅▄▄▃▆×▂▅▅▄    61%    0%  28/28

Lowest % left per 6h   ▁→█ more left   × 0%   · missing   Seen = bins
↑↓ provider    Enter details    t range    c custom    r reload    ? help
```

Look first at **Agy → 3P 5h**. It touched zero while the other three Agy windows still had room. Claude Weekly is low at the end of the range. Grok has only eight populated columns, so its comfortable-looking result has weaker evidence. Each fact is legible without color. No dashboard tiles compete with the graph.

- **Same time and height scale across every row.** Taller means more capacity left. Each column is the lowest remaining percentage actually observed in that interval. `Last` is the final reading **in range**, even if the last cell is blank. `Low` is the range minimum. `Seen` counts populated display intervals, never time online or successful probes. Label the chart **Lowest % left per 6h** at this width. Use the absolute bounds and SASE timezone in the header.
- **Group by provider, align by window.** Stable provider order by canonical name, then broad and longer allowances before scoped or short ones, with key as tie-breaker. Keep a provider together. Never reorder on every refresh. Use compact, unambiguous names derived from existing window metadata. Disambiguate collisions with key or scope. Always expose the full key in detail.
- **Quiet color.** Use the Statistics accent on the selected edge and breadcrumb, existing provider colors on names, a neutral high-contrast ink for the bars and the theme-aware capacity palette on numeric lows. Keep the cursor and labels visible in plain text. Recheck contrast on the actual background since `_usage_indicator_palette.py` was tuned for a badge. Use `×` for an observed zero, a dim `·` for no observation and `—` for a missing number. Preserve `<1%`, exact zero and overage through the existing Rust formatter. A rejected request and a quantitative zero are separate facts.
- **Fit the available body.** Grow the graph to 56 cells before adding a timestamp column. At smaller widths remove Seen first, show it in detail, then shorten the graph to 14 cells for a week. Below that, stack label and numbers above the strip. Keep selected rows visible in the existing scroll area. Shorten labels by display cells, never by bytes. Offer ASCII levels `1…8`, `0` and `.` if block glyphs are unreliable. Markdown should include a numeric table usable without the graph.

This uses the [ONS guidance on small multiples](https://service-manual.ons.gov.uk/data-visualisation/chart-types/small-multiple-charts) for common axes and the [W3C guidance on color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) for redundant cues. [Grafana's null handling](https://grafana.com/docs/grafana/latest/visualizations/panels-visualizations/visualizations/time-series/#connect-null-values) illustrates why leaving gaps visible is an explicit choice.

### Enter should explain a specific low

```text
Usage  ›  Agy    7d    EST                    4 windows    Probe OK now
3P 5h   Claude / GPT     82% last    0% low    26 of 28 bins seen

         Dec 11                Dec 18
Low      ▇▆▆▅▄▇▆▆▄▃▇▆··▇▆▅▅▄▂▄▆▄▇▆▂×▅    Per 6h, lowest left
Last     █▇▇▇▆█▇▇▇▆██··█▇▆▇█▇▇█▇▇█▇█▇    Per 6h, last reading

Dec 18   03:55     0% left     probe     reset due 04:00
         04:05    93% left     probe     first reading after 04:00
         11:55    82% left     probe     reset due 14:00

Other windows                  Last    Low   Lowest seen
  Gemini 7d                     91%    19%   Dec 17 08:05
  Gemini 5h                     74%    18%   Dec 15 22:10
  3P 7d                         85%    29%   Dec 17 11:40

↑↓ window    Backspace providers    t range    r reload    ? help
```

This is the same week and the same first strip. **Low and Last together** show that one six-hour column contained both exhaustion and recovery. The exact rows tell the stronger story. The provider reported zero at 03:55 and 93% at 04:05 on either side of a reported 04:00 boundary. We do not know the exact recovery instant or how long the allowance was exhausted.

Open on the window with the lowest observed remaining value, breaking ties by most recent low then stable key. That's a choice of initial focus, never a provider score. Keep focus by identity when new readings arrive. Show the key, applicability, available duration, last observed time, sample count, source and any overage for that window. Show the low, first observed reading at or after its reported reset when available, and last point, coalescing duplicates. If no relevant reset was reported, say so. If none was observed afterward, say “No later reading in range.” Never infer a reset from an upward jump or synthesize a refill. Preserve vendor rejection separately.

Use the second strip and exact rows in a single focus area. Keep the other windows selectable below. The example abbreviates secondary metadata. For an old date, omit current health from the header. For a range ending now, “Probe OK now” is separate from the age of the last measurement. A passive stream event can be fresh while the probe is failing. Mark stale or reset-passed readings as historical. In a range ending now, flag a stale Last directly in the overview and show its timestamp on focus. For instance, “82%*” with “* last seen 3h ago” prevents a formerly healthy window from appearing ready.

## Interaction and command contract

| Intent | Statistics | CLI |
| --- | --- | --- |
| Open | `#` → `6` → `v` → `0`, or search `usage`, `quota`, `capacity`, `allowance`, `reset` | `sase stats usage` |
| Change time | Existing `t` / `T` and `c` | `sase stats usage -r 24h` |
| Inspect | `↑` / `↓` selects provider, Enter opens it. Arrows then select a window. | `sase stats usage -p agy -r 7d` |
| Return | Backspace restores the provider and scroll position. Keep the range. | Omit `-p` |
| Inspect a past day | `c` then `2026-12-17` | `sase stats usage -p agy -r 2026-12-17 -f markdown` |
| Reload or export | `r` rereads local data. `?` explains definitions and active keys. | `sase stats usage -p agy -p muse -r 30d -j` |

**One deliberate shortcut change.** Append Usage as the tenth view. Preserve 1–9, the `v`, `0` and `'` openers, Last, `[` / `]`, text search, paste and bare Admin Center digits. Assign **0 only in an empty picker**, so both `v0` and `00` work. Today that second zero keeps the picker open. This is tested, so treat it as an intentional behavior change. Fix the hint generator in `statistics_view_picker_modal.py` to say “1–9, 0 jump” instead of computing “1–0” from the first and last items. If preserving the no-op is more important, leave Usage unnumbered and use `v` → `u` → Enter. No global `u` shortcut.

Route the existing remappable `next_row`, `prev_row`, `open_row` and `drill_up` actions by active view. The current defaults include `j` / Down / Ctrl+N and Up / Ctrl+P. Avoid promising `k`, which is Footprint's Keep. Keep all Footprint writes gated there. Show **This machine · all projects** in Usage, disable project, macro and group actions there, and preserve their state on return. The range remains shared. A provider disappearing during detail should produce a named unavailable state with Backspace available, never silently land on another provider.

**CLI surface.** Follow the existing Stats pattern with `-f/--format rich|markdown|json`, `-j/--json`, repeatable `-p/--provider` and `-r/--range`. Here `-p` follows `sase usage list`. Use provider completion, deduplicate exact resolved keys, and render a detail section for every explicitly requested provider. One provider eligible by default still opens the overview. In noninteractive output include each window's detail so nothing requires a cursor. No fetch, refresh, project, window grammar or group-by flags. Reject invalid ranges, unknown provider typos and conflicting formats with exit 2. Empty, sparse, disabled or partially available reports succeed with explicit states. A failed history read that prevents the whole report is exit 1 with an actionable error.

**Enabled and unavailable.** Resolve the default set once off-thread with `eligible_usage_providers()`. A valid eligible provider with no data gets a named row. Existing automatic eligibility requires probe capability, so this definition excludes passive-only plugins. Allow explicit lookup of a registered provider or an exact retained key outside the default set, marked “history only” when ineligible. A supported collector awaiting data, unsupported collection, an auth error and disabled collection each get distinct copy. For a fresh installation say “History starts with the next successful collection. See current allowances in Providers · Usage.” For a past range without data, offer the first retained date and range keys instead. If globally off, show “Usage collection off” and explain whether retained data can still be selected. Explicit lookups never enable collection. Identify historical exceptions in the report and label the default scope “eligible now” even for a past date.

## What the chart can honestly say

Remaining capacity behaves like a **gauge** in [Prometheus terminology](https://prometheus.io/docs/concepts/metric_types/#gauge). It can rise or fall. Subtracting endpoints across resets cannot recover total consumption. The number of probes is also biased by adaptive cadence and passive traffic.

I simulated a deliberately demanding five-hour allowance, declining linearly from full and renewing every five hours. I sampled every five minutes for seven days starting at a renewal. Split those 2,016 readings into 28 six-hour columns. Each column contained a reading at or below 10% left.

| Value drawn per column | Columns showing ≤10% | What the reader sees |
| --- | ---: | --- |
| Mean | 0 of 28 | A comfortable-looking 44–58% band |
| Last | 5 of 28 | A deceptive repeating wave from sampling a five-hour cycle every six hours |
| Minimum | 28 of 28 | Correct warning in every column, but a flat trace |

This deliberately extreme test exposes a failure mode. **The minimum can flatten an entire week.** Label the statistic, keep Last beside it and show both traces in detail. When a display interval exceeds a known window duration, hint “Try 24h for short windows.” With one-hour columns the same simulated lows range from 1.7% to 81.7%. Do not auto-switch metrics by provider or quietly change the selected range.

### Rules for reproducible numbers

1. Use `src/sase/stats/ranges.py` and its default 7d. Relative periods are elapsed time. Calendar inputs are SASE-local, include the final named date, and cap at now. Query by window `observed_at` in `[start, end)`. Keep fractional seconds. Use one clock per request. Use the requested bounds even when the first observation is late. For `all`, replace the epoch sentinel with the earliest retained sample among the selected series and label the effective start. Keep missing prefixes for explicit requests and disclose retention clipping.
2. In Rust, build a bounded common grid independent of terminal width. Suggested base intervals are 10 minutes for 24h, 1 hour for 7d, 4 hours for 30d and 12 hours for 90d. For other spans choose the smallest sensible step of at least five minutes giving at most 192 bins, widening further for very long requests. Anchor at the range start and clip the last bin. Use timestamps for boundaries and timezone offsets on ambiguous labels. When the span fits in a single bin, retain the exact low and last with their times and omit the trend claim. No shifting series to a common “day since reset.”
3. Each bin contains count, lowest remaining observation, last observation and their timestamps, or explicit nulls when empty. Use Rust `remaining_percent` on raw `used_percent`, retaining overage. Largest used wins Low, latest timestamp wins ties. Last is latest by observation time. For the weekly display reduce whole adjacent hours in groups of 3, 6 or 12 for 56, 28 or 14 cells respectively. Use the same reduction for other spans, with a labeled partial tail. Merge by count sum, maximum used and latest point. Recompute Seen for the display resolution. A populated cell can still contain a long gap. Show sample count and longest observed gap including uncovered edges in detail.
4. Scale positive percentages as `ceil(8 × remaining / 100)` on a fixed eight-step ramp. Use distinct zero and absent glyphs. Never interpolate, repeat a reading into future cells, backfill from the latest cache, or equate one sample with a trend. Show a lone observation at its own time with “1 reading”. Exclude observations whose reported reset was already past at observation time from the usable series and count those separately. A reset passing later does not erase a valid point. Keep period boundaries as metadata. Two periods in the same cell can contribute the low and last independently.
5. Return base bins plus exact range summaries and the low's follow-up evidence. Supply a single shared projection for coarser strips to both Rich surfaces. [Textual's Sparkline](https://textual.textualize.io/widgets/sparkline/) supports a numeric reducer and defaults to maximum. That alone does not implement this missing-data and fixed-scale contract. A short Rich `Text` strip fits the current Statistics body and the CLI. Do not reuse Projects' quiet-day averaging.

## Where history should come from

**Write once at the Rust merge boundary.** Probes in `src/sase/llm_provider/usage/refresh_runner.py` and partial Claude events in `_claude_passive.py` converge at `provider_usage_record_observation` in `crates/sase_core_py/src/provider_policy/mod.rs`. The Rust store validates and canonicalizes the observation before taking its lock. It fences stale writers, handles complete and partial inventories, rejects losing windows, and atomically writes the current snapshot. Reuse those decisions.

There is a subtle trap in `crates/sase_core/src/provider_usage/store.rs` around lines 302–362 and 1155–1300. **The write’s `accepted` flag describes the record as a whole.** An error can update the last attempt while leaving old numbers unchanged. A partial event can replace just one window. A new full inventory can retire a key. Sampling every public window after every accepted write would fabricate history.

| Input | Numeric history |
| --- | --- |
| New successful full observation | Record the incoming windows that won the existing merge. |
| Stream updates A, cached B survives | Record A only. B has no new timestamp. |
| Error, auth failure, authoritative empty inventory, retired key, or refresh bookkeeping | No synthetic measurement. Keep old points within retention and distinguish current status. |
| Repeated observation at the same source time | Idempotent upsert. A winning correction replaces that point. The same value at a later genuine observation time is useful evidence. |
| Old account generation, tombstoned or out-of-order loser | No point. No revival from stale state. |

Have `merge_window` report the actual inserted/replaced candidates, including the initial-record path. Stage only normalized winners in memory. After `write_state_unlocked` succeeds and the usage lock is released, commit them in one short, best-effort history transaction. Do not change the public observation result or wait for SQLite while holding the usage lock. Resolve duplicate timestamps by the store's ordering token then receive time, including reversed delivery after unlock. A failed snapshot write produces no history. A crash in between can lose a point. Accept that limited failure mode, rate-limit a sanitized warning and expose known write failures or a cache-newer-than-history discrepancy. Do not promise lossless capture or quietly repair a gap with fabricated samples.

### Storage, privacy and cost

Use a separate, owner-only local SQLite file, proposed `$SASE_HOME/llm_provider_usage_history.sqlite`, beside the current store. Keep the strict, versioned `llm_provider_usage.json` shape unchanged. Expanding that frequently locked JSON file would force normal reads and writes to carry historical data. Daily JSONL would simplify append but move deduplication, interrupted tails, scanning and pruning into another subsystem. A second poller wastes probes and misses short-lived windows. The Rust crate already depends on `rusqlite`. Its Footprint store demonstrates bounded lock waits and read-only opens.

- **Series table.** Use canonical provider, account generation, a private opaque context discriminator, canonical key and normalized applicability. Split incompatible scope or known duration changes. Missing optional duration alone should not fragment a series. Use sanitized display fields. Neither a changing reset timestamp nor a mutable display label is the identity. Preserve Fable alias normalization in `provider_usage/compatibility.rs`. One series can span many renewals. Never merge generations or pick a different window to fill a gap.
- **Identity limit.** Default refresh and passive paths pass `USAGE_REFRESH_CONTEXT_ID = "default"` in `_refresh_model.py`, `_refresh_submit.py` and `_claude_passive.py`. Generation fences catch changes the store knows about. A login change behind the same context may go undetected. Say **this machine** and separate detected segments. Do not claim per-account accounting or start storing login identities. Show the latest in-range segment for a key in the overview with a “+ earlier” marker when needed. Show earlier segments separately in detail with dates, scope and the common axis.
- **Sample table.** Use `(series_id, observed_at)` as clustered primary key, with raw used percent, reported reset and period start if present, source, vendor state and internal ordering evidence. A [WITHOUT ROWID table](https://www.sqlite.org/withoutrowid.html) and [conditional UPSERT](https://www.sqlite.org/lang_upsert.html) suit this narrow key. Store no raw responses, auth material, prompts, diagnostics, model-call records or personal identifiers. Use private directory/file permissions for journals too. Keep internal ids, context and ordering data out of JSON output.
- **Lifecycle.** Respect global and per-provider collection opt-outs, including passive writes. Document the new retention and provide a history-only off switch through the normal config path. Keep at most 90 days queryable, prune in bounded batches during writes and existing maintenance even if collection has stopped, and give the file a disk owner and explicit cleanup path. Add a size backstop, e.g. 128 MiB initially, evicting oldest data and disclosing truncation if passive traffic or plugins outrun the estimate. Track prune boundaries separately from first observed timestamps. Disabling collection must not imply deletion or trigger a destructive cleanup.
- **Failure isolation.** Open read-only without creating an absent DB. Treat missing, busy and corrupt differently. Retry busy only within a small [busy timeout](https://www.sqlite.org/c3ref/busy_timeout.html). Keep a stale report with a timestamp only if its selection still matches. Show a useful error on corruption and never rebuild automatically from the cache. Use short reads and benchmark contention. [SQLite WAL](https://www.sqlite.org/wal.html) can help concurrent local readers but requires a suitable local filesystem and a supported SQLite build. Do not make a journaling change to unrelated stores.

### A sizing check

I created and removed a synthetic SQLite 3.46.1 database for each cadence. Ten series, 90 days without interruption, no passive events, no extra indices. I inserted time-ordered rows in bulk into a `WITHOUT ROWID` table with integer series, six REAL fields (observation time, used, reset, period start, ordering token and receipt time) and two integer source/state codes. The timed query for each series grouped by integer elapsed bucket with count, maximum used and maximum timestamp. Times below are the median of five warm passes after one warm-up pass, covering all ten series.

| Interval from `default_config.yml` | Points | File | 7d, hourly | 90d, 12h |
| --- | ---: | ---: | ---: | ---: |
| 300s idle | 259,200 | 14.7 MiB | 10.8 ms | 118 ms |
| 120s active | 648,000 | 37.2 MiB | 24.2 ms | 343 ms |

These numbers bound neither production size nor latency. They omit real write transactions, metadata, concurrent refreshes, finding associated rows for extrema, binding conversion and painting. They support keeping raw points initially and doing even a weekly load off the UI thread. Measure the full query before building rollups. If needed, stream ordered rows through a Rust reducer or introduce finalized hourly summaries with exact raw edges.

## One implementation for both clients

1. **Rust first.** Add a versioned `query_provider_usage_stats` request and response in the provider usage domain, with merge, read, retention and deterministic reduction tests. Include filtered identities, resolved bounds, clock and metric policy as explicit inputs. Register and round-trip the PyO3 binding, release in order and move SASE's `sase-core-revision.txt` CI pin past it. Check binding validation and the supported wheel range. No Python fallback.
2. **Shared report.** Add `src/sase/stats/usage/` for the thin query adapter and immutable report. Both `load_statistics_view` and the CLI call the same loader. Return early in `stats/loader.py` as Footprint does. Avoid loading run/activity telemetry, Git or project stats entirely. Supply a typed `StatisticsViewData.usage`. Share formatting in `stats/render/`. Load all bounded window summaries at once so navigation and resizing need no disk I/O.
3. **TUI.** Add the spec, legends and search terms in `stats/registry.py`, then the digit map, help, scope chips, actions, view dispatch and empty states under `ace/tui/modals/`. In `statistics_pane.py` and `statistics_pane_rendering.py`, require Usage's own payload in selection matching and paint checks. A generic run payload cannot satisfy it. Keep inactive filter values for pane bookkeeping. Skip `_cache_filter_options` for Usage so it cannot prematurely mark project choices ready or seed a filter. Reuse the visible-only 30-second worker, generation checks and refresh coalescing. Track provider/window selection separately from load identity. Keep work off the message pump, release the GIL for heavy Rust work, and repaint from memory on navigation.
4. **CLI.** Extend `main/parser_stats.py`, `main/stats_handler.py` and its hard-coded implemented-view error. Add a Usage handler and an envelope builder in `stats/envelope.py`. Keep bare `sase stats` help and `sase usage` behavior. Reuse `ValueKind.PROVIDER` from `parser_usage.py`. Regenerate the Footprint catalog with `just sync-footprint-catalog` and update CLI reference, provider usage, Statistics navigation, key hints, and telemetry documentation.
5. **Stable JSON.** Use `schema = sase.stats.usage`, `schema_version = 1` and the usual `generated_at`, `machine`, `query`, `versions`, `data`. Report requested providers and selection policy, requested/effective range, timezone, retention and clipping, bin boundaries, diagnostics and provider states. Each window exposes key, scope, duration, segment, counts, first/last/low evidence, reset follow-up, largest gap and aligned nullable bins. Use numeric percentages with full precision, epoch timestamps in seconds and explicit nulls. Keep `current` separate from range facts. JSON must be independent of terminal width. For example, the following proposed projection should answer the central question without parsing glyphs.

```sh
sase stats usage -p agy -r 7d -j |
  jq '.data.providers[].windows[] | {key, low: .low.remaining_percent, last: .last.remaining_percent, when: .low.observed_at}'
```

## What would convince me to ship

- Replay real-shaped synthetic fixtures through the actual merge path. Cover all ten example windows, empty start, one sample, repeated timestamps, partial and full writes, a superseded key, old generations, scope changes, missing resets, changed reset estimates, rejected status, over-100 use, sub-percent remainder, probe failures with fresh passive events and malformed data. Verify that an unchanged sibling never gets another sample.
- Compare direct Rust results, binding, JSON, Markdown, redirected Rich and TUI with a frozen clock. Test exact interval edges, spring and fall timezone changes, unsampled prefixes, long gaps, 90d clipping and `all`. Assert identical low, last, evidence times and base coverage after resize. Include a past date followed by a newer cache value that must not appear as that day's Last.
- Inject failed snapshot writes, failed and out-of-order history writes, busy/corrupt/missing files, rollover and pruning. Verify normal refresh scheduling, routing and the live indicator are unaffected. Assert zero provider calls and no history writes from open, reload, range changes or CLI queries. Confirm private output fields never leak.
- Exercise rapid `v0`, `00`, digit-after-text, bracketed paste, Last, cancel, remaps and Footprint regression tests. Update the intentional zero expectations in `test_statistics_view_{number_select,picker_modal,picker_burst}.py` and the help legend. Switch views and ranges during slow reads. Verify no stale paint, no navigation reloads and no project-seed side effect. Snapshot light, dark and plain output in narrow and wide layouts. Measure p95 selection-to-paint against SASE's 16 ms navigation target.
- **Usability test.** Give someone the overview without narration. Can they identify which Agy allowance ran out, distinguish Grok's gaps from zero, and find the first reading after the low without changing ranges? If the first answer is “Agy ran out,” strengthen the scope labels. If the graph reads as time spent empty, make “lowest observed” more prominent.

## Recommended solution

Ship **a read-only Usage view and `sase stats usage` backed by the same Rust history query**. Record only accepted window changes at the existing collection boundary. Keep 90 days locally, disclose gaps, and let the existing current-usage tools own refresh. Use aligned low-capacity strips, an exact last reading and one provider drilldown that reveals the evidence around a dip. The deciding benefit is being able to see **which allowance hit zero yesterday even when it looks healthy today**.
