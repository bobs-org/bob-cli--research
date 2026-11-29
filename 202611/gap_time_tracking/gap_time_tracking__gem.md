# Tracking & Visualizing Unaccounted Time Across Bob

**Date:** 2026-11-29
**Scope:** `bob-cli`, `bob-plugins` (`bob-ledger-tools`), `bob-mac-capture`, and the Bob vault
**Research Goal:** Evaluate the merit of tracking "untracked" time between a day's first and last Pomodoro, critique pitfalls and requirement trade-offs, propose a collision-free glossary term, and design an intuitive, reliable, visually cohesive implementation across daily files, period notes, Stats Dash, and the Capture Panel's default idle view — including live intra-day visibility and supporting features.

---

## 1. Executive Summary & Verdict

**Is this a good idea? Yes — with three essential guardrails.** Measuring the empty wall-clock intervals between a day's first and last Pomodoro is a **zero-habit, 100% derived signal** that aligns with Bob's Stats engine principle (`docs/stats.md` § Engine principle) and closes a missing feedback loop between two tools Bob already built: **Off-Clock Pomodoros** (`[off:: Nm]`) and **past-Pomodoro gap backfill** (`x=E~N` / `x=E~` in `src/native/capture/pomodoro_timeline.rs`). Today, Bob has the shovel to backfill gaps, but no map showing where the holes are.

However, an empirical audit of Bryan's real vault (**184 Pomodoro days** from `2026-06-02` through `2026-11-28`, containing **1,242 gaps totaling 1,116.6 hours**) exposes **five real traps** that would break a naive implementation:

1. **Terminology collision:** `"untracked"` already belongs to `Off-Clock Pomodoro` (glossary aliases `untracked pomodoro, untracked session`, CLI alias `-k untracked`, deprecated `#untracked` tag, `health.homes.untracked_sessions`) and to pre-adoption days (`DataQuality::NotTracked`). Reusing `"untracked time"` would create persistent confusion across code, docs, and UI.
2. **Goodhart's Law on raw minutes:** Optimizing raw unaccounted minutes downward *punishes* returning for an evening session after a legitimate afternoon break (e.g., logging 1h at 19:00 after a 5h break *quadruples* gap time even though you tracked more!). Raw gap minutes must be paired with **Ledger Coverage %** (`covered / day_span`, `direction: up`).
3. **The Off-Clock Boundary Explosion (empirical surprise):** In November 2026, **19 of 28 days (68%)** end on an auto-settled Off-Clock Pomodoro (typically a `19:00–20:00` family/park `MEET`), adding up to **+6h 05m** of evening gap on days when work ended at `12:55`–`14:00` (`42.6 hours` of trailing pre-event void across Oct–Nov).
4. **The Live Today Paradox:** Counting `now - last_closed_end` directly into today's Stats total causes unaccounted time to creep upward after work ends for the evening, only to vanish retroactively at midnight; and ignoring a running Pomodoro falsely counts active work as a gap.
5. **Naive subtraction breaks on overlaps and zero-Pomodoro days:** Eight historical days have overlapping closed spans (two where `sum(recorded) > day_span`, which would yield *negative* gaps under naive subtraction!), and reporting `0m` on a zero-Pomodoro day would reward zero tracking with a "perfect" downward metric.

### Recommended Solution at a Glance

| Design Pillar | Recommendation |
| :--- | :--- |
| **Glossary Term** | **Unaccounted Time** (short label `Unaccounted`), paired with **Day Span** (`first → last`) and **Ledger Coverage** (`Coverage %`). Individual holes remain **Ledger Gaps** (`~N`). |
| **Canonical Math** | One shared Rust engine (`src/native/day_timeline.rs`) using **half-open wall-clock interval union** `[start, end)` across closed Worked (`[t::]`) and Off-Clock (`[off::]`) sessions. `worked_wall + off_clock_only_wall + unaccounted = day_span` always holds with `unaccounted ≥ 0`. Zero-Pomodoro days are `null` / `missing`, never `0m`. |
| **Live Today Split** | Separate **Sealed Unaccounted** (closed interior gaps + pre-running gap; reported in provisional Stats) from the **Live Open Tail** (`+Nm now` since `last_closed_end` when idle; ticks every minute in Capture Panel and Today's Day Ribbon, vanishes if no later session starts). Active running Pomodoros are never counted as gaps. |
| **Hero Visual** | One cohesive **Day Ribbon** (chronological 6 px timeline bar from `first_start` to `last_end`/`now`: solid type-hue Worked capsules, dashed Off-Clock capsules, subtle recessed Unaccounted voids, pink active bar + `now` hairline today) shared across **Daily Files**, **Stats Dash**, and the **Capture Panel**. |
| **Period Representation** | `Unaccounted` fact (with `typical` + pooled `Coverage %` sub-hint), a toggleable **`COVERAGE` stacked Day-Span chart** (`Worked` + `Off-clock` + `Unaccounted`) on the shared child-period axis, and a compact coverage cell in `bob-period-parts`. |
| **Top Supporting Features** | (1) `x=~N` / `x=~` backfill bridge in Capture picker & tooltips; (2) `gap_size` + **06:00–22:00 Time-of-Day Leak Profile** in Stats Dash; (3) `open_past_pomodoros` health lint (catches 15 real forgotten sessions in the vault today); (4) `bob pomodoro --unaccounted` for the Hammerspoon menu bar; (5) `bob periods brief` v3 facts; (6) optional `[buffer::]` settlement alignment in `settle.rs`. |

---

## 2. Empirical Baseline: What Bryan's Vault Actually Looks Like

Before designing a single pixel or formula, we ran a read-only audit of all **1,205 canonical daily notes** in `~/bob` (`2023-07-19` through `2026-11-28`, excluding in-progress `2026-11-29`). Closed timed Pomodoros begin on `2026-06-02` (with one earlier bare-span day on `2026-05-28`), giving **184 complete Pomodoro days**.

### 2.1 Overall Coverage & Envelope Metrics

Using exact half-open interval union (`Env_all` = first closed session of either clock to last closed session of either clock; `Env_worked` = first closed Worked session to last closed Worked session, still counting interior Off-Clock sessions as covered):

| Window | Days (`≥1` closed) | Median Day Span (`all`) | Median Covered (`all`) | Median Unaccounted (`all`) | Pooled Coverage (`all`) | Median Day Span (`worked` bounds) | Median Unaccounted (`worked` bounds) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **All History** (`2026-05-28..11-28`) | 184 | 10h 58m (`658m`) | 4h 30m (`270m`) | 5h 58m (`358m`) | **42.8%** (`834.6h / 1951.2h`) | 10h 25m (`625m`) | 5h 42m (`342m`) |
| **Last 90 Days** (`2026-08-30..11-28`) | 91 | 12h 00m (`720m`) | 4h 40m (`280m`) | 7h 30m (`450m`) | **39.6%** (`420.4h / 1060.7h`) | 11h 25m (`685m`) | 6h 35m (`395m`) |
| **Nov 2026 (Off-Clock Era)** | 28 | 14h 02m (`842m`) | 4h 40m (`280m`) | 9h 00m (`540m`) | **35.3%** (`133.0h / 376.6h`) | 11h 35m (`695m`) | 7h 25m (`445m`) |

Monthly trend across `2026-06..2026-11`:

| Month | Days | Median Span | Median Worked | Median Off-Clock | Median Unaccounted | Pooled Coverage |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `2026-06` | 30 | 10h 08m | 4h 30m | 0m | 5h 38m | 43.0% |
| `2026-07` | 31 | 8h 55m | 3h 55m | 0m | 5h 25m | 43.7% |
| `2026-08` | 30 | 10h 35m | 5h 25m | 0m | 4h 48m | **51.6%** |
| `2026-09` | 30 | 11h 08m | 4h 55m | 0m | 5h 42m | 45.8% |
| `2026-10` | 31 | 11h 50m | 4h 25m | 0m | 7h 25m | 38.8% |
| `2026-11` (`1..28`) | 28 | 14h 05m | 3h 12m | 1h 30m | 9h 02m | 36.2% |

> **Key empirical takeaway:** More than half of Bryan's span between first and last Pomodoro is currently unaccounted for (**57.2%** historically; **64.7%** in November 2026). That validates why Bryan feels a real gap in visibility — and proves this metric has substantial room to move.

### 2.2 Where Do the Unaccounted Minutes Actually Live? (Gap-Size Distribution)

Across the **336 gaps** in November 2026 (`243.6h` total) and **1,242 gaps** across all history (`1,116.6h` total):

| Gap Bucket | Nov 2026 Count (%) | Nov 2026 Hours (% of gap time) | All-History Count (%) | All-History Hours (% of gap time) | Interpretation |
| :--- | ---: | ---: | ---: | ---: | :--- |
| **1–5m** | 61 (18.2%) | 5.1h (**2.1%**) | 149 (12.0%) | 12.4h (**1.1%**) | Normal inter-Pomodoro transitions |
| **6–15m** | 70 (20.8%) | 14.2h (**5.9%**) | 203 (16.3%) | 41.2h (**3.7%**) | Classic Pomodoro breaks |
| **16–30m** | 72 (21.4%) | 29.1h (**11.9%**) | 254 (20.5%) | 105.4h (**9.4%**) | Extended breaks / context drift |
| **31–60m** | 63 (18.8%) | 47.6h (**19.5%**) | 277 (22.3%) | 212.9h (**19.1%**) | Missed sessions / meals / errands |
| **61–120m** | 44 (13.1%) | 62.2h (**25.6%**) | 224 (18.0%) | 324.1h (**29.0%**) | Major unlogged blocks |
| **121–240m** | 21 (6.2%) | 57.8h (**23.7%**) | 113 (9.1%) | 295.2h (**26.4%**) | Multi-hour afternoon/evening voids |
| **>240m (4h+)** | 5 (1.5%) | 27.6h (**11.3%**) | 22 (1.8%) | 125.3h (**11.2%**) | Split days / pre-evening-event voids |

**What this distribution proves for design:**
- **Micro-gaps (1–15m) are 39% of gaps by count, yet only 8.0% of unaccounted time.** Highlighting every 5-minute break in red or decorating every 5-minute transition in `## Pomodoros` would create massive visual noise to chase 2–8% of the problem.
- **60.6% of all unaccounted time lives in gaps > 1 hour** (just 20.8% of gaps), and **80.1% lives in gaps > 30 minutes**. The UI must make *big holes* visually unmistakable while keeping short breaks calm.

### 2.3 Real Vault Edge Cases & Anomalies Observed

Every single one of these exists in Bryan's real `~/bob` history today and must be handled cleanly by design:

| Edge Case | Observed Count | Concrete Vault Evidence | Design Implication |
| :--- | ---: | :--- | :--- |
| **Off-clock session at day boundary** | **19 of 28 Nov days (68%)** | `20261118` (`13:50` last worked → `19:00–20:00` Lincoln Park w/ Abby: **+310m** gap); `20261124` (`12:55` → `19:00–20:30`: **+365m**); `20261114` (**+360m**); `20261128` (`12:00–19:00` Nona visit: **+95m**) | Must evaluate `all` vs `worked` envelope bounds explicitly (see § 3.2). |
| **Forgotten open timed Pomodoro on past day** | **15 days** (12 since Oct) | `20261128` line 61: `- [ ] (**1025-1050** [t:: 25m]) — BUILD`; `20261108` (`1830-2030 [off:: 120m]`); `20261109` (`1815-2000 [off:: 105m]`) | Creates phantom gaps & lost Worked/Off-clock minutes; merits a dedicated `open_past_pomodoros` health lint. |
| **Overlapping closed spans** | **8 days** (`2` with `sum(rec) > span`) | `20260528`, `20260602`, `20260712`, `20260921`, `20260930`, `20261013`, `20261110`, `20261124` (`19:00-20:00` + `19:00-20:30`) | **Proves naive `span - sum(recorded)` goes negative.** Interval union is mandatory. |
| **Out-of-order closed rows** | **7 days** | `20261107` (`0815-0830` before `0735-0750`), `20261120`, `20261123`, `20261124` | Must always sort intervals chronologically, never trust file line order. |
| **Overnight span (`end < start`)** | **1 day** | `20260930`: `- [x] (**2340-0000** [t:: 20m]) — BUILD` | Normalize `end < start` to `end + 1440` (matching `src/native/stats/homes.rs:911`). |
| **Zero-length closed span** | **2 days** | `20261126`: `07:30-07:30 (0m) FIX` | Skip `end == start` intervals (matching `homes.rs:914` and `pomodoro_timeline.rs:49`). |
| **Single-session day** | **1 day** | 1 closed Pomodoro → `span = covered`, `unaccounted = 0m`, `coverage = 100%` | Mathematically valid `0m` gap; distinguish from 0-Pomodoro days (`null`/`missing`). |
| **Span ≠ recorded `[t::]`/`[off::]`** | **0 rows** | 0 discrepancies across entire vault, though manual overrides remain legal in Bob | Wall-clock interval union `[start, end)` stays authoritative for gaps, just like `detect_overlaps`. |
| **Unsettled event buffers** | Multiple Nov days | `20261118` (`[buffer:: -20m]`), `20261128` (`[buffer:: -10m]`), `20261129` (`[buffer:: -30m]` Walk home) | `src/native/task_status_hooks/settle.rs:101-116` settles on bare `event.span`, leaving declared travel buffers as Unaccounted Time. |

---

## 3. Critique of the Plan & Justified Requirement Adjustments

### 3.1 Critique 1: Raw Unaccounted Minutes Alone Triggers Goodhart's Law

The stated goal is *"to increase the amount of time that I track (i.e. decrease the amount of 'untracked' time over time)."* Optimizing **raw unaccounted minutes** alone has two perverse failure modes:

1. **The Split-Day / Evening-Return Penalty:** Suppose on Monday you track `08:00–13:00` (5h span: 3h tracked, **2h unaccounted**, 60% covered). On Tuesday you track the exact same 3h in the morning, spend 5 hours with family, and return for an extra 1h focused session at `18:00–19:00` (11h span: 4h tracked, **7h unaccounted**, 36% covered). Raw unaccounted minutes *more than tripled* (`2h → 7h`) even though you tracked **more** time. Any system whose sole score is raw gap minutes subtly discourages you from logging a late session after a long break — the easiest way to keep gap minutes low is to **stop logging altogether once a big break occurs**.
2. **Rest Anxiety & Busywork Padding:** Normal Pomodoro work requires 5–15m breaks. Treating every unlogged minute as a red failure risks pushing Bryan into logging trivial `"10:20–10:30 — REST"` rows just to push a number toward zero, which contradicts Bob's low-friction, zero-busywork ethos (`docs/stats.md` § Later and rejected).

**Justified Adjustment #1:** Track **both** `Unaccounted` (minutes, `direction: down`) **and** `Coverage` (`covered / day_span`, ratio %, `direction: up`) as first-class companion metrics, and always pair scalar totals with the chronological **Day Ribbon**. Keep normal breaks visually calm (recessed neutral hatch, never alarm-red).

### 3.2 Critique 2: The Off-Clock Boundary Explosion (All-Session vs. Worked-Only Bounds)

This is the single most important product trade-off our empirical audit uncovered. Because `bob task reconcile` automatically settles ended off-clock `MEET` Event Tasks (`decisions:ended-off-clock-events-settle`), **19 of 28 days in November 2026** end on a `19:00–20:00` or `19:00–20:30` family event (`Lincoln Park w/ Abby`, `Shoprite + Lion King`, `Visit Nona`). Compare `2026-11-24` and `2026-11-27`:

- **Tue `2026-11-24`:** Last Worked session ended at `12:55`. Auto-settled `19:00–20:30` off-clock `MEET` stretched the envelope to `20:30` → **10h 40m** unaccounted (`+6h 05m` purely after work stopped).
- **Fri `2026-11-27`:** Last Worked session ended at `13:55`. No evening calendar event → **5h 20m** unaccounted.

Identical workdays produce a **2× difference in Unaccounted Time** solely depending on whether an evening activity happened to sit on Google Calendar.

There are two honest mental models:
- **Option A — All-Session Envelope (`[first any closed, last any closed]`, default recommended):**
  - *Matches Bryan's literal request* ("between the first pomodoro of my day and the last"), treats `Off-Clock Pomodoros` as true first-class sessions (never second-class), and stays **100% identical** to `src/native/capture/pomodoro_timeline.rs` (`Timeline::build`), so the exact same gaps appear in Day Strip, Stats Dash, Capture Panel, and `x=E~N` backfill.
  - *Cost:* Trailing voids before an evening off-clock event inflate raw gap minutes on days when Bryan isn't tracking evening life.
  - *Mitigation:* On the **Day Ribbon**, off-clock blocks draw **dashed**, so a trailing `13:50–19:00` gap ending at a dashed `19:00–20:00` block is visually self-explanatory at a glance rather than looking like scattered workday distraction.
- **Option B — Worked-Bounded Envelope (`[first worked, last worked]`, with interior off-clock counted as covered):**
  - *Immune* to auto-settled evening calendar events; cleanly measures workday accountability (`7h 25m` median vs `9h 00m` in Nov 2026).
  - *Cost:* Diverges from `pomodoro_timeline.rs`'s `~N` gaps, ignores gaps before an evening event even when Bryan *did* plan to work (e.g., today `2026-11-29` has three tasks snoozed to `17:00` before `19:00` Friberger Park!), and leaves days with only Off-Clock Pomodoros undefined.

**Justified Adjustment #2:** Use **All-Session Envelope (`all`) as the canonical default** so every surface agrees with `pomodoro_timeline.rs` and honors Off-Clock Pomodoros as full ledger entries, **AND** expose an optional config knob (`stats.unaccounted.bounds: all | worked`, default `all`) so Bryan can switch to Worked-bounded if he finds evening auto-settled events noisy in practice. Regardless of bounds, **interior Off-Clock Pomodoros always count as covered (accounted) time** — never as Unaccounted Time — and `unaccounted`/`coverage` stay **clock-lens independent** in Stats (switching `-k worked` / `-k off-clock` / `-k total` must never pretend a logged `[off:: 60m]` lunch is unaccounted!).

### 3.3 Critique 3: The Live Today Paradox

Bryan asks to *"visualize untracked time throughout my day (i.e. not just in past daily files)."* Consider today (`2026-11-29`) at `16:29 EST`:
- First closed Pomodoro: `07:35–08:00`. Last closed Pomodoro: `15:50–16:10`.
- Sealed interior gaps (`07:35 → 16:10`): **5h 25m** (`325m`).
- Elapsed since `16:10` with no running session: **19m** (growing every minute).

If we lump `now - last_closed_end` into today's Stats number, two bugs happen:
1. Once Bryan finishes for the day at `16:10`, his "unaccounted time" grows by 1 minute every minute until midnight (`+7h 50m`!), then abruptly drops back to `5h 25m` at `00:00`!
2. If a Pomodoro *is* running (`16:15–16:40`), only looking at closed rows would falsely count `16:15–16:29` as unaccounted until he hits `x`.

**Justified Adjustment #3:** Strictly separate **Sealed Unaccounted** from the **Live Open Tail (`+Nm now`)**:
- **Sealed Unaccounted** covers closed gaps between `first_start` and `last_closed_end`, plus `[last_closed_end, running_start)` if a session is currently running after `last_closed_end`. Today's provisional `bob stats` point uses **Sealed Unaccounted only** (matching how `worked` counts closed sessions only).
- **Active Running** (`[running_start, max(now, running_end)]`, including overdue time until closed) is **never** counted as Unaccounted Time.
- **Live Open Tail** (`[last_closed_end, now)` when idle after the first closed session) is exposed as a separate live field and rendered on live surfaces (**Capture Panel Day Ribbon** and **Today's Day Strip**) as a ticking trailing indicator (`+19m now`) that updates every minute locally without spawning `bob`. If Bryan starts a new session, that tail crystallizes into a sealed gap; if he stops for the night, it cleanly disappears tomorrow.

### 3.4 Critique 4: Zero-Pomodoro Days Must Never Score `0m`

Because `unaccounted` has `direction: down` (lower is better), reporting `0m` on a day with **no closed timed Pomodoros** would make a totally untracked day beat a disciplined 8-hour workday with 20m of breaks, and would artificially pull down the 7-day `typical` median.

**Justified Adjustment #4:** Any day with `0` closed timed Pomodoros (or only zero-length spans) produces `value: null`, `quality: missing`, `reason: "no closed Pomodoros"`, displaying `–` — matching `habits` (nothing due) and `keep_rate` (zero denominator) in `docs/stats.md`. Single-Pomodoro days (`1` closed timed session) honestly report `0m` unaccounted and `100%` coverage (only 1 of 184 days historically).

### 3.5 Critique 5: Surface Density & Visual Discipline

All four requested surfaces already carry carefully tuned height and attention budgets:
- **Day Strip:** Strict `≤ 132 px` one-line height budget (`docs/stats.md:1660`), no cards/borders/shadows.
- **Period Strip:** `260–282 px` height budget (`docs/stats.md:1717`), `44 px` / `62 px` stacked plots.
- **Stats Dash:** Validated 5-hue palette (`orange`, `violet`, `green`, `blue`, `gray`), thin-client rendering.
- **Capture Panel Idle Agenda:** Fixed eye line, zero scrolling below eye line, farthest-first fold ladder (`decisions:idle-capture-shows-ledger-agenda`), trailing walk marks `s w b` sharing the title row (`decisions:idle-capture-mirrors-walk-attention`).

**Justified Adjustment #5:** Do **not** add heavy new cards or duplicate the title row's trailing edge. Instead, unify all surfaces around a single ultra-compact **6 px Day Ribbon** component (~20–24 pt in Capture Panel, ~24 px in Day Strip) that folds gracefully (`ribbon → 1-line text summary` in Capture Panel; toggleable via the existing `● ■ ━` lane switch in Day Strip) and reuses Bob's exact Type hues and dashed Off-Clock styling.

### Summary Table of Justified Adjustments

| # | Original Prompt Requirement | Justified Adjustment | Why |
| :-: | :--- | :--- | :--- |
| **A1** | Track raw "untracked" minutes downward | Track **Unaccounted minutes (`down`)** *paired with* **Coverage % (`up`)** and the **Day Ribbon** | Prevents Goodhart's Law penalty for returning after a long break; keeps short breaks non-punitive. |
| **A2** | Between first and last Pomodoro (unspecified clock bounds) | Canonical default **`all` closed sessions** (matching `pomodoro_timeline.rs`), with interior Off-Clock always covered, clock-lens independence, and optional `stats.unaccounted.bounds: all \| worked` | Resolves the 68%-of-Nov-days evening off-clock boundary effect transparently without breaking `x=~N` parity. |
| **A3** | Visualize throughout today (live) | Split **Sealed Unaccounted** (provisional Stats) from **Live Open Tail (`+Nm now`)** (live UIs only); exclude active/overdue running sessions | Prevents evening wind-down from inflating closed totals and prevents running work from reading as a gap. |
| **A4** | Zero-Pomodoro days (implicit) | Report `null` / `missing` (`–`), never `0m` | Prevents untracked days from scoring a "perfect 0m" or corrupting `typical` medians. |
| **A5** | Add glossary term for "untracked time" | Retire `"untracked"` for this concept; adopt **`Unaccounted Time`** (with `Day Span` & `Ledger Coverage`) | Eliminates direct collision with `Off-Clock Pomodoro` (`#untracked`, `-k untracked`) and `not_tracked`. |

---

## 4. Glossary Term Design: `Unaccounted Time`

### 4.1 Why `"Untracked Time"` Cannot Be Used

In Bob today, `"untracked"` is already overloaded in five places:
1. **`glossary:off-clock-pomodoro`**: literally carries aliases `off-clock session, untracked pomodoro, untracked session`.
2. **Task clock tags (`docs/reference/vault-format.md:314`)**: `#untracked` is a readable deprecated alias for `#off`.
3. **Stats CLI (`src/native/stats/clock.rs:58`)**: `bob stats -k untracked` is a hidden CLI alias for `-k off-clock`.
4. **Stats JSON (`src/native/stats/report.rs:399`)**: `health.homes.untracked_sessions` counts Off-Clock Pomodoros.
5. **Stats Data Quality (`src/native/stats/value.rs`)**: `DataQuality::NotTracked` (`not_tracked`) means dates before tracking began.

Other tempting words also collide with existing Bob terms:
- **Drift** → collides with `clock_drift` (`docs/stats.md:274`, `docs/develop/reconcile-drift.md`).
- **Gap** (standalone) → collides with `AgendaEvents.gap` (upcoming free window before the next calendar event: `"38m free · =7 fits"`) and `journal_gap` (missing review journal events).
- **Open Time** → collides with open Pomodoros and open tasks.
- **Unclaimed** → already an internal enum across `capture_record.rs` and `transfer.rs`.
- **Idle / Dead / Lost / Waste** → judgmental or collides with `Idle Agenda`, violating Bob's neutral factual voice (`docs/periods.md:293`).

### 4.2 Candidate Comparison

| Candidate | Short Label | Ledger Fit | Bob Collisions | Pros & Cons |
| :--- | :--- | :--- | :--- | :--- |
| **Unaccounted Time** *(Recommended)* | `Unaccounted` | `Worked + Off-clock + Unaccounted = Day span` | **Zero** | Literal accounting/ledger vocabulary matching `bob-ledger-tools` and "the ledger"; immediately clear to humans and agents; completely neutral; `UNACCOUNTED` (11 chars) is shorter than existing `REVIEW CLOSED` (13 chars). |
| **Dark Time** *(Runner-up)* | `Dark time` / `Dark` | `Worked + Off-clock + Dark = Day span` | Near-zero (minor echo of CSS "dark mode") | Punchy, vivid, ultra-short in compact pills (`5h 25m dark`), similar poetic register to `Rotten Log`. Needs one-sentence gloss on first encounter. |
| **Unlogged Time** | `Unlogged` | `Worked + Off-clock + Unlogged = Day span` | Minor echo of `Work Log` / `Rotten Log` | Plain and concise, though "logged" in Bob usually refers to task child logs or daily-note existence (`N of M days logged`). |
| **Unclocked Time** | `Unclocked` | `On-clock · Off-clock · Unclocked` | Zero in code | Clever linguistic triad, **but** too easily confused with `Off-clock` in speech and skimming. |

**Recommendation:** Adopt **`Unaccounted Time`** as the canonical glossary term (with `Dark Time` noted as the best alternative if Bryan prefers a shorter, more metaphorical name in the vein of `Rotten Log`). Keep **`Day Span`** (the interval from first to last closed Pomodoro) and **`Ledger Coverage`** (accounted share of the Day Span) as defined companion terms inside the same strand rather than fragmenting into three tiny glossary pages.

### 4.3 Proposed Glossary Strand (`sase/memory/glossary/unaccounted-time.md`)

> # Unaccounted Time
>
> aka unaccounted, gap time, ledger gap, day span, ledger coverage
>
> The wall-clock minutes strictly between a canonical daily note's first and last closed timed [[pomodoro]] that are covered by neither a worked (`[t::]`) nor an [[off-clock-pomodoro]] (`[off::]`). Bob derives it at read time from the half-open interval union of the day's closed timed spans — never by subtracting recorded minutes, so overlapping sessions never under-report or go negative, and row order never matters. Together, worked wall-clock time, non-overlapping off-clock time, and Unaccounted Time form an exact partition of the day's **Day Span** (first start to last end); the accounted share (`covered / day_span`) is **Ledger Coverage**.
>
> A day with zero closed timed Pomodoros has no Day Span and reports `missing` (`–`), never `0m`. On today's note, sealed interior gaps (including any gap before a currently running Pomodoro) count as provisional Unaccounted Time in [[stats-dash]] and the [[day-strip]], while elapsed idle time after the last closed Pomodoro stays a separate **live open tail** (`+Nm now`) on live surfaces — ticking every minute in the [[capture-panel]] and today's Day Ribbon, crystallizing into Unaccounted Time only if a later Pomodoro starts, and vanishing when the day closes without one. Active running and overdue Pomodoros are never Unaccounted Time.
>
> Drawn as recessed empty track on the chronological Day Ribbon (beside solid worked blocks and dashed off-clock blocks) and summarized across weeks, quarters, years, and windows in the [[stats-strip]] and [[stats-dash]]. Individual gaps of five minutes or more align with `x=` past-Pomodoro `~N` segments for backfill.
>
> Not an [[off-clock-pomodoro]] (which is recorded time off the work clock), not a `not_tracked` pre-adoption day, not an upcoming Calendar `gap` in the Capture Panel, and not `clock_drift` or a `journal_gap`.

---

## 5. Architecture & Single-Engine Data Model

### 5.1 Governing Architecture & Existing Decisions

This design adheres to every governing Bob architecture decision:
- **`decisions:mac-capture-is-a-thin-client`** & **`docs/stats.md` § Engine principle:** `bob-cli` owns 100% of interval parsing, overlap merging, gap calculation, `typical` medians, pooled coverage ratios, and duration formatting. Neither Obsidian JS nor Swift ever subtracts timestamps or formats derived spans (except ticking the live `now - last_closed_end` counter locally between refreshes, matching the existing Now countdown under `decisions:idle-capture-shows-ledger-agenda`).
- **`decisions:off-clock-pomodoros-count-apart`**, **`decisions:off-clock-follows-tag-then-note-default`**, **`decisions:off-clock-note-defaults-filter-by-task-type`:** Both Worked (`[t::]`) and Off-Clock (`[off::]` + bare legacy spans) sessions are accounted time on the Day Span; `unaccounted` and `coverage` never change when switching Stats clock lenses (`-k worked|off-clock|total`).
- **`decisions:theme-hue-is-config-pin-exempt-area-hash`:** Worked and Off-Clock capsules on the Day Ribbon wear Bob's resolved Task Type hue (first configured type component, or muted gray for exempt/unconfigured/unnamed).
- **`decisions:bob-cli-releases-ride-a-daily-train`:** Every JSON addition is **strictly additive within `schema_version: 1`** (decoded with `decodeIfPresent` in Swift and optional checks in JS), so `bob-cli`, `bob-plugins`, and `bob-mac-capture` can deploy cleanly across the daily release train without contract breakage.

#### Figure 1: Single-Engine Architecture

```mermaid
---
title: "How do all four surfaces stay consistent on Unaccounted Time?"
accTitle: "Single-engine Unaccounted Time architecture"
accDescr: "The proposed day_timeline engine in bob-cli feeds stats, periods, and capture-pomodoros JSON to Obsidian plugins and Bob Mac Capture without duplicating interval math."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 200
---
flowchart TB
  subgraph CLI["bob-cli (authority)"]
    direction TB
    LEDGER["`**Daily ledgers**<br/>## Pomodoros spans`"]
    ENGINE["`**Proposed day_timeline**<br/>Union, gaps, coverage`"]
    STATS["`**bob stats & periods**<br/>Closed history JSON`"]
    AGENDA["`**capture-pomodoros**<br/>Live ribbon & ~N gaps`"]
    LEDGER ==>|"parse spans"| ENGINE
    ENGINE -->|"closed days"| STATS
    ENGINE -->|"today live"| AGENDA
  end
  subgraph OBS["bob-plugins"]
    direction TB
    PLUGINS["`**Obsidian surfaces**<br/>Day Strip, Periods, Dash`"]
  end
  subgraph MAC["Bob Mac Capture"]
    direction TB
    PANEL["`**Idle Capture Panel**<br/>Day Ribbon + 1m tick`"]
  end
  STATS -->|"schema-1 JSON"| PLUGINS
  AGENDA -->|"tasks JSON"| PANEL
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class ENGINE focus
  class ENGINE proposed
  class LEDGER,STATS,AGENDA muted
  class PLUGINS,PANEL outcome
  style CLI fill:none,stroke:#3B78C2
  style OBS fill:none,stroke:#2E7D4F
  style MAC fill:none,stroke:#6B7280
```

*Caption: One proposed `day_timeline` module in `bob-cli` derives closed and live intervals from `## Pomodoros` and serves Obsidian plugins and Bob Mac Capture through additive schema-1 JSON so no client duplicates interval math.* (Verified with Mermaid CLI 12.0.0: 587.9 × 836 px, 100.0% fit.)

### 5.2 Shared Pure Rust Primitive: `src/native/day_timeline.rs`

Extract the interval parser already proven in `src/native/stats/homes.rs:904` (`parse_session_interval`) and align it with `src/native/capture/pomodoro_timeline.rs`:

1. **Input for a day `D`:**
   - Closed timed Pomodoros: `(line, start_min, end_min, clock: Worked | OffClock, name, primary_type_hue)` with `end_min < start_min` normalized to `end_min + 1440` and `end_min == start_min` ignored.
   - Optional live context (today only): `now_min` (local minutes since midnight) and optional currently running open timed Pomodoro `(line, start_min, end_min, clock, name, hue)`.
   - Policy `bounds: EnvelopeBounds::All | EnvelopeBounds::Worked` (default `All`).
2. **Closed-Day Sweep-Line Calculation:**
   - Determine envelope `[origin, terminus]` from the bounding set (`All`: all closed sessions; `Worked`: worked closed sessions only). If empty, return `DayTimeline::Empty` (`unaccounted = None`, `coverage = None`, `span = None`).
   - Clip all closed intervals (Worked + Off-Clock) to `[origin, terminus]`.
   - Build an exact **flat chronological segment partition** via coordinate compression over all interval endpoints inside `[origin, terminus]` (precedence when two closed rows overlap: `Worked` > `OffClock` — visually clean, while `health.homes.overlap_minutes` still reports exact overlap!):
     - Every sub-interval is classified as `Worked`, `OffClock`, or `Unaccounted`.
     - Adjacent `Unaccounted` pieces never happen (gaps are maximal disjoint intervals `[v_j, u_{j+1})`).
     - `span_minutes = terminus - origin`
     - `worked_wall_minutes = Σ Worked segments`
     - `off_clock_wall_minutes = Σ OffClock segments`
     - `covered_minutes = worked_wall_minutes + off_clock_wall_minutes`
     - `unaccounted_minutes = span_minutes - covered_minutes` (exact `≥ 0`)
     - `coverage_bps = round(10_000 * covered_minutes / span_minutes)`
3. **Live-Today Classification (Illustrated in Figure 2):**
   - If a Pomodoro is currently running (`R_start, R_end`):
     - If `R_start > last_closed_end` (and `last_closed_end` exists), `[last_closed_end, R_start)` joins today's **Sealed Unaccounted** gaps (it already happened before the running session began).
     - `[R_start, max(now_min, R_end)]` is emitted as an **`Active` segment** (never unaccounted; overdue stays part of `Active`).
     - `open_tail = None` (no ticking idle tail while working!).
   - If NO Pomodoro is running and `now_min > last_closed_end`:
     - `open_tail = Some(OpenTail { since_min: last_closed_end, since_hhmm, since_at_iso, elapsed_minutes: now_min - last_closed_end })`.
     - Sealed gaps remain strictly `[origin, last_closed_end]`.

#### Figure 2: Live-Day Minute Classification Rules

```mermaid
---
title: "How is every minute after the first Pomodoro classified today?"
accTitle: "Live-day minute classification rules"
accDescr: "Decision tree classifying minutes after the first Pomodoro into worked, off-clock, sealed unaccounted, active running, or the live open tail."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 170
---
flowchart TD
  Q1{{"`**In a closed span?**`"}}
  Q2{{"`**Which clock?**`"}}
  Q3{{"`**Before last end?**`"}}
  Q4{{"`**Session running?**`"}}
  Q5{{"`**Before its start?**`"}}
  WORKED["`**Worked**<br/>Solid type block`"]
  OFF["`**Off-clock**<br/>Dashed, covered`"]
  SEALED["`**Sealed Unaccounted**<br/>In Stats & Ribbon`"]
  ACTIVE["`**Active Running**<br/>Pink live bar`"]
  TAIL["`**Live Open Tail**<br/>+Nm now only`"]
  Q1 -->|Yes| Q2
  Q2 -->|"Worked"| WORKED
  Q2 -->|"Off-clock"| OFF
  Q1 -->|No| Q3
  Q3 -->|Yes| SEALED
  Q3 -->|No| Q4
  Q4 -->|No| TAIL
  Q4 -->|Yes| Q5
  Q5 -->|Yes| SEALED
  Q5 -->|No| ACTIVE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  class Q1,Q2,Q3,Q4,Q5 decision
  class WORKED,OFF,ACTIVE outcome
  class SEALED,TAIL focus
```

*Caption: Every minute after today's first Pomodoro lands in one unambiguous state — converging arrows into `Sealed Unaccounted` mean either condition qualifies — keeping evening idle time out of Stats and active sessions out of gap totals.* (Verified with Mermaid CLI 12.0.0: 859.2 × 958 px, 76.0% fit.)

### 5.3 Stats Engine Integration (`src/native/stats/`)

Add a 7th metric kind `timeline` (`MetricSpec::Timeline { measure: UnaccountedMinutes | Coverage | DaySpan }`) to `src/native/stats/registry.rs`, evaluated in the same single vault pass with zero extra file reads (daily notes already parse `closed_pomodoros` in `src/native/stats/index.rs:671`; we only add `open_timed_pomodoros: Vec<OpenTimedPomodoro>` to `DailyNoteInputs` to power today's live state and the `open_past_pomodoros` health lint!):

| Built-in ID | Kind / Measure | Unit / Direction / Color | In Default Overview? | Definition |
| :--- | :--- | :--- | :---: | :--- |
| `unaccounted` | `timeline`, `unaccounted_minutes` | `minutes` / **`down`** / `gray` | **Yes** (or opt-out via `stats.hide`) | Unaccounted minutes between first and last closed Pomodoro on D. |
| `coverage` | `timeline`, `coverage` | `ratio` (bps) / **`up`** / `orange` | Focus selector + sub-hint everywhere *(opt-in tile)* | Accounted wall-clock minutes divided by Day Span (`num = covered`, `den = span`), pooled across windows. |
| `day_span` | `timeline`, `day_span` | `minutes` / `neutral` / `gray` | Focus selector only | Wall-clock minutes from first closed start to last closed end on D. |

**Parts dimensions on `unaccounted`:**
- `gap_size`: `short` (`1–15m`), `medium` (`16–45m`), `long` (`46–120m`), `extended` (`>120m`) — always sums to `unaccounted_minutes`.
- `time_of_day`: `morning` (`<12:00`), `afternoon` (`12:00–17:00`), `evening` (`≥17:00`) — splits cross-boundary gaps proportionally by exact minute overlap with each band, so Σ `time_of_day` = `unaccounted_minutes`.

**Additive Schema-1 JSON Extensions (Zero Breaking Changes):**
1. **`bob stats -f json`** adds:
   - `day_timelines`: `BTreeMap<NaiveDate, DayTimelineJson>` (present when any `timeline` or `worked` metric is requested; covers displayed days including provisional today):
     ```json
     "2026-11-29": {
       "start": "07:35", "end": "16:10", "start_min": 455, "end_min": 970,
       "span_minutes": 515, "span_display": "8h 35m",
       "worked_wall_minutes": 165, "worked_wall_display": "2h 45m",
       "off_clock_wall_minutes": 25, "off_clock_wall_display": "25m",
       "unaccounted_minutes": 325, "unaccounted_display": "5h 25m",
       "coverage_bps": 3689, "coverage_display": "37%",
       "gap_count": 9,
       "open_tail": { "since": "16:10", "since_at": "2026-11-29T16:10", "minutes": 19, "display": "19m" },
       "running": null,
       "segments": [
         {"kind": "worked", "start": "07:35", "end": "08:00", "start_min": 455, "end_min": 480, "minutes": 25, "display": "25m", "label": "PLAN", "hue": null, "line": 35},
         {"kind": "unaccounted", "start": "08:00", "end": "08:30", "start_min": 480, "end_min": 510, "minutes": 30, "display": "30m", "gap_index": 9},
         {"kind": "off_clock", "start": "08:30", "end": "08:45", "start_min": 510, "end_min": 525, "minutes": 15, "display": "15m", "label": "MEET", "hue": "blue", "line": 37}
       ]
     }
     ```
   - `hourly_coverage`: 24-element (or active-hour) window summary `[{hour, active_minutes, covered_minutes, unaccounted_minutes, coverage_bps, coverage_display}]` over complete days in the window (for Stats Dash's Time-of-Day Leak Profile).
   - `health.homes.open_past_pomodoros`: `[{date, path, line, time_range, minutes, off_clock, name}]` + single `open_past_pomodoro` warning.
2. **`bob periods show <PERIOD> -f json`** adds:
   - `unaccounted` fact in `facts[]` (after `worked`, with `coverage: {bps, display}` sub-object and standard `typical` prior-period median + `▲/▼/=` when closed).
   - `charts.coverage`: stacked per-column `{worked, off_clock, unaccounted, span, coverage_display}` aligned with `charts.roots` and `charts.types`.
   - `children[].unaccounted` (`{value, display, display_short, quality}`) and `children[].coverage` (`{bps, display}`).
3. **`bob capture-pomodoros --tasks -f json`** adds:
   - Top-level `day_timeline`: exact same `DayTimelineJson` shape as above for today only (omitted when 0 closed Pomodoros exist yet, keeping morning payloads lean), with `gap_index` populated directly from `pomodoro_timeline::Timeline::build` so every visual gap maps 1:1 to `x=E~N`!

---

## 6. Visual & Interaction Design Across All Four Surfaces

Every surface follows one **Visual Language Grammar**:

| Element | Visual Treatment (Light & Dark, High-Contrast Safe) | Semantic Meaning |
| :--- | :--- | :--- |
| **Worked block** | Solid filled rounded capsule in Task Type hue (or `--bob-stats-orange` in aggregate charts) | Accounted work (`[t::]`) |
| **Off-Clock block** | Hollow/28%-tinted capsule with `1px dashed` border in hue (`◌` glyph in text) | Accounted non-work (`[off::]`) — reuses existing Bob off-clock token |
| **Unaccounted void** | Recessed empty track with subtle low-contrast diagonal micro-hatch (`--text-faint` at ~18% opacity) | Empty wall-clock gap (`░` glyph in plain text/CLI) |
| **Active Running** *(today)* | Solid pink/accent capsule (`CaptureEditorPalette.pomodoroStart`) + crisp 1px `now` hairline | In-progress session (never a gap) |
| **Live Open Tail** *(today, idle)* | Softly dotted trailing segment between `last_closed_end` and `now` hairline; label `+Nm now` warms gently to amber at `≥ 15m` | Ticking live idle time |

### 6.1 Surface 1: Daily Files (`YYYY/YYYYMMDD.md` — Day Strip + Inline Ledger Gap Dividers)

#### A. Day Strip Upgrade (`bob-day-strip` inside `bob-plan`)

```text
WORKED          UNACCOUNTED       REVIEWED    DONE      CREATED   REVIEW CLOSED
2h 45m          5h 25m            48          15        21        ◐ not yet
typical 3h 20m  typical 6h 10m    typical 42  typical 18 typical 20
◌ +25m off-clock · 37% covered

07:35 ━━━░░◌░░░━━░━░━━░░░░░░━░░━░◌░━······▏16:29      37% · +19m now · so far · 16:29  ● ■ ━
● bob 1h 20m  ● sase 50m  ● gtd 50m  +2
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
■ BUILD 1h 05m  ■ PLAN 50m  ■ FIX 35m  ■ READ 10m
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

- **Facts Row:** Adds `UNACCOUNTED` immediately after `WORKED` (putting the two time pillars side-by-side). Keeps Bob's exact 3-tier fact stack (uppercase muted label, tabular numeral+unit value, quiet `typical` line with `▲/▼/=` on closed days). Below `UNACCOUNTED`, a quiet `37% covered` link opens Stats Dash on `coverage` with day `D` pinned. At narrow widths (`<44em`), 6 facts wrap cleanly into a symmetric **3 × 2 grid** (actually cleaner than today's 3 + 2!).
- **The Day Ribbon (3rd Lane, ~24 px tall):**
  - Sits right above the Roots/Types bars (or toggles cleanly via the quiet 3-mark lane switch `● ■ ━`: default shows all three, adding only ~24 px to today's ~132 px height).
  - Spans `first_start` → `last_end` (past days) or `first_start` → `max(now, running_end)` (today).
  - **Live intra-day ticking:** On today's note, `bob-ledger-tools` ticks the `+19m now` tail and nudges the `now` hairline once per minute purely in JS from Bob's `open_tail.since_at` — zero extra `bob` spawns!
  - **Hover & Click:** Hovering any session capsule names `11:00–11:25 (25m) · BUILD · bob, sase`; hovering any gap names `Unaccounted · 11:30–12:55 (1h 25m) · ~5 gap`; clicking a session jumps to its line in `## Pomodoros`; clicking the ribbon label opens Stats Dash pinned to day `D` with `unaccounted` focused.
  - **Zero-Pomodoro / Future day:** Future daily notes render nothing (unchanged). A zero-Pomodoro day shows `UNACCOUNTED –` and omits the Day Ribbon (matching how `no Pomodoros` omits the Types lane).

#### B. Inline Gap Dividers Inside `## Pomodoros` (Live Preview & Reading View)

When reading or editing a daily note's `## Pomodoros` list, gaps between consecutive timestamps (`1130` → `1255`) are invisible without mental arithmetic. Using the same read-only CM6 `WidgetType` / Reading post-processor architecture already used by `273-plugin-pomodoro-home-chips.js`:
- Between two chronologically adjacent closed Pomodoros separated by **`≥ 15m`** (configurable; skips noisy 5–10m normal breaks!), render a whisper-quiet non-editable divider:
  ```text
  - [x] (1100-1125 25m) — BUILD  [bob]
  - [x] (1125-1130 5m)  — FIX    [bob]
      ┄┄  1h 25m unaccounted · 11:30–12:55  (x=~5)  ┄┄
  - [x] (1255-1315 20m) — BUILD  [bob]
  ```
- On today's note, when idle `≥ 15m` after the last closed Pomodoro, render one subtle live trailing divider right below the last closed row:
  ```text
      ┄┄  19m since 16:10 · backfill: x=~4  ┄┄
  ```
- **Safety:** Strictly display-only (never edits Markdown bytes), disappears completely in Source mode, Vim `j/k` skips block widgets cleanly, and toggleable via `Toggle Pomodoro gap dividers` command (`stats.ledger_gap_dividers: true|false`, default `true` at `≥ 15m`).

---

### 6.2 Surface 2: Period Notes (`YYYY-Www`, `YYYY-Qn`, `YYYY`, `all_time`)

Period notes (`bob-stats-strip` + `bob-period-parts`) already share the Day Strip's fact grammar and stacked child-period column charts (`239-plugin-period-strip-charts-render.js`).

```text
WORKED          UNACCOUNTED       REVIEWED     DONE         CREATED      REVIEW CLOSED
15h 45m         52h 10m           316          135          192          6 of 7
typical 24h 18m typical 56h 40m   typical 357  typical 187  typical 223
◌ +13h 40m off-clock · 36% covered

COVERAGE  ● Worked 15h 45m  ◌ Off-clock 13h 40m  ░ Unaccounted 52h 10m      so far · Mon–Sun  ● ■ ▒
   ░         ░         ░         ░         ░         ░         ░
   ░         ░         ░         ░         ░         ◌         ░
   ◌         ◌         ░         ░         ░         ◌         ░
   █         █         █         █         █         █         █
  Mon 23    Tue 24    Wed 25    Thu 26    Fri 27    Sat 28    Sun 29
  3h 00m    1h 55m    3h 05m    2h 55m    2h 20m    1h 10m    2h 45m
   33%       22%       29%       37%       38%       72%       37%
```

1. **Stats Strip Fact Row:** Adds `Unaccounted` (total period unaccounted minutes over `typical` prior-period median, marked `▲/▼/=` once closed; `so far` while open) plus the pooled `36% covered` sub-hint right under it (clicking opens Stats Dash scoped to that period with `unaccounted` focused).
2. **`COVERAGE` Chart on the Shared Child-Period Axis:**
   - Adds a 3rd chart band `COVERAGE` alongside `ROOTS` and `TYPES` in the period strip chart switcher (e.g., `Both` keeps Roots + Types by default to preserve the `260–282 px` height budget, OR cycles `Roots+Types → Coverage → All 3` — even better: make `Coverage` one click on the quiet chart switch AND allow `stats.period_strip.charts: [roots, types, coverage]` so Bryan can pin it always-on if he loves it!).
   - Each column stacks **Worked** (solid orange), **Off-clock** (dashed outline), and **Unaccounted** (subtle hatched gray) to total **Day Span** (for weeks: daily span; for quarters/years: weekly summed span; for all-time: quarterly summed span).
   - Hover tooltip on any child column shows the exact 3-way split + coverage % (`Tue Nov 24 · Day span 13h 40m · 22% covered (1h 55m worked · 1h 05m off-clock · 10h 40m unaccounted)`).
3. **`bob-period-parts` Live Table:**
   - Adds a compact **`Coverage`** (or **`Unacc.`**) column beside `Worked`: e.g. `5h 25m · 37%` with a miniature 28 px horizontal coverage fill bar (solid orange + dashed off-clock + faint empty track). On narrow widths (`< 520px`), collapses cleanly to just `37%` so the `Summary` column never loses breathing room.

---

### 6.3 Surface 3: Stats Dash (`dash_stats.md` + `bob stats` CLI)

Stats Dash is where Bryan answers *"Am I actually decreasing Unaccounted Time over weeks/months, and WHERE is it leaking?"*

1. **Window Day-Span Composition Bar (in `.bob-stats-lanes`):**
   - Right below the Roots and Types window bars (or as a sleek compact 3rd lane header), show the complete-window Day Span partition:
     ```text
     ● Worked 89h 40m (24%)   ◌ Off-clock 43h 20m (11%)   ░ Unaccounted 243h 35m (65%)    376h 35m span
     ████████████▒▒▒▒▒▒▒▒░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
     ```
   - Clicking focuses `unaccounted` (no extra fetch; already in the loaded report!).
2. **Overview Tile & Focus Chart:**
   - `UNACCOUNTED` tile shows **daily median** (`6h 35m /day`), favorable/unfavorable delta vs prior window (`▼ 14% vs prior 4w` with `direction: down`), and sparkline.
   - `COVERAGE` sits right in the **Focus metric** selector (and can be pinned into `stats.overview` in `config.yml`), plotting daily/weekly/monthly pooled Coverage % (`direction: up`) with the 7-day rolling median and p25–p75 quartile band!
3. **New Dedicated `timeline` Family Context Panel (`statsPanelTimeline`):**
   When `unaccounted`, `coverage`, or `day_span` is focused, Stats Dash renders a purpose-built panel matching Bob's exact typography and keyboard model:
   - **When a single day is pinned** (e.g., clicked from a Day Strip or Focus Chart bar):
     - **Full-Width Interactive Day Ribbon** with hour ticks (`06  08  10  12  14  16  18  20`), solid type-hue Worked blocks, dashed Off-Clock blocks, hatched Unaccounted voids, and click-to-open-line!
     - **Day Gaps Table:** Every gap on that day sorted by duration (`11:30–12:55 · 1h 25m · between FIX → BUILD`), clicking opens that daily note at the surrounding Pomodoro line.
   - **When viewing a whole window (7d / 4w / 3m / 1y / all):**
     - **Panel A — Gap Size Breakdown:** Four horizontal bars (`1–15m transitions`, `16–45m breaks`, `46–120m blocks`, `2h+ voids`) showing count, total hours, and % share. Immediately distinguishes transition friction from missing multi-hour blocks.
     - **Panel B — Time-of-Day Leak Profile (06:00–22:00):** A clean 17-column horizontal bar/heatmap strip showing pooled **% Covered vs % Unaccounted by clock hour** across all active days in the window:
       ```text
       TIME OF DAY · SHARE OF ACTIVE SPAN ACCOUNTED (4w)
       06   07   08   09   10   11   12   13   14   15   16   17   18   19   20
       82%  74%  68%  61%  55%  42%  28%  31%  24%  19%  29%  18%  22%  64%  51%
       ███  ███  ██▓  ██░  █▓░  █░░  ▓░░  ▓░░  ▒░░  ▒░░  ▓░░  ▒░░  ▒░░  ██░  █▓░
       ```
       *Why this earns its space:* One glance tells Bryan *"my mornings 06:00–10:00 are ~70% tracked, 12:00–18:00 is where tracking drops to ~22%, and 19:00 spikes back up because of off-clock calendar events."*
     - **Panel C — Largest Gaps in Window:** Top 10 gaps (`Thu Nov 26 · 11:30–12:30 · 1h 00m`), each clickable to jump straight to that daily note.
4. **Terminal `bob stats`:** Works natively (`bob stats`, `bob stats show unaccounted -c`, `bob stats show coverage -c`, `-f csv`), printing `gap_size` and `time_of_day` parts in the existing 256-color table layout.

---

### 6.4 Surface 4: Capture Panel Default View (Bob Mac Capture Idle Agenda)

Look at the existing Capture Panel idle agenda (`bob-mac-capture/docs/idle-agenda.md` & `CaptureAgendaView.swift`): it is clean, native macOS `.thinMaterial`, height-budgeted below a fixed eye line, and never scrolls unless overflowed.

```text
Today · Sun 29 Nov                                  12 done · 2h 45m  ◌ 25m off-clock   s 16  w 3  b 3
07:35 ━━━░░◌░░░━━░━░━━░░░░░░━░░━░◌░━······▏16:29                     37% · 5h 25m · +19m now
HEADLINE  Prepare today's list of tasks to prepare for Yogi!
TODAY 3/13  alarm 3
┌─────────────────────────────────────────────────────────────────────────────────────────────────────┐
│ ▶ FIX                                                                                   08:00–08:30 │
...
```

**Design details tailored to Bob Mac Capture's strict contracts:**
1. **Zero Title-Row Crowding:** Keep the Title Row untouched (`Today · Date` on left; `done · worked`, `◌ off-clock`, and `s w b` walk marks on right) so narrow panels never collide with walk attention marks.
2. **One Compact `dayTimeline` Row (~20 pt tall!) Immediately Below the Title Row:**
   - **Left:** `first_start` tabular caption (`07:35`).
   - **Center (flex-fill):** The **6 px Day Ribbon** drawn with SwiftUI `Canvas` / `SharedRailCapsule` (solid `PomodoroHomeColor` capsules for Worked, dashed `SharedRailCapsule(offClock: true)` for Off-Clock, faint recessed track for sealed Unaccounted gaps, pink active capsule when running, dotted warm-tinted open tail from `last_closed_end` to the 1 px `now` hairline when idle).
   - **Right of bar:** `end` / `now` tabular caption (`16:29`) + crisp compact summary:
     - While running: `37% · 5h 25m` (secondary monospaced digits)
     - While idle `< 15m`: `37% · 5h 25m · +8m` (secondary)
     - While idle `≥ 15m`: `37% · 5h 25m · +19m` with `+19m` gently tinted warm `.orange`/amber (exact same understated accent as `alarm woke 15:32` — noticeable, never loud!).
   - **Hidden before first closed Pomodoro (`0 pt`):** Clean morning start with zero empty bar clutter.
   - **Minute-Granularity Live Tick (Zero Subprocess Churn):** Add `timelineNeedsTick` alongside `hasLiveCountdown`, `calendarNeedsTick`, and `snoozedNeedsTick` in `CaptureAgendaPresentation.swift`. While visible and idle after the first closed session, Swift computes `now - openTail.sinceAt` once per minute and repaints the live tail length + `+Nm` counter with zero vault reads and zero `bob` spawns!
   - **Hover Tooltip & VoiceOver:** Hover `.help(...)` summarizes today's live state and backfill hints:
     `"Day span 07:35–16:29 · 37% tracked (2h 45m worked, 25m off-clock) · 5h 25m unaccounted across 9 gaps · Live idle: 19m since 16:10 (backfill: x=4~) · Largest gap: 1h 25m 11:30–12:55 (x=~5)"`.
     Decorative ribbon geometry is `.accessibilityHidden(true)`; the row exposes one clean VoiceOver summary (matching `EventNoteRailView`!).
   - **Fit Planner Integration (`CaptureAgendaFitPlanner.swift`):**
     - Adds `.dayTimeline` row kind with two fold states: `.full` (~20 pt ribbon + summary) → `.compact` (~14 pt text-only `"37% tracked · 5h 25m unaccounted · +19m now"`).
     - Folds right alongside Calendar (`full → compact` after Later groups reach `oneRow`), never disappears while closed sessions exist, and never shifts the fixed eye line!
   - **Zero Conflict with `calendarRailView`:** The top Day Ribbon covers **past → now** (`07:35 → 16:29`), while the Calendar Band's existing `calendarRailView` covers **now → upcoming events** (`16:00 → 20:00`). Together they give Bryan seamless past-to-future situational awareness.

---

## 7. Objectively Useful Supporting Features (And Anti-Features to Reject)

### 7.1 High-ROI Supporting Features

| # | Feature | Where | Why It Objectively Helps Reduce Unaccounted Time | Phase |
| :-: | :--- | :--- | :--- | :---: |
| **1** | **Gap-to-Backfill Bridge (`x=` picker & hints)** | `bob-cli` (`pomodoro_timeline.rs`, `capture_complete`), `bob-mac-capture` | Enrich existing `x=` timeline picker rows (`~5 gap 1130-1255`) with duration and block count (`1h 25m · 17 blocks`), and show `x=~N` / `x=4~` hints in Day Ribbon tooltips and inline gap dividers. Closes the loop between *seeing* a hole and *filling* it in 3 keystrokes. | **MVP** |
| **2** | **Forgotten Open-Pomodoro Health Lint (`open_past_pomodoros`)** | `bob-cli` (`stats`, `periods list -p`, `nightly`) | Empirically catches **15 real historical past days** in Bryan's vault (including `2026-11-28` line 61) where an unclosed timed row (`- [ ] (**1025-1050** [t:: 25m])`) silently turned real work into phantom Unaccounted Time. Zero false positives. | **MVP** |
| **3** | **Time-of-Day Leak Profile (06:00–22:00) & Gap-Size Parts** | `bob-cli` (`stats`), `bob-plugins` (`bob-stats`) | Empirically, 60.6% of Bryan's gap time is in `>1h` holes, not 5m breaks. Showing *when* (which hours) and *what size* gaps leak turns a passive metric into a concrete habit diagnostic. | **MVP** |
| **4** | **Mac Menu Bar Idle Gap Awareness (`bob pomodoro --unaccounted`)** | `bob-cli` (`pomodoro.rs`), `chezmoi` Hammerspoon (`pomodoro_countdown.lua`) | Bryan's Hammerspoon indicator already flashes `φ Nm` on Fibonacci intervals when idle beside `⇥ 16:10 · 2h 45m`. Adding an additive `--unaccounted` flag emits `[UNACCOUNTED 325m]` so the menu bar (or its dropdown) shows live coverage and idle drift **without opening Obsidian or Capture Panel**. | **Phase 2** |
| **5** | **Off-Clock Buffer Settlement Alignment (`settle.rs`)** | `bob-cli` (`task_status_hooks/settle.rs`) | Today `settle.rs:101-116` settles ended off-clock events on bare `event.span`, ignoring `[buffer:: -30m]` (e.g., *"Walk home from Cranford train station"*), creating 10–30m of phantom Unaccounted Time before settled events. Settling over `buffered_timeline_range` (already trimmed against on-clock sessions!) aligns `settle.rs` with `decisions:event-buffers-widen-the-span`. | **Phase 2** |
| **6** | **Period Brief v3 Evidence (`bob periods brief`)** | `bob-cli` (`periods/brief.rs`) | Adds `unaccounted`, `day_span`, `coverage`, and top 3 gaps (on day briefs) to `brief v3` JSON/Markdown so drafting agents have verified numbers when summarizing a day or week (obeying the existing no-blame/no-score rules). | **Phase 2** |
| **7** | **Low-Friction Ad-Hoc Off-Clock Backfill Decision (`x=E #off`)** | `bob-cli` (`capture`, reopening `decisions:off-clock-pomodoros-count-apart`) | **Decision point for Bryan:** Today, unlinked Pomodoros are always Worked (`decisions:off-clock-pomodoros-count-apart`), so logging a 45m non-calendar lunch/errand as `[off::]` requires creating a throwaway task (`20261129.md` line 81). Allowing explicit `#off` on an unlinked `x=` backfill (e.g. `x=9~5 #off - Lunch`, without triggering `clock_drift`) would slash friction for accounting for big non-calendar life blocks — **only** if Bryan wants to log those blocks instead of leaving them unlogged. | **Optional / Needs Decision** |

### 7.2 Explicitly Rejected Anti-Features

Consistent with `docs/stats.md` § Later and rejected and `docs/periods.md`:
- **No productivity grades or scores** (no "C-" or "37/100" badge). Show factual minutes, percentages, and timelines.
- **No red alarms on short breaks (≤ 15m).** Breaks sustain deep work; keep them visually quiet.
- **No synthetic `"UNTRACKED"` rows written into Markdown.** Unaccounted Time stays 100% read-time derived so the vault stays clean and human-authored.
- **No gap-free streak counters.** Streaks incentivize fake padding over honest reflection.
- **No OS window/app-tracking daemon.** Bob's ledger measures deliberate sessions, not passive surveillance.

---

## 8. Recommended Solution & Phased Implementation Roadmap

### 8.1 Recommended Design Decisions (Summary)

1. **Name it `Unaccounted Time`** (`unaccounted` + `coverage` + `day_span` metrics) and add the canonical glossary strand `sase/memory/glossary/unaccounted-time.md` plus a new architecture decision record (`decisions:unaccounted-time-is-derived-from-interval-union`).
2. **Use half-open wall-clock interval union in one shared Rust `day_timeline` engine**, defaulting to **all closed timed sessions (`bounds: all`)** with interior Off-Clock counted as covered, `null`/`missing` on zero-Pomodoro days, and an optional `stats.unaccounted.bounds: all | worked` config escape hatch.
3. **Separate Sealed Unaccounted from today's Live Open Tail (`+Nm now`)** so provisional Stats stays stable while the Capture Panel and Today's Day Ribbon tick live every minute without extra `bob` spawns.
4. **Ship one unified 6 px Day Ribbon visual** across Daily Files, Stats Dash, and the Capture Panel, paired with the `COVERAGE` stacked span chart on Period Notes and the 06:00–22:00 Time-of-Day Leak Profile on Stats Dash.

### 8.2 Phased Cross-Repo Rollout Plan

Because `bob-cli`, `bob-plugins`, and `bob-mac-capture` deploy independently (`decisions:bob-cli-releases-ride-a-daily-train`), every phase lands additively in dependency order:

| Phase | Repository | Deliverables & Verification |
| :---: | :--- | :--- |
| **1** | `bob-cli` | Build shared `src/native/day_timeline.rs` (unifying interval parsing with `homes.rs` and `pomodoro_timeline.rs`). Add `timeline` metric kind (`unaccounted`, `coverage`, `day_span`), `gap_size` & `time_of_day` parts, `day_timelines`, `hourly_coverage`, and `health.homes.open_past_pomodoros` to `bob stats` (schema 1 additive). Add hand-computed T-vector golden tests covering overlaps, out-of-order rows, midnight wrap, zero-length rows, single-session days, zero-Pomodoro days, off-clock boundary cases, and live today (`active` vs `open_tail`). |
| **2** | `bob-cli` | Extend `bob periods show` (`facts`, `charts.coverage`, `children[]`) and `bob capture-pomodoros --tasks` (additive `day_timeline` with `~N` gap indices). Enrich `x=` timeline picker labels with gap duration & block count. Update `docs/stats.md`, `docs/periods.md`, and `docs/capture.md`. |
| **3** | `bob-plugins` | Implement **Day Strip** `UNACCOUNTED` fact + 6 px **Day Ribbon** (with 1-minute live tick on today & `● ■ ━` lane switch), **Period Strip** `Unaccounted` fact + `COVERAGE` stacked chart + `bob-period-parts` coverage column, and **Stats Dash** Window Day-Span bar + `timeline` family context panel (Pinned Day Ribbon, Gap-Size Breakdown, 06:00–22:00 Leak Profile, Top-10 Clickable Gaps). Validate with `npm test`, `npm run validate`, and real-browser light/dark + narrow/wide preview (`scripts/preview-stats-block.cjs`). |
| **4** | `bob-mac-capture` | Decode `day_timeline` additively (`decodeIfPresent`) in `CaptureCore`, add `CaptureAgendaDayRibbonView` (~20 pt) + `timelineNeedsTick` 1-minute live tail ticker + `CaptureAgendaFitPlanner` `.full → .compact` fold step + VoiceOver summary + render fixtures (`capture-agenda.png`). Verify via `Scripts/macos-ci-check` and exact-SHA macOS CI green. |
| **5** | `bob-cli`, `bob-plugins`, `chezmoi`, memory | **High-ROI Polish & Documentation:** (a) Inline `## Pomodoros` gap dividers (`≥ 15m` threshold, Live Preview + Reading View); (b) `bob periods brief` v3 unaccounted/coverage fields; (c) `bob pomodoro --unaccounted` + Hammerspoon menu-bar integration; (d) evaluate `settle.rs` buffered-span settlement and optional `x=E #off` decision with Bryan; (e) publish `glossary:unaccounted-time` and the governing decision record via `/sase_memory_write`. |

### 8.3 Two Quick Questions for Bryan Before Writing the Implementation Plan

1. **Envelope bounds default:** Given that 19 of 28 November days end on an auto-settled `19:00–20:00` family/park `MEET` (adding 1–6h of post-work gap), do you want the default envelope to be **`all` closed sessions** (literal first-to-last Pomodoro, aligned with `x=~N`, with off-clock boundaries clearly dashed on the Day Ribbon) or **`worked`-bounded** (first-to-last Worked Pomodoro, with interior off-clock counted as covered)?
2. **Ad-hoc off-clock backfill (`x=E #off`):** Do you want to stay with today's rule (off-clock sessions always link an `#off` / off-clock-area task, `decisions:off-clock-pomodoros-count-apart`) or reopen it so you can log a non-calendar 45m lunch/break directly with `x=9~5 #off - Lunch` without creating a task?
