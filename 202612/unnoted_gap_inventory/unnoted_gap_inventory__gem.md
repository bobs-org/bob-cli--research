# Tracking All ≥ 15m Gaps in `## Gaps` (`^all-gaps-in-section`): Desirability & Implementation Research

> **Task under review:** `~/bob/bob.md:62-67` (`^all-gaps-in-section`) — *"Track all >=15m gaps in 'Gaps' section!"* with requirements to (1) add "empty gap bullet" to `glossary:gap-note`, (2) add a keymap to add gap notes on past gaps transforming an empty gap bullet into a gap note, and (3) flag empty gap bullets so the user knows to add a note.

## Bottom line

**Build it — this feature solves a real, empirically verified workflow failure, provided seven requirements are tightened first.**

When Gap Notes were designed on 2026-12-02, we assumed `## Gaps` should stay strictly sparse and quiet (expecting high skip rates, relying on post-write prompts plus muted ghost rows for anything missed). Three days of real vault usage (2026-12-03 through 2026-12-06) disproved that assumption on three counts:

1. **You actually note ~100% of your ≥ 15m gaps** (`7/7` on Dec 4, `10/10` on Dec 5, and `8/8` of post-launch interactive gaps on Dec 3), not ~30%.
2. **17.3% of your ≥ 15m settled gaps — and 11 of your last 14 days' final gaps (79%) — are bracketed silently in the background** by auto-settled off-clock calendar events (`bob task reconcile` / `bob gcal sync`) with zero prompt. That is literally what happened on 2026-12-06 at `11:46:11`, when `Swings!` (`1130-1145`) settled silently and left an unprompted **2h 55m** gap (`08:35–11:30`) 49 minutes before you created `^all-gaps-in-section`.
3. **Current ghost rows and Obsidian controls do not fit a Vim-first workflow.** Ghost rows are a single un-cursorable CodeMirror block widget dumped out of chronological order at the bottom of `## Gaps`, vanish completely whenever `## Gaps` does not exist yet or the stats cache is stale, carry zero salience, and disappear in mobile/Source Mode/raw Markdown. Meanwhile, **zero Obsidian commands or keymaps exist** for adding or editing a Gap Note.

**Recommended approach:** Materialize **pin-only empty gap bullets (`- **HHMM**`)** for **settled gaps ≥ `gaps.note_prompt` (default 15m) only** — never for the live open tail and never storing end times or durations. Because a childless empty gap bullet holds zero authored prose, Bob can keep it synchronized via a tiny, idempotent set-reconciliation pass piggybacking on the exact `bob capture`, `bob task reconcile`, and `bob gcal sync` writes that already touch today's (and yesterday's) daily note — auto-pruning or re-pinning cleanly when gaps vanish or shift, while preserving every human word and child bullet forever. Pair this with **two Obsidian keymaps** (`Ctrl+Enter` on any `## Gaps` row, matching Bank Row muscle memory, plus `Alt+G` from anywhere on today's or any past daily note), a **fixed, context-rich `GapNoteModal`**, and **layered flagging** (inside `## Gaps`, above the fold in the Day Strip, and compactly in Mac Capture) without polluting the `]s` review walk or breaking `bob gaps check`.

### Summary of requirement adjustments

| # | Original task (`^all-gaps-in-section`) | Recommended adjustment | Why |
| --- | --- | --- | --- |
| **A1** | "Every gap >=15m should have a gap bullet" | **Settled gaps only — never the live unbracketed open tail.** | Per `decisions:gap-time-is-read-from-the-ledger`, an unbracketed evening tail falls outside the day's span at midnight; materializing it would create a bogus `after_span` zombie bullet every night. |
| **A2** | Hardcoded `>=15m` | **Use existing `gaps.note_prompt` (default 15m) + add opt-out `gaps.track_empty: true` (`note_prompt: off` disables both).** | Single threshold across offers, `noteworthy`, `-u`, and empty bullets; reversible escape hatch if daily gap-inbox tracking ever feels like homework. |
| **A3** | Day scope unspecified | **Auto-sync today (and yesterday when `gcal sync -n 2` writes it); never retroactively mutate older historical notes.** Add manual `bob gaps sync [-D DAY \| -r RANGE]`. | Catches evening auto-settled gaps before morning review (`gtd_daily.md:18,24`) without spamming hundreds of pre-adoption daily notes with thousands of flagged rows. |
| **A4** | Lifecycle unspecified | **Childless empty bullets are Bob-owned scaffolding (auto-pruned/re-pinned on ledger edits); bullets with text or indented children are human prose (never deleted).** | Vault git audit (Dec 1–6) shows **20%** of settled ≥ 15m gaps later vanish via backfills/edits and **4.4%** shift start pin; auto-pruning prevents orphan clutter and false `gap_note_covered` warnings. |
| **A5** | Syntax unspecified | **Use bare pin `- **HHMM**` (not `- [ ] **HHMM**`, not ranges, not sentinel text).** | Zero stored geometry (**27%** of gaps shift end time with zero file churn), zero Obsidian Tasks / `task-status-cycler` checkbox collision, and instant inline Vim `A` editing. |
| **A6** | "Add keymap to allow adding gap notes on past gaps" | **Wire both `Ctrl+Enter` (on any `## Gaps` row, today or past) and `Alt+G` (anywhere on any daily note, opening a gap picker when off a gap row), and upgrade `GapNoteModal` for past/empty gaps.** | `Ctrl+Enter` matches Bank Rows on empty bullets; `Alt+G` fits Bob's `Alt+{F,N,P,Z}` card family with zero conflicts and reaches past days that have no `## Gaps` section yet. Fixes a live bug where `GapNoteModal` shows today-only `x=~HHMM` on past days (`249y:110-115`). |
| **A7** | "Empty gap notes should be flagged somehow" | **Flag in three layers (`## Gaps` rows + heading chip, above-the-fold Day Strip badge, Mac hero count) — not in `]s` review walk (v1) and not as `bob gaps check` exit-1 errors; suppress duplicate ghost rows.** | `## Gaps` sits below the fold; `]s` is governed for `#task` tiers (`decisions:review-walk-is-tiered`); exit-1 lint on pending empty bullets would break clean checks daily. |

---

## 1. Evidence: why the current design failed in real use

### 1.1 Empirical vault audit (2026-11-23 – 2026-12-06)

Running `bob gaps list -D DAY -f json` across the 14 days ending 2026-12-06 shows how gaps actually behave in your vault:

| Day | All settled gaps | ≥ 15m gaps | Noted ≥ 15m | < 15m gaps | Total gap min | ≥ 15m min | Noted ≥ 15m min |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2026-11-23 .. 12-02 (10d) | 90 | 67 | 0 *(pre-launch)* | 23 | 4,700 | 4,495 | 0 |
| 2026-12-03 *(launch day)* | 18 | 11 | **8** | 7 | 515 | 460 | 325 |
| 2026-12-04 | 13 | 7 | **7** *(100%)* | 6 | 450 | 410 | 410 |
| 2026-12-05 | 12 | 10 | **10** *(100%)* | 2 | 630 | 620 | 620 |
| 2026-12-06 *(partial)* | 3 | 3 | **2** | 0 | 230 | 230 | 55 |
| **14-day total** | **136** | **98** *(7.0/day)* | — | **38** | — | — | — |

Two findings stand out immediately:

1. **You treat ≥ 15m Gap Notes as a complete daily accounting, not a sparse occasional note.** Every interactive ≥ 15m gap after launch on Dec 3 (`8/8`), Dec 4 (`7/7`, plus a 5m gap), Dec 5 (`10/10`), and Dec 6 morning (`2/2`) was noted.
2. **Off-clock calendar events silently create your biggest blind spot.** Across the 98 settled ≥ 15m gaps over those 14 days:
   - **17 of 98 (17.3%)** were bracketed by an off-clock `MEET` Event Task settled automatically by `bob task reconcile` or `bob gcal sync` — which **never fires an interactive prompt**.
   - **11 of 14 days (79%)** had their **final gap of the day** bracketed by an evening off-clock event (`Swings!`, `Basketball`, `Friberger Park`, `John St Xmas Block Party`, etc.).
   - Look at the exact git history of `2026/20261206.md` immediately before you filed `^all-gaps-in-section`:
     - `06:38` & `08:16`: both morning interactive gaps (`06:20–06:55`, `07:35–07:55`) were noted.
     - `08:35`: last morning Pomodoro ended.
     - `11:46:11` (commit `369f12c79`): `bob task reconcile` auto-settled `1130-1145` `Swings!` (`[off:: 15m] — MEET`), silently settling a **2h 55m gap (`08:35–11:30`)** with zero prompt and leaving `## Gaps` showing only `0620` and `0735`.
     - `12:35:46` (commit `8de5ca809`): you created `^all-gaps-in-section` in `~/bob/bob.md`.
   - Crucially, because the post-write prompt already captures the ~83% of gaps settled interactively (and you answer ~100% of them), materializing empty bullets will **not** flood `## Gaps` with 7–10 empty lines every day; in steady state, only **~1–2 empty bullets/day** wait for attention (background-settled events plus occasional skipped prompts).

### 1.2 Verified structural flaws in the current Obsidian UX

Auditing `bob-plugins` (`bob-ledger-tools` and `task-status-cycler`) revealed four concrete defects that make the current sparse-plus-ghost design frustrating in daily use:

1. **Zero Obsidian keymaps or commands for Gap Notes.** Across every plugin in `bob-plugins`, zero `addCommand` registrations open the Gap Note card. The only Obsidian entry points are mouse-clicking a ghost row, mouse `Alt+Click` (or Tab + arrow + `n`) on the tiny Day Strip ribbon segment, or opening Stats Dash.
2. **Ghost rows are hostile to Vim and break chronology (`278e-plugin-gap-section-paint.js:662-731`).**
   - All unnoted ≥ 15m gaps are rendered inside a **single CodeMirror `Decoration.widget({ block: true })` appended after the last row**. Vim `j`/`k` skips over the widget completely — you cannot move the cursor onto an unnoted gap or edit it inline.
   - Because all ghosts sit at the end of the section, early unnoted gaps render **out of chronological order** (e.g., on `20261203.md`, `06:55–07:25` and `07:30–08:00` appear *below* `15:45`).
   - When a note has no `## Gaps` heading yet (`278e:118`), `gapSectionClassify` returns `null`, so **no ghost rows render at all**.
   - Ghost styling (`styles.css:3921-3938`) is intentionally muted gray (`--text-muted`, dashed outline), giving zero visual urgency, and vanishes completely in Source Mode, mobile Obsidian (where `bob` cannot spawn), git diffs, and plain text.
3. **`GapNoteModal` is stripped-down and buggy when opened on past or non-offer gaps (`249y-plugin-gap-note-card-modal.js:61-74, 110-115`).**
   - Opening by `{ date, pin }` renders only `GAP · 08:35` (no end time, no duration, no neighbour mini-ribbon).
   - Editing an existing note opens an empty input field instead of prefilling the current text.
   - Lines 110–115 render the `record it x=~HHMM ⧉` fill button **even on past days**, where `x=~HHMM` fills are invalid and refused by `bob capture`.
4. **No above-the-fold signal.** `## Gaps` lives at EOF (lines 80–150 of a daily note). Nothing at the top of the note tells you that an auto-settled event left an unnoted gap waiting below.

### 1.3 Empirical gap-mutation audit (2026-12-01 – 2026-12-06 git history)

Any proposal that writes gap stubs into Markdown must confront ledger drift: how often does a settled ≥ 15m gap change *after* it first appears? Replaying every git commit of `2026/20261201.md` through `2026/20261206.md` (350+ commits across 6 days, 45 final ≥ 15m gaps):

| Mutation after a ≥ 15m gap first settles | Count (6 days, 45 final gaps) | Share | Consequence for pin-only empty bullet `- **HHMM**` |
| --- | ---: | ---: | --- |
| **End shifted** (later session moved/resized) | 12 | 26.7% | **Zero file edits!** Pin `HHMM` is unchanged. |
| **Vanished** (backfilled with `x=`, extended, or edited < 15m) | 9 | 20.0% | **Must auto-prune** childless empty bullet; otherwise 1–2 stale rows/day accumulate. |
| **Start shifted** (partial backfill at gap head, e.g. `1155→1210`) | 2 | 4.4% | **Auto-re-pin** (prune old empty pin, insert new start pin). |
| **Split into two ≥ 15m gaps** | 0 | 0.0% | Handled automatically by set reconciliation. |

This table is the decisive engineering proof behind two core design choices:
1. **Pin-only (`- **HHMM**`) is mandatory** — storing end times or durations would churn the file on 27%+ of gaps and violate `decisions:gap-time-is-read-from-the-ledger`.
2. **Automatic pruning/re-pinning of childless empty bullets is mandatory** — without it, 1 in 5 gaps would leave a stale empty row behind.

---

## 2. Is materializing empty gap bullets actually better than fixing virtual ghosts?

Before committing to write empty bullets into Markdown, we should compare the two genuine architectural contenders head-to-head:

- **Option A (Recommended): Materialized pin-only empty gap bullets (`- **HHMM**`)** in `## Gaps`, synced by Bob for settled ≥ threshold gaps, plus keymaps, fixed `GapNoteModal`, and layered flagging.
- **Option B (Alternative): Keep `## Gaps` strictly sparse** (zero empty bullets on disk); rewrite Obsidian's ghost paint to interleave chronologically + synthesize a virtual section when `## Gaps` is absent + add `Alt+G` gap picker + add Day Strip flagging.

| Criterion | Option A: Materialized `- **HHMM**` | Option B: Sparse + Enhanced Virtual Ghosts |
| --- | --- | --- |
| **Vim `j`/`k` cursor & inline editing** | **First-class.** Every ≥ 15m gap is a real Markdown line in chronological order; cursor lands directly on `- **0835**` for `Ctrl+Enter`/`Alt+G`, OR type inline with Vim `A`. | **Structurally blocked.** CodeMirror `Decoration.widget` blocks cannot hold a Vim cursor; `j`/`k` jumps over them; inline `A` is impossible. |
| **Mobile, Source Mode, git, terminal, agents** | **100% visible everywhere** with zero plugin or CLI dependency. | **Invisible** on mobile Obsidian (no `bob` spawn), Source Mode, raw Markdown, and git diffs. |
| **Cold/stale cache resilience** | **Always present.** Even before `bob stats` refreshes, the empty bullet line is right there in chronological order. | **Disappears** when stats cache is cold, stale, or pin-mismatched (`278d:582-586`), and has no body anchor when `## Gaps` is absent. |
| **Background write churn** | **Minimal (piggybacked).** `bob capture`, `bob task reconcile`, and `bob gcal sync` *already* atomically rewrite the daily note on the exact event that settles or fills a gap. Zero extra commits in the common case. | **Zero writes** until prose is authored. |
| **Sync & drift complexity** | **Moderate, bounded.** Needs a ~50-line idempotent set-reconciler wired into `capture`, `reconcile`, `gcal sync`, and Obsidian start-skip. Brief drift possible after raw hand-edits until next `reconcile` (same as authored Gap Notes today). | **Low on disk, high in CodeMirror.** Interleaving multi-slot block widgets around folded subtrees and synthesizing a virtual `## Gaps` section is fragile CM6 plumbing. |
| **Ledger-derived geometry invariant** | **Preserved in substance.** `- **HHMM**` stores a clock pin only — zero end times, durations, or counters. Span, tracked, Gap Time, coverage, and Worked remain 100% ledger-derived. | **Preserved verbatim.** |
| **Burnout / "homework" risk** | **Real, mitigated.** Only ~1–2 bullets/day stay empty in normal use; non-blocking (not tasks, not in `]s`); reversible via `gaps.track_empty: false`. | **Lowest**, since skipping leaves no file trace. |

### Verdict & governing decisions impact

**Option A wins decisively for your workflow.** Your vault is Vim-first (`obsidian_vimrc.md`), you note ~100% of ≥ 15m gaps, and you explicitly value honest visual salience for gaps (e.g. `^gap-work-red-green`, `^worked-gap-time`, and your highlight on `ref/chat/gap_time_tracking`). Option B would add complex CodeMirror widget machinery while still leaving `## Gaps` un-navigable with `j`/`k` and blind on mobile/Source Mode.

**Decision records affected** (record via `/sase_memory_write` at implementation time; never edit accepted records in place):
- **Add new record `decisions:empty-gap-bullets-track-unnoted-gaps`** — pin-only `- **HHMM**` scaffolding for settled ≥ `gaps.note_prompt` gaps, auto-pruned when childless, never counted as noted, opt-out via `gaps.track_empty: false`.
- **Mark `decisions:gap-notes-are-pin-keyed-annotations` partly superseded** — retires only the *"sparse section / skipping writes nothing"* clause; pin-keyed read-time join, zero stored geometry, and never-delete-authored-prose remain in force.
- **Refine `decisions:gap-time-is-read-from-the-ledger`** (note link / supersession pointer) — empty pin bullets still store zero ranges, durations, or counters, so every Gap Time metric remains byte-identical with or without them.
- **Unchanged and respected:** `decisions:gap-notes-follow-their-stretch`, `decisions:gap-fill-tokens-pin-the-clock`, `decisions:mac-capture-is-a-thin-client`, `decisions:idle-capture-shows-day-ribbon`, `decisions:review-walk-is-tiered`, `decisions:review-attention-follows-the-walk`, `decisions:q-and-ctrl-bracket-mirror-esc`, `decisions:bob-cli-releases-ride-a-daily-train`.

---

## 3. Requirement adjustments (called out explicitly)

1. **A1 — Settled gaps only, never the live open tail.**
   - *Task said:* "Every gap >=15m should have a gap bullet in this section!"
   - *Change:* Materialize empty bullets **only for settled gaps** (`Segment::Gap` in `DaySpan`) ≥ threshold, never for `LiveView::OpenGap`.
   - *Why:* An unbracketed evening open tail is not Gap Time (`decisions:gap-time-is-read-from-the-ledger`). Materializing it would require timer-driven background writes while you are away from your desk and would leave a bogus `after_span` empty bullet at the end of every night. (You can still manually note an open tail via the late-close offer, `Alt+G`, or `bob gaps note`, which creates an *authored* Gap Note as today.)

2. **A2 — Tie threshold to `gaps.note_prompt` and add an opt-out switch.**
   - *Task said:* ">=15m"
   - *Change:* Use `gaps.note_prompt` (default `15`, range `1–240`; `off` disables both offers and empty bullets) plus an additive `gaps.track_empty: true` boolean in `config.yml`.
   - *Why:* Keeps one threshold across offers, `noteworthy`, `bob gaps -u`, and empty bullets, and lets you revert cleanly to sparse mode if tracking every gap ever feels burdensome.

3. **A3 — Today (+ yesterday on `gcal sync`), never automatic retroactive backfill.**
   - *Task said:* Day scope unspecified.
   - *Change:* Auto-sync runs on **today's daily note** (in `bob capture`, `bob task reconcile`, `bob gcal sync`, and Obsidian start-snippet skip) and on **yesterday's daily note only when `bob gcal sync` writes it** (or when `## Gaps` already exists and date is `>= today - 1 day`). Older archived daily notes are never mutated automatically; an explicit `bob gaps sync [-D DAY | -r RANGE] [-d]` handles opt-in backfill.
   - *Why:* Catches the 79% of days whose final gap is bracketed by an evening event right before your morning `Summarize yesterday` / `Reflect on yesterday` chores (`gtd_daily.md:15,18,24`), while leaving hundreds of older notes untouched.

4. **A4 — Childless empty bullets auto-prune and re-pin; prose/children are sacred.**
   - *Task said:* Lifecycle unspecified.
   - *Change:* Any `- **HHMM**` bullet with **no text and no indented child bullets** is Bob-owned scaffolding: if a fill (`x=~HHMM`), resize, or edit covers it, shifts its start pin, merges it with a noted gap, or shrinks the gap below threshold, Bob prunes/re-pins it silently with **no `gap_note_covered` warning**. The moment text or indented children exist, Bob treats it as human prose and never deletes it.
   - *Why:* 20% of settled ≥ 15m gaps vanish and 4.4% shift start pin during normal editing (§1.3).

5. **A5 — Bare pin syntax (`- **HHMM**`), not checkboxes or placeholders.**
   - *Task said:* Syntax unspecified ("empty gap bullet").
   - *Change:* Column-0 `- **HHMM**` (no trailing space, no `[ ]`, no `🤷`, no end time/duration).
   - *Why:* Avoids Obsidian Tasks / `task-status-cycler` checkbox collision (which forced Bank Rows to build `192-bank-row-guard.js` across plugins), keeps authored Gap Notes symmetric (`- **HHMM** TEXT`), incurs zero churn on end-time shifts, and allows instant Vim `A` typing.

6. **A6 — Dual keymaps (`Ctrl+Enter` + `Alt+G`) and rich past-gap `GapNoteModal`.**
   - *Task said:* "Add keymap to allow adding gap notes on past gaps! This should transform an empty gap bullet to a gap note!"
   - *Change:* Wire **(1) `Ctrl+Enter`** on any `## Gaps` row (empty bullet or authored Gap Note, today or past) AND **(2) `Alt+G`** (`bob-ledger-tools:note-gap`) from anywhere on a daily note (today or past, even without `## Gaps`, opening a keyboard-first Gap Picker when not on a `## Gaps` row). Upgrade `GapNoteModal` to show full `start–end · Nm` and neighbour mini-ribbon for past/empty gaps, prefill existing text on edit, and fix the bug at `249y:110-115` that shows `record it x=~HHMM ⧉` on past days.
   - *Why:* `Ctrl+Enter` gives Bank-Row muscle memory right on `- **HHMM**`; `Alt+G` fits `Alt+{F,N,P,Z}` with zero hotkey conflicts (verified against `hotkeys.json`, `obsidian_vimrc.md`, and all plugins) and works on *any* past day without scrolling.

7. **A7 — Layered flagging, ghost deduplication, exit-0 lint, and no `]s` pollution in v1.**
   - *Task said:* "Empty gap notes should be flagged somehow (so the user is aware that they should probably add a gap note)."
   - *Change:* Flag on three surfaces — (1) `## Gaps` row + heading chip, (2) above-the-fold Day Strip `GAPS` badge, and (3) Mac Capture compact `◦ N/M noted` count. Suppress ghost rows whenever a gap already has an empty bullet. Report valid empty bullets as `counts.empty` (exit 0) in `bob gaps check`, never as errors. Keep empty gaps out of `]s` and out of a new `]g` walk in v1.
   - *Why:* Below-the-fold-only flags are missed until scroll; duplicate ghosts + empty bullets would clutter `## Gaps`; exit-1 errors on pending bullets would break clean lints; `]s` is governed for `#task` freshness (`decisions:review-walk-is-tiered`).

---

## 4. Recommended design

### 4.1 Row grammar & semantics (`GapRowKind::Empty`)

A daily note's `## Gaps` section now holds two valid row kinds (plus diagnostic `Malformed`):

```markdown
## Gaps

- **0620** Trying to get field/choice descriptions added to sase_blog_zettel
- **0735** Abby woke up (read her "The Lion Inside")
- **0835**
```

- **Parsing (`src/native/gap_notes/parse.rs` & JS twin `065-gap-notes-rows-twin.js`):**
  - Column-0 `- **HHMM**` (also accepting `HH:MM` / `H:MM` on read, optional trailing spaces only) parses as **`GapRowKind::Empty`** (`kind: "empty"`, `minutes: Some(m)`, `hhmm: Some("0835")`, `text: None`, `has_children: children_end > line_index + 1`).
  - Previously this line parsed as `Malformed` (`parse.rs:386`, `065:270`, and `vectors.json`). Both Rust and the JS twin update together via shared `tests/fixtures/gap_notes/vectors.json`.
  - Duplicate-pin detection (`mark_duplicate_pins`) spans both `Note` and `Empty` rows so two rows on the same pin are always flagged.
- **Read-time join (`src/native/gap_notes/join.rs`):**
  - `GapRowKind::Empty` rows **never** enter `attached`, **never** increment `noted` or `noted_minutes`, **never** emit `◦` rings on any ribbon, and **never** suppress `offer::has_attached_note`.
  - They join into a separate `empty: Vec<EmptyRow>` classifying each row against `DaySpan` as `Attached` (inside an unnoted settled gap ≥ threshold), `BelowThreshold` (inside an unnoted gap < threshold), `AlreadyNoted` (gap also has an authored note), `Covered` (inside a session), or `Outside` (before/after span, future, no span).
- **Log Recall & Insights:**
  - `src/native/log_history/parse.rs`: skip `GapRowKind::Empty` silently (never index blank text, never increment `excluded.unparsed`).
  - `src/native/gap_notes/insight.rs`: empty bullets contribute 0 minutes to phrases; their gap minutes remain under `unnoted`.
- **Writer (`src/native/gap_notes/write.rs` & JS twin `066-gap-notes-write-twin.js`):**
  - `upsert(note, pin, text)` matches `GapRowKind::Note | GapRowKind::Empty` on `pin` — **transforming `- **0835**` into `- **0835** <text>` in place** while preserving any indented children.
  - `ensure_empty(note, pin)` inserts `- **HHMM**` in pin-sorted order (creating `## Gaps` at EOF if absent), no-oping if any `Note` or `Empty` row already holds `pin`.
  - `bob gaps note -a PIN -c` (clear): if clearing an authored `Note` on a settled ≥ threshold gap while `track_empty` is enabled, demotes the row to `- **HHMM**` (keeping children if any, or blanking only the summary line) so `sync` will not immediately re-insert a row you just cleared; if covered, outside, < threshold, or `track_empty: false`, removes the row (and drops the heading if empty).

### 4.2 Synchronization lifecycle (`sync_empty_bullets`)

The synchronization engine is a pure, deterministic, idempotent set-reconciler (`src/native/gap_notes/sync.rs`):

```text
Inputs: daily note `contents`, computed `DaySpan`, resolved `threshold` (when track_empty && note_prompt != off)

1. Parse all real `## Gaps` sections and join against `day`.
2. Desired pin set D = { gap.start | settled Segment::Gap in day.segments
                                     with gap.minutes >= threshold
                                     and 0 attached GapRowKind::Note rows }.
3. In the FIRST `## Gaps` section only (never touch duplicate sections):
   - Keep every GapRowKind::Note and GapRowKind::Malformed untouched.
   - Keep every GapRowKind::Empty with children (children_end > line_index + 1) untouched.
   - For childless GapRowKind::Empty rows:
       * Keep at most one row whose pin is in D.
       * Prune every other childless empty row (covered, shrunk < threshold,
         start-shifted, merged with a noted gap, outside span, or duplicate).
4. For each pin in D not yet represented by a kept empty row:
   - Insert `- **HHMM**` in pin-sorted order (creating `## Gaps` at EOF if absent).
5. If pruning emptied the first `## Gaps` section completely, drop the heading.
```

```mermaid
---
title: "Proposed: how does an empty gap bullet stay accurate without losing prose?"
accTitle: "Empty gap bullet lifecycle"
accDescr: "A settled gap of at least 15 minutes creates a flagged empty gap bullet. Adding text converts it to a permanent authored Gap Note that follows its stretch if later covered. A head backfill re-pins an empty bullet. When a gap is filled, covered, or shrunk below 15 minutes, a childless empty bullet is auto-pruned while one with indented children is kept muted."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TD
  SETTLED["`**Settled gap >= 15m**<br/>Unnoted in daily ledger`"]
  EMPTY["`**Empty gap bullet**<br/>- **HHMM** (flagged)`"]
  NOTE["`**Authored Gap Note**<br/>- **HHMM** text`"]
  FOLLOW["`**Follows stretch**<br/>Moves or kept muted`"]
  REPIN["`**Re-pinned bullet**<br/>New start pin synced`"]
  Q_CHILD{{"`**Has children?**`"}}
  PRUNE["`**Auto-pruned**<br/>No covered warning`"]
  KEPT["`**Kept muted**<br/>Preserves child prose`"]

  SETTLED -.->|"capture, reconcile,<br/>or gcal sync"| EMPTY
  EMPTY ==>|"Ctrl+Enter, Alt+G,<br/>card, CLI, or Vim A"| NOTE
  NOTE -->|"Later covered<br/>by session"| FOLLOW
  EMPTY -.->|"Head backfill;<br/>>= 15m left"| REPIN
  EMPTY -.->|"Filled, covered,<br/>or < 15m left"| Q_CHILD
  Q_CHILD -.->|"No"| PRUNE
  Q_CHILD -->|"Yes"| KEPT

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3

  class SETTLED,REPIN,PRUNE focus
  class EMPTY,Q_CHILD decision
  class NOTE,FOLLOW,KEPT outcome
  class SETTLED,EMPTY,REPIN,PRUNE proposed
```

*Settled gaps ≥ 15m receive a childless empty bullet that Bob re-pins or prunes on ledger edits, while adding text or children converts it into human-owned prose that Bob never deletes. (Rendered 825.97 × 764 px, fit 79.0%, mermaid-cli 12.0.0 under the PDF config.)*

**Writer hook-in points (zero extra file writes on the normal path):**

| Writer | When `sync_empty_bullets` runs | Why it works cleanly |
| --- | --- | --- |
| **`bob capture`** (`src/native/capture/gap_note.rs`) | In the same atomic batch commit on today's staged file: `apply_follow` → `stage_gap_note` (`-g`) → **`sync_empty_bullets`** → `finish_gap_note`. | Reuses the already-computed post-write `DaySpan`. If `-g` noted the gap, no empty bullet is written. If interactive (Mac Capture `=`), `- **HHMM**` lands in the commit and `offer` still fires; answering the Mac card transforms it in place via `bob gaps note`, while pressing Esc leaves `- **HHMM**` flagged on disk! Zero Swift changes needed for the write flow. |
| **`bob task reconcile`** (`src/native/task_status_hooks/sync.rs`) | Immediately after `apply_gap_note_follow` on today's composed daily file. | When reconcile auto-settles an off-clock Event Task (`Swings!`, `Basketball`), the empty bullet lands in the **exact same atomic commit**. Also heals any drift from Obsidian hand-edits on today's note. |
| **`bob gcal sync`** (`src/native/gcal/plan.rs`) | After planning MEET rows on a daily note whose date is `today` or `yesterday` (or that already has `## Gaps`). | Catches born-done past/ended meetings synced by `bob gcal sync -n 2` on yesterday morning without touching older archived daily notes. |
| **Obsidian start snippet** (`249za-plugin-gap-note-prompts.js`) | When `offerForLine` returns a settled back-gap (`!offer.open`) and the user skips the modal, call `gapNotesModel.ensureEmpty(before, pin)` in the open editor. | Avoids waiting for background `reconcile` when you press Esc on a start-snippet prompt in Obsidian. |
| **Manual CLI** (`bob gaps sync`) | `bob gaps sync [-b DIR] [-D DAY \| -r RANGE] [-d] [-f human\|json]` (alphabetical options with short aliases per `cli_rules.md`). | Lets you sync any past day (e.g. `2026-12-03`) or preview with `-d` without automatic bulk vault edits. |

**Known trade-off (intentional and documented):** If you delete `- **0835**` by hand (`dd`) on *today's* note without filling the gap, the next `bob capture` or `bob task reconcile` will re-insert it (matching Bob-owned catalogs like `## Areas` / `## Notebooks`). On days older than yesterday, automatic sync never runs, so hand deletion sticks. If you ever want per-gap permanent dismissal without prose, a struck tombstone (`- ~~**0835**~~`) is a clean additive v2 extension — intentionally deferred to keep v1's grammar minimal.

### 4.3 Keymaps & upgraded `GapNoteModal`

Two complementary Obsidian bindings cover both in-section navigation and whole-note / past-day access, with **zero conflicts** against `hotkeys.json`, `obsidian_vimrc.md`, and all `bob-plugins` defaults:

1. **`Ctrl+Enter` on any `## Gaps` row** (routed from `task-status-cycler` `140-plugin-vim.js` + `160-plugin-completion.js` → `bob-ledger-tools` via the exact cross-plugin claim pattern Bank Rows already use):
   - Cursor on an **empty gap bullet** (`- **0835**`, today or any past day) → opens `GapNoteModal` directly for `(date, 0835)` and transforms `- **0835**` into `- **0835** <text>` in place.
   - Cursor on an **authored Gap Note** (`- **0835** old text`, today or any past day) → opens `GapNoteModal` prefilled with `old text` for editing (Esc/blank Enter cancels with no write; an explicit **Clear** button or `Ctrl+Backspace` clears back to empty/removed when editing).
   - Cursor on a **covered/outside empty bullet** → refuses cleanly with an inline notice ("That pin is covered by a session — run `bob gaps sync`") instead of writing an invalid note.

2. **`Alt+G` (`bob-ledger-tools:note-gap` — "Add or edit gap note")** — matches Bob's `Alt+{F,N,P,Z}` card-hotkey family:
   - Cursor on a `## Gaps` row → opens `GapNoteModal` directly for that `(date, pin)` (identical to `Ctrl+Enter`).
   - Cursor **anywhere else** on a canonical daily note (today OR any past day — **even a past note with no `## Gaps` section yet!**) → opens a compact keyboard-first **Gap Picker** populated from `bob gaps list -D DAY -f json`:
     - Lists the day's gaps in chronological order (`08:35–11:30 · 2h 55m · needs note` highlighted at top/flagged; noted rows show `◦ <text>`; `< 15m` gaps stay selectable for manual notes).
     - Pre-selects the first (or latest) unnoted ≥ threshold gap; `Ctrl+N`/`Ctrl+P` / arrows move, `Enter` opens `GapNoteModal`, `Esc`/`Ctrl+[`/`q` closes (`decisions:q-and-ctrl-bracket-mirror-esc`).
   - Invoked from a **non-daily note** → targets **today's** daily note (opening the card directly if exactly one settled ≥ threshold gap is unnoted, otherwise opening today's Gap Picker).

3. **Required `GapNoteModal` upgrades (`249x` / `249y` / `249z`):**
   - Add a lightweight read-only context lookup (from `bob gaps list -D DAY -f json` — or an additive `before`/`after` bead pair on each gap entry in `bob gaps list` JSON) so opening the card for any empty bullet or past gap displays the **full kicker** (`GAP · 08:35–11:30 · 2h 55m`) and **neighbour mini-ribbon** (`FIX ▆▆━━━━ ◦ ━━━━▆▆ MEET`), not bare `GAP · 08:35`.
   - **Prefill existing text** (selected for easy overwrite) when editing an authored Gap Note.
   - **Hide the `record it x=~HHMM ⧉` button when `date !== today`** (fixing the live bug at `249y:110-115`).
   - Ensure `gapNoteCardSave` works identically on past daily notes (already passes `-D dateText` to `bob gaps note` and edits via the active editor or preimage-guarded `vault.process`).

### 4.4 Layered flagging design (visible, calm, never broken)

Because `## Gaps` sits at EOF (often below the fold on lines 100–150), flagging needs **three coordinated surfaces** using Bob's existing warning/attention visual vocabulary (`styles.css:945-952, 4041-4055`):

1. **Inside `## Gaps` (Live Preview & Reading View — `278d`, `278e`, `278f`, `styles.css`):**
   - **Empty row (`.bob-gap-row--empty`):**
     - Distinct **warning-tinted hollow dashed glyph** (`◌` in `--text-warning` / `--bob-stats-red-soft`, distinct in shape from noted `○` even in monochrome/forced-colors).
     - Subtle **2px left amber/red rail and ~5% tinted row wash** (mirroring `bob-block-marks` waiting rows in `styles.css:4042-4054`), so unnoted rows jump off the page when scanning `## Gaps`.
     - Quiet tabular `HH:MM` pin (reuses the existing `bob-gap-pin` widget; caret line reveals raw `**HHMM**` for direct Vim editing).
     - **Clickable trailing pill** (`::after`, never copied on yank): `08:35–11:30 · 2h 55m · needs note` in warning tint; clicking opens `GapNoteModal` for that pin, and tooltip hints `Ctrl+Enter or Alt+G to add a gap note`.
     - **Stale empty bullet** (covered/outside/shrunk before next reconcile): painted muted (`covered · run bob gaps sync`) so it never falsely nags.
   - **`## Gaps` heading chip (`.bob-gap-heading-chip`):**
     - When `empty_count > 0` (or unnoted settled ≥ threshold gaps exist), wears a warning-tinted border/ink and reads e.g. `◦ 2 of 3 noted · 1 needs note` (reverting to calm `◦ 3 of 3 noted · 3h 50m of 3h 50m` once filled).
   - **Ghost row deduplication (`278d:432-480`):**
     - Suppress ghost rows for any gap segment that already has an attached `Empty` bullet. Ghost rows remain only as a fallback when `gaps.track_empty: false`, during brief pre-reconcile hand-edit windows, or on unsynced older notes.

2. **Above the fold on the daily note — Day Strip (`239-plugin-day-strip-*` & `239-plugin-day-ribbon-model.js`):**
   - Under the **GAPS** fact (currently showing `◦ 2 noted` and today's `┄ +50m open`), when settled ≥ threshold gaps are unnoted (`empty_count > 0` or `unnoted_settled > 0` on a note with `## Gaps`), show a **clickable amber/red caption**: e.g. `1 needs note` (alongside `◦ 2/3 noted`).
   - Clicking jumps the cursor straight to the first empty bullet in `## Gaps` (or opens `GapNoteModal` directly).
   - Update `dayRibbonSelectDaySpan`, `dayRibbonDecodeGapNotes`, and **`dayRibbonDedupKey` (`239-plugin-day-ribbon-model.js:443`)** to include `emptyCount` so Day Strip repaints reliably whenever an empty bullet appears or gets filled.

3. **Bob Mac Capture & CLI (lightweight, additive):**
   - **Mac Capture idle ribbon (`CaptureAgendaDaySpan.swift`):** upgrade the existing hero suffix from `· ◦ 2 noted` to `· ◦ 2/3 noted` (subtle warning tint when settled gaps await notes) using additive fields on `day_span.gap_notes` — zero new subprocesses, zero eye-line budget impact (`decisions:idle-capture-shows-day-ribbon`).
   - **`bob gaps` (terminal):** highlight unnoted ≥ threshold / empty-bullet rows with a warning `needs note` cue.
   - **`bob gaps check`:** report valid attached empty bullets in `counts.empty` (exit **0**, not an error!). Only *stale* empty bullets (covered, outside, below-threshold, duplicate) emit lint findings with `bob gaps sync` as the fix command.
   - **`bob periods brief yesterday`:** when `empty_count > 0`, note the unnoted settled count alongside `noted_gaps` so morning summary/reflection reminds you before summarizing yesterday.

4. **Why NOT `]s` review walk or a 5th `]g` bracket family in v1:**
   - Mixing non-task gap lines into `]s` violates `decisions:review-walk-is-tiered` / `decisions:review-attention-follows-the-walk` and breaks `bob walks` conformance vectors S1–S7.
   - Adding a 5th bracket family `g` (`[[ s w n b g ]]`) spans `bob walks`, status-bar walker footer, `bob-navigation-hotkeys`, `obsidian_vimrc.md`, and Mac Capture's `WalkAttentionStore` — disproportionate complexity for ~1–2 rows on today/yesterday. Keep it as a clean future option only if you ever find yourself accumulating unnoted empty bullets across multiple past days.

### 4.5 Contracts, compatibility & glossary draft

**Additive JSON (schema_version 1 — no `!` breaking change, rides the daily release train):**
- `day_span.segments[].notes` and `live.notes` continue to contain **authored Gap Notes only** (never empty bullets!), so older `bob-plugins` and `bob-mac-capture` builds never draw false `◦` rings or miscount `noted`.
- `day_span.gap_notes` gains additive fields:
  - `empty_count: u32` (valid attached empty bullets on settled ≥ threshold gaps)
  - `empty: [{at, line, start, end, minutes}]` (omitted when empty; used by `278d` to attach extent pills to `- **HHMM**` rows and maintain stale-pin checks without flashing blank on empty→note conversion!)
  - `stale_empty: [{at, line, reason}]` (omitted when empty; lets Obsidian mute stale empty rows cleanly before reconcile prunes them)
- `bob gaps list -f json` gaps gain additive optional `before` / `after` neighbour beads (reusing `offer::OfferBead`) and `empty_line: Option<usize>` so Obsidian's Gap Picker and `GapNoteModal` have full context with one spawn.
- `bob gaps note -f json` gains additive `from_empty: bool` (omitted or false otherwise).
- `bob-cli` stats per-file cache (`src/native/stats/index.rs`): bump cache schema version so `GapNoteFact` round-trips `kind: "empty"` and re-parses any previously cached `"malformed"` rows.

**Proposed addition to `glossary:gap-note` (write via `/sase_memory_write` at implementation time):**

> An **empty gap bullet** is a column-0 `- **HHMM**` row in `## Gaps` with no text yet: Bob-owned scaffolding materialized for an unnoted settled gap of at least `gaps.note_prompt` minutes (default 15, controlled by `gaps.track_empty`). It is flagged in `## Gaps` and the [[day-strip]] until noted, never wears a `◦` ring, never counts in `noted`, `noted_minutes`, or Log Recall, and never tracks the live unbracketed open tail. Transforming it via `Ctrl+Enter`, `Alt+G`, `bob gaps note`, or direct typing turns it into a permanent Gap Note in place; if a later fill or edit covers the gap, shifts its start, or shrinks it below threshold while it has no text or child bullets, Bob prunes or re-pins it automatically without a covered-note warning.

---

## 5. Phased implementation plan & test matrix

| Phase | Repo | Deliverables |
| --- | --- | --- |
| **P1: Contract & Sync** | `bob-cli` | `GapRowKind::Empty` in `parse.rs`, `join.rs`, `write.rs` (`upsert` replaces empty in place, `ensure_empty`, clear-to-empty), `sync.rs` (`sync_empty_bullets`), wire into `capture/gap_note.rs`, `task_status_hooks/sync.rs`, and `gcal/plan.rs` (today + yesterday), `bob gaps sync`, `bob gaps check` `counts.empty`, `bob gaps list` neighbour beads, `gaps.track_empty` config, `log_history` skip, stats cache schema bump, updated `tests/fixtures/gap_notes/vectors.json`, `docs/gap-notes.md`, `glossary:gap-note`, `decisions:empty-gap-bullets-track-unnoted-gaps`. |
| **P2: Obsidian UX & Keymaps** | `bob-plugins` | Copy updated `vectors.json` byte-for-byte; update JS twins (`065`, `066`); `278d`/`278e`/`278f` + `styles.css` empty-row flagged paint, clickable pills, heading chip warning tone, ghost dedup; Day Strip `N needs note` caption + `dayRibbonDedupKey`; `Ctrl+Enter` claim in `task-status-cycler` → `bob-ledger-tools`; `Alt+G` (`bob-ledger-tools:note-gap`) + Gap Picker; upgraded `GapNoteModal` (full range/beads, edit prefill, hide `x=~HHMM` on past days); start-snippet skip `ensureEmpty`; `bob plugins sync`. |
| **P3: Mac Idle Awareness** | `bob-mac-capture` | Optional additive decode of `empty_count` / `noteworthy` on `CaptureAgendaDaySpan.GapNotes` to show `· ◦ N/M noted` in the idle ribbon hero line; verify exact-SHA macOS CI green. *(Note: Mac Capture's post-write card already transforms `- **HHMM**` in place after P1 with zero Swift changes!)* |

**Critical verification vectors to require:**
- **Grammar & writer parity (Rust + JS twin):** `- **0835**` parses as `empty`; duplicate pin with a `note` flags `duplicate_pin`; `upsert(0835, "text")` replaces empty in place keeping children; `ensure_empty` is idempotent and sorted.
- **Sync engine:** idempotence (`sync(sync(x)) == sync(x)`); settled ≥ 15m gets bullet, < 15m does not, live open tail does not; gap already noted at mid-gap pin (`1130` inside `1115–1315`) does NOT get a second empty bullet at `1115`; head backfill re-pins `1155 → 1210`; whole fill prunes with zero `gap_note_covered` warning; childless empty bullet prunes when shrunk < 15m; empty bullet **with indented children** is never deleted.
- **Offer & capture integration:** `bob capture =` writes `- **HHMM**` AND still emits `gap_note.offer`; `bob capture = -g "lunch"` writes `- **HHMM** lunch` (no empty bullet); `bob task reconcile` settling an off-clock Event Task creates the empty bullet in the same write; `bob gcal sync -n 2` syncs yesterday's newly settled gap without touching 30-day-old notes.
- **Consumer isolation:** `day_span` geometry (span, tracked, gaps, coverage, worked) byte-identical with/without empty bullets; `segments[].notes` excludes empty bullets; `noted` and `noted_minutes` exclude empty bullets; Log Recall `gap` ignores empty bullets without raising `excluded.unparsed`; `bob gaps check` exits `0` on valid empty bullets.
- **Obsidian UX:** `Ctrl+Enter` on empty bullet opens card with full range/beads and transforms in place; `Ctrl+Enter` on authored note prefills text; `Alt+G` on past day without `## Gaps` opens picker and creates section+note; `record it x=~HHMM` is hidden on past days; ghost rows never duplicate empty bullets; Day Strip repaints when empty bullet is created/filled.

---

## 6. Open questions for Bryan before implementation

1. **Keymap pairing:** Confirm **`Ctrl+Enter`** on any `## Gaps` row (matching Bank Rows) plus **`Alt+G`** anywhere on a daily note (matching `Alt+{F,N,P,Z}`), or prefer a different shortcut?
2. **Batch flow on multiple empty bullets:** When you press `Ctrl+Enter` on an empty gap bullet and save a note while another empty bullet remains in the same note, should `GapNoteModal` **close immediately** (predictable, default recommendation for v1 since most days have 1 empty bullet) or **stay open advancing to the next empty bullet** like Bank's Category card?
3. **Yesterday auto-sync:** Confirm letting `bob gcal sync -n 2` sync empty bullets on yesterday's note (catching evening events before morning review), while keeping older past days manual via `bob gaps sync -D DAY`?
4. **Dec 3–6 backfill:** Once shipped, run `bob gaps sync -r 2026-12-03..today` once to materialize the remaining unnoted gaps from launch week (3 on Dec 3, 1 on Dec 6), or start clean from the ship day forward?

---

## Provenance

Verified directly on 2026-12-06 against the vault, `bob-cli`, `bob-plugins`, and `bob-mac-capture`:

- **Vault evidence:** `~/bob/bob.md:62-67` (`^all-gaps-in-section`), `~/bob/bob.md:72-73,681-686`, `~/bob/done/bob_done.md` gap tasks, `~/bob/gtd_daily.md`, `~/bob/_templates/daily.md`, `~/bob/obsidian_vimrc.md`, `~/bob/.obsidian/hotkeys.json`, `~/.config/bob/config.yml`, `~/bob/2026/20261203.md`–`20261206.md`, `~/bob/img/20261205_103901.png`, `~/bob/img/20261205_103946.png`, `~/bob/ref/chat/gap_time_tracking.md`, `~/bob/.bob/ref-sources/chat/gap_notes--3eafc9299109/source.md`, 14-day `bob gaps list -f json` audit, 6-day vault git commit replay (`369f12c79`, `8de5ca809`, etc.), and `bob gaps check -r 30d`.
- **`bob-cli` source & docs:** `docs/gap-notes.md`, `docs/gap-time.md`, `docs/walks.md`, `src/native/gap_notes/{mod,parse,join,write,follow,offer,insight,cli}.rs`, `src/native/capture/{mod,gap_note}.rs`, `src/native/task_status_hooks/sync.rs`, `src/native/gcal/plan.rs`, `src/native/day_span/schema.rs`, `src/native/log_history/parse.rs`, `src/native/stats/{span,index}.rs`, `src/native/config/gaps.rs`, `src/native/tick/`.
- **`bob-plugins` source & docs:** `plugins/bob-ledger-tools/src/{065,066,239,248,249x,249y,249z,249za,278d,278e,278f,278g,291}*.js`, `plugins/bob-ledger-tools/styles.css`, `plugins/task-status-cycler/src/{110,140,160}*.js`, `docs/{bob-ledger-tools,bob-navigation-hotkeys,task-status-cycler}.md`.
- **`bob-mac-capture` source:** `Sources/CaptureCore/CaptureAgendaDaySpan.swift`, `Sources/BobMacCapture/CapturePanelController.swift`.
- **Audited SASE memory reads:** `roster:decisions`, `sase_artifacts.md`, `cli_rules.md`, decisions `gap-notes-are-pin-keyed-annotations`, `gap-notes-follow-their-stretch`, `gap-time-is-read-from-the-ledger`, `gap-fill-tokens-pin-the-clock`, `named-clock-pins-record-their-placeholder`, `start-now-shows-the-gap-it-brackets`, `idle-capture-shows-day-ribbon`, `idle-capture-mirrors-walk-attention`, `review-attention-follows-the-walk`; glossary `Gap Note`, `Gap Time`, `Day Strip`, `Stats Strip`, `Capture Panel`, `Command Mode`, `Schedule Log`, `Morning GTD Review Footer`, `Walker Footer` (with linked strands).
