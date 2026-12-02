# Gap Notes: Architecture, Critique, and Design for Annotating Gap Time in Bob

## 1. Executive Summary & Verdict

**Is adding Gap Notes a good idea? Yes — with six deliberate adjustments.**

Gap Time already tells Bryan *how much* of his day sits outside recorded sessions (a median of ~6h/day across Jun–Nov and ~9h/day in Nov, with 81% of gap minutes concentrated in the three largest daily gaps) and *where* those holes fall on the timeline. What Gap Time cannot yet tell him is **why** those holes happened. On `2026-12-01` Bryan wrote `Gap time is a big problem!` in his daily reflection, and on `2026-12-02` set `<=4 hours of gap time!` as his top daily intention. Without lightweight annotations, a 2-hour afternoon hole caused by unplanned doomscrolling looks identical to a 2-hour hole caused by taking care of family, running an unscheduled errand, or forgetting to start a timer.

Gap Notes fill the exact same behavioral role for Gap Time that `🥀 **ROTTEN LOG**` (`decisions:rotten-keeps-are-logged`) fills for task freshness:

- **Accountability without shame or metric distortion:** naming what happened during a gap creates gentle mindfulness at the transition back to tracked work without shrinking Gap Time or inflating off-clock/worked totals.
- **Root-cause visibility across time:** turning opaque hours into concrete reasons (`lunch`, `errands`, `reading HN`, `forgot timer`) reveals which gaps belong in standing off-clock tasks (`x=~HHMM @love:…`) and which reflect focus leaks to fix.
- **Grounded reviews:** `bob periods brief` currently reports bare top-gap timestamps; Gap Notes let daily summaries and weekly reviews explain *why* coverage dipped instead of guessing.

However, a naive implementation of the initial sketch carries four real traps uncovered by inspecting Bryan's actual vault history and all three Bob repositories (`bob-cli`, `bob-plugins`, `bob-mac-capture`):

1. **Prompt fatigue:** Bryan averages **10.5 gaps/day** (median **11.0**, P90 **15/day**), and **27% of those gaps are under 15 minutes** (representing only **4.2%** of gap minutes). Prompting on every 5-minute sliver will train reflexive Enter-dismissal on the big gaps that actually matter.
2. **A subtle geometry trap and missed closure paths:** Diffing live `day_span` before vs. after closing a running Pomodoro finds **zero** new gaps (because a running session already bracketed its preceding gap while running). Worse, half of Bryan's human session recordings in the last week (**47 of 94**) were direct closed inserts (`x=` past recordings), and **13.6%** of gaps in the last 14 days were right-bracketed by background auto-settled off-clock `MEET` rows with no interactive close at all.
3. **The Shadow Ledger trap:** If typing `"lunch"` into a Gap Note is easier than recording an off-clock fill (`x=~1130 @love:lunch`), Gap Notes could silently compete with off-clock tracking instead of complementing it.
4. **Reinventing completion:** Bob already ships a vault-derived, frecency-ranked, cross-platform phrase recall engine (`bob logs list` / `docs/log-recall.md`, shared across Rust, JS, and Swift with conformance vectors). Building a bespoke gap-note completion engine would duplicate battle-tested infrastructure.

**Recommended solution in one paragraph:** Store Gap Notes lazily in a trailing **`## Gaps`** H2 section at the bottom of canonical daily notes (`- **HHMM-HHMM** <note>`, sorted chronologically, with optional nested detail bullets). Keep Gap Time strictly ledger-derived; match Gap Notes to live ledger gaps by interval overlap (`exact`, `partial`, `covered`) and never silently delete human prose. Detect newly settled gaps via a **closed-only span diff** across both interactive closes (`x`, `Nx`, `@route:id=x`, Obsidian `Ctrl+Enter`) and `x=` past recordings (skipping partial fills of already-open internal gaps), gated by a configurable minimum duration (`gaps.prompt_min_minutes`, default **15m**). Present a **post-commit** optional Gap Note card in Bob Mac Capture and Obsidian backed by **`bob logs list -l gap`** (`LogKind::Gap`, roomy 5-row `USED BEFORE` band + **`Tab` completion** + **`⌘F` fill-instead** bridge). Visually mark every noted gap across all surfaces with one coherent idiom: a **hollow ring/knot (`◦`)** on the bare gap thread of spatial ribbons (Obsidian Day Strip, weekly When weave, Mac Capture idle ribbon, terminal ribbon) and **`✎ <note>`** in tooltips, Stats Dash, `x=~` picker rows, `bob gaps`, and period briefs.

---

## 2. Empirical Vault Audit

To ground every design choice in Bryan's real workflow rather than intuition, a read-only audit was run against `~/bob/2026/` (last 60 daily notes and last 14 daily notes) and the last 7 days of vault Git history.

### 2.1 Daily Note Structure (Last 32 Daily Notes, Nov–Dec 2026)

Every recent canonical daily note (`202611*.md` and `202612*.md`) has an extraordinarily clean, uniform H2 structure:

| H2 Heading | Frequency (of 32 notes) | Position |
| --- | --- | --- |
| `## Events` | 32 / 32 (100%) | Top, after `bob-plan` fence |
| `## Pomodoros` | 32 / 32 (100%) | Middle (main ledger) |
| `## Snoozed` | 6 / 32 (19%) | Trailing, created lazily after `## Pomodoros` |
| *(any other H2)* | 0 / 32 (0%) | None |

Daily notes have zero extraneous H2 sections. A trailing `## Gaps` section placed after `## Snoozed` (when present) or `## Pomodoros` preserves this exact hierarchy without colliding with any user prose.

### 2.2 Gap Volume, Duration Curve, and Prompt Fatigue

Across the **last 60 daily notes** (60 days with a span, 876 closed sessions, **630 gaps**, **470.8 hours** of Gap Time) and the **last 14 daily notes** (205 closed sessions, **140 gaps**, **107.7 hours**):

| Min Duration Threshold | Gaps (60d) | % of Gaps (Prompts) | % of Gap Minutes | Median / Day | Mean / Day | P90 / Day | 14d % Gaps / % Mins |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `>= 5m` *(all gaps)* | 630 | 100.0% | 100.0% | 11.0 | 10.50 | 15 | 100.0% / 100.0% |
| `>= 10m` | 527 | 83.7% | 98.2% | 9.0 | 8.78 | 12 | 82.9% / 98.1% |
| **`>= 15m` *(recommended)*** | **460** | **73.0%** | **95.8%** | **8.0** | **7.67** | **10** | **71.4% / 95.7%** |
| `>= 20m` | 404 | 64.1% | 92.8% | 7.0 | 6.73 | 9 | 63.6% / 93.1% |
| `>= 30m` | 305 | 48.4% | 85.0% | 5.0 | 5.08 | 7 | 47.9% / 85.4% |
| `>= 60m` | 152 | 24.1% | 63.2% | 2.0 | 2.53 | 4 | 27.9% / 68.4% |

Key observations from the data:

1. **Every gap in the last 60 days is at least 5 minutes** because Pomodoro timestamps snap to 5-minute boundaries; there are no 1–4m slivers unless hand-edited or clock-pinned.
2. **Short 5-minute agent-orchestration bursts are rising:** `35.1%` of closed sessions in the last 14 days (72 of 205, vs. `26.0%` over 60 days) are 5-minute sessions (`athena agent` / `apollo research` check-ins). That naturally creates frequent small inter-burst pauses (`5m–10m`).
3. **15 minutes is the clean knee of the curve:** Setting the default prompt floor at `15m` eliminates **27.0%** of prompt interruptions (dropping median prompts from 11→8/day and P90 from 15→10/day) while still capturing **95.8%** of all gap minutes. It also aligns cleanly with Bob's existing `OPEN_HINT_MINUTES = 15` (`src/native/day_span/schema.rs:15`) and the `under_15m` / `15m_to_1h` bucket boundary (`docs/gap-time.md`). For an even quieter workflow, `30m` cuts prompts in half (`5/day`) while still covering **85%** of gap minutes — making the threshold configurable (`gaps.prompt_min_minutes`) lets Bryan tune it effortlessly.

### 2.3 How Pomodoros Actually Close (Last 7 Days Vault Git History)

Inspecting transitions on `2026/202611*.md` and `2026/202612*.md` over the past 7 days:

| Ledger Transition | 7-Day Count | Design Implication |
| --- | ---: | --- |
| Open timed row → Closed (`=` then `x` / `Ctrl+Enter`) | **47** | Standard interactive close path. |
| Directly inserted closed row (`x=` past record, or start+close within one sync) | **47** | **Half of human closes!** `x=` must trigger the Gap Note prompt too when it brackets a new gap. |
| Directly inserted off-clock `MEET` (background `gcal sync` / `reconcile` settle) | **10** | **13.6% of recent gaps** are bracketed with *no interactive prompt*. Retroactive annotation must be effortless. |
| Open timed row removed without closing (`x0` reset, swap, or edit) | **35** | **Validates prompting at close, never at start:** prompting on `=` would fire on 35 phantom/reset starts per week. |

---

## 3. Critique of the Plan & Justified Requirement Adjustments

### 3.1 Strategic Critique: What Works vs. What Could Go Wrong

**What is genuinely great about this plan:**
- **Prompting at close (not start) is right.** Starting a session requires low-friction entry into focus, and the vault data proves 35 open starts/week get reset, swapped, or edited before closing. At close time, the session's bounds are finalized and Bryan is already in brief reflection mode (often typing a Work Log summary).
- **Making the note strictly optional is essential.** Zero coercion keeps closing a Pomodoro fast (one extra `Enter` or `Esc` to skip).
- **Rich completion from prior notes is the highest-leverage UX feature.** Gap reasons repeat heavily day to day (`lunch`, `with Abby`, `errands`, `break`, `reading HN`, `forgot timer`). Two-key selection (`Ctrl+N` / `↓` then `Enter`, or `lu` + `Tab` + `Enter`) keeps annotation under 2 seconds.
- **A daily-note `## Gaps` section fits Bob's vault philosophy.** Human-authored narrative belongs in readable Markdown inside the note it describes, just like `## Events`, `## Snoozed`, and `🥀 **ROTTEN LOG**`.

**The three risks to guard against:**
1. **The Shadow Ledger Trap (Gap Notes vs. Off-Clock Pomodoros):** `plan:202611/gap_time.md` established that standing life blocks (lunch, family, errands) should be filled with `x=~HHMM @love:…` off-clock Pomodoros so Coverage rises honestly while Worked stays clean. If Gap Notes become a lazy substitute for off-clock fills, Gap Time will stay artificially high while Bryan feels he already "logged" lunch.
   - *Design countermeasure:* (a) Gap Notes **never** reduce Gap Time or Coverage (`decisions:gap-time-is-read-from-the-ledger` stays intact for all geometry); (b) in Mac Capture's Gap Note card, provide a one-key **`⌘F` ("Fill gap instead")** action that dismisses the note prompt and prefills `x=~HHMM ` in the capture editor so turning a gap into a real off-clock session is just as fast as noting it!
2. **Prompt Fatigue & Reflexive Dismissal:** Compare `decisions:rotten-keeps-are-logged`, whose reopen condition warns against exceeding ~5 prompts per morning or >80% blank entries. Prompting 11–15 times/day including 5-minute bathroom/rounding breaks will quickly create banner blindness.
   - *Design countermeasure:* Default `gaps.prompt_min_minutes: 15` (configurable down to `5` or up to `30+`), plus `gaps.prompt_on_close: true` toggle.
3. **Partial Reopening of `decisions:gap-time-is-read-from-the-ledger`:** That record states *"Bob reads the ledger and writes no gap rows or counters."* Writing `- **HHMM-HHMM** <note>` rows into `## Gaps` does persist user-authored gap annotations to the daily note.
   - *Design countermeasure:* Explicitly narrow the invariant in a new decision record (partly refining `decisions:gap-time-is-read-from-the-ledger`): **Bob derives all gap geometry, durations, counts, and coverage strictly from `## Pomodoros` and never writes unnoted gap rows or `[gap::]` counters; `## Gaps` stores only human-authored notes keyed by time span.**

### 3.2 Six Justified Adjustments to the Requirements

Every adjustment below modifies or sharpens an implicit or explicit part of the initial request:

| # | Original Requirement / Assumption | Proposed Adjustment | Justification |
| --- | --- | --- | --- |
| **A1** | Prompt whenever closing a Pomodoro adds *any* new gap. | Gate automatic prompts by **`gaps.prompt_min_minutes` (default `15`)**; allow manual notes on any gap ≥ 5m (or any custom span). | Cuts prompt fatigue by **27%** (11→8/day) while still prompting for **95.8%** of gap minutes; matches `OPEN_HINT_MINUTES = 15`. |
| **A2** | Trigger on "closing a Pomodoro" (`x` / `Ctrl+Enter`). | Trigger on **both** running-Pomodoro closes (`x`, `Nx`, `@route:id=x`, Obsidian `Ctrl+Enter`) **and** `x=` past recordings that bracket time outside the prior closed span — **never** on partial fills that merely split an existing closed gap. | `x=` accounts for ~50% of Bryan's closes; diffing **closed-only** spans fixes the running-session blind spot while avoiding false prompts when shrinking an existing gap. |
| **A3** | Only prompt at close time. | Add **first-class retroactive entry & editing** (`bob gaps note`, clicking gaps on Day Ribbon / Stats Dash, Obsidian `Add/Edit gap note` command, direct `## Gaps` editing). | **13.6%** of recent gaps are right-bracketed by background auto-settled `MEET`s that never pass through an interactive close, plus Bryan will naturally skip prompts when busy and fill them at review time. |
| **A4** | *(Unspecified commit timing)* | Use **post-commit prompting** in Mac Capture and Obsidian: the Pomodoro close commits first, then the optional Gap Note card appears. | `Esc` or `Ctrl+[` safely skips the optional note without leaving the Pomodoro accidentally running; matches Obsidian's post-close modal pattern (`finalizeClosedTasks`) and keeps `bob capture` free of a fourth pre-commit handshake gate. |
| **A5** | Build completion support selecting from previous gap notes. | Extend Bob's existing **Log Recall** engine (`bob logs list -l gap`, `LogKind::Gap`) with **immediate roomy 5-row display on open + `Tab` completion + inline prefix ghost text**. | Zero duplicate phrase database; reuses shared Rust/JS/Swift frecency ranking (`7d` half-life, newest pinned, 4 match tiers, `(mtime, size)` cache) with free minute precision from `(daily_date, gap_end)`. |
| **A6** | Consider `## Gaps` at the bottom of daily files as the home. | Adopt **`## Gaps` as the canonical Markdown home**, AND pair it with **render-time surfacing everywhere gaps appear** (including an optional Live Preview inline gap divider inside `## Pomodoros` and a `Top gap reasons` breakdown in Stats Dash). | Preserves clean ledger parsing in `## Pomodoros`, full Obsidian search/wikilinks/mobile editability, zero `.bob/` opacity, and chronological readability where Bryan works. |

---

## 4. Storage Home & Daily-Note Format

### 4.1 Trade-Off Comparison of Storage Options

| Criterion | **A: Trailing `## Gaps` H2 in daily file *(Recommended)*** | B: Inline bullets inside `## Pomodoros` | C: Daily-note YAML frontmatter (`gap_notes:`) | D: Per-host journal (`.bob/gaps/<host>.jsonl`) |
| --- | --- | --- | --- | --- |
| **Human-readable & editable in Obsidian / mobile** | **Excellent** — plain Markdown list, identical idiom to `## Snoozed` | Good in-place, but clutters active task execution list | Poor — hidden behind Day Card; Obsidian Properties mangles structured YAML | **Invisible** in Obsidian; requires CLI to read or fix typos |
| **Obsidian search, wikilinks & `bob task archive` repair** | **Native** — backlinks and link repair work automatically | Native | Partial — wikilinks inside YAML lists break easily | None — `.bob/` is excluded from vault scans |
| **Ledger parser safety (`## Pomodoros` invariants)** | **100% isolated** — `pomodoros_section_range` stops at next `## ` | **High risk** — breaks column-0 assumptions in 5+ Rust/JS scanners & reorder | Isolated | Isolated |
| **`bob logs list` integration** | **Trivial** — `log_history` already scans all Markdown with `(mtime, size)` cache | Harder — mixes with Pomodoro notes (`%n`) | Requires YAML parsing in `log_history` | Separate JSONL reader needed |
| **Chronological visibility beside sessions** | Visible at bottom + **optional Live Preview inline dividers in `## Pomodoros`** | Always inline | Hidden at top | Hidden |
| **Multi-host sync (`vault-sync`)** | Same daily file already synced for `## Pomodoros` & `## Snoozed` | Same daily file | Same daily file | Append-only union merge (best only for high-concurrency prefs) |

**Why Option A wins decisively:** `.bob/` journals (`decisions:theme-prefs-live-in-per-host-journal`, `decisions:relation-label-prefs-live-in-per-host-journal`, `decisions:private-event-notes-beat-google-per-field`) exist for machine preferences or pre-birth event overrides before a daily note exists. A Gap Note *always* belongs to an existing canonical daily note that already holds at least two timed Pomodoros. Placing it in a lazily created trailing `## Gaps` section gives it the exact ergonomics of `## Snoozed` (`docs/snooze.md`) and `🥀 **ROTTEN LOG**` (`decisions:rotten-keeps-are-logged`), while keeping `## Pomodoros` untouched.

### 4.2 Canonical `## Gaps` Section & Row Grammar

Position in canonical daily note `YYYY/YYYYMMDD.md`:
1. `## Events`
2. `## Pomodoros`
3. `## Snoozed` *(optional; `src/native/snooze/plan.rs:960` inserts immediately at `pomodoros_section_range.end`, so `## Snoozed` always stays above `## Gaps` automatically)*
4. `## Gaps` *(optional, created lazily on first gap note for the day; removed if its last row is deleted via `bob gaps rm`)*

Canonical Markdown written by Bob:

```markdown
## Gaps

- **0950-1200** lunch with Kelly and errands
- **1415-1450** distracted reading HN
	- pulled into a thread about Rust async cancellation
```

Grammar & parsing contract (pure Rust parser in `src/native/gap_notes/parse.rs`, pinned by shared `tests/fixtures/gap_notes/vectors.json`):

- **Section bounds:** First `## Gaps` H2 (fence-aware and frontmatter-aware, matching `## Pomodoros` and `## Snoozed`). Trailing text after `## Gaps` still opens the section; duplicate `## Gaps` headings are linted (`duplicate_gap_headers`) and ignored. Ends at the next `## ` heading or EOF.
- **Row shape (writer canonical):** `- **HHMM-HHMM** <summary>` at column 0, sorted chronologically by `(start, end)`.
  - Uses 24-hour four-digit `HHMM-HHMM` without colons, matching `## Events` (`**0830-0845**`), `## Pomodoros` (`**0945-0950**`), and `## Snoozed` (`**1300**`).
  - **No stored duration or `[gap::]` key:** Duration (`2h 10m`) is computed live from the span (never written to disk, so it never drifts and respects `docs/gap-time.md`).
  - **Forgiving reader:** Accepts `**HH:MM-HH:MM**`, `**HH:MM–HH:MM**` (en-dash), and an optional ` — ` separator after the bold span so hand-typed Obsidian edits parse cleanly.
  - **Child bullets:** Indented sub-bullets belong to the row as optional detail context (preserved byte-for-byte on edits, excluded from `bob logs list` phrase indexing so completion phrases stay single-line and crisp).
  - **No checkboxes, no `#task`:** Guarantees zero interference with Obsidian Tasks, Dataview, `bob plan`, `bob walks`, `bob task reconcile`, or `src/native/task_relations/mentions.rs` (`scan_mentions` only scans `#task`-owned lines).

### 4.3 Interval Matching & Lifecycle When the Ledger Changes

Because gaps are derived dynamically from `## Pomodoros`, a note in `## Gaps` can outlive the exact boundaries of its original gap (e.g., Bryan shifts an adjacent Pomodoro by 5 minutes, partially fills a gap with `x=4~1130`, or completely fills it with `x=~0950 @love:lunch`).

Matching algorithm (`src/native/gap_notes/match.rs`):

| Relationship between note `[ns, ne)` and current ledger gaps | Classification (`note_match`) | Behavior |
| --- | --- | --- |
| Exact match `[ns, ne) == [gs, ge)` | `exact` | Attaches directly to gap `[gs, ge)`. |
| Strictly positive overlap `min(ne, ge) > max(ns, gs)` with one or more current gaps | `partial` | Attaches to each overlapping gap so a 5-minute Pomodoro shift or partial fill never orphans Bryan's note! |
| Zero overlap with any current gap, and `[ns, ne)` falls inside the day's span | `covered` | **Never silently deleted.** Excluded from active ribbon gap segments; rendered with a quiet `covered` pill in `## Gaps` Live Preview and reported by `bob gaps check`. Undoing/reopening the fill immediately restores it. |
| Zero overlap, and `[ns, ne)` falls outside the day's span (e.g., Pomodoro was reopened) | `outside_span` | Preserved intact; rendered with a quiet `unmatched` pill in Live Preview until a later session re-brackets it. |

Multiple notes overlapping a single gap (e.g., user manually split a 2-hour gap into two annotated sub-windows `- **0950-1100** errands` and `- **1100-1200** lunch`) are joined chronologically in display (`errands · lunch`) while keeping each individual entry in `notes[]`.

When `bob capture` dry-runs an `x=~HHMM` fill whose stretch already carries a Gap Note, the preview adds a helpful informational line (`covers noted gap 09:50–12:00: "lunch with Kelly"`), keeping the note intact in `## Gaps` rather than destroying authored text.

---

## 5. Prompt Trigger Geometry & Cross-Surface Interaction Design

### 5.1 Exact Trigger Rule: Closed-Only Span Diff

A critical pitfall in `src/native/day_span/compute.rs`: while a Pomodoro is **running** (`1200-1225` at `now = 12:14`), `day_span` already includes `[12:00, 12:14)` as tracked and already emits `[09:50, 12:00)` as a `Segment::Gap`. Diffing live `day_span(before)` against `day_span(after)` when closing `1200-1215` would see **zero new gaps** and never prompt!

The exact, bug-free rule (`src/native/gap_notes/diff.rs`) diffs **closed-only** sessions before vs. after the write:

```mermaid
---
title: "When does a Pomodoro write prompt for a Gap Note?"
accTitle: "Gap Note prompt trigger decision flow"
accDescr: "Four checks decide whether a Pomodoro close or past recording triggers the optional Gap Note prompt, using closed-only ledger spans before and after the write."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 240
---
flowchart TD
  WRITE["`**Interactive close or x=**<br/>Diff closed-only spans`"]
  Q1{{"`**Outside prior closed span?**`"}}
  Q2{{"`**Meets min duration?**`"}}
  Q3{{"`**Already noted in Gaps?**`"}}
  SKIP["`**Skip prompt**<br/>Commit silently; edit later`"]
  PROMPT["`**Open optional Gap Note**<br/>Used Before recall + Tab`"]
  WRITE ==> Q1
  Q1 -->|No: first row or partial fill| SKIP
  Q1 -->|Yes: newly bracketed gap| Q2
  Q2 -->|"No: below threshold (default 15m)"| SKIP
  Q2 -->|Yes| Q3
  Q3 -->|Yes: matched note exists| SKIP
  Q3 -->|No| PROMPT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class WRITE focus
  class Q1,Q2,Q3 decision
  class PROMPT outcome
  class SKIP focus
```

*Caption: Only newly bracketed gaps outside the prior closed span that meet the duration threshold and lack an existing note open the optional prompt; first sessions, back-to-back closes, partial fills of existing gaps, resets, and already-noted gaps commit silently.*

Verification across all 9 geometric scenarios:

| Scenario | Closed Before | Write | Closed After | Prompt? |
| --- | --- | --- | --- | --- |
| 1. First session of day | *(none)* | Close `0800-0825` | `0800-0825` (no gap) | No |
| 2. Back-to-back close | `0800-0825` | Close `0825-0850` | `0800-0850` (no gap) | No |
| 3. Normal close after break | `0800-0825` | Close running `0910-0935` (`x` / `Ctrl+Enter`) | Gap `0825-0910` (45m) | **Yes** |
| 4. Short break below threshold | `0800-0825` | Close running `0830-0855` | Gap `0825-0830` (5m) | No (`< 15m`) |
| 5. `x=` past record after break | `0800-0825` | `x=2` at `0935` (`0925-0935`) | Gap `0825-0925` (1h) | **Yes** |
| 6. `x=~~` before first session | `0910-0935` | `x=3~0800` (`0800-0815`) | Gap `0815-0910` (55m) | **Yes** |
| 7. Partial fill inside existing gap | `0800-0825`, `1000-1025` | `x=3~0900` (`0900-0915`) | Splits existing gap into `0825-0900`, `0915-1000` | **No** *(inside prior span; filling shouldn't punish with prompts)* |
| 8. Reset (`x0`) or zero-length | `0800-0825` | `x0` on `0910-0935` | `0800-0825` | No |
| 9. Pre-noted gap | `0800-0825` + `## Gaps` `0825-0910` | Close `0910-0935` | Gap already overlapped by note | **No** |

### 5.2 Post-Commit Prompting vs. Pre-Commit Gate (Mac Capture & Obsidian)

In Bob Mac Capture, interactive choices like Pull-In (`pull_in_choice_required`) and Inbox Route (`inbox_route_choice_required`) use a pre-commit refusal gate because the user's answer changes the primary task writes. A Gap Note is different: **it is strictly optional metadata about a gap that has already elapsed**, and it must never risk leaving a finished Pomodoro accidentally running if Bryan reflexively taps `Esc`.

Comparing the two models:

- **Pre-commit gate (`--require-gap-note-choice`):** Atomic single write, but chains a 4th sequential refusal card after Mail Close → Pull-In → Inbox Route, adds complex CLI protocol flags, and causes `Esc` to abort closing the Pomodoro (high risk of leaving a session running when in a hurry).
- **Post-commit overlay *(Recommended)*:**
  1. `bob capture` commits the Pomodoro close or `x=` past recording normally and returns an additive top-level **`new_gaps: [...]`** array in its JSON response (also returned in `--dry-run` so the live preview can show a quiet 1-line heads-up `New gap 09:50–12:00 · 2h 10m` before Return).
  2. When `new_gaps` is non-empty (and `gaps.prompt_on_close` is enabled), Bob Mac Capture clears the submitted draft and transitions directly into the compact **Gap Note card** at the exact same eye-line instead of dismissing the panel (identical in architecture to `GcalNotePanelModel` / `Command-E` event-note mode under `decisions:private-event-notes-beat-google-per-field` and `decisions:mac-capture-is-a-thin-client`).
  3. Pressing **Return on a non-blank note** calls `bob gaps note <span_key> <text> --day <date>` and advances to the next gap (if a multi-item `x=` batch created >1 gap) or hides the panel.
  4. Pressing **blank Return**, **`Esc`**, or **`Ctrl+[`** immediately hides the panel — the Pomodoro is already safely closed!
  5. Pressing **`⌘F`** ("Fill gap instead") switches straight back to the Capture Panel prefilled with `x=~0950 ` ready for an off-clock task link (`@love:lunch`), bridging the Gap Note ↔ Off-Clock Fill decision in one keystroke.

```text
╭─ Gap note ──────────────────────────────── 09:50–12:00 · 2h 10m ╮
│ [ What happened during this gap? (optional)                   ] │
├─────────────────────────────────────────────────────────────────┤
│ ↻ USED BEFORE                                     ⌃N ⌃P · ⇥ fit │
│ │ lunch with Kelly                                      6× · 1d │
│   break / decompress                                    4× · 2d │
│   distracted on HN                                      3× · 4h │
│   errands                                               2× · 3d │
│   with Abby                                             2× · 5d │
├─────────────────────────────────────────────────────────────────┤
│ ↵ Save (blank skips) · ⇥ Complete · ⌘F Fill x=~0950 · Esc Skip  │
╰─────────────────────────────────────────────────────────────────╯
```

### 5.3 Obsidian Close & Retroactive Entry (`bob-plugins`)

- **On `Ctrl+Enter` Pomodoro close (`task-status-cycler/src/170-plugin-pomodoro.js`):**
  1. Capture the pre-edit `lines` snapshot of the daily note before `applyPomodoroCompletionPlan`.
  2. After `applyPomodoroCompletionPlan`, `writePomodoroWorkLogNoteGroups`, and `finalizeClosedTasks` (including any Successor Offer modal) finish, run the shared pure `newlySettledGaps(beforeLines, afterLines, minMinutes)` helper (verified against `tests/fixtures/gap_notes/vectors.json`).
  3. If any eligible unnoted gaps settled and `gaps.prompt_on_close` is true, open **`GapNoteModal`** — styled identically to `LaneReleaseSummaryModal` (`bob-navigation-hotkeys/src/190-summary-modals.js`) and wired to `bob-navigation-hotkeys`'s existing `LogRecall` API with `kind: "gap"` and `density: "roomy"`.
  4. Honors `decisions:q-and-ctrl-bracket-mirror-esc` (`Esc` and `Ctrl+[` dismiss/skip; `q` types inside the text field).
  5. **Editor write vs. subprocess:** When the target daily note is the currently active Obsidian editor (the `Ctrl+Enter` case and Day Ribbon click case), apply the sorted `## Gaps` insert directly via the active editor buffer using a pure helper pinned to `tests/fixtures/gap_notes/vectors.json` (matching `061-snooze-rows-twin.js` and `task-status-cycler` Work Log writes, avoiding disk-vs-editor race conditions and preserving Obsidian Undo), and push the new phrase into the Log Recall per-session overlay immediately. For non-active daily notes (e.g., clicking `Add note` from `dash_stats.md` on a past day), invoke `bob gaps note <span_key> <text> --day <date> -f json`.
- **On-demand Obsidian entry points (solving auto-settled `MEET`s & past days):**
  - **Day Ribbon (Day Strip):** On **past days** (where no `fill` exists), clicking a gap opens `GapNoteModal` pre-populated with any existing note (edit/save/clear!). On **today**, plain click keeps copying `x=~HHMM` (`docs/gap-time.md`), while **`Alt+Click`** or pressing **`n`** with a gap focused in keyboard navigation opens `GapNoteModal`!
  - **Stats Dash (`dash_stats.md`):** Each ranked gap row in the Selected Day panel gets a quiet `Add note` / `Edit note` chip next to `Copy fill` (works for today and any historical day!).
  - **Command palette / hotkey:** `Add or edit gap note` opens a picker of the current daily note's gaps (unnoted first, then noted) → `GapNoteModal`.

### 5.4 Terminal CLI (`bob gaps`, obeying `cli_rules.md`)

`plan:202611/gap_time.md` deferred `bob gaps` because Gap Time was read-only. Gap Notes introduce mutations (`note`, `rm`), making a top-level **`bob gaps`** noun group (mirroring `bob snooze`) the clean canonical interface:

- **`bob gaps`** (defaults to flag-only, read-only **`bob gaps list`** — satisfies `cli_rules.md`):
  - Options (alphabetical, every public long option has a short alias): `-b/--bob-dir DIR`, `-d/--day DATE`, `-f/--format human|json`, `-u/--unnoted`.
  - Human output renders the colored day ribbon followed by a scannable table of the day's gaps (`09:50–12:00  2h 10m  ✎ lunch with Kelly  x=~0950` vs. `14:15–14:50  35m  · unnoted  x=~1415`), plus coverage and noted-time summary.
- **`bob gaps note <SPAN> <TEXT>`**:
  - `<SPAN>` accepts `0950-1200`, `09:50-12:00`, or today's ranked selector `~1` / `~2`.
  - Options: `-a/--append`, `-b/--bob-dir DIR`, `-d/--day DATE`, `-f/--format human|json`, `-n/--dry-run`.
  - Upserts the chronological `- **HHMM-HHMM** <text>` row under `## Gaps` (updating the summary line while preserving indented detail bullets unless `--append` is passed).
- **`bob gaps rm <SPAN>`**: removes the matching `## Gaps` row and deletes the `## Gaps` heading if emptied.
- **`bob gaps check`**: lints malformed rows, duplicate `## Gaps` headers, and `covered` / `outside_span` notes.
- **`bob capture` in terminal/scripts:** Never blocks for interactive input; prints a quiet dim hint line in human output when `new_gaps` is non-empty (`tip: new 2h 10m gap (09:50–12:00) — note it with: bob gaps note 0950-1200 "…"`).

---

## 6. Completion Support: Extending Bob's Existing Log Recall Engine

Bryan specifically asked for **excellent completion support allowing selection from previous gap notes**. Rather than inventing a second phrase index, extending Bob's existing **Log Recall** subsystem (`src/native/log_history/`, `docs/log-recall.md`) is an architectural home run:

1. **Add `LogKind::Gap` (`gap`) as the 5th log kind in `bob logs list`:**
   - `src/native/log_history/scan.rs` already walks every Markdown note in the vault behind a per-note `(mtime_ns, size)` JSON cache (bump `CACHE_VERSION` from 2 → 3).
   - For canonical daily notes (`YYYY/YYYYMMDD.md`), `parse::scan_note` reads first-line summaries from `## Gaps` via `gap_notes::parse`.
   - **Free minute precision:** Each row `- **0950-1200** lunch with Kelly` inside `2026/20261202.md` yields `last_used = "2026-12-02 12:00"` (the minute the gap ended) and deduplication key `(LogKind::Gap, "2026-12-02 0950-1200", key)`. No extra timestamp clutter on the Markdown line!
   - **Zero breaking change:** `LogRecallCatalog.swift` decodes `kind` as an open `String` with `decodeIfPresent`, and `bob-navigation-hotkeys`'s `183-log-recall-model.js` filters by `kind`. Clients querying gap notes call `bob logs list -l gap -f json` (and tests checking `LogKind::ALL` update cleanly).
2. **Ranking & matching (100% shared Rust / JS / Swift vectors):**
   - Normalization: Unicode NFC + lowercase + collapsed whitespace.
   - Literal match tiers in strict order: `exact` → `prefix` → `word` (e.g., `kel` matches `lunch with Kelly`, `hn` matches `distracted on HN`) → `substring`.
   - Within each tier: **newest matching phrase pinned first**, then **frecency score** (`Σ 0.5^(age_days / 7)`), then `recency_rank`, then alphabetical key.
   - *Critique of time-of-day heuristics:* Adding hour-of-day boosts was considered and rejected for v1 — deterministic frecency order preserves muscle memory (`Ctrl+N` / `↓` always grabs the most recent note) and stays byte-identical across Rust, JS, and Swift vectors (`tests/fixtures/log_recall/vectors.json`).
3. **Ergonomic upgrades tailored to the Gap Note prompt:**
   - **Immediate 5-row `USED BEFORE` band on open:** Even with an empty input field, show the top 5 recent/frequent phrases right away (with use count and age, e.g., `6× · 1d`). Reusing a recent reason takes just `↓` (or `Ctrl+N`) + `Return`!
   - **`Tab` completes the top match** (following `decisions:relation-card-tab-accepts-ctrl-d-hides`): if a row is highlighted, `Tab` accepts it; if nothing is highlighted and the user has typed a query (or even on empty query), `Tab` fills the top matching phrase into the input field without submitting so Bryan can either press `Return` immediately or append detail (`lunch with Kelly` → `lunch with Kelly at Taco De Ojo`).
   - **Inline prefix ghost completion:** When the top match is a strict prefix of the typed text (`lun` → `lun` + muted `ch with Kelly`), show faint inline ghost text accepted by `Tab` or `→` at end-of-line.
   - **Clean cold start:** When no prior gap notes exist yet, the `USED BEFORE` band collapses to zero height (no fake canned defaults cluttering Bryan's personal vocabulary). Within 2–3 days, his real recurring phrases organically populate the list.

---

## 7. Visual Language & Surfacing Everywhere Gaps Are Shown

Gap Time's visual grammar (`docs/gap-time.md`) is **beads on a thread**: worked sessions are solid colored beads, off-clock sessions are dashed beads, and gaps are bare 1px hairline thread — with no red, no hatch, no shame, and no score.

### 7.1 The Noted-Gap Visual Mark: A Knot (`◦`) on the Thread + `✎` in Text

To mark noted gaps everywhere without violating the beads-on-a-thread calm aesthetic or color-blind / forced-colours accessibility:

- **Spatial ribbons (Day Strip, Weekly When Weave, Mac Capture Idle Ribbon, Terminal Ribbon):**
  - Unnoted gap: bare 1px hairline thread (`--text-faint` / `.tertiaryLabelColor` / terminal `·`).
  - **Noted gap:** a **hollow circular ring ("knot") centered on the thread**, paired with a slightly firmer thread stroke (`--text-muted` / `.secondaryLabelColor`):
    - **Obsidian Day Strip (8px track):** 5px hollow circle (`border: 1.5px solid var(--text-muted); background: var(--background-primary); border-radius: 50%`) centered on the gap midpoint; steps to `--interactive-accent` on hover/focus. In forced-colours mode: `border-color: CanvasText; background: Canvas;`.
    - **Weekly `When` Weave (4px compact track):** 3.5px hollow circle centered on the 1px thread — automatically inherited because `periodStripRenderWhenWeave` calls `dayRibbonRenderNode`!
    - **Bob Mac Capture (16pt SwiftUI `Canvas`):** 4.5pt filled-background + stroked-`.secondary` circle at `(midX, 8.0)` (`lineWidth: 1.25 + strokeBoost`).
    - **Labelled gap overhead text (`rank <= 3` and `>= 30m`):** appends a subtle `◦` or `✎` indicator (`2h 10m ✎`) so even at a glance you see which major holes are explained!
    - **Terminal ribbon (`bob capture-pomodoros --tasks`, `bob gaps`):** replaces bare dim `·` with **`◦`** (U+25E6 WHITE BULLET) in subtle cyan/muted foreground — unmistakably distinct from `·` even without ANSI color!
  - *Why a hollow ring beats a solid dot or tinted bar:* A solid dot or shaded rectangle can read like a tiny 5-minute worked or off-clock session bead; a hollow circular knot sits *on* the thread and reads unmistakably as an annotation attached to empty space.
- **Textual & list surfaces (Tooltips, Stats Dash, `x=~` picker, `bob gaps`, `## Gaps` Live Preview, Period Briefs):**
  - Reuse Bob's established user-authored-note glyph **`✎`** (already used on `Day and Period Card` for `✎ edited`).

### 7.2 Complete Cross-Surface Matrix (All 10 Surfaces)

| # | Surface | Visual Mark & Surfacing Behavior | Accessibility & Degradation |
| --- | --- | --- | --- |
| 1 | **Daily Note `## Gaps` (Obsidian Live Preview)** | Canonical home (`- **0950-1200** lunch with Kelly`). Live Preview paints a tabular time-range pill (`09:50–12:00`), derived duration badge (`2h 10m`), heading summary chip (`2 notes · 2h 45m`), and `covered` / `unmatched` badge if ledger changed (mirroring `278a-plugin-snooze-row-paint.js`). | Source mode, Reading view, and Mobile remain clean editable Markdown. |
| 2 | **Daily Note `## Pomodoros` *(Optional toggle)*** | Pure render-time CM6 inline divider between Pomodoros with a gap ≥ threshold (`── 2h 10m · ✎ lunch with Kelly ──` or muted `── 35m · + add note ──`), gated by `stats.inline_gap_dividers` (default `false` in v1 or opt-in). Zero Markdown inside `## Pomodoros`. | Clicking opens `GapNoteModal`; turning toggle off restores bare ledger. |
| 3 | **Day Strip Ribbon (`bob-plan` / `bob-day-stats`)** | Noted gaps wear the **5px hollow knot `◦`** on the hairline + `✎` on overhead duration labels. Tooltip: `Gap 09:50–12:00 · 2h 10m · ✎ lunch with Kelly · click to copy x=~0950 · Alt+click to edit note`. Past days: click edits/adds note directly. Keyboard: `←`/`→` walks segments, `n` edits note. | `display.summary` speaks noted status; forced-colours uses `CanvasText` / `Canvas`. |
| 4 | **Period Strip — Weekly `When` Weave** | Reuses `dayRibbonRenderNode` compact track → every noted gap wears the **3.5px hollow knot `◦`** across all 7 days, letting Bryan spot unexplained holes across an entire week in one glance. | Row `title` / `aria-label` includes `N of M gaps noted`. |
| 5 | **Stats Dash (`dash_stats.md`) — Gap Time Family** | 1) **Selected day ranked gaps:** inline `✎ <note>` text + `Add note` / `Edit note` chip beside `Copy fill`.<br>2) **Window `Largest gaps` (`top_gaps`):** appends `· ✎ <note>` on each top gap row.<br>3) **New `Gap reasons` breakdown panel** (from `gap_time.by_note`): horizontal bars grouping noted gap minutes by normalized phrase (`lunch with Kelly — 6h 20m · 5×`, `reading HN — 3h 40m · 4×`, plus `Unnoted`). | Degrades cleanly against older `bob` without `by_note` or `note`. |
| 6 | **Bob Mac Capture — Idle Day Ribbon** | SwiftUI `Canvas` draws the **4.5pt hollow knot `◦`** on noted gap threads; hover `.help` tooltip and `accessibilityValue` list noted gap annotations. | Respects `colorContrast == .increased` and `reduceMotion`; decodes `note` via `decodeIfPresent`. |
| 7 | **Bob Mac Capture — `x=~` Past-Segment Picker** | `capture-complete` `pomodoro_past_segment` candidates append `· ✎ <note>` (`~0950 gap 0950-1200 · whole 2h 10m · ✎ lunch with Kelly`), helping Bryan recognize which gap he is filling! | Optional `note` string on candidate; older clients ignore it. |
| 8 | **Terminal Ribbon (`bob capture-pomodoros --tasks`)** | Unnoted gap cell stays `·`; noted gap cell renders **`◦`** in subtle cyan/muted accent (`07:35 ██·▒◦◦███· 17:45`). | Shape differs (`·` vs `◦`) even without TTY color. |
| 9 | **Terminal `bob gaps` CLI** | Colored ribbon + chronological gap table marking `✎ <note>` vs `· unnoted`, duration, rank, and `x=~HHMM` fill token; `-u` shows unnoted gaps only. | Plain text when piped; `-f json` for scripting. |
| 10 | **Period Briefs (`bob periods brief`)** | Day brief `top_gaps` includes each gap's `note` (`09:50–12:00 (2h 10m) — lunch with Kelly`); period brief adds top recurring `gap_notes` themes so drafted daily/weekly reviews stay grounded in facts. | Additive brief fields; no change to token budgets unless notes exist. |

*(Hammerspoon's menu bar item `mac pom` displays only aggregate daily totals, never individual gaps — keeping its menu-bar title untouched avoids clutter; optionally its idle dropdown line can append `· 2/7 noted` in a later polish pass.)*

Visual preview of the Day Strip and Stats Dash with Gap Notes:

```text
DAY STRIP (today, 12:20)
 06:15 → 12:15 · span 6h 00m                       28% tracked · so far · 12:20
                             1h 05m                 2h 10m ✎
 ▬ ─ ▬▬ ─ ▬▬ ───── ╌▬╌ ─ ▬ ─── ▬ ───────◦─────── ▬▬┄┄│
 Hover on 09:50–12:00:
   Gap 09:50–12:00 · 2h 10m · ✎ lunch with Kelly · click to copy x=~0950 · Alt+click to edit note

STATS DASH — SELECTED DAY (2026-12-02)
 Ranked gaps
   ~1  09:50–12:00 · 2h 10m · ✎ lunch with Kelly      [Edit note] [Copy fill]
   ~2  07:25–08:30 · 1h 05m                           [Add note]  [Copy fill]
   ~3  09:10–09:45 · 35m    · ✎ distracted on HN      [Edit note] [Copy fill]
```

---

## 8. System Architecture, Schema-1 Contracts & Phased Rollout

```mermaid
---
title: "How do Gap Notes flow from daily Markdown to every surface?"
accTitle: "Gap Notes architecture across vault, bob-cli, and thin clients"
accDescr: "Daily note Pomodoros and proposed Gaps sections feed bob-cli's day_span matcher and LogKind::Gap recall, which stream additive schema-1 JSON to Obsidian, Mac Capture, and terminal surfaces."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 12
    wrappingWidth: 200
---
flowchart TB
  subgraph VAULT["Vault (YYYY/YYYYMMDD.md)"]
    POM["`**## Pomodoros**<br/>Session ledger`"]
    GAPS["`**## Gaps (proposed)**<br/>- **HHMM-HHMM** note`"]
  end
  subgraph CLI["bob-cli (Single Engine)"]
    ENGINE["`**day_span + gap_notes**<br/>Union & overlap match`"]
    RECALL["`**bob logs -l gap**<br/>Frecency recall`"]
  end
  subgraph CLIENTS["Thin Clients"]
    OBS["`**Obsidian**<br/>Ribbon ◦ · Dash · modal`"]
    MAC["`**Mac Capture**<br/>Prompt · ribbon ◦ · x=~`"]
    TERM["`**CLI & Briefs**<br/>bob gaps · ◦ · brief`"]
  end
  POM -->|"closed spans"| ENGINE
  GAPS -->|"notes"| ENGINE
  GAPS -->|"history"| RECALL
  ENGINE -->|"day_span JSON"| OBS
  ENGINE -->|"agenda & x=~"| MAC
  ENGINE -->|"stats & brief"| TERM
  RECALL -.->|"USED BEFORE"| OBS
  RECALL -.->|"USED BEFORE"| MAC
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class POM,OBS,MAC,TERM muted
  class ENGINE,RECALL focus
  class GAPS outcome
  class GAPS proposed
  style VAULT fill:none,stroke:#6B7280
  style CLI fill:none,stroke:#3B78C2
  style CLIENTS fill:none,stroke:#2E7D4F
```

*Caption: `bob-cli` remains the single semantic engine for gap geometry, note matching, and `LogKind::Gap` phrase recall, streaming strictly additive schema-1 JSON to every thin client.*

### 8.1 Additive Schema-1 Wire Changes (Zero Contract Breaks)

All JSON extensions stay within `schema_version: 1` / `day_span.version: 1`, requiring **no `!` breaking commit** (`decisions:bob-cli-releases-ride-a-daily-train`) and degrading gracefully when `bob`, `bob-plugins`, and `Bob Mac Capture` upgrade independently:

1. **`day_span` (`src/native/day_span/schema.rs`):**
   - On `segments[]` where `kind == "gap"`: add optional `note: String`, `note_line: usize`, `note_match: "exact" | "partial"`, and `notes: [{ start, end, text, line, details }]` (omitted when unnoted).
   - On `gaps`: add `noted: usize` and `noted_minutes: i64`.
   - Optional `unmatched_gap_notes: [{ start, end, text, line, status: "covered" | "outside_span" }]` (omitted when empty).
2. **`bob capture` JSON (`src/native/capture/`):**
   - Additive top-level `new_gaps: [{ date, start, end, span_key, minutes, display, fill }]` (present in both `--dry-run` and commit results when a close or `x=` newly brackets eligible unnoted gap(s); omitted otherwise).
3. **`bob logs list` (`src/native/log_history/`):**
   - Add `gap` (`LogKind::Gap`, label `"Gap Notes"`, emoji `"✎"`, `recency_precision: "minute"`).
4. **`bob stats` (`src/native/stats/`):**
   - Bump `STATS_CACHE_SCHEMA` 1 → 2; store parsed `gap_notes` in `DailyNoteInputs` during the single vault pass.
   - `gap_time.top_gaps[]` adds optional `note: String`; `gap_time` adds `by_note: [{ key, text, minutes, count, display }]`, `noted_minutes`, and `unnoted_minutes`.
5. **`bob capture-complete` (`src/native/capture_complete/pomodoros.rs`):**
   - `pomodoro_past_segment` gap candidates add optional `note: String`.
6. **`bob periods brief` (`src/native/periods/brief.rs`):**
   - Day brief `top_gaps[]` adds optional `note: String`; period briefs add top `gap_reasons` summary.
7. **Config (`~/.config/bob/config.yml`):**
   - `gaps.prompt_on_close` (`bool`, default `true`)
   - `gaps.prompt_min_minutes` (`u16`, default `15`)
   - `stats.inline_gap_dividers` (`bool`, default `false`)

### 8.2 Governing Decisions Respected

- `decisions:gap-time-is-read-from-the-ledger` — Geometry, span, tracked union, Gap Time, and coverage remain 100% ledger-derived; a new record explicitly clarifies that `## Gaps` stores only user-authored notes.
- `decisions:gap-fill-tokens-pin-the-clock` & `decisions:named-clock-pins-record-their-placeholder` — Fill tokens keep exact whole-gap semantics; `⌘F` in the Gap Note card feeds `x=~HHMM` directly.
- `decisions:off-clock-pomodoros-count-apart` & `decisions:settled-events-fill-their-buffers` — Off-clock sessions continue to shrink gaps; Gap Notes never pretend to be off-clock sessions.
- `decisions:mac-capture-is-a-thin-client` & `decisions:idle-capture-shows-day-ribbon` — Mac Capture parses no Markdown and computes no spans; it consumes `new_gaps`, `day_span`, and `bob logs list -l gap` and writes via `bob gaps note`.
- `decisions:q-and-ctrl-bracket-mirror-esc` — Every Gap Note prompt/modal honors `Esc` and `Ctrl+[` (with `q` typing inside the text field).
- `decisions:relation-card-tab-accepts-ctrl-d-hides` — `Tab` completes the selected or top-matching prior note.
- `decisions:rotten-keeps-are-logged` — Behavioral precedent for non-metric, human-authored friction logging with optional skip.
- `decisions:bob-cli-releases-ride-a-daily-train` — All schema changes are additive; no `Cargo.toml` or `CHANGELOG.md` edits.

### 8.3 Phased Implementation Roadmap

| Phase | Repo | Scope | Verification Gate |
| --- | --- | --- | --- |
| **1. `gap-notes-core`** | `bob-cli` | `src/native/gap_notes/` (`parse`, `match`, `diff`, `write`, `cli`), shared `tests/fixtures/gap_notes/vectors.json`, `bob gaps {list,note,rm,check}`, config keys, `LogKind::Gap` in `bob logs list`. | `just check`, `just docs-check` |
| **2. `gap-notes-surfaces-cli`** | `bob-cli` | Wire `gap_notes` into `day_span` schema, `bob capture` (`new_gaps` on `x` & `x=`), `capture-complete` (`x=~` picker notes), `bob stats` (`top_gaps.note`, `by_note`), `bob periods brief`, and terminal `◦` ribbon. | `just check`, cross-surface parity test, release `bob stats` latency within +10% |
| **3. `gap-notes-obsidian-ui`** | `bob-plugins` | Day Ribbon & weekly When weave `◦` hollow knot + tooltips + click/Alt+click/`n` edit; Stats Dash inline `✎` notes, `Add/Edit note` chips, and `Gap reasons` bars; `## Gaps` Live Preview row paint (`covered`/`unmatched` pills + heading chip). | `npm test`, `npm run docs:check`, preview PNGs (light/dark/forced-colors), `bob plugins sync` |
| **4. `gap-notes-obsidian-prompt`** | `bob-plugins` | Post-close `GapNoteModal` in `task-status-cycler` + `bob-navigation-hotkeys` (`LogRecall` `kind: "gap"`, roomy 5-row band, `Tab` completion, inline ghost), plus `Add/Edit gap note` command and optional `stats.inline_gap_dividers`. | `npm test`, shared `gap_notes` vector parity test, `bob plugins sync` |
| **5. `gap-notes-mac-capture`** | `bob-mac-capture` | Decode `new_gaps`, `GapSegment.note`, and picker `note`; add post-commit `GapNoteCardView` (`USED BEFORE` via `bob logs list -l gap` + `Tab` + `⌘F` fill-instead); draw `◦` knot on `CaptureAgendaDayRibbonView`; show `✎` note in `x=~` picker. | `Scripts/macos-ci-check` + green exact-SHA macOS CI |
| **6. `gap-notes-docs-memory`** | `bob-cli` | Update `docs/gap-time.md`, `docs/log-recall.md`, `docs/reference/vault-format.md`, `docs/reference/json-outputs.md`, `docs/stats.md`, `docs/periods.md`; add `glossary:gap-note` + update related glossary strands + file decision record via `/sase_memory_write`. | `just docs-gen`, `just docs-check`, `sase memory init` |

---

## 9. Proposed Glossary Term & Memory Updates

### 9.1 New Strand: `sase/memory/glossary/gap-note.md`

- **Canonical keyword:** `Gap Note`
- **Aliases:** `gap notes`, `gap reason`, `gaps section`

> A user-authored annotation explaining what happened during a specific interval of [[gap-time]], stored as a column-0 bullet `- **HHMM-HHMM** <note>` under a daily note's trailing `## Gaps` section (with optional indented detail sub-bullets). The section is created lazily on the first note for a day and stays absent on unnoted days.
>
> Gap Notes are explanatory annotations, never ledger time records: Bob continues to compute span, tracked union, Gap Time, and coverage solely from timed [[pomodoro]] rows ([[decisions:gap-time-is-read-from-the-ledger]]). Adding a Gap Note never shrinks Gap Time, changes coverage, or attributes time to a [[root-parent]] or [[task-type]]. When a noted interval is later covered by an `x=` fill or an [[off-clock-pomodoro]], Bob preserves the note in `## Gaps` and marks it covered at render time rather than deleting human prose.
>
> When an interactive Pomodoro close or `x=` past recording newly settles a gap meeting `gaps.prompt_min_minutes` (default 15 minutes) that does not already carry a note, [[capture-panel]] and Obsidian offer an optional Gap Note prompt backed by `bob logs list -l gap` (Log Recall frecency completion across prior daily notes, with `Tab` completion and a fill-instead shortcut). Blank Enter or Escape skips without writing; `bob gaps note` and clicking a gap on the [[day-strip]] or [[stats-dash]] also add or edit notes retroactively for any day, including gaps bracketed by auto-settled [[event-task]]s.
>
> Everywhere gaps are rendered, noted gaps carry a visual mark: a hollow ring (`◦`) on the bare gap thread of the [[day-strip]], weekly [[stats-strip]] When weave, [[capture-panel]] idle ribbon, and terminal ribbon, and `✎ <note>` in tooltips, the [[stats-dash]] Gap Time panels, the `x=~` past-segment picker, `bob gaps`, and `bob periods brief`.
>
> Not an [[off-clock-pomodoro]] (which records tracked time off the work clock and reduces Gap Time), a [[pomodoro]] note (`%n`), a [[work-log]] or [[rotten-log]] entry on a task, a [[snoozed-task]] row in `## Snoozed`, or a private calendar event note (`.bob/gcal/`). See `docs/gap-time.md` and `docs/log-recall.md`.

### 9.2 Companion Memory Updates (During Implementation via `/sase_memory_write`)

- **`glossary:gap-time`:** Add a short cross-reference noting that individual gaps may carry a [[gap-note]] without altering Gap Time or coverage.
- **`glossary:day-strip`, `glossary:stats-strip`, `glossary:stats-dash`:** Note the `◦` thread knot on noted gaps, tooltip/inline `✎` note text, and Stats Dash `Gap reasons` breakdown.
- **New decision record (`decisions:gap-notes-annotate-ledger-gaps`):** Records `## Gaps` storage, closed-only diff triggering, `gaps.prompt_min_minutes` default (`15`), post-commit prompting, `LogKind::Gap` reuse, and lossless `covered` status — explicitly marking `decisions:gap-time-is-read-from-the-ledger` as partly refined (ledger still owns all geometry and never writes empty gap rows or counters).

---

## 10. Recommended Solution (Final Decision Sheet)

| Dimension | Recommended Choice |
| --- | --- |
| **Storage Home** | Trailing `## Gaps` H2 at the bottom of `YYYY/YYYYMMDD.md` (after `## Snoozed` if present, else `## Pomodoros`), created lazily. |
| **Markdown Format** | `- **HHMM-HHMM** <note>` sorted chronologically, optional indented detail bullets, forgiving colon/en-dash reader, no stored duration or `[gap::]` key. |
| **Ledger Geometry Rule** | 100% unchanged: Gap Time & coverage stay ledger-derived; notes match current gaps by exact/overlap interval; filled/covered notes stay preserved with a `covered` Live Preview pill. |
| **Prompt Trigger** | Closed-only span diff on interactive closes (`x`, `Nx`, `@route:id=x`, Obsidian `Ctrl+Enter`) **and** `x=` past recordings; fires only for newly bracketed gaps outside the prior closed span, `>= gaps.prompt_min_minutes` (default `15m`), not already noted. |
| **Prompt Flow** | **Post-commit** optional card in Mac Capture & Obsidian (`Esc` / `Ctrl+[` / blank `Enter` skips safely with Pomodoro already closed; Mac Capture adds `⌘F` to prefill `x=~HHMM ` instead). |
| **Completion Engine** | Extend `bob logs list` with `LogKind::Gap` (`-l gap`, free minute precision from `(date, end)`), roomy 5-row `USED BEFORE` band immediately visible on open, `Ctrl+N`/`Ctrl+P`/`↓`/`↑` + **`Tab` completion** + inline prefix ghost. |
| **Retroactive Access** | `bob gaps {list,note,rm,check}` CLI + Day Ribbon click/Alt+click/`n` + Stats Dash `Add/Edit note` chips + Obsidian command + direct `## Gaps` editing. |
| **Visual Marking** | **Hollow ring/knot (`◦`)** on bare gap threads (Day Strip, weekly When weave, Mac Capture idle ribbon, terminal ribbon) + **`✎ <note>`** in tooltips, Stats Dash, `x=~` picker, `bob gaps`, `## Gaps` Live Preview, and period briefs. |
| **Optional Bonus** | Opt-in Live Preview inline gap dividers inside `## Pomodoros` (`stats.inline_gap_dividers: false` by default) — pure CM6 render-time decoration, zero ledger Markdown. |
| **Review Check-In** | Revisit after 4 weeks (mirroring Rotten Log & Gap Time reviews): if >75% of prompts are skipped blank, raise default `prompt_min_minutes` to `30`; if most notes are standing life activities (`lunch`, `errands`), promote `⌘F` fill workflows. |
