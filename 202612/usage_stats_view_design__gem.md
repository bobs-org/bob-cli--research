---
title: "Statistics → Usage View & `sase stats usage`: Architecture, Critique, and Visual Design"
date: 2026-12-18
researcher: gem
task: "~/bob/sase.md#^usage-stats-view"
status: proposal
---

# Statistics → Usage View & `sase stats usage`: Architecture, Critique, and Visual Design

## Executive Summary & Verdict

**Verdict: Build it — it fills a genuine analytical gap that neither `04 Providers` nor Launch Control's `u` modal covers — but adjust six implicit assumptions in the task before writing code.**

The single most important finding from inspecting `sase`, `sase-core`, and `~/.sase/` is that **no subscription-usage time-series history exists on disk today**:

- `~/.sase/llm_provider_usage.json` stores only the **current merged snapshot** per provider (capped at 512 KiB in `sase_core::provider_usage::store`).
- `~/.sase/telemetry/metrics.sqlite` (414 MiB on this host, 47 metrics) tracks token counts, invocation counts, latencies, and `sase_llm_provider_auto_disables_total`, but records **zero** subscription-window utilization samples.

Building `Statistics → Usage` and `sase stats usage` therefore means building **two coupled capabilities** behind one Rust core boundary (`decisions:rust-core-required`):

1. **A dedicated, fail-open Rust usage-history store** (`~/.sase/llm_provider_usage_history.sqlite`) fed directly inside `sase_core::provider_usage::store::record_provider_usage_observation()` — the single write choke point already used by AXE's 60-second `usage` routine, TUI/CLI refreshes, and Claude's passive stream events.
2. **A shared offline query + Rich/Markdown/JSON rendering stack** (`sase.stats.usage` + `sase.stats.render.usage_*`) powering both `Admin Center → Statistics → Usage` (view #10 via the newly shipped fuzzy view picker) and `sase stats usage`, featuring **Synchronized Small-Multiples Lane Charts** (native `FiraCode` eighth-blocks, zero color collisions), **sawtooth-aware burn/pace/cycle analytics**, and a **high-value Provider Drilldown** that decomposes multi-window providers and correlates quota burn against agent runs and models.

---

## 1. Ground-Truth Codebase & Live Data Audit

### 1.1 Current Storage Reality

| Store / Surface | Location | What It Stores Today | Why It Alone Cannot Power Usage Trends |
| :--- | :--- | :--- | :--- |
| Live usage cache | `~/.sase/llm_provider_usage.json` | Latest normalized windows, refresh schedules, active leases (`MAX_STORE_BYTES = 512 KiB`) | Overwrites prior readings on every observation (`docs/reference/providers/usage.md` explicitly states: *"current state, not a history of every sample"*) |
| Local telemetry DB | `~/.sase/telemetry/metrics.sqlite` | 47 Prometheus-style metrics (414 MiB: 163k raw 48h, 265k 5m 30d, 328k 1h 365d) | Records zero subscription-window gauges; token counts are incomplete (e.g., Codex emits no token counters) and are conceptually distinct from plan allowances |
| Provider disables | `~/.sase/llm_provider_disables.json` | Currently active temporary disables only (e.g., `claude` hard-disabled `source: "ace"`) | Self-cleans expired disables; no historical disable log (only `sase_llm_provider_auto_disables_total` counter in telemetry, 11 rows total since Sep 2026) |
| Agent artifact index | `~/.sase/agent_artifact_index.sqlite` | Durable per-run metadata (`llm_provider`, `model`, `effort`, timestamps, durations, outcomes) | Great for *correlating* which models/runs drove depletion, but knows nothing about subscription quota percentages or resets |

### 1.2 Live Provider Window Inventory (Empirical Snapshot)

Inspecting `~/.sase/llm_provider_usage.json` and `sase_core/src/provider_usage/indicator.rs` on this machine shows the exact heterogeneity across the five currently eligible usage providers (`eligible_usage_providers()`):

| Provider | Brand Palette (`provider_palette.py`) | Badge | Headline `weekly_all` Anchor (`indicator.rs`) | Secondary Windows | Key Vendor Quirks |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **`agy`** | `#6E5DE7` / `#A99CF5` | 🪐 | `gemini-weekly` (`model_family: gemini`, 7d) | `gemini-5h` (5h), `3p-weekly` (7d), `3p-5h` (5h) | Untouched `3p-*` windows report `used=0.0`, `resets_at=None`, `period_start=None` until first call |
| **`claude`** | `#FF5F00` / `#FFAF00` | 🎭 | `weekly` (`product: claude`, `dur=None`) | `weekly:claude-fable-5` (`models`), `session` (5h) | `duration_seconds` is `None`; `resets_at` parsed from prose can jitter ±60s; receives both active probes and passive `stream_event` partial updates |
| **`codex`** | `#10A37F` / `#63D9B6` | 🤖 | `codex:primary` (`account`, 7d) | Occasional `codex:secondary` or `unknown`-scope buckets | Known to jump unexpectedly (e.g., +40pp) or reset entire windows early (`~/bob/sase_usage.md`); no telemetry token counters |
| **`grok`** | `#00C8D7` / `#5FE3EF` | 🚀 | `included_weekly` (`account`, 7d) | `included_monthly` (if monthly plan) | Post-reset unified billing omits `creditUsagePercent` (normalized to `0%` used by `grok.rs`); exposes exact `period_start` |
| **`muse`** | `#3D9BFF` / `#8CC4FF` | 🦋 | `weekly` (`account`, `dur=None`) | `session` (5h, `dur=18000s`) | Weekly block intentionally carries `duration_seconds=None`; free `echo`-mint probe |

**Single write choke point verified:** Every active probe (`src/sase/llm_provider/usage/refresh_runner.py` — invoked both inline by `sase_chop_usage_refresh` on AXE's 60s routine and as a proc by TUI/CLI refreshes) and every passive Claude stream event (`src/sase/llm_provider/usage/_claude_passive.py`) funnels through one Rust function: `sase_core::provider_usage::store::record_provider_usage_observation()`.

### 1.3 Existing Statistics & Visual Constraints

- **Fuzzy View Picker (`^stats-fuzzy-views`):** Just shipped (`aa98cadc0a`, `e684bf2608`). `STATISTICS_VIEW_DIGIT_MAP` assigns digits `1`–`9` to the nine existing views (`overview`, `runners`, `projects`, `providers`, `activity`, `macros`, `plans_questions`, `perf`, `footprint`). The picker model (`statistics_view_picker_model.py`) already renders digitless views cleanly (`shortcut or ' '`) and matches by label prefix, keywords, and `cli_name`.
- **Shared TUI + CLI Pattern (`sase stats project`):** `src/sase/stats/project/` + `src/sase/stats/render/` + `src/sase/stats/envelope.py` establish the canonical blueprint: one Rust-backed query object, one injectable `RenderContext(width, color, unicode, now, timezone, machine)`, one Rich composer shared verbatim by TUI and CLI, a pipe-safe Markdown renderer, and a versioned JSON envelope (`schema`, `schema_version: 1`, `generated_at`, `machine`, `query`, `versions`, `data`).
- **Bundled Font Glyph Audit (`src/sase/ace/tui/fonts/`):** Measuring the actual TTF cmaps and horizontal advance metrics (`hmtx`) used by ACE's `resvg_py` visual snapshot pipeline reveals a critical constraint for terminal charting:

| Glyph Family | Codepoints | `FiraCode-Regular/Bold` | `DejaVuSans.ttf` | Advance Width (`em`) | Snapshot / Terminal Implication |
| :--- | :--- | :---: | :---: | :---: | :--- |
| Block elements (`▁▂▃▄▅▆▇█░▒▓`) | `U+2580..259F` | **32 / 32** | 32 / 32 | `0.6154` (exact cell) | Crisp, native monospace everywhere; zero fallback |
| Box drawing (`─│┤└┄┈╭╮╯╰`) | `U+2500..257F` | **128 / 128** | 128 / 128 | `0.6154` (exact cell) | Crisp, native monospace everywhere; zero fallback |
| Geometric gauges (`◐◑◷▲`) | `U+25B2, 25D0..F7` | **Yes** | Yes | `0.6154` (exact cell) | `◐` passes `test_tab_icon_glyphs.py` natively |
| Braille (`⠀..⣿`) | `U+2800..28FF` | **0 / 256** | 256 / 256 | **`0.7324` (+19% wider!)** | Triggers proportional `DejaVuSans` fallback; risks width drift in SVG snapshots |
| Pause symbol (`⏸`) | `U+23F8` | **No** | **No** | Missing | Renders `.notdef` tofu! Use `✕`/`×`/`⊘` or text badge `off` instead |

---

## 2. Critique of the Plan & Justified Requirement Adjustments

### 2.1 Is This Feature a Good Idea?

**Yes — strongly.** SASE currently has three distinct questions users ask about LLM providers, and only two of them are answered today:

1. *"Which provider/model ran how many agents, how fast, and with what success rate?"* → **`Statistics → Providers`** (workload attribution).
2. *"How much quota is left right this second so I know what to launch or disable?"* → **Header indicator + Launch Control `u` modal + `sase usage list`** (real-time operations).
3. *"How fast am I burning through each subscription over days/weeks? Which plans am I starving on vs. wasting money on? When did resets, spikes, or auto-disables happen, and what drove them?"* → **Unanswered today.**

Look at Bryan's own recent workflow in `~/bob/sase.md` (`^drop-grok-upgrade-goog`, `^gem-over-grok`, `^upgrade-gemini-ai`): evaluating whether to drop a $300/mo Grok plan in favor of Google AI Ultra or shift `@xl` pools between Opus and Neon is *literally* a multi-week quota-utilization decision.

Furthermore, this design **cleanly supersedes the depletion-analytics half of the older P3 task in `~/bob/sase_usage.md`** (*"Drastically improve the 'Usage' view! List every window… show statistics that show how/when it was depleted"*). Putting historical trends and depletion analytics inside `Statistics → Usage` — instead of bloating the compact Launch Control `u` modal — gives it the Statistics time-range bar (`t`/`T`/`c`), full-screen chart canvas, `sase stats usage` CLI parity, and keeps the `u` modal fast and focused on live operations.

### 2.2 Six Explicit Requirement Adjustments

Each adjustment below refines or challenges an implicit assumption in `^usage-stats-view`:

| # | Original Requirement / Assumption | Recommended Adjustment | Why This Is Justified |
| :-: | :--- | :--- | :--- |
| **1** | Implies usage trends can be plotted immediately over `7d`/`30d`/`90d` | **Add Phase 1 dedicated Rust history recording first + first-class cold-start & partial-coverage UX** | No subscription-usage history exists on disk today. Shipping the lightweight recorder first starts accumulating real data immediately; on Day 1, the view must still show live readings + an honest *"History recording started <date>"* banner rather than an empty/broken screen. |
| **2** | *"overview of the usage trend for enabled providers"* | **Define "enabled providers" as `eligible_usage_providers()` — explicitly *including* temporarily routing-disabled providers** | In SASE, hitting 100% triggers a temporary routing disable (`llm_provider_disables.json`, e.g., Claude right now). Hiding routing-disabled providers would make the #1 exhausted provider vanish from the Usage view! Exclude only collection-disabled/hidden providers by default, with `-I/--include-inactive` (not `-D/--include-disabled`, which is ambiguous) to include retired/historical ones. |
| **3** | *"a useful graph showing this trend"* (unspecified axis & multi-window rule) | **Plot `Used % (0–100%)` on trend graphs; keep `Remaining %` on live badges; plot each provider's `weekly_all` anchor in overview** | `glossary:usage-window` forbids averaging or merging overlapping windows. Plotting **Used %** gives natural upward burn curves, clean multi-week peak skylines (`30d`/`90d`), positive burn rates (`+18 pp/d`), and intuitive ceiling hits at `100%`, while pairing `X% used · Y% left` in cards preserves consistency with the header bar's `% left` convention. |
| **4** | *"support drilling down into a specific provider… If there are none, maybe we don't need drilldown support?"* | **YES — keep Provider Drilldown as a core feature, not optional** | Thinking hard reveals **four high-value details impossible in an all-provider overview**: (1) expanding all secondary windows (`gemini-5h`, `3p-weekly`, `weekly:claude-fable-5`, `session`), (2) overlaying ideal even-burn pace + projected runout + `75%`/`90%` threshold rails, (3) cycle-by-cycle depletion & anomaly ledger (early resets, sudden spikes), and (4) correlated agent/model burn drivers from `agent_artifact_index.sqlite`. |
| **5** | Unspecified chart rendering style (temptation: 5-line Braille overlay) | **Use Synchronized Small-Multiples Lanes (native `FiraCode` eighth-blocks `▁`–`█`), not a 5-line Braille overlay** | Terminal cells hold one ANSI foreground color: 5 overlapping Braille curves collide and erase each other whenever providers cluster near `0–25%`. Moreover, `FiraCode` has `0/256` Braille glyphs (`DejaVuSans` fallback is +19% wider). Synchronized stacked lanes give 24–48 vertical levels, zero collisions, instant cross-provider failover reading, and crisp ASCII/Markdown degradation. |
| **6** | View placement, scope, and offline behavior | **Make `Usage` strictly offline read-only, global (not project-scoped), placed after `Providers` in `VIEW_ORDER` without breaking digits `1`–`9`** | Subscription allowances are account/machine-wide, not per-project (hide the Project chip like `Footprint`). Never run provider CLIs from `sase stats usage` or TUI view switches (`sase usage refresh` owns probing). Leaving `STATISTICS_VIEW_DIGIT_MAP` `1`–`9` intact preserves existing muscle memory while `v` → `u` → `Enter` jumps directly to `Usage` (the only view starting with `U`). |

---

## 3. Storage & Backend Architecture (`sase-core`)

### 3.1 Storage Trade-Off Analysis

| Criterion | Option A: Telemetry `metrics.sqlite` | Option B: Append-Only JSONL Log | **Option C (Recommended): Dedicated `llm_provider_usage_history.sqlite`** |
| :--- | :--- | :--- | :--- |
| Independence from `telemetry.enabled` | **No** — disabling perf telemetry breaks Usage history | Yes | **Yes** — follows `llm_provider.usage_metrics.enabled` |
| Preserves `resets_at`, `period_start`, `vendor_state`, `account_generation`, `source` | **No** — scalar float + `labels_json` only; `resets_at` in labels causes cardinality explosion | Yes | **Yes** — typed columns + normalized window metadata |
| Multi-process gauge semantics (`pid=NNN`) | **Broken** — `range_from_rows` merges distinct `source` PIDs via sum/mean and overwrites min/max | Safe with lock, but partial lines risk corruption | **Atomic** — SQLite WAL + `busy_timeout = 250ms` inside `sase_core` |
| Accurate reset & anomaly detection after 30d rollup | **Lost** — generic `rollup_1h` cannot separate scheduled reset from mid-window Codex drop | Full raw until byte-truncation unexpectedly drops old days | **Exact** — explicit `usage_cycles` + `usage_events` tables preserved indefinitely; `usage_rollup_1h` stores `delta_used_pos`, `reset_count`, `exhausted_seconds` |
| Query speed on `90d`/`all` & disk footprint | Contends with 414 MiB DB and 15s flushes | O(N) full-file scan every load | **< 5 ms indexed queries; ~10–15 MiB/year** with dedup + 90d raw / 1h rollup |
| Fits `decisions:rust-core-required` | Partially (Python stubs + flusher risks losing short-lived CLI/chop writes) | Needs custom parser | **100% Rust-owned** inside `sase_core::provider_usage::history` |

### 3.2 Dedicated SQLite Schema (`~/.sase/llm_provider_usage_history.sqlite`)

Hosted alongside `~/.sase/llm_provider_usage.json`, opened in WAL mode with `synchronous = NORMAL`, `busy_timeout = 250ms`, and the same corruption-quarantine helper pattern used by `sase_core::telemetry::store`:

```sql
-- Schema version & recording start watermark
CREATE TABLE meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

-- Latest descriptive metadata per (provider, window_key) so sample rows stay tiny
CREATE TABLE window_meta (
    provider          TEXT NOT NULL,
    window_key        TEXT NOT NULL,
    label             TEXT NOT NULL,
    applicability_json TEXT NOT NULL,
    duration_seconds  REAL,
    weekly_all        INTEGER NOT NULL DEFAULT 0,
    first_seen_at     REAL NOT NULL,
    last_seen_at      REAL NOT NULL,
    PRIMARY KEY (provider, window_key)
);

-- Raw deduplicated observations (retained 90 days; rolled into usage_rollup_1h afterward)
CREATE TABLE usage_samples (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    observed_at         REAL NOT NULL,
    provider            TEXT NOT NULL,
    context_id          TEXT NOT NULL,
    account_generation  INTEGER NOT NULL,
    window_key          TEXT NOT NULL,
    used_percent        REAL NOT NULL,
    exceeded_by_percent REAL,
    resets_at           REAL,
    period_start        REAL,
    duration_seconds    REAL,
    vendor_state        TEXT NOT NULL,   -- allowed | warning | rejected | unknown
    source              TEXT NOT NULL    -- probe | stream_event
);
CREATE INDEX idx_usage_samples_lookup
    ON usage_samples (provider, window_key, account_generation, observed_at);
CREATE INDEX idx_usage_samples_time
    ON usage_samples (observed_at);

-- Hourly rollups for samples older than 90 days (retained 2 years)
CREATE TABLE usage_rollup_1h (
    bucket_ts           INTEGER NOT NULL, -- UTC hour floor
    provider            TEXT NOT NULL,
    context_id          TEXT NOT NULL,
    account_generation  INTEGER NOT NULL,
    window_key          TEXT NOT NULL,
    sample_count        INTEGER NOT NULL,
    first_used          REAL NOT NULL,
    last_used           REAL NOT NULL,
    min_used            REAL NOT NULL,
    max_used            REAL NOT NULL,
    delta_used_pos      REAL NOT NULL,    -- sum of positive intra-cycle deltas only
    exhausted_seconds   REAL NOT NULL,    -- wall time at >=100% or rejected
    reset_count         INTEGER NOT NULL,
    PRIMARY KEY (bucket_ts, provider, context_id, account_generation, window_key)
);

-- Durable billing/quota cycle summaries (retained indefinitely; ~300-600 rows/year)
CREATE TABLE usage_cycles (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    provider            TEXT NOT NULL,
    context_id          TEXT NOT NULL,
    account_generation  INTEGER NOT NULL,
    window_key          TEXT NOT NULL,
    cycle_start_at      REAL NOT NULL,
    cycle_end_at        REAL,             -- NULL while active; set on reset
    expected_reset_at   REAL,
    peak_used_percent   REAL NOT NULL,
    total_burn_pp       REAL NOT NULL,
    first_exhausted_at  REAL,             -- first sample >= 100% or rejected
    exhausted_seconds   REAL NOT NULL DEFAULT 0,
    anomaly_count       INTEGER NOT NULL DEFAULT 0,
    closed_reason       TEXT              -- scheduled_reset | early_reset | account_change
);
CREATE INDEX idx_usage_cycles_lookup
    ON usage_cycles (provider, window_key, cycle_start_at);

-- Discrete operational & anomaly events (retained indefinitely)
CREATE TABLE usage_events (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    ts                  REAL NOT NULL,
    provider            TEXT NOT NULL,
    window_key          TEXT,             -- NULL for provider-wide events (auto_disable, collector)
    kind                TEXT NOT NULL,    -- scheduled_reset | early_reset | usage_spike | auto_disable | collector_failing | collector_recovered
    delta_pp            REAL,
    detail_json         TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX idx_usage_events_lookup
    ON usage_events (provider, ts);
```

### 3.3 Write Path, Dedup Policy, and Storage Budget

- **Hook point:** Inside `sase_core::provider_usage::store::record_provider_usage_observation()`, **immediately after** `write_state_unlocked()` succeeds (and after validation, account-generation fencing, and alias normalization via `compatibility::normalize_window_identity()`).
- **Fail-open guarantee:** History writes run outside `llm_provider_usage.lock` (using SQLite's own WAL locking). Any SQLite error is logged/counted as a diagnostic and **never** causes `record_provider_usage_observation()` to fail or block live usage snapshots.
- **Change + Heartbeat deduplication:** For each incoming window, compare against the most recent row for `(provider, window_key, context_id, account_generation)`:
  - Insert a new row if **any** of:
    1. No prior sample exists (or `account_generation` changed).
    2. `|used_percent - prev.used_percent| >= 0.05` (captures every real movement, including sub-percent `agy` movements, while ignoring noise).
    3. `resets_at` shifted by `> 60s` (ignores sub-minute prose rounding jitter on Claude).
    4. `vendor_state` or `exceeded_by_percent` changed.
    5. `observed_at - prev.observed_at >= 900.0` (15-minute heartbeat — **crucial** so flat usage at `34%` is provably distinct from a collector outage or powered-off machine!).
- **Day-1 bootstrap seed:** When `llm_provider_usage_history.sqlite` is first initialized and `llm_provider_usage.json` already contains valid windows, seed one initial row per current window at its `observed_at` timestamp and set `meta['recording_started_at']`.
- **Auto-disable event hook:** Add one fail-open call `record_provider_usage_event(provider, kind="auto_disable", ...)` inside `sase.llm_provider.usage_limit_disable._handle_possible_usage_limit()` right beside `LLM_PROVIDER_AUTO_DISABLES.inc()` (and similarly on collector `ok ↔ failing` transitions in `record_provider_usage_refresh_attempt()`).
- **Disk math:** 5 providers × ~2.5 windows × ~96–120 deduped rows/day ≈ **1,200–1,500 rows/day** (~450k rows/year). Keeping 90 days raw (~120k rows ≈ 9 MiB) + 2 years of 1h rollups (~150k rows ≈ 6 MiB) + permanent cycles/events (< 1 MiB) holds steady at **~10–15 MiB total** (less than 4% of `metrics.sqlite`).
- **Maintenance:** Rollup + prune runs inside `sase_chop_state_retention` (at most once per 24h via timestamp in `meta`) — **never** on read queries.

---

## 4. Core Analytics, Reset Classification & Domain Math

Subscription allowances are **periodic sawtooth waves**, not unbounded counters. Naive averages or end-minus-start deltas produce misleading or negative numbers the moment a reset occurs inside the selected range. Every analytical computation below belongs in `sase-core` (`provider_usage_history_query`) so the TUI, `sase stats usage`, and JSON output agree bit-for-bit.

### 4.1 Consecutive-Sample Transition Classifier

```mermaid
---
title: "How are consecutive usage samples classified?"
accTitle: "Consecutive usage sample transition classifier"
accDescr: "Decision tree classifying two consecutive window samples into account change, scheduled reset, early drop anomaly, usage spike, or normal burn."
config:
  layout: dagre
  flowchart:
    rankSpacing: 16
    nodeSpacing: 14
    wrappingWidth: 170
---
flowchart TD
  Q1{{"`**Account changed?**`"}}
  Q2{{"`**Reset +>10m?**`"}}
  Q3{{"`**Drop >=10pp?**`"}}
  Q4{{"`**Past reset?**`"}}
  Q5{{"`**Jump >=25pp?**`"}}

  ACCT["`**New segment**<br/>Zero delta`"]
  RESET["`**Scheduled reset**<br/>Close cycle · ↻`"]
  EARLY["`**Early drop**<br/>Anomaly · no neg`"]
  SPIKE["`**Usage spike**<br/>Add burn + ▲`"]
  BURN["`**Normal burn**<br/>Add max(0, Δ)`"]

  Q1 -->|Yes| ACCT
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
  class ACCT,RESET,BURN outcome
  class EARLY,SPIKE risk
```

*Figure 1: Comparing each consecutive sample's `account_generation`, `resets_at` jump (`> 10 min` tolerance to ignore Claude prose rounding jitter), and `used_percent` delta separates real consumption from scheduled resets, unexpected early vendor drops (such as Codex mid-window resets), and short-interval quota spikes (`>= 25 pp` within `<= 15 min`).*

*(Note: This exact classifier also produces the durable `usage_events` stream that future notification work in `~/bob/sase_usage.md` — "Start sending a sase notification when usage is unexpectedly increased" — can subscribe to directly without duplicating detection logic.)*

### 4.2 Deterministic Metrics Computed by `provider_usage_history_query`

1. **Primary ("Anchor") Window Selection:** Reuse `sase_core::provider_usage::indicator::is_weekly_all_window()` so the Overview chart's default window for every provider matches the TUI header indicator (`agy:gemini-weekly`, `claude:weekly`, `codex:codex:primary`, `grok:included_weekly`, `muse:weekly`). If a future provider has no `weekly_all` window, fall back deterministically to longest-duration account/all-model window, then tightest current window — always naming the selected `window_key` explicitly.
2. **Reset-Aware Cumulative Burn (`total_burn_pp` & `cycles_consumed`):**
   - Sum `max(0.0, curr.used_percent - prev.used_percent)` across all intra-segment `BURN` and `SPIKE` transitions; ignore negative deltas and reset drops.
   - `cycles_consumed = total_burn_pp / 100.0` (e.g., `2.45×` over 30d = 2.45 full weekly allowances consumed).
3. **Burn Rate (`burn_pp_per_day` / `burn_pp_per_hour`):**
   - For weekly/monthly windows: `total_burn_pp / observed_coverage_days` (guarded: requires `>= 2h` of coverage to report a rate, otherwise `null` / `—`).
   - For 5-hour session windows: report `pp/hour`.
4. **Cycle Pace Ratio & Projection (Live Ranges Ending at "Now" Only):**
   - Resolve `effective_duration`: explicit `duration_seconds`, else `604_800s` for `weekly`/`weekly_all` windows (Claude, Muse), `18_000s` for `session`.
   - Resolve `cycle_start = period_start.unwrap_or(resets_at - effective_duration)` when `resets_at` is known.
   - `elapsed_pct = clamp(((now - cycle_start) / effective_duration) * 100, 0, 100)`.
   - **`pace_ratio = used_percent / elapsed_pct`** (suppressed when `resets_at` is `None` [e.g. untouched `agy:3p-*`], or when `elapsed_pct < 5%` / `< 1h` into a weekly cycle, avoiding absurd `40×` division spikes right after a reset!).
   - **Projected Outcome at Reset:**
     - If already `>= 100%` or `vendor_state == rejected`: `status = "exhausted"`, show time until reset (`resets in 1d 12h`).
     - Else estimate `projected_rate` using a conservative blend (`0.6 × cycle_to_date_rate + 0.4 × trailing_24h_rate`, or pure `cycle_to_date_rate` when `< 24h` elapsed):
       - If `used_percent + projected_rate * remaining_time >= 100`: `status = "will_exhaust"`, `eta_seconds = (100 - used_percent) / projected_rate`, `early_by_seconds = time_to_reset - eta_seconds`.
       - Else: `status = "on_track"`, `projected_at_reset = used_percent + projected_rate * remaining_time`.
5. **Time Exhausted & Wall-Hit Count:**
   - Integrate wall-clock intervals between consecutive samples where `prev.used_percent >= 100.0` (or `vendor_state == "rejected"`) **and** the gap `curr.observed_at - prev.observed_at <= max(2 * heartbeat, 1800s)` (bounded so offline gaps don't inflate exhaustion hours!).
6. **Sample Coverage & Explicit Gaps (`coverage_ratio`):**
   - Divide the requested `[start_ts, end_ts)` into `N` display buckets (matching terminal plot width, e.g. `40–100` columns; or fixed hour/day buckets for JSON/Markdown).
   - A bucket with **no sample** and whose surrounding gap exceeds `max(2 * cadence, 1800s)` is emitted as `value: null` (`missing` / gap), **never** coerced to `0.0` and **never** linearly interpolated across outages!
   - Within a populated bucket, emit `(last_used, max_used, min_used, delta_pos, has_reset, has_disable, has_anomaly)` so wide ranges (`30d`, `90d`) preserve peak spikes and reset markers without averaging them away!
7. **Drilldown Attribution (`agent_artifact_index.sqlite` Read-Only Join):**
   - When drilling into one provider (`provider = Some(p)`), query `agent_artifact_index.sqlite` over the exact same `[start_ts, end_ts)` (reusing `sase_core::agent_stats::run` index queries):
     - Per-model run counts, shares, success rates, and mean durations for provider `p`.
     - Per-bucket run counts aligned to the top 5 steepest `+Δpp` burn buckets (identifying *"Dec 13 08:00–16:00: +42 pp across 68 runs, top model claude-opus-4-6 (51)"*).
     - Best-effort telemetry token summary (`sase_llm_input_tokens_total`, `sase_llm_output_tokens_total`, `sase_llm_cache_read_tokens_total`) when `telemetry.enabled == true` and rows exist (explicitly marked `—` when absent, e.g. Codex).

---

## 5. Visual & Interaction Design (Intuitive, Reliable, Beautiful)

### 5.1 Design Language & Consistency With SASE Admin Center

- **Palette discipline:**
  - **Provider series identity** uses `sase.integrations.provider_palette.provider_style_for(provider)` (`agy=#6E5DE7`, `claude=#FF5F00`, `codex=#10A37F`, `grok=#00C8D7`, `muse=#3D9BFF`) + `provider_badges.py` emoji (`🪐 🎭 🤖 🚀 🦋`) — the exact visual language users already recognize on Agents, Launch Control, and `Projects`.
  - **Live remaining-capacity callouts** reuse `sase.ace.tui.widgets._usage_indicator_palette.usage_percent_color(remaining, dark=...)` (the WCAG-checked 10-bucket fuel gradient from `#65C3ED` full blue down to `#FF5F6D` critical red).
  - **Chart warning/critical tinting:** Within each provider's lane, columns in `[0%, warn_percent)` paint in the provider's brand hue; columns in `[warn_percent, critical_percent)` tint toward `#FFD700` (gold); columns `>= critical_percent` / `100%` paint in `#FF5F5F` (critical red) — so danger pops off the screen *even when scanning 5 providers in a fraction of a second*.
  - **Glyph safety:** Every structural/chart glyph is drawn from verified native `FiraCode` codepoints (`▁▂▃▄▅▆▇█`, `─│┤└┄░`, `▲`, `◐` as the view glyph) plus `↻` and `✕` (already verified in `DejaVuSans.ttf` and used in SASE's header indicator and telemetry tiles). Never use `⏸` (absent from all bundled fonts) or Braille (0/256 in `FiraCode`, +19% width drift in `DejaVuSans`).
  - **ASCII & Markdown graceful degradation:** Controlled through `RenderContext.unicode` (`_.:-=+*#` spark/lane blocks, `|`/`-` axes, `R`/`X`/`!` markers) — matching `sase/stats/render/primitives.py`.

### 5.2 Overview Surface (`All Enabled Providers`)

Structured into three scannable bands inside the existing `StatisticsPane` shell (`#statistics-tiles` + `#statistics-body`):

1. **Top Hero Strip (5 Fixed-Geometry Tiles in `#statistics-tiles`, matching `Overview` and `Perf`):**
   - **Tightest Now:** Lowest remaining % among enabled primary windows (e.g., `0% left` / `🎭 claude weekly`, colored by `status_color`).
   - **Active Headroom:** Count of healthy (`>= 20% left`) vs low/exhausted providers (e.g., `4 / 5 healthy` / `1 exhausted`).
   - **Quota Burned (Range):** Total primary-window cycles consumed across enabled providers (e.g., `1.73× cycles` / `↑ 18% vs prev` when prior window has coverage).
   - **Exhausted Time:** Summed provider-hours at 100% / rejected in range (e.g., `31h 12m` / `1 auto-disable`).
   - **Next Reset:** Nearest upcoming primary-window reset (e.g., `1d 12h` / `🎭 claude Dec 19 19:00`).

2. **Hero Visualization: Synchronized Small-Multiples Lane Chart (Default `g = Primary`):**

```text
╭─ Usage Trend · Primary Windows · Last 7 days (Dec 11 – Dec 18) ──────────── 0–100% used ──╮
│                                                                                           │
│ 🪐 AGY     gemini-wk  100┤                                                     21% used   │
│                        50┤                                                ▁▂▃  79% left   │
│                         0└······························↻─────────────▁▂▃▄████  1.6× pace │
│                                                                                           │
│ 🎭 CLAUDE  weekly     100┤             ▁▃▅▇██████████████████████████████████ 100% used   │
│                        50┤      ▁▂▄▆█████████████████████████████████████████   0% left   │
│                         0└───────████████████████████████████████████████████  off · 1d12h│
│                                                                                           │
│ 🤖 CODEX   primary    100┤         ▆█                                          34% used   │
│                        50┤    ▁▃▅▇████                          ▁▂▃▄▆▇███████  66% left   │
│                         0└─────████████↻─────────────────▁▂▃▄▅▆▇█████████████  0.7× pace  │
│                                                                                           │
│ 🚀 GROK    weekly     100┤                                                      1% used   │
│                        50┤                       ▁▂▃▄▅                         99% left   │
│                         0└─────────────▁▂▃▄▅▆▇█████████↻───────────────────▁▁  0.1× pace  │
│                                                                                           │
│ 🦋 MUSE    weekly     100┤                                                     15% used   │
│                        50┤                                                     85% left   │
│                         0└─────────────────────────────↻──────▁▂▃▃▄▄▅▅▆▆▆▆▆▆▆  0.2× pace  │
│                            Dec 11     Dec 12     Dec 13     Dec 14     Dec 15  Dec 16 Now │
│                                                                                           │
│  █ used % (0–100%)   · no data gap   ↻ reset   ✕ auto-disable   ▲ anomaly                 │
╰───────────────────────────────────────────────────────────────────────────────────────────╯
```

*Why this chart works:*
- **24 vertical levels per 3-row lane** (`3 × 8` eighth-blocks = ~4% precision; bumps to 4 rows = 32 levels when `<= 3` providers are visible).
- **Vertical eye alignment** instantly reveals multi-provider failover choreography (Claude hits 100% → Codex and Agy climb).
- **Right-rail live callout** gives exact `used %`, `left %` (in the 10-bucket palette), and `pace` / `off · countdown` without eye-hopping to a separate table.
- **Honest gap encoding:** Unrecorded spans render as dim `·` along the baseline (`0└······`) instead of fake zeroes or interpolated bridges.

3. **Interactive Provider Summary Table (Below the Graph — `j`/`k` + `Enter` to Drill In!):**

```text
╭─ Providers · Press Enter to drill into a provider ────────────────────────────────────────╮
│   Provider   Anchor Window  Left / Used     Pace       Burn/d   Cycles  Exhausted  Reset  │
│ ▸ 🎭 CLAUDE  weekly          0%  (100%)  ✕ exhausted   +18.4pp   1.00×   31h 12m   1d12h  │
│   🪐 AGY     gemini-wk      79%   (21%)  ! 1.6× fast   +22.6pp   0.21×        —    6d01h  │
│   🤖 CODEX   primary        66%   (34%)  ✓ 0.7× ok     +11.2pp   0.89×        —    3d10h  │
│   🦋 MUSE    weekly         85%   (15%)  ✓ 0.2× low     +3.3pp   0.15×        —    2d12h  │
│   🚀 GROK    weekly         99%    (1%)  ✓ 0.1× idle    +1.4pp   0.46×        —    6d07h  │
╰───────────────────────────────────────────────────────────────────────────────────────────╯
```

Default sort: **attention-first** (exhausted / fastest-burning / tightest headroom at top — matching how operators triage capacity!).

### 5.3 Grouping Modes via `g` (`cycle_group`)

Consistent with `Projects`, `Macros`, `Perf`, and `Footprint`, pressing `g` (or CLI `-g/--group-by`) cycles the view's granularity without leaving the tab:

1. **`primary` (Default):** One `weekly_all` anchor lane per enabled provider + provider summary table.
2. **`windows` ("All Windows"):** Expands every observed window grouped under its provider header (e.g., `agy` → `gemini-wk`, `gemini-5h`, `3p-wk`, `3p-5h`; `claude` → `weekly`, `weekly:fable`, `session`; `muse` → `weekly`, `session`), each with its own synchronized 2-row lane and row metrics — directly realizing the multi-window vision from `~/bob/sase_usage.md`.
3. **`cycles` ("By Cycle"):** Compares billing cycles across providers over `30d`/`90d`/`all` (cycle window, peak %, time to exhaustion, total pp burned, resets, anomalies) — ideal for subscription ROI audits!

### 5.4 Provider Drilldown (`Enter` in TUI / `sase stats usage -p <provider>` in CLI)

Pressing `Enter` on a highlighted provider row (or clicking it) transitions cleanly into Provider Drilldown; pressing `Backspace` returns to All Enabled Providers (reusing `next_row`, `prev_row`, `open_row`, `drill_up` already defined in `StatisticsPaneKeymaps`!).

**What Provider Drilldown renders (and why it earns its place):**

1. **Provider Status Banner:** Plan (`SuperGrok Heavy`, etc.), account mode (`subscription`), active temporary disable badge (`hard-disabled by ace · expires in 2d 8h`), collector health (`✓ ok`, `⚠ degraded`, `✕ failing`), sample count, and `% coverage` in range.
2. **5 Drilldown Hero Tiles:** `Tightest Now` (`% left` / `% used`), `Burn Rate` (`+pp/d` + peak day), `Cycles Used` (`N.NN×` + resets + auto-disables), `Exhausted` (duration + `% of range`), `Next Reset` (countdown + exact local timestamp).
3. **Expanded Multi-Window Trend Panel:**
   - **Primary / Selected Window (6 rows tall = 48 vertical levels = ~2% precision!)** featuring:
     - Horizontal dashed `75%` warn (gold) and `90%` critical (red) rails (`┄`).
     - Subtle `·` **ideal even-burn pace diagonal** (`0%` at `cycle_start` → `100%` at `resets_at`) so over-burning vs under-burning is visually obvious at a glance.
     - Event markers (`↻` reset, `✕` auto-disable, `▲` anomaly) on the axis.
   - **All Secondary Windows** stacked below on the exact same X-axis (3 rows each), with `j`/`k` allowing the user to highlight which window's cycle ledger is focused (or `g` cycling `windows` ↔ `cycles`).
4. **Side-by-Side Bottom Panels (Stacked below 108 cols, matching `Runners` and `Perf`):**
   - **Left — Depletion Drivers (this machine):**
     - *Top Burn Bursts:* Top 5 steepest `+Δpp` intervals (4h or 1d buckets depending on range) paired with exact **agent runs** and **dominant model** from `agent_artifact_index.sqlite`.
     - *Models on `<PROVIDER>`:* Run count, share bar, and (when telemetry is enabled and present) input/output/cache token totals.
   - **Right — Cycles & Events Ledger:**
     - *Cycles in Range:* Start → End, Peak %, Depleted In (time to 100%, or `—` if never hit), Exhausted Duration.
     - *Events & Anomalies:* Chronological list of resets (`↻`), auto-disables (`✕`), unexpected early drops, and sudden jumps (`▲`), plus collector outage windows if any.

### 5.5 Responsive Breakpoints & TUI Performance (`tui_perf.md`)

- **Wide (`>= 120` cols):** 5 hero tiles + full-width lanes + side-by-side bottom panels in drilldown.
- **Medium (`80–119` cols):** Compact tile captions, trimmed table columns (drop `Exhausted` when all zero, compact `Left (Used)`), stacked drilldown bottom panels below `108` cols (`_USAGE_STACK_BELOW_WIDTH = 108`).
- **Narrow (`< 80` cols):** Hide tiles if needed or compact to 2 lines, 2-row lanes without right-rail pace text (shown in table below), narrow table (`Provider`, `Left`, `Pace`, `Reset`).
- **Event-loop discipline (`tui_perf.md`):**
  - All SQLite & artifact-index queries run in `StatisticsPane`'s existing exclusive thread worker (`run_worker(..., thread=True)`).
  - `j`/`k` row highlight repaints inline in `< 2 ms` (zero I/O, zero worker restart).
  - Auto-refresh on the 30s Statistics timer checks an `(mtime_ns, size)` change token on `llm_provider_usage.json`, `llm_provider_usage_history.sqlite` (+ `-wal`), and `llm_provider_disables.json`, skipping unchanged ticks (rule 14).
  - **Strictly offline:** Never spawns provider CLIs on open, range change, or refresh (`r` reloads local stores only; hint notes `sase usage refresh` / Launch Control `u` for live probes).

### 5.6 `sase stats usage` CLI Contract (`cli_rules.md` Compliant)

Registers alongside `project` under `sase stats` (`src/sase/main/parser_stats.py` & `src/sase/main/stats_handler_usage.py`), with options sorted alphabetically and every long option paired with a short alias:

```text
usage: sase stats usage [-h] [-f {json,markdown,rich}]
                        [-g {cycles,primary,windows}] [-I] [-j]
                        [-p PROVIDER] [-r RANGE] [-w WINDOW]
```

| Option | Short | Description | Default |
| :--- | :---: | :--- | :--- |
| `--format` | `-f` | Output format (`json`, `markdown`, `rich`) | `rich` |
| `--group-by` | `-g` | Grouping (`primary`, `windows`, `cycles`) | `primary` (overview) / `windows` (single `-p`) |
| `--help` | `-h` | Show help, metric definitions epilog, and examples | — |
| `--include-inactive` | `-I` | Include collection-disabled/hidden providers with history in range | `false` |
| `--json` | `-j` | Shorthand for `--format json` | `false` |
| `--provider` | `-p` | Filter to provider (`ValueKind.PROVIDER` completion; repeatable; 1 provider = drilldown!) | all eligible |
| `--range` | `-r` | `today`, `24h`, `7d`, `30d`, `90d`, `all`, `Nh/Nd/Nw`, `YYYY-MM`, `YYYY-MM-DD`, `START..END` | `7d` |
| `--window` | `-w` | Focus one exact window key (valid with single `-p`) | provider anchor |

**Behavior parity with `sase stats project`:**
- Zero `-p`: Renders the exact same Overview (tiles/summary card + synchronized lanes chart + provider table + coverage note + legend) via the shared `render_usage_stats(view, group_by, ctx)` function!
- Single `-p claude`: Automatically switches to the full **Provider Drilldown** (exact same pattern as `sase stats project -p sase`).
- Multiple `-p claude -p codex`: Renders a filtered 2-provider overview comparison!
- `-f json` / `-j`: Emits the shared versioned stats envelope (`schema: "sase.stats.usage"`, `schema_version: 1`) containing `recording_started_at`, `coverage`, `providers[]` (current state, summary stats, active disable, collector health, per-window bucketed time series, cycles, events), and `drilldown` (when single-provider: `models[]`, `top_burn_buckets[]`, optional `tokens`).
- `-f markdown`: Pipe-safe GFM report with no ANSI escapes, plain-text sparkline/trend rows, Markdown tables, definitions footer, and provenance line (`Generated by ...`).

---

## 6. Recommended Solution & Implementation Roadmap

### Architecture Summary

1. **Rust Core (`sase-core`, `crates/sase_core/src/provider_usage/history/`):**
   - Owns `~/.sase/llm_provider_usage_history.sqlite` (schema, dedup+15m heartbeat writer, Day-1 snapshot bootstrap, WAL concurrency, corruption quarantine, 90d raw → 1h rollup maintenance).
   - Hooks fail-open recording directly inside `record_provider_usage_observation()`, `record_provider_usage_refresh_attempt()` (collector health transitions), and exposes `provider_usage_record_event()` for `usage_limit_disable.py`.
   - Exposes `provider_usage_history_query(sase_home, request)` returning one typed wire payload combining live snapshot + active disables + history series + reset/anomaly classification + cycle summaries + (on drilldown) `agent_artifact_index.sqlite` run/model correlation.
2. **Shared Python Domain & Render Layer (`sase`, `src/sase/stats/usage/` + `src/sase/stats/render/usage_*.py`):**
   - Thin facade `load_usage_stats(UsageStatsQuery)` calling the Rust binding (plus optional telemetry token enrichment when enabled).
   - Pure, Textual-free Rich renderers (`render_usage_stats`, `render_usage_drilldown`, `render_usage_lanes_chart`) and Markdown renderer (`render_usage_stats_markdown`), all taking `RenderContext`.
   - Shared versioned envelope `usage_stats_envelope()` in `src/sase/stats/envelope.py`.
3. **TUI + CLI Integration:**
   - Add `"usage"` to `STATISTICS_VIEW_SPECS` in `src/sase/stats/registry.py` right after `"providers"` with glyph `"◐"`, `cli_name="usage"`, `groupings=("primary", "windows", "cycles")`, and rich search keywords (`quota`, `limits`, `allowance`, `burn`, `capacity`, `windows`, `subscription`, `reset`). Keep `STATISTICS_VIEW_DIGIT_MAP` `1`–`9` unchanged.
   - Wire `StatisticsPane` (`statistics_pane_usage.py` mixin, `j/k` + `Enter` / `Backspace` drilldown, mtime change token, `StatisticsHelpModal` Usage methodology section, `StatisticsSessionState`).
   - Wire `sase stats usage` in `parser_stats.py` and `stats_handler_usage.py`, regenerate `docs/reference/cli/stats.md`, and add unit + visual snapshot tests (using `sase/testing/usage_synthetic.py` fixtures so goldens never touch real `~/.sase`).

### Phased Rollout Plan (Recommended Epic Shape)

| Phase | Repo(s) | Scope | Why This Order Matters |
| :---: | :--- | :--- | :--- |
| **1** | `sase-core` + `sase` (pin bump) | SQLite history store, fail-open recorder hook inside `record_provider_usage_observation`, Day-1 bootstrap seed, `auto_disable` event hook, retention chop integration | **Ship immediately** so real usage history begins accumulating in `~/.sase/llm_provider_usage_history.sqlite` right away! |
| **2** | `sase-core` + `sase-core-py` | `provider_usage_history_query` Rust query engine: bucket resampling, reset/early-drop/spike classifier, pace/ETA math, cycle summaries, `agent_artifact_index` drilldown join, comprehensive unit tests | Locks down all domain math and edge cases (Claude prose jitter, Codex drops, untouched `agy` 3p windows, account-generation fences) before UI work |
| **3** | `sase` | `sase.stats.usage` loader, shared Rich lanes/drilldown/table renderers, Markdown & JSON envelope, `sase stats usage` CLI + tests + CLI reference docs | Delivers end-to-end usable CLI (`sase stats usage` & `sase stats usage -p claude`) and exercises every renderer across 60/80/120/160 widths |
| **4** | `sase` | `Statistics → Usage` TUI view, fuzzy picker registration, `j/k`/`Enter`/`Backspace` provider drilldown, `g` grouping, `StatisticsHelpModal`, visual snapshot goldens & glyph audit | Thin Textual shell over Phase 3's already-tested renderers; verifies zero event-loop stalls and pixel-crisp `FiraCode` rendering |

### Governing SASE Decisions & Glossary Cited

- `decisions:rust-core-required` — Shared history store, transition classifier, pace/burn math, and query contract belong in `sase-core` with no Python fallback.
- `glossary:usage-window` — Overlapping usage windows are independent and are never added, averaged, or merged.
- `decisions:corpus-before-mechanism` — Avoid speculative ML forecasting or multi-machine sync before single-host history proves its value; keep projections simple, transparent, and inspectable.
- `sase/memory/tui_perf.md` — Off-thread workers, inline `j/k` highlight repaints, stat-only mtime refresh tokens, zero provider subprocesses in UI/stats paths.
- `sase/memory/cli_rules.md` — Alphabetical flags, short aliases for every public long option, rich colored output by default, excellent `-h` epilog with definitions and examples.

### Open Questions for Bryan (Before Planning / Implementation)

1. **Default chart orientation:** Confirm **Used % (`0% → 100%` upward burn)** as the default trend Y-axis (with `% left` prominently shown on every card/row), or do you strongly prefer **Remaining % (`100% → 0%` fuel-tank burn-down)** on the graph itself?
2. **Superseded `sase_usage.md` task:** Should the epic close/link the old P3 task *"Drastically improve the 'Usage' view!"* in `~/bob/sase_usage.md` once `Statistics → Usage` + `All windows` grouping + provider drilldown ship? (And would you like a one-key shortcut like `s` inside Launch Control's `u` modal to jump straight to `Statistics → Usage` for the highlighted provider?)
3. **Retention horizon:** Is **90 days raw + 2 years 1-hour rollups + permanent cycle/event summaries** (~10–15 MiB total) the right default, or would you prefer longer raw retention (e.g., 180d)?
