# Statistics → Usage View & `sase stats usage`: Consolidated Design, Critique, and Architecture

## Executive Summary & Verdict

**Verdict: Build it.**

Adding a **Usage** view to Admin Center → Statistics paired with a shared **`sase stats usage`** CLI fills a genuine analytical gap in SASE:

1. **`Statistics → Providers` (`04`)** answers *workload attribution*: which provider, model, and effort ran on this machine, how often runs succeeded, and how long they took.
2. **Header usage indicator + Launch Control `Providers · Usage` (`u`) + `sase usage`** answer *real-time capacity*: how much subscription allowance is left right now, and trigger explicit refreshes.
3. **`Statistics → Perf` (`08`)** answers *latency and counter health*: p50/p95 durations, stalls, and raw telemetry totals.
4. **Unanswered today:** *How fast am I burning through each subscription allowance over days or weeks? Which window hit zero yesterday even though it looks healthy after an overnight reset? Which plans am I starving on versus overpaying for (`^drop-grok-upgrade-goog`, `^gem-over-grok`), when did resets, sudden jumps, or auto-disables happen, and which local agent runs drove those bursts?*

Inspecting `sase`, `sase-core`, and live `~/.sase/` state reveals the foundational constraint that shapes the implementation: **no historical subscription-usage time series exists on disk today**. `~/.sase/llm_provider_usage.json` intentionally overwrites older window readings on every accepted observation (`MAX_STORE_BYTES = 512 KiB`), while `~/.sase/telemetry/metrics.sqlite` records zero subscription-window gauges and omits token counters entirely for providers like Codex that do not emit `usage.json`.

Building `^usage-stats-view` reliably therefore requires **two coupled deliverables behind one Rust core boundary (`decisions:rust-core-required`)**:

1. **A fail-open, bounded local usage-history SQLite store (`~/.sase/llm_provider_usage_history.sqlite`)** written in `sase_core::provider_usage` right after `record_provider_usage_observation()` releases `llm_provider_usage.lock`—recording **only** incoming windows that actually won `merge_window` (with change + 15-minute heartbeat deduplication, 90-day raw retention, and 2-year hourly rollups + cycle summaries).
2. **A strictly offline, shared Rust query (`provider_usage_history_query`) and Python Rich/Markdown/JSON presentation layer (`sase.stats.usage` + `sase.stats.render`)** driving both `Statistics → Usage` (view `0` in the fuzzy view picker) and `sase stats usage`, featuring **Synchronized Small-Multiples Lane Charts** (`0–100%` peak used per bucket, native `FiraCode` eighth-blocks, secondary-window bottleneck badges, `g` grouping across `Primary` / `All Windows` / `By Cycle`) and a **one-level Provider Drilldown** (`Enter` / `-p <provider>`).

---

## 1. Ground-Truth Audit & Resolution of Researcher Disagreements

### 1.1 Empirical Data & Codebase Reality

Direct inspection of `sase`, `sase-core`, `~/bob/sase.md`, `~/bob/sase_usage.md`, and live `~/.sase/` stores establishes five non-negotiable facts:

- **Task & prerequisite state:** `^stats-fuzzy-views` (`sase-1zv`) landed on 2026-12-18 (`aa98cadc0a`), replacing the rigid sub-tab strip with `StatisticsViewPickerModal` (`select_view: "v,0"`, `jump_to_entry: "'"`). Digits `1`–`9` map to the nine existing views in `STATISTICS_VIEW_DIGIT_MAP`, leaving `0` unassigned in `_DIGITS = tuple("0123456789")`.
- **Heterogeneous live windows (`glossary:usage-window`):** The five currently eligible providers (`eligible_usage_providers()`: `agy`, `claude`, `codex`, `grok`, `muse`) expose **ten independent windows** with diverse scopes and durations:
  - **`agy`:** 4 windows (`gemini-weekly` 7d, `gemini-5h` 5h, `3p-weekly` 7d, `3p-5h` 5h); untouched `3p-*` windows report `used_percent = 0.0`, `resets_at = None`, `period_start = None`.
  - **`claude`:** `weekly` (`product: claude`, `duration_seconds = None`), `weekly:claude-fable-5` (`models` subset—observed at **89% left** while general `weekly` was **0% left**!), and `session` (5h); `resets_at` parsed from prose jitters by `±60s`, and passive `stream_event` updates emit partial window inventories.
  - **`codex`:** `codex:primary` (`account`, 7d) plus occasional `codex:secondary`; known to jump `+40 pp` or reset mid-window unexpectedly (`~/bob/sase_usage.md`), and records **zero token counters** in `metrics.sqlite` across hundreds of calls.
  - **`grok`:** `included_weekly` (`account`, 7d, exact `period_start`), plus optional `included_monthly`.
  - **`muse`:** `weekly` (`account`, `duration_seconds = None`) and `session` (5h, `18000s`).
- **Single Rust write choke point—with a merge trap:** Every active probe (`refresh_runner.py`, including AXE's `sase_chop_usage_refresh`) and passive event (`_claude_passive.py`) converges at `sase_core::provider_usage::store::record_provider_usage_observation()`. However, in `store.rs` (lines 317–360, 1155–1252), `outcome.accepted` (`changed`) is `true` even when an `Error` attempt only updates `last_attempt` while old `record.windows` remain untouched, or when a `Partial` stream event updates window `A` while cached window `B` sits unchanged. Sampling all surviving public windows after every accepted write would fabricate timestamps.
- **Statistics keymap & loader traps:**
  - In `src/sase/default_config.yml` (lines 729–749), `keymaps.statistics` binds `next_row: "j,down,ctrl+n"`, `prev_row: "up,ctrl+p"`, `open_row: "enter"`, `drill_up: "backspace"`, and **`keep_feature: "k"`** (Footprint's Keep action). Binding `"k"` a second time fails scoped duplicate validation, and hard-coding `"j/k"` in footer hints lies about `prev_row`.
  - In `statistics_view_picker_modal.py` (line 586), `jump_hint` formats `f"{shortcuts[0]}–{shortcuts[-1]} jump"`. Assigning `"0"` to Usage without adjusting that formatter produces `"1–0 jump"`.
  - In `statistics_pane_workers.py` (lines 332–344), `_cache_filter_options()` unconditionally sets `_project_filter_options_ready = True` even when `result.project_stats is None and result.views is None`, breaking lazy current-project filter seeding if a user opens Usage before Projects.
- **Bundled font glyph metrics (`src/sase/ace/tui/fonts/`):** ACE's `FiraCode-Regular/Bold` carries all 32 block elements (`▁▂▃▄▅▆▇█░▒▓`, `U+2580..259F`), all 128 box-drawing glyphs (`─│┤└┄╭╮╯╰`), and geometric symbols (`◐`, `▲`) at exact monospace cell advance (`0.6154 em`). By contrast, Braille (`U+2800..28FF`) has **0/256** glyphs in `FiraCode` (falling back to `DejaVuSans.ttf` at `0.7324 em`, `+19%` wider), and `⏸` (`U+23F8`) is missing from all bundled fonts (`.notdef` tofu).

### 1.2 Resolving Conflicts Across the Three Predecessor Reports

| Design Axis | Predecessor Positions | Consolidated Decision & Rationale |
| :--- | :--- | :--- |
| **1. What "Usage" charts** | `cdx` & `gem`: Subscription allowance window history via a new `sase-core` SQLite store.<br/>`grk`: Telemetry output-token series (`metrics.sqlite`) + static current allowance badge, deferring window history via `decisions:corpus-before-mechanism`. | **Chart subscription allowance windows (`cdx` + `gem`); relegate token counters to optional Drilldown context.** `decisions:corpus-before-mechanism` governs *SASE memory retrieval machinery*, not observability. On live data, `grk`'s output-token chart renders a blank `·······` line for Codex (203 calls, zero token metrics), misses non-SASE CLI/IDE consumption, ignores model cost weights, and cannot answer any depletion/reset question in `~/bob/sase_usage.md`. |
| **2. Chart Y-axis & bucket statistic** | `cdx`: 1-row `Remaining %` (`100→0%`), plotting bucket minimum remaining (`Low`) + separate `Last` strip in drilldown.<br/>`gem`: Multi-row `Used %` (`0→100%`), plotting upward burn + right-rail `% left` & `% used`. | **Plot `Peak Used %` (`0→100%`, `max_used_percent` per bucket) in multi-row lanes (`gem`), paired with prominent `% left` live badges (`cdx` + SASE header convention).** Plotting `Remaining %` fills idle plans (`99% left` Grok) with heavy solid `████` walls while exhausted plans (`0% left`) vanish to minimal height. Plotting `Peak Used %` (`0→100%`) keeps idle plans quiet at baseline, towers to `100%` in critical red when a window hits the wall (never averaging away pre-reset exhaustion), and pairs `79% left (21% used)` on the right rail so header `% left` literacy stays effortless. |
| **3. Multi-window overview vs clutter** | `gem`: Default overview shows 1 `weekly_all` anchor lane per provider (`g` toggles `All Windows`).<br/>`cdx`: Overview always renders all 10 windows as 1-row strips so an `agy:3p-5h` exhaustion isn't hidden behind `agy:gemini-weekly`. | **Hybrid:** Default overview (`g = primary`) renders **one 3-row (`24`-level) anchor lane per provider** so all 5 providers fit on one screen without scrolling, **plus automatic secondary-window bottleneck/divergence sub-badges** whenever any non-anchor window hit `>= warn_percent` / `0% left` in range (e.g., `⚠ 3p-5h hit 0% left`) or diverges by `>= 25 pp` among weeklies (`fable-wk 89% left`). Pressing `g` (`windows`) expands all 10+ windows into synchronized 2-row lanes. |
| **4. Write-path deduplication** | `cdx`: Store every merge-winning raw sample (259k–648k rows / 15–37 MiB over 90d; 118–343 ms 90d queries).<br/>`gem`: Change + 15m heartbeat dedup (~120k rows / ~9 MiB over 90d; `< 10 ms` queries) + 2y 1h rollups. | **Combine `cdx`'s exact `merge_window`-winner filter with `gem`'s change + 15m heartbeat dedup & 1h rollups.** Only merge-winning incoming windows are eligible; deduplicating unchanged sub-`0.05 pp` polls while emitting a 15-minute liveness heartbeat cuts DB size and 90d latency by ~5× while still proving collector liveness vs offline gaps. |
| **5. Picker shortcut & CLI provider arg** | `cdx` & `grk`: Assign digit `0` in `STATISTICS_VIEW_DIGIT_MAP`.<br/>`gem`: Leave Usage digitless.<br/>`cdx` & `gem`: CLI `-p/--provider` (repeatable).<br/>`grk`: Positional `[PROVIDER]`, forbid `-p`. | **Assign digit `0` (`v0` / `00` = 2-key jump) AND use repeatable `-p/--provider` on `sase stats usage`.** `_DIGITS` in `StatisticsViewPickerModal` already binds `0`–`9`; assigning `0` fulfills `^stats-fuzzy-views`'s minimal-keystroke goal (with the `"1–9, 0 jump"` hint fix). On CLI, repeatable `-p/--provider` with `ValueKind.PROVIDER` completion matches `sase usage list -p` and `sase stats project -p` (`cli_rules.md`). |

---

## 2. Critique of the Original Task & Justified Requirement Adjustments

The core direction of `^usage-stats-view`—putting historical usage trends in `Statistics` with a shared `sase stats usage` command rather than cramming charts into Launch Control's live `u` modal—is **spot-on**. It cleanly fulfills and supersedes the depletion-analytics half of the older P3 task in `~/bob/sase_usage.md` (*"Drastically improve the 'Usage' view! List every window… show statistics that show how/when it was depleted"*), while keeping Launch Control's `u` modal fast and operational.

However, a literal implementation of the brief has seven sharp traps. We recommend **seven explicit adjustments**:

1. **ADJUSTMENT 1 — Ship a fail-open Rust usage-history recorder (`llm_provider_usage_history.sqlite`) with first-class Day-1 cold-start UX.** Because no historical window samples exist on disk today, `sase-core` must begin recording accepted window observations immediately (seeding initial rows from valid cached windows in `llm_provider_usage.json`). On Day 1—or whenever the requested range precedes `recording_started_at`—the view renders live headroom plus an explicit coverage banner (*"History recording started Dec 18 07:30 EST · 14m observed of 7d range"*), never fabricating backfilled history.
2. **ADJUSTMENT 2 — Define "enabled providers" as `eligible_usage_providers()`, explicitly *keeping* temporarily routing-disabled providers visible.** When a provider hits 100% quota, SASE writes a temporary disable to `llm_provider_disables.json` (e.g., `claude` hard-disabled). Filtering out routing-disabled providers would make the most exhausted provider disappear from the Usage chart! Exclude only collection-disabled or uninstalled providers by default, and expose CLI `-I/--include-inactive` (plus explicit `-p <provider>`) to inspect retained history for inactive providers.
3. **ADJUSTMENT 3 — Never merge or average overlapping windows (`glossary:usage-window`); use `weekly_all` anchor lanes + bottleneck callouts + `g` (`Primary` / `All Windows` / `By Cycle`).** A 5-hour session cap, a general weekly allowance, and a Fable-only weekly allowance cannot be summed or averaged. Defaulting to each provider's `is_weekly_all_window()` anchor keeps the overview compact, while secondary bottleneck badges and one-key `g` (`All Windows`) prevent a `3p-5h` or `session` wall-hit from hiding behind a healthy weekly bar.
4. **ADJUSTMENT 4 — Keep Provider Drilldown (`Enter` / single `-p <provider>`) as a core feature.** Drilldown strongly earns its place by answering four questions that cannot fit on the multi-provider overview: (a) synchronized trends for *all* windows of that provider (`6`-row primary chart with ideal even-burn pace diagonal + `75%`/`90%` rails, stacked above `3`-row secondary windows), (b) exact low/reset/recovery transition timestamps around dips, (c) cycle-by-cycle depletion and anomaly history (Codex mid-window drops, `+25 pp` spikes, auto-disables), and (d) same-machine burn drivers from `agent_artifact_index.sqlite` (top `+Δpp` intervals matched to agent runs and models, plus telemetry token composition where recorded and explicit `"not recorded"` for Codex).
5. **ADJUSTMENT 5 — Render Synchronized Small-Multiples Lane Charts with native `FiraCode` eighth-blocks (`▁`–`█`), never overlapping multi-provider Braille lines.** Terminal cells support one foreground color per character: five overlapping curves collide whenever providers cluster near `0–25%`, and `FiraCode` lacks Braille glyphs (`+19%` fallback width drift in SVG visual snapshots). Stacked synchronized lanes give 24 vertical levels per 3-row lane (`~4%` resolution; 48 levels in drilldown), zero color collisions, and instant cross-provider failover comparison.
6. **ADJUSTMENT 6 — Strictly read-only and machine-wide (never probe providers; mark Project filter `"not applied"`).** Opening Usage, changing ranges, pressing `r`, or running `sase stats usage` must open SQLite read-only (`SQLITE_OPEN_READ_ONLY`), emit zero history writes, and spawn zero provider subprocesses (`sase usage refresh` and Launch Control `u` own live probing). Because subscription allowances are account/machine-wide rather than per-project, keep the Statistics Project scope chip dimmed with `" · not applied"` (matching `Perf`) and make `p`/`P` a no-op on Usage while preserving `_project_filter` for other views.
7. **ADJUSTMENT 7 — Assign picker shortcut `0` (appending Usage as view #10) and drop `"limits"` from Usage's search keywords.** Appending Usage at index 10 keeps `1`–`9` completely stable while enabling two-key `v0` and `00` jumps. Dropping `"limits"` from Usage's keywords avoids colliding with `02 Runners` (which already claims `"limits"`), while `"quota"`, `"allowance"`, `"windows"`, `"depletion"`, `"burn"`, `"capacity"`, `"subscription"`, and `"reset"` uniquely target Usage.

---

## 3. Backend & Storage Architecture (`sase-core`)

<div id="figure-architecture">

```mermaid
---
title: "How do usage writes and read-only queries stay isolated?"
accTitle: "Usage history write boundary and shared read-only query architecture"
accDescr: "Observations enter sase-core merge, writing the live snapshot under lock and appending only winning window samples fail-open to SQLite afterward; the shared Rust query reads local stores offline for TUI and CLI."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 180
---
flowchart TD
  subgraph CORE["Rust core (sase-core)"]
    MERGE["`**Merge observation**<br/>Validate & fence`"]
    SNAP["`**Live snapshot**<br/>Current JSON`"]
    HIST["`**History SQLite**<br/>90d raw · 2y 1h`"]
    RUNS["`**Run & token stores**<br/>Artifacts · telemetry`"]
    QUERY["`**Usage stats query**<br/>Read-only series & pace`"]
  end
  subgraph CLIENTS["Shared Python & frontends (sase)"]
    direction LR
    RENDER["`**Shared renderers**<br/>Rich · MD · JSON`"]
    TUI["`**Statistics → Usage**<br/>TUI view 0`"]
    CLI["`**sase stats usage**<br/>Offline CLI`"]
  end

  MERGE -->|"under lock"| SNAP
  MERGE -.->|"post-unlock winners"| HIST
  SNAP -->|"live state"| QUERY
  HIST ==>|"history"| QUERY
  RUNS -.->|"drilldown"| QUERY
  QUERY -->|"wire report"| RENDER
  RENDER --> TUI
  RENDER --> CLI

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3

  class MERGE,SNAP,RUNS muted
  class HIST,QUERY focus
  class HIST,QUERY proposed
  class RENDER,TUI,CLI outcome
  class RENDER,TUI,CLI proposed
  style CORE fill:none,stroke:#3B78C2
  style CLIENTS fill:none,stroke:#2E7D4F
```

</div>

*Figure 1: `record_provider_usage_observation` commits `llm_provider_usage.json` under the exclusive usage lock, then writes only merge-winning incoming windows fail-open to `llm_provider_usage_history.sqlite` after unlock (dashed nodes/arrows denote new proposed components; converging arrows into `Usage stats query` combine history + live state, with optional local run/token enrichment on single-provider drilldown; rendered with Mermaid CLI 12.0.0 at 688.8 × 1004 px, 88.9% PDF fit).*

### 3.1 Why Dedicated `~/.sase/llm_provider_usage_history.sqlite` Wins

- **Decoupled from `telemetry.enabled` and PID counter merging:** `metrics.sqlite` (414 MiB on this host) disables when perf telemetry is off, merges distinct `pid=` sources via counter/gauge rules unfit for multi-process window snapshots, and cannot store `resets_at`, `period_start`, `vendor_state`, or `account_generation` without label-cardinality explosion.
- **Protects `llm_provider_usage.json` hot path:** Keeping the versioned 512 KiB JSON cache untouched avoids bloating every header-indicator read and refresh-lease lock with historical arrays.
- **100% Rust-owned (`decisions:rust-core-required`):** `sase_core` already depends on `rusqlite` (used in `telemetry` and `footprint`). Hosting `crates/sase_core/src/provider_usage/history/` (exposed via `crates/sase_core_py/src/provider_policy/`) guarantees bit-for-bit identical domain logic across TUI, CLI, and future web/gateway frontends with zero Python fallback.

### 3.2 Exact Merge-Boundary Recording Contract

Inside `sase_core::provider_usage::store::record_provider_usage_observation()`:

1. **Collect only actual merge winners:** Modify `merge_window` (and initial `record_from_observation` when `observation.outcome == UsageCollectionOutcome::Ok` and `!observation.authoritative_empty`) to return normalized candidate samples **only** for incoming windows that were actually inserted or replaced in `record.windows` (after account-generation fencing, tombstone filtering, `stored_window_wins`, and `compatibility::normalize_window_identity()`).
   - Partial stream update on `claude:session` while `claude:weekly` survives unchanged → records `session` only; `weekly` gets **no** synthetic timestamp.
   - Probe error, unauthenticated outcome, authoritative empty inventory, or out-of-order loser → emits **zero** numeric window samples (collector health transitions `ok ↔ failing` are recorded separately as lightweight `usage_events`).
2. **Post-unlock, fail-open SQLite transaction:** Return `(outcome, winning_samples)` after `write_state_unlocked()` succeeds and `with_usage_lock` releases `llm_provider_usage.lock`. If `history_enabled` is true, open `llm_provider_usage_history.sqlite` (`0600` permissions, WAL mode, `synchronous = NORMAL`, `busy_timeout = 250ms`), seed once from existing valid snapshot windows on initial DB creation (`meta['recording_started_at']`), and commit `winning_samples`. Any SQLite error increments a rate-limited diagnostic warning and **never** fails `record_provider_usage_observation()`.
3. **Change + 15-minute heartbeat deduplication & idempotent ordering:**
   - Normalize series identity by `(provider, context_id, account_generation, window_key, applicability_hash)` in `usage_series` (splitting a new `series_id` if `account_generation` advances or applicability scope incompatibly changes, while tolerating missing optional `duration_seconds` and mutable display labels).
   - Upsert on `(series_id, observed_at)` ordered by `(ordering_token, received_at)` so repeated timestamps or reversed post-unlock deliveries converge deterministically.
   - Against the latest stored sample for `series_id`, persist the new point iff: (a) first point in series, (b) `|used_percent - prev.used_percent| >= 0.05`, (c) `resets_at` shifted by `> 60s` (ignoring Claude's `±60s` prose-parsed reset jitter), (d) `vendor_state` or `exceeded_by_percent` changed, or (e) `observed_at - prev.observed_at >= 900.0` (**15-minute liveness heartbeat**, distinguishing flat usage from collector/host downtime).
4. **Operational events hook:** Expose `provider_usage_record_event` so `sase.llm_provider.usage_limit_disable` records `auto_disable` events alongside `LLM_PROVIDER_AUTO_DISABLES.inc()`, and `record_provider_usage_refresh_attempt` records `collector_failing` / `collector_recovered` transitions.
5. **Schema & bounded lifecycle (~10–15 MiB steady state):**
   - Tables: `meta`, `usage_series` (metadata + `weekly_all` + `first_seen_at`/`last_seen_at`; internal `context_id` and `ordering_token` never serialized to public JSON), `usage_samples` (`WITHOUT ROWID` clustered on `(series_id, observed_at)`), `usage_rollup_1h` (`first_used`, `last_used`, `min_used`, `max_used`, `delta_used_pos`, `exhausted_seconds`, `reset_count`, `sample_count`), `usage_cycles` (durable billing/reset cycle summaries), and `usage_events`.
   - Retention runs in `sase_chop_state_retention` (`src/sase/scripts/sase_chop_state_retention.py`, throttled to once per 24h) plus a `128 MiB` hard size backstop: roll raw samples older than **90 days** into `usage_rollup_1h`, prune 1h rollups/cycles/events older than **2 years**, track `pruned_before_ts` separately from `recording_started_at`, and disclose retention clipping whenever a requested range precedes `max(recording_started_at, pruned_before_ts)`. Disabling collection stops writes without deleting retained history.

---

## 4. Domain Math, Transition Classifier & Honest Resampling

<div id="figure-classifier">

```mermaid
---
title: "How are consecutive window samples classified?"
accTitle: "Consecutive usage sample transition classifier"
accDescr: "Five checks classify a valid window sample relative to the prior sample into segment split, scheduled reset, early vendor drop, usage spike, or normal burn."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 10
    wrappingWidth: 160
---
flowchart TD
  Q1{{"`**Account or scope split?**`"}}
  Q2{{"`**Reset shifted >10m?**`"}}
  Q3{{"`**Drop >= 10 pp?**`"}}
  Q4{{"`**Crossed prior reset?**`"}}
  Q5{{"`**Jump >= 25 pp / 15m?**`"}}

  SPLIT["`**New segment**<br/>Zero delta`"]
  RESET["`**Scheduled reset**<br/>Close cycle · ↻`"]
  EARLY["`**Early drop**<br/>Anomaly · zero Δ`"]
  SPIKE["`**Usage spike**<br/>Add +Δpp · ▲`"]
  BURN["`**Normal burn**<br/>Add max(0, Δpp)`"]

  Q1 -->|Yes| SPLIT
  Q1 -->|No| Q2
  Q2 -->|Yes| RESET
  Q2 -->|No| Q3
  Q3 -->|Yes| Q4
  Q4 -->|Yes| RESET
  Q4 -->|No| EARLY
  Q3 -->|No| Q5
  Q5 -->|Yes| SPIKE
  Q5 -->|No| BURN

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414

  class Q1,Q2,Q3,Q4,Q5 decision
  class SPLIT,RESET,BURN outcome
  class EARLY,SPIKE risk
```

</div>

*Figure 2: After filtering out already-expired samples (`resets_at < observed_at`), consecutive window observations classify into segment splits, scheduled resets (`↻`), unexpected early vendor drops (such as Codex mid-window resets), rapid spikes (`▲`), or normal upward burn—ensuring resets never subtract negative deltas from cumulative burn (converging arrows into `Scheduled reset` mean either condition suffices; rendered with Mermaid CLI 12.0.0 at 801.0 × 1006 px, 81.5% PDF fit).*

### 4.1 Deterministic Rules in `provider_usage_history_query`

1. **Stale-reset filtering:** Exclude any sample whose reported `resets_at` was *already in the past at `observed_at`* (`resets_at + 60s < observed_at`) from active series statistics, counting it separately in diagnostics. A valid point whose reset passes *later* remains a valid historical observation.
2. **Width-independent base grid + shared display reduction:**
   - Parse range bounds via `sase.stats.ranges` (`[start_ts, end_ts)`, default `7d`, SASE timezone for calendar inputs, `all` anchored to earliest retained sample across selected series).
   - Build a width-independent base grid in Rust (`<= 192` base bins: `10m` for `24h`/`today`, `1h` for `7d`, `4h` for `30d`, `12h` for `90d`, widening cleanly for `all`). JSON emits these exact width-independent base bins; Rich/Markdown reduce whole adjacent base bins to fit available plot columns (`14` / `28` / `56`+ columns) so TUI and CLI never diverge.
   - Each bin carries `(sample_count, first_used, last_used, min_used, max_used, max_used_at, delta_used_pos, has_reset, has_disable, has_anomaly)` or explicit `null` when empty. **Never** coerce missing bins to `0%` and **never** linearly interpolate across collector outages (`gap > max(2 * heartbeat, 1800s)`).
3. **Sawtooth-aware summary metrics:**
   - **Anchor window selection:** Reuse `sase_core::provider_usage::indicator::is_weekly_all_window()` (`agy:gemini-weekly`, `claude:weekly`, `codex:codex:primary`, `grok:included_weekly`, `muse:weekly`), falling back deterministically to longest-duration all-model window, then highest `used_percent`, then stable `window_key`.
   - **Cumulative burn & cycles:** `total_burn_pp = sum(max(0, Δused))` across `BURN` and `SPIKE` transitions; `cycles_consumed = total_burn_pp / 100.0` (e.g., `1.85×` = 1.85 full allowances burned in range).
   - **Burn rate:** `total_burn_pp / observed_coverage_days` (`pp/d` for weekly/monthly, `pp/h` for 5h session windows; requires `>= 2h` of observed coverage, else `null` / `—`).
   - **Cycle pace & conservative runout ETA (only for live ranges ending at `now`):** When `resets_at` is in the future and at least `max(1h, 5% of duration)` has elapsed in the active cycle (preventing absurd `40×` division spikes immediately after a reset, and suppressing pace on untouched `resets_at = None` windows like `agy:3p-*`), compute `pace_ratio = used_percent / elapsed_cycle_percent` and conservative `projected_rate = 0.6 * cycle_rate + 0.4 * trailing_24h_rate` (`exhausted`, `will_exhaust` with early-by countdown, or `on_track`). For historical ranges (`YYYY-MM-DD`), omit live health/pace and report strictly in-range `Last` (`last_in_range`), `Peak Used` (`Low Left`), and `Reset Follow-up` (first reading observed at or after the reported reset boundary, never inferred without a post-reset sample).
   - **Bounded exhausted duration:** Sum consecutive sample intervals where `used_percent >= 100.0` or `vendor_state == rejected` only while `Δt <= max(2 * heartbeat, 1800s)` so powered-off hours never inflate exhausted time.

---

## 5. Visual & Interaction Design (Intuitive, Reliable, Beautiful)

### 5.1 Overview Screen (`Statistics → Usage`, Default `g = Primary`)

Usage uses the existing `StatisticsPane` shell (`#statistics-tiles` + `#statistics-body`), provider brand colors (`sase.integrations.provider_palette`) and badges (`🪐 🎭 🤖 🚀 🦋`), and `_usage_indicator_palette.usage_percent_color()` for `% left` readouts (rechecked against the pane background rather than badge fills alone):

- **5 Fixed-Geometry Hero Tiles (`#statistics-tiles`):**
  1. **Tightest Now:** Lowest `% left` across eligible windows (e.g., `0% left` / `🎭 claude weekly`, or `3p-5h` if tighter than primary!).
  2. **Active Headroom:** Count of healthy (`>= 25% left`, matching `warn_percent=75`) vs low/exhausted eligible providers (`4 / 5 healthy · 1 exhausted`).
  3. **Primary Cycles Burned:** Sum of primary-window `cycles_consumed` in range (`2.71×` + delta vs prior window when covered).
  4. **Time Exhausted:** Bounded wall-clock time any eligible provider spent at `0% left` / rejected in range (`31h 12m · 1 auto-disable`).
  5. **Next Reset:** Nearest upcoming reset among constrained (`>= 50% used`) or primary windows (`1d 12h · 🎭 claude`).

- **Synchronized Small-Multiples Lane Chart + Secondary Bottleneck Callouts (`#statistics-body`):**

```text
╭─ Usage Trend · By Provider (Primary) · Last 7 days (Dec 11 07:00 – Dec 18 07:00 EST) ── Peak 0–100% used ─╮
│                                                                                                           │
│ 🎭 CLAUDE  weekly       100┤             ▁▃▅▇██████████████████████████████████   0% left  (100% used)    │
│  ↳ also: fable-wk 89%    50┤      ▁▂▄▆█████████████████████████████████████████  ✕ off · resets in 1d 12h │
│                           0└───────████████████████████████████████████████████  peak 100% · 28/28 bins   │
│                                                                                                           │
│ 🪐 AGY     gemini-wk    100┤                                                     79% left   (21% used)    │
│  ↳ ⚠ 3p-5h hit 0% left   50┤                                                ▁▂▃  ! 1.6× pace · +22.6 pp/d │
│                           0└····························↻──────────────▁▂▃▄████  peak  21% · 16/28 bins   │
│                                                                                                           │
│ 🤖 CODEX   primary      100┤         ▆█                                          66% left   (34% used)    │
│                          50┤    ▁▃▅▇████                          ▁▂▃▄▆▇███████  ✓ 0.7× pace · +11.2 pp/d │
│                           0└─────████████↻─────────────────▁▂▃▄▅▆▇█████████████  peak  92% · 28/28 bins   │
│                                                                                                           │
│ 🦋 MUSE    weekly       100┤                                                     85% left   (15% used)    │
│                          50┤                                                     ✓ 0.2× pace ·  +3.3 pp/d │
│                           0└────────────────────────────↻───────▁▂▃▃▄▄▅▅▆▆▆▆▆▆▆  peak  15% · 28/28 bins   │
│                                                                                                           │
│ 🚀 GROK    included-wk  100┤                                                     99% left    (1% used)    │
│                          50┤                       ▁▂▃▄▅                         ✓ 0.1× pace ·  +1.4 pp/d │
│                           0└─────────────▁▂▃▄▅▆▇█████████↻───────────────────▁▁  peak  64% · 28/28 bins   │
│                              Dec 11     Dec 12     Dec 13     Dec 14     Dec 15     Dec 16     Dec 17 Now │
│  █ peak used % per 6h   · missing bin   ↻ reset   ✕ auto-disable   ▲ anomaly   * stale reading (>2× cad.) │
╰───────────────────────────────────────────────────────────────────────────────────────────────────────────╯
╭─ Providers · This machine · ↑/↓ or j move · Enter provider details · g All Windows ───────────────────────╮
│   Provider   Anchor Window   Left (Used)     Tightest Other    Pace / Status   Burn/d   Cycles   Reset    │
│ ▸ 🎭 CLAUDE  weekly            0% (100%)     fable-wk 89%      ✕ exhausted     +18.4pp   1.00×   1d 12h   │
│   🪐 AGY     gemini-wk        79%  (21%)     ⚠ 3p-5h hit 0%    ! 1.6× fast     +22.6pp   0.21×   6d 01h   │
│   🤖 CODEX   codex:primary    66%  (34%)     —                 ✓ 0.7× on track +11.2pp   0.89×   3d 10h   │
│   🦋 MUSE    weekly           85%  (15%)     session 61%*      ✓ 0.2× low       +3.3pp   0.15×   2d 12h   │
│   🚀 GROK    included-wk      99%   (1%)     —                 ✓ 0.1× idle      +1.4pp   0.46×   6d 07h   │
╰───────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```

**Why this visual design works:**
- **Instant triage without hiding secondary bottlenecks:** Notice `🪐 AGY`: its `gemini-wk` lane is only `21% used`, yet the `↳ ⚠ 3p-5h hit 0% left` sub-badge and `Tightest Other` column immediately warn that Agy's third-party 5h window exhausted during the week, inviting `Enter` (or `g`) to inspect it. Similarly, `🎭 CLAUDE` surfaces `fable-wk 89%` right below `weekly 0% left`.
- **Redundant non-color cues (WCAG-safe):** Every state carries shape + text (`✕` exhausted/disabled, `!` fast pace, `✓` healthy, `·` missing bin, `↻` reset, `▲` spike/early-drop anomaly, `*` stale last reading), while bar columns paint in the provider's brand hue below `warn_percent` (`75%`), tint gold in `[75%, 90%)`, and turn critical red (`#FF5F6D`) at `>= 90%` / rejected.
- **Stable ordering:** Order providers stably by canonical provider ID (`agy`, `claude`, `codex`, `grok`, `muse`) or keep a consistent attention badge without shuffling row positions on background 30-second auto-refreshes (**recommended default: canonical alphabetical provider order** so `j`/`Up` cursor position never jumps under the user's fingers, while Tile 1 always calls out the tightest provider!).

### 5.2 Grouping Modes (`g` / `-g/--group-by`)

1. **`primary` (`By Provider`, default):** 3-row (`24`-level) anchor lane per provider + secondary bottleneck badges + provider summary table.
2. **`windows` (`All Windows`):** Expands every independent window grouped under its provider (`agy` → `gemini-wk`, `gemini-5h`, `3p-wk`, `3p-5h`, etc.) as synchronized 2-row (`16`-level) lanes with per-window `Left`, `Peak Used (Low Left)`, `Burn`, `Reset`, and `Seen bins`—directly delivering the full multi-window overview from `~/bob/sase_usage.md`. When `bucket_width > window_duration` (e.g., 5h window on a `7d` 6h grid), display a subtle caption hint: *"Short 5h windows show 6h peaks; press `t` for `24h` to inspect intra-cycle sawtooth."*
3. **`cycles` (`By Cycle`):** Multi-provider billing-cycle comparison table (`Provider`, `Window`, `Cycle Span`, `Peak Used`, `Burned pp`, `Time to 0%`, `Exhausted Time`, `Closed Reason / Anomalies`)—purpose-built for `30d`/`90d`/`all` subscription audits.

### 5.3 Provider Drilldown (`Enter` in TUI / `sase stats usage -p <provider>`)

Pressing `Enter` on a provider opens its single-level drilldown (`Backspace` restores the provider table and scroll offset without changing the time range):

1. **Header & Health Strip:** Breadcrumb `Usage › Agy · Last 7 days · EST`, plan & account mode, active routing disable badge (from `llm_provider_disables.json`), collector health (`probe OK` vs `⚠ failing`, kept distinct from passive stream freshness), and sample coverage (`1,340 samples · 26/28 bins seen · longest gap 12h 10m`).
2. **Focused Window 6-Row Chart + Synchronized Sibling Windows:**
   - Initial window focus selects the window that came closest to exhaustion in range (`max_used_percent`, tie-breaking by most recent peak then stable `window_key`), or `--window/-w <key>` on CLI; `next_row`/`prev_row` switches focused window inside drilldown.
   - The focused window renders at **6 rows (`48` vertical eighth-block levels)** with dashed `75%` warn and `90%` critical rails (`┄`), a subtle ideal even-burn pace diagonal on the active cycle, and **exact dip/recovery evidence lines** right beneath it (e.g., `Dec 18 03:55: 0% left (100% used, probe, reset due 04:00) → Dec 18 04:05: 93% left (7% used, first reading after 04:00) → Dec 18 11:55: 82% left`).
   - All sibling windows for that provider stack immediately below on the identical X-axis (2–3 rows each) with full metadata (`window_key`, scope, duration, reset, source, overage).
3. **Side-by-Side Bottom Attribution & Ledger Panels (stacked below `108` columns, matching `Runners` and `Perf`):**
   - **Left — Same-Machine Burn Drivers (`agent_artifact_index.sqlite` + optional `metrics.sqlite`):** Top 5 steepest `+Δpp` intervals matched to local agent run counts and dominant models in those exact time buckets, plus per-model run/duration breakdown and token composition (`output`, `uncached input`, `cache read`; missing counters like `cache_create` or Codex tokens explicitly labeled `"not recorded"`, never `0`, with clear disclosure that external CLI/IDE sessions outside SASE also consume subscription quota).
   - **Right — Cycles & Events Ledger:** Completed and active cycles in range plus chronological `usage_events` (`↻ scheduled_reset`, `▲ early_reset` / `usage_spike`, `✕ auto_disable`, `⚠ collector_failing`).

### 5.4 Responsive Breakpoints & TUI Performance (`tui_perf.md`)

- **Breakpoints:**
  - `>= 120` cols (`wide`): 5 hero tiles, 56-column lanes with right-rail callouts, full summary table, side-by-side drilldown bottom panels.
  - `80–119` cols (`medium`): Compact tile captions, 28-column lanes, compact table (`Left (Used)` combined, `Cycles` omitted if narrow), stacked drilldown panels below `108` cols.
  - `< 80` cols (`narrow`): Hide tiles below `72` cols, 14–20 column 2-row lanes with stats stacked above each strip, 4-column narrow table (`Provider`, `Left`, `Status`, `Reset`), ASCII fallback (`_.:-=+*#`, `R`/`X`/`!`) when `RenderContext.unicode=False`.
- **Zero event-loop stalls (`tui_perf.md`):**
  - Early return in `load_statistics_view("usage", ...)` inside `StatisticsPane`'s exclusive thread worker (`run_worker(..., thread=True)`), releasing the GIL inside `sase_core_rs`.
  - Cursor movement (`next_row`/`prev_row`) and `g` grouping (`primary`/`windows`/`cycles`) repaint purely from the already-loaded `UsageStatsView` in memory (`< 2 ms`, zero disk I/O, well inside SASE's `16 ms` p95 target). Provider drilldown attribution loads either eagerly for the small 5-provider summary or via one fast worker pass cached per `(provider, range)`.
  - 30-second auto-refresh checks stat-only `(mtime_ns, size)` tokens on `llm_provider_usage.json`, `llm_provider_usage_history.sqlite` (+ `-wal`), and `llm_provider_disables.json` (rule 14), doing zero work on quiet ticks.

---

## 6. Shared CLI & JSON Contract (`sase stats usage`)

Compliant with `sase/memory/cli_rules.md` (alphabetical options, short alias on every public long option, rich colored default, pipe-safe Markdown, versioned JSON envelope, no `list` child so bare `sase stats` keeps listing implemented views `{project,usage}`):

```text
usage: sase stats usage [-h] [-f {json,markdown,rich}]
                        [-g {cycles,primary,windows}] [-I] [-j]
                        [-p PROVIDER] [-r RANGE] [-w WINDOW]
```

| Flag | Long Option | Behavior & Default |
| :---: | :--- | :--- |
| `-f` | `--format {json,markdown,rich}` | Output format (default: `rich`; shares `RenderContext` renderers with TUI) |
| `-g` | `--group-by {cycles,primary,windows}` | Grouping mode, matching TUI `g` key (default: `primary` for overview, `windows` for single `-p`) |
| `-h` | `--help` | Help with metric definitions epilog (from `USAGE_REPORT_LEGENDS`) and `jq` examples |
| `-I` | `--include-inactive` | Include collection-disabled/retired providers that have retained history in range |
| `-j` | `--json` | Shorthand for `--format json` (conflict with `-f rich|markdown` exits `2`) |
| `-p` | `--provider PROVIDER` | Repeatable filter (`ValueKind.PROVIDER` completion). 0 `-p` = all eligible overview; 1 `-p` = full Provider Drilldown; 2+ `-p` = filtered multi-provider overview |
| `-r` | `--range RANGE` | `today`, `24h`, `7d` (default), `30d`, `90d`, `all`, `Nh/Nd/Nw`, `YYYY-MM`, `YYYY-MM-DD`, `START..END` |
| `-w` | `--window WINDOW` | Focus one `window_key` in single-provider drilldown (invalid without single `-p` → exit `2`) |

- **Exit codes & empty/off states:** Invalid range, unknown provider typo, `-w` without single `-p`, or conflicting `-j`/`-f` → exit `2`. Unreadable/corrupt SQLite DB preventing report generation → exit `1` with actionable error (never auto-rebuilding fake history from cache). Valid queries with cold-start empty history, sparse coverage, `usage_metrics.enabled = false` (*"Usage collection is off; showing retained history"* or *"No retained history"*), or missing telemetry counters succeed with exit `0` and explicit state copy.
- **Versioned JSON envelope (`sase/stats/envelope.py`):** `schema = "sase.stats.usage"`, `schema_version = 1`, carrying `generated_at`, `machine`, `query` (`providers`, `selection_policy`, `include_inactive`, `group_by`, `window`, `range`, `timezone`), `versions`, and `data` (`recording_started_at`, `pruned_before_ts`, `clipped_by_retention`, `base_bin_seconds`, `bin_starts`, `diagnostics`, `providers[]` with separate `current` vs `in_range` summaries, per-window `low_remaining`/`peak_used`/`last_in_range`/`reset_followup`/`longest_gap_seconds`/`bins[]`/`cycles[]`/`events[]`, and `drilldown` attribution with `absent_reason: "not_recorded"` for unrecorded token counters).

---

## 7. Open Questions With Recommended Defaults (For `research.74.plan`)

Every open design question below carries a concrete **recommended default** so `research.74.plan` can proceed without blocking:

1. **Default chart Y-axis orientation:**
   - *Recommended default:* **Plot `Peak Used % (0% → 100%)` upward** on lane charts, while leading every right-rail badge and table readout with **`X% left (Y% used)`**. (Keeps idle subscriptions visually quiet, makes `100%` ceiling hits unmistakable, and preserves `% left` parity with the header bar.)
2. **Overview provider row ordering:**
   - *Recommended default:* **Canonical alphabetical provider order** (`agy`, `claude`, `codex`, `grok`, `muse`) so row indices never jump under the cursor during 30-second background refreshes, while Hero Tile 1 (`Tightest Now`) and row status badges (`✕` / `!`) highlight urgent capacity issues immediately.
3. **View picker shortcut & catalog position:**
   - *Recommended default:* **Append `"usage"` as the 10th entry in `STATISTICS_VIEW_SPECS` (glyph `"◐"`, `cli_name="usage"`) and assign `"usage": "0"` in `STATISTICS_VIEW_DIGIT_MAP`**, fixing `statistics_view_picker_modal.py`'s hint formatter to render `"1–9, 0 jump"` and updating the three unassigned-zero picker tests.
4. **Retention & storage budget:**
   - *Recommended default:* **90 days raw** (`usage_samples`, change + 15m heartbeat dedup) + **2 years of 1-hour rollups, cycle summaries, and events** (`128 MiB` size backstop), maintained once per 24h in `sase_chop_state_retention` and governed by `llm_provider.usage_metrics.history.{enabled: true, raw_retention_days: 90}`.
5. **Relationship to `~/bob/sase_usage.md` (*"Drastically improve the 'Usage' view!"*) & cross-modal jump:**
   - *Recommended default:* Keep Launch Control's `u` modal focused on fast live cache inspection and `u` refresh triggers (do not bloat it with historical charts); optionally add a lightweight hint in empty/cold-start Usage states pointing to `Providers · Usage` / `sase usage refresh`, and treat `Statistics → Usage` (`g = All Windows` + Provider Drilldown) as fulfilling the historical depletion-analytics scope of that P3 note.

---

## 8. Recommended Phased Implementation Roadmap

1. **Phase 1 — Rust Usage-History Store & Post-Unlock Recorder (`sase-core` + `sase` pin ratchet):**
   - Implement `crates/sase_core/src/provider_usage/history/` (`llm_provider_usage_history.sqlite` WAL schema, `0600` perms, Day-1 snapshot bootstrap seed, `merge_window`-winner-only collection, change + 15m heartbeat dedup, `provider_usage_record_event`, and 24h-throttled 90d→1h rollup/prune maintenance wired into `sase_chop_state_retention`).
   - Expose PyO3 bindings in `crates/sase_core_py/src/provider_policy/`, add merge/partial-stream/error/tombstone/out-of-order/dedup tests, and ratchet `sase-core-revision.txt`. *Landing Phase 1 first starts accumulating real local usage history immediately.*
2. **Phase 2 — Rust Query Engine & Sawtooth Analytics (`sase-core` + `sase-core-py`):**
   - Implement `provider_usage_history_query` (width-independent base grid, stale-reset filtering, Figure 2 transition classifier, reset-aware `total_burn_pp`/`cycles_consumed`, guarded `pace_ratio` & runout projection, bounded `exhausted_seconds`, secondary-window bottleneck summary, and read-only `agent_artifact_index.sqlite` drilldown attribution).
3. **Phase 3 — Shared Python Loader, Renderers & `sase stats usage` CLI (`sase`):**
   - Build `src/sase/stats/usage/` and Textual-free renderers in `src/sase/stats/render/` (synchronized `FiraCode` eighth-block lanes, drilldown 6-row chart + attribution/cycle panels, pipe-safe Markdown tables, `sase.stats.usage` v1 JSON envelope).
   - Wire `sase stats usage` in `parser_stats.py` and `stats_handler.py`, update `just sync-footprint-catalog`, and regenerate `docs/reference/cli/stats.md`.
4. **Phase 4 — `Statistics → Usage` TUI Integration, Picker Digit `0` & Visual Verification (`sase`):**
   - Register `"usage"` in `src/sase/stats/registry.py` and `"usage": "0"` in `STATISTICS_VIEW_DIGIT_MAP` (fixing `"1–9, 0 jump"` and picker zero tests).
   - Wire `StatisticsPane` early-return loading, `_cache_filter_options` guard, dimmed `" · not applied"` Project chip, `g` grouping (`primary`/`windows`/`cycles`), view-routed `next_row`/`prev_row`/`open_row`/`drill_up` drilldown, stat-only mtime refresh tokens, `StatisticsHelpModal` legends, docs (`admin-center.md`, `usage.md`, `telemetry.md`), and hermetic dark/light/narrow visual snapshot tests (`< 16 ms` p95 navigation).
