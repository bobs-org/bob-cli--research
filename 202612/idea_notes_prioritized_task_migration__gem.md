# Idea Notes: Migrating Prioritized Tasks Out of Large Area and Project Notes

**Bead:** `bob-cli-1bq` (`bob.md#^ideas-notes`)  
**Researcher:** `gem`  
**Date:** 2026-12-31  
**Scope:** Architecture, empirical performance analysis, critique, requirements review, UX design, and glossary draft across `bob-cli`, `bob-plugins`, `bob-mac-capture`, and Bryan's Bob vault.

---

## 1. Executive Summary & Recommendation

**Verdict: Yes — this feature is genuinely worth building, but NOT via the naive imperative design ("hook every priority and unblock gesture in Obsidian JS + Rust").**

Live-vault measurements and synthetic benchmarks confirm Bryan's core hypothesis:

1. **`sase.md` (111.7 KB, 1,038 list items) and `bob.md` (83.0 KB, 867 list items) are extreme structural outliers** — 3.5–5× larger than the rest of the vault. Over **72% of their list items** sit in `### Blocked`, and **77–87% of their open `#task` lines** are prioritized future-scheduled tasks (`88/114` in `sase.md`, `73/84` in `bob.md`). Active open work (`Tasks` + `Review` + `In Progress` + `Next`) accounts for only **7.8% of `sase.md`** and **5.0% of `bob.md`**.
2. **Per-note operations degrade sharply with note size** across both Rust and JavaScript:
   - `bob capture --dry-run` note-edit (`dry-run-note-edit`): **43.0 ms p50 / 51.0 ms p95** at 350 lines vs. **256.8 ms p50 / 438.7 ms p95** at 1,600 lines on Apollo (**6.0–8.6× slower**; 3.0× slower even on Athena).
   - `bob-ledger-tools` `taskAnatomyNoteModel` (runs on every document edit): **20.0 ms p50 / 37.1 ms p95** at 1,142 lines vs. **4.9 ms / 6.3 ms** at 362 lines (**4.1–5.9× faster** when prioritized tasks move out).
   - `bob-ledger-tools` `taskSettleNote` (runs synchronously on task gestures): **12.6 ms p50 / 26.8 ms p95** at 1,142 lines vs. **3.8 ms / 8.5 ms** at 362 lines (**3.3× faster**).
   - Third-party Obsidian costs that Bob cannot optimize away (Obsidian Tasks full-file re-parse, Dataview re-index, CodeMirror 6 Live Preview DOM/folding over 1,500+ lines) shrink proportionally with the file — especially impactful on the 8 GB M1 MacBook (`hypnos`).
3. **However, four major hidden landmines make the literal imperative design dangerous:**
   - **Live-vault naming collision:** `sase_ideas.md` (61 notes, 18 inlinks), `dev_ideas.md` (68 notes, 16 inlinks), and `gtd_ideas.md` (39 notes) **already exist** as vault-root `type: "[[notebook]]"` notes (`decisions:notebook-routes-write-notes` forbids checkboxes in notebooks).
   - **JS task-move freeze:** `bob-navigation-hotkeys`'s `planAndWriteTaskMoveFiles` sequentially reads **every Markdown file in the vault (~9,547 notes)** and runs full-vault regexes — **535 ms p50 / 634 ms p95 CPU alone** on 9,500 tiny synthetic notes, plus 1.5–4+ s of real disk I/O. Firing that on every `Alt+P` / `Space`→`1`–`4` / Decay Card gesture would violate `decisions:walk-landings-take-half-a-second` (≤ 0.5 s median) and make morning review dramatically slower than today.
   - **~38 code paths vs. 1 state invariant:** There are **8 prioritization families (~18 entry points)** and **10 unblocking families (~20 entry points)** across `bob-cli`, `bob-plugins`, `bob-mac-capture`, mobile, and raw Markdown edits. Hooking gestures imperatively will inevitably leak, lose 1-step `Ctrl+Z` undo in Obsidian, and drift between Rust and JS (notice JS `planTaskMoveAcrossFiles` does not even drag bound agent notes today, unlike Rust `task_move`).
   - **P1 ping-pong churn:** In `sase.md` + `bob.md`, **P1 tasks (15 tasks = 9.3% of prioritized tasks) drive 45% of all daily unblocks (~3.3/day out of ~7.4/day)** while holding only ~9% of the bytes.

### Recommended Solution (Summary)

Build **State-Invariant Paired Idea Notes**, mirroring `done/` archives (`Future ↔ Present → Past`):

```text
ideas/<stem>_ideas.md   ↔   <stem>.md   →   done/<stem>_done.md
   (parked ideas)          (active work)      (closed history)
```

- **Distinct paired satellite species:** `type: "[[ideas]]"`, `parent: "[[<host>]]"`, stored under `ideas/<parent-rel>/<stem>_ideas.md` (exact structural twin of `done/<parent-rel>/<stem>_done.md`). Opt-in per host via authored frontmatter `ideas: P2 | P1 | P3 | P4 | true | off` (editable in `=` Area/Project Settings) plus Bob-owned derived reciprocal `idea_note: "[[ideas/<stem>_ideas]]"`.
- **Single authoritative Rust mover (`bob task reconcile` + `bob ideas sync`) + eager Rust routing at birth (`bob capture`) and bulk reroll (`bob task reroll`):**
  - Guarantees **100% coverage of every prioritization and unblocking method** (including midnight rollovers, hand edits, mobile, Gmail holds, prereq closes, and `vault-sync`) with **one** guarded mover, full link/`dependsOn`/`ref`/agent-note repair, and one revertible Git commit.
  - Keeps Obsidian gestures (`Space`, `Alt+P`, Decay Card, `Alt+]`, `Ctrl+Enter`) **instant (~3 ms), 1-step `Ctrl+Z` undoable, and compliant with the 0.5 s walk-landing budget** — the 1–3 tasks you touch settle cleanly into `### Blocked` and sweep out on the next `bob tick` (or on-demand via `bob ideas sync` / card action).
  - Because overnight `bob task reconcile` unblocks **and** returns due ideas in the same pass, **morning `]s` review lands in the small, fast host note (`sase.md`)**, never in the large idea note.
- **Configurable priority threshold defaulting to `P2+` (with `P1` supported):** Sheds ~91% of prioritized bytes while eliminating 45% of daily cross-file bounce churn (and keeping "revisit this week" P1s visible in the host note).
- **Beautiful, calm Obsidian UX:** A clickable **link to the paired idea note** on the Host Area/Project Card with inline, non-zero per-priority counts (**`💡 sase_ideas  P1 13 · P2 16 · P3 59`**, omitting any `P1`–`P4` level with zero tasks, per Bryan's 12:26 note), a dedicated **Idea Card** on `ideas/<stem>_ideas.md` with a live priority-distribution ribbon, and **priority-rung grouping (`### P1` / `### P2` / `### P3` / `### P4`, sorted soonest-scheduled-first)** turning an 88-task `### Blocked` wall into a curated backlog.
- **Optional Phase 3 (deferred until measured):** If Bryan still wants instant disappearance inside Obsidian after living with Phase 1–2, first replace `planAndWriteTaskMoveFiles`'s 9,500-file scan with a reverse-link-indexed candidate prefilter (< 30 ms, which also accelerates `Ctrl+Shift+M` and Inbox Routing 10–50×), then add eager JS moves with reconcile remaining the authoritative backstop.

---

## 2. Empirical Diagnosis: Vault Data & Performance Benchmarks

All vault measurements below were collected read-only via `bob query` and `bob notebooks list -f json` against Bryan's live vault on 2026-12-31. All benchmarks ran synthetically in memory or throwaway vaults without modifying `~/bob`.

### 2.1 Live Vault Size & Task Composition

Across every `type: "[[area]]"` and `type: "[[project]]"` note in the vault, `sase.md` and `bob.md` dominate file size and prioritized-task count by an order of magnitude:

| Note | Bytes | List items | Open `#task` | Prioritized (`P1 / P2 / P3 / P4`) | Non-Pri Open | Closed `#task` | Pri with `^id` | Pri `#ref` | Pri `dependsOn` | Inlinks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `sase.md` | **111,709** | **1,038** | 114 | **88** (`13 / 16 / 59 / 0`) | 26 | 34 | 61 (69%) | 8 | 7 | 499 |
| `bob.md` | **83,019** | **867** | 84 | **73** (`2 / 32 / 37 / 2`) | 11 | 27 | 55 (75%) | 2 | 9 | 429 |
| `sase_bob.md` | 40,347 | 287 | 14 (+27 reqs) | 4 (`4 / 0 / 0 / 0`) | 10 | 16 | — | 0 | 0 | — |
| `dev.md` | 23,667 | 203 | 21 | 19 (`0 / 7 / 12 / 0`) | 2 | 13 | 10 (53%) | 1 | 1 | 171 |
| `love.md` | 20,982 | 190 | 27 | 26 (`0 / 7 / 17 / 2`) | 1 | 2 | 7 (27%) | 2 | 0 | — |
| `sase_art.md` | 19,034 | 226 | 24 | 23 (`1 / 1 / 21 / 0`) | 1 | 0 | 6 (26%) | 1 | 2 | — |
| `cash.md` | 18,131 | 222 | 24 | 20 (`1 / 3 / 15 / 1`) | 4 | 1 | 9 (45%) | 0 | 1 | — |
| `sase_better_macros.md` | 14,113 | 161 | 18 | 17 | 1 | 0 | — | — | — | — |
| `sase_better_tui.md` | 12,996 | 152 | 19 | 18 | 1 | 0 | — | — | — | — |
| All other area/project notes | ≤ 12.9 KB | ≤ 110 | ≤ 16 | ≤ 12 | — | — | — | — | — | — |

**Key structural breakdown inside `sase.md` and `bob.md` (list items by section):**

| Section | `sase.md` items (% of note) | `bob.md` items (% of note) |
| --- | ---: | ---: |
| `### Blocked` | **764 (73.6%)** | **629 (72.5%)** |
| `### Done & Canceled` | **186 (17.9%)** | **166 (19.1%)** |
| Active open (`## Tasks`, `### Review`, `### In Progress`, `### Next`) | **81 (7.8%)** | **43 (5.0%)** |
| `## Future Work` / other | 7 (0.7%) | 29 (3.3%) |
| **Total** | **1,038 (100%)** | **867 (100%)** |

Four critical observations jump out of this data:

1. **Every single open prioritized task in `sase.md` (88/88) and `bob.md` (73/73) is currently `[?]` Blocked.** Migrating them out cuts `sase.md` by **~70–75 KB (~70%)** and `bob.md` by **~55–60 KB (~70%)**.
2. **A second, immediate ~18–19% bloat comes from `### Done & Canceled`:** `sase.md` holds 34 recently closed tasks (31 done + 3 canceled in the last 7 days, 186 list items) and `bob.md` holds 27 closed tasks (166 list items). Tightening `archive_keep` on those two notes immediately trims another ~15–20 KB with zero new code.
3. **69–75% of prioritized tasks carry `^block-id` anchors**, and **10 of them are `#ref` reading tasks** (`8` in `sase.md`, `2` in `bob.md`), while **16 carry `dependsOn` links** (`7` in `sase.md`, `9` in `bob.md`). Moving them **cannot** skip full link repair, dependency ID repair, or reference residence handling.
4. **Opt-in per note is clearly justified:** Only 2 notes today exceed 40 KB (with `dev`, `love`, `cash`, `sase_art` sitting around 18–24 KB). Turning idea notes on vault-wide would create dozens of tiny 3–10 task satellite files for zero measurable speed win.

### 2.2 Daily Churn / Ping-Pong Rate (Measured from Live Scheduled Dates)

From the live `scheduled` dates of all 161 prioritized tasks in `sase.md` + `bob.md` (relative to 2026-12-31):

| Priority | Window (midpoint) | Count (`sase` + `bob`) | Share of tasks | Due in ≤ 7d | Due in ≤ 31d | Steady-state unblocks/day | Share of daily churn |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **P1** (`high`) | 2–7d (4.5d) | **15** (`13 + 2`) | **9.3%** | **14** | 15 | **~3.3 / day** | **44.6%** |
| **P2** (`medium`) | 8–30d (19d) | **48** (`16 + 32`) | 29.8% | 19 | 48 | **~2.5 / day** | 33.8% |
| **P3** (`low`) | 31–90d (60.5d) | **96** (`59 + 37`) | 59.6% | 7 | 32 | **~1.6 / day** | 21.6% |
| **P4** (`lowest`) | 91–365d (228d) | **2** (`0 + 2`) | 1.2% | 0 | 0 | ~0.01 / day | 0.1% |
| **Total (P1–P4)** | — | **161** | **100%** | **40** | **95** | **~7.4 / day** | **100%** |
| **P2–P4 only** | — | **146** | **90.7%** | **26** | **80** | **~4.1 / day** | **55.4%** |

Because most returning ideas get re-rolled during morning review, moving all P1–P4 tasks causes **~12–15 cross-file moves/day** across just `sase.md` and `bob.md` (rewriting 2+ files plus inlink/ref/agent repairs each time). Excluding P1 eliminates **45% of all daily bounce-back churn** while still moving **90.7% of prioritized tasks**.

### 2.3 Empirical Benchmarks: What Speeds Up vs. What Slows Down

Measured on Apollo (`bob 0.10.0+391.g896af0d`, Node `v24.15.0`) plus recorded cross-host baselines from `docs/develop/capture-performance.md` and `docs/develop/plugins/editor-performance.md`:

#### A. Per-Note Operations (Directly Improved by Shrinking `sase.md`)

| Operation | Large Note (~`sase.md` today) | Shrunk Note (ideas migrated out) | Shrunk + `archive_keep: 10` | Speedup |
| --- | ---: | ---: | ---: | ---: |
| `bob capture --dry-run` (`dry-run-note-edit`, Apollo, 10 runs) | **256.8 ms p50 / 438.7 ms p95** (1,600L) | **43.0 ms p50 / 51.0 ms p95** (350L) | — | **6.0× p50 / 8.6× p95** |
| `bob capture --dry-run` (`dry-run-note-edit`, Athena, `docs/develop/capture-performance.md`) | 54.5 ms p50 / 60.2 ms p95 (1,500L) | 18.1 ms p50 / 21.4 ms p95 (335L) | — | **3.0×** |
| `bob-ledger-tools` `taskAnatomyNoteModel` (per edit, Apollo, 25 runs) | **20.04 ms p50 / 37.08 ms p95** (1,142L, 78 KB) | **4.90 ms p50 / 6.31 ms p95** (362L, 21 KB) | **3.56 ms / 4.29 ms** (266L, 16 KB) | **4.1–5.6×** |
| `bob-ledger-tools` `taskSettleNote` (per gesture, Apollo, 25 runs) | **12.59 ms p50 / 26.79 ms p95** (1,142L, 78 KB) | **3.82 ms p50 / 8.51 ms p95** (362L, 21 KB) | **2.43 ms / 3.54 ms** (266L, 16 KB) | **3.3–5.2×** |
| Full `bob-ledger-tools` + `bob-chips` expanded typing workload (`docs/develop/plugins/editor-performance.md`) | 48–58 ms/keystroke on Apollo (2,020L) | Scales down with full-note scans (`264-*`, `271*`, `278-*`, `284-*`, `220-*`, `241*`) | Smaller still | Substantial |

In real Obsidian on Bryan's 8 GB M1 MacBook (`hypnos`), each edit to `sase.md` also pays **Obsidian Tasks' full-file re-parse**, **Dataview's full-file re-index**, **CodeMirror 6 Live Preview layout/folding**, and **`bob-sase` scanning**. Shrinking `sase.md` from 112 KB → ~25–30 KB directly reduces all of these simultaneously.

#### B. Vault-Wide Operations (Unchanged — Total Task Count Does Not Drop)

Measured read-only on Bryan's live vault (Apollo):

| Command | Measured Wall Time | Effect of Idea Notes |
| --- | ---: | --- |
| `bob task reconcile --dry-run` | 13.12 s | Neutral (same total tasks; tiny marginal cost for extra file) |
| `bob task archive --dry-run` | 45.39 s | Neutral |
| `bob walks -f json` | 1.14 s | Neutral |
| `bob projects list -f json` | 0.50 s | Neutral |
| `bob task reroll --dry-run` | 0.46 s | Neutral |
| `bob-ledger-tools` vault-wide freshness rebuild (`docs/develop/profiler.md`) | ~140 ms / walk landing | Neutral (still largest single cost in `]s` walk landings) |

#### C. The Hidden Danger: Current JS Task-Move Cost (`planAndWriteTaskMoveFiles`)

Inspecting `bob-plugins/plugins/bob-navigation-hotkeys/src/655-plugin-inbox-route.js:250-258` revealed that every JS move (`Ctrl+Shift+M` and Inbox Routing) sequentially reads **every Markdown file in the vault** (`for (const file of vault.getMarkdownFiles()) await this.getTaskMoveFileSnapshot(file)`) and passes all ~9,500 files into `planTaskMoveAcrossFiles` (`250-task-move.js:242-264`), which splits lines and runs Markdown-context + regex link rewriting over every file synchronously on the main thread:

| Other Notes in `otherContents` (tiny 10-line synthetic notes) | `planTaskMoveAcrossFiles` CPU Only (Apollo) | Real Vault Impact (9,547 multi-KB files + sequential `await` I/O) |
| ---: | ---: | --- |
| 0 notes (no block ID / prefiltered) | **7.99 ms p50 / 23.00 ms p95** | ~10–30 ms |
| 1,000 notes | 52.71 ms p50 / 55.29 ms p95 | ~200–400 ms |
| 5,000 notes | 343.84 ms p50 / 350.95 ms p95 | ~1–2 s |
| **9,500 notes** | **535.51 ms p50 / 634.10 ms p95** | **~1.5–4+ s main-thread freeze** |

Wiring the current JS mover into `Alt+P`, `Space`→`1`–`4`, or Decay Card would **destroy** `decisions:walk-landings-take-half-a-second` (0.5 s median / 1.0 s worst). Even worse, `250-task-move.js` currently lacks `agents::residence::plan_agent_residence` (which Rust `src/native/task_move/plan.rs:1203` implements), so JS moves of tasks with logged agent runs leave agent notes' `parent:`/`task:` stale.

### 2.4 Existing Vault Collision: `sase_ideas.md`, `dev_ideas.md`, `gtd_ideas.md`

`bob notebooks list -f json` shows three existing vault-root `type: "[[notebook]]"` files matching `<stem>_ideas.md`:

| Path | Type | Parent | Notes | `last_note` | Inlinks | Summary |
| --- | --- | --- | ---: | --- | ---: | --- |
| `sase_ideas.md` | `[[notebook]]` | `[[sase]]` | 61 | `null` | 18 | *"Open ideas and proposals for SASE, captured in zorg (Oct 2025 – Feb 2026)."* |
| `dev_ideas.md` | `[[notebook]]` | `[[dev]]` | 68 | `null` | 16 | *"Open, uncommitted ideas and proposals for my developer tooling."* |
| `gtd_ideas.md` | `[[notebook]]` | `[[gtd]]` | 39 | `null` | — | *"Open ideas and experiments for improving my GTD habits and system."* |

`bob_ideas.md` does not exist yet. Under `decisions:notebook-routes-write-notes`, notebooks cannot contain any checkbox (`notebook_checkbox` hard error) and `@sase_ideas` writes note bullets. Putting a task-bearing idea note at `ideas/sase_ideas.md` while `sase_ideas.md` remains at root would also make bare `[[sase_ideas]]` ambiguous across Obsidian and Bob's `NoteIndex`.

---

## 3. Critical Evaluation & Comparison of Alternatives

### 3.1 Critique of the Raw Proposal

**What is genuinely right about this plan:**
- It targets the exact empirical culprit: **72–74% of `sase.md` and `bob.md` is parked prioritized backlog**.
- Unlike code-only optimizations, splitting the file also slashes third-party Obsidian costs (Tasks, Dataview, CodeMirror 6) and eliminates cognitive clutter when working in `sase.md` or `bob.md`.
- It completes a deeply intuitive three-stage spatial lifecycle that Bob already halfway has: **Future (`ideas/`) ↔ Present (`<note>.md`) → Past (`done/`)**.

**Five flaws in the raw proposal that must be corrected before building:**
1. **Conflating "idea notes" with existing `*_ideas.md` notebooks** would collide with `sase_ideas.md`, `dev_ideas.md`, and `gtd_ideas.md` and violate `decisions:notebook-routes-write-notes`.
2. **Imperative gesture hooking ("whenever prioritized / whenever unblocked") is brittle by design.** Across `bob-cli`, `bob-plugins`, `bob-mac-capture`, mobile, and Vim text edits, there are **~38 distinct entry points** (§5.3). Only a **declarative state-based invariant** enforced by `bob task reconcile` can truly guarantee "regardless of how the task was prioritized" and "unblocked via ANY method."
3. **Synchronous cross-file JS moves on every priority/unblock gesture break three core Obsidian ergonomics:**
   - Breaks 1-step `Ctrl+Z` undo (`Space`→`2`, `Alt+P`, Decay Card, `Alt+]`) because Obsidian's editor undo cannot roll back multi-file moves.
   - Violates `decisions:walk-landings-take-half-a-second` unless `planAndWriteTaskMoveFiles` is rewritten to use reverse-link indexing first.
   - Creates jarring cursor jumps if you hand-unblock a task inside `ideas/sase_ideas.md` and it vanishes out from under you while you were about to edit its notes/requirements.
4. **Anti-oscillation gap in Requirement 1:** When a prioritized task unblocks on its scheduled date, it **keeps `[priority:: ...]`** on its line. If the outbound trigger checked only "has priority" instead of "has priority **and** strictly future `[scheduled::]` (`> today`)", unblocked tasks would immediately bounce back into the idea note in an infinite loop.
5. **P1 churn dominates daily traffic:** Including P1 (2–7 day window) adds 45% of all daily cross-file moves for only 9% of the size reduction.

### 3.2 Alternatives Comparison

| Approach | Shrinks `sase.md` / `bob.md`? | Fixes Obsidian Tasks/Dataview/CM6 cost? | 100% entry-point coverage? | Keeps `Ctrl+Z` & ≤ 0.5 s walk? | Engineering / Maintenance Cost | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| **A. Pure Perf Optimization + `archive_keep` + Auto-fold `### Blocked`** | ~18% only (done tasks) | No — Tasks, Dataview, CM6 still parse 90+ KB | N/A | Yes | Medium (incremental CM6/anatomy parsers) | Good **complement**, insufficient alone |
| **B. Manual Sub-project Decomposition** | Partial (already tried; `sase.md` still has 88 loose ideas) | Partial | N/A | Yes | Low code, high human GTD friction (loose ideas aren't projects) | Doesn't solve loose P2–P4 ideas |
| **C. Eager Move Everywhere (Rust + JS on all ~38 paths)** | **Yes (~70% smaller)** | **Yes** | Fragile (dual engines; still needs reconcile backstop) | **No** (breaks `Ctrl+Z`; requires rewriting JS mover first) | **Very High** (2 move engines + ~20 JS hooks + golden parity) | Over-engineered for v1 |
| **D. State-Invariant Paired Idea Notes (Rust Reconcile Authority + Eager Capture/Reroll; optional Phase 3 Fast JS)** | **Yes (~70% smaller)** | **Yes** | **Yes — 100% by construction** | **Yes** (instant 3 ms single-file gestures, full `Ctrl+Z`, ≤ 0.5 s walk) | **Medium** (1 Rust engine reusing `task_move` + `collect_done::pair` patterns) | **Recommended** |

**Why D beats C decisively:** Architecture D is a **strict subset** of C. You must build the Rust state-invariant engine regardless (midnight rollovers are >95% of unblocks, and mobile/hand edits require a Rust backstop). Shipping D first delivers 100% of the file-size reduction, 100% of the entry-point reliability, and zero risk to `Ctrl+Z` or walk-landing latency — exactly matching how `bob task archive` (`done/`) already succeeds in Bob. If Bryan later misses instant disappearance inside Obsidian during the ≤15-minute window before `bob tick`, Phase 3 can layer an indexed fast JS mover on top without redoing any Phase 1–2 work.

---

## 4. Proposed Adjustments to the Requirements (Explicitly Called Out)

Bryan asked to *"make any adjustments to the requirements that you think are justified but clearly call these out."* Below are six concrete adjustments:

| # | Original Requirement / Note | Proposed Adjustment | Justification |
| --- | --- | --- | --- |
| **A1** | *"to `[link withheld]` files (e.g. `[link withheld]`)"* | Make idea notes a **new paired satellite note type** (`type: "[[ideas]]"`) at canonical path `ideas/<parent-rel>/<stem>_ideas.md` (mirroring `done/<parent-rel>/<stem>_done.md`), **not** a `[[notebook]]` note. | `sase_ideas.md`, `dev_ideas.md`, and `gtd_ideas.md` already exist as `[[notebook]]` files (`decisions:notebook-routes-write-notes` forbids tasks in notebooks). A dedicated `ideas/` directory keeps vault root clean and mirrors `done/`. Preflight detects any basename collision with legacy `*_ideas.md` notebooks (rename dormant `sase_ideas.md` → `sase_zorg_ideas.md` before enabling `sase.md`). |
| **A2** | *"require that this behavior be configured on the project file (e.g. in its frontmatter)?"* | Confirm per-note opt-in on **both area and project notes** via authored frontmatter `ideas: P2 \| P1 \| P3 \| P4 \| true \| off` (editable in `=` Area/Project Settings per `decisions:card-editors-cover-authored-type-fields`) + Bob-owned `derived` reciprocal `idea_note: "[[ideas/<stem>_ideas]]"` (mirroring `done_tasks:`). | Keeps small notes untouched while supporting big areas (`dev`, `love`, `cash`) and big projects (`sase`, `bob`) uniformly. Reciprocal frontmatter enables rename-safe pairing like `collect_done/pair.rs`. |
| **A3** | *"giving it a (or rolling its) priority"* (all P-levels) | Add a **configurable minimum priority threshold** (`ideas: P2` recommended default, with `ideas: P1` / `ideas: true` supported for all levels). | Live vault data shows P1 is 9.3% of tasks but **45% of daily bounce-back churn** (3.3/day). Defaulting to `P2+` shrinks `sase.md` and `bob.md` by ~65–70% while cutting daily cross-file moves nearly in half, and keeps "this week" P1 work visible in the host note. Bryan can still set `ideas: P1` on any note if he wants all P1–P4 moved. |
| **A4** | *"should result in that file being moved..."* + *"regardless of how"* + *"unblocked via ANY method"* | Enforce via a **declarative state invariant owned by Rust** (`bob task reconcile` + `bob ideas sync` on `bob tick`, plus eager Rust routing in `bob capture` and `bob task reroll`), with **anti-oscillation guards**: outbound requires `priority >= threshold` **AND** strictly future `scheduled > today` (excluding `^prj`, nested subtasks, active `[*]`/`[/]`/Today-linked, and recurring tasks); inbound triggers whenever an open task in the idea note is **no longer Blocked**. | Catches 100% of all ~38 prioritization and unblocking paths (including midnight rollovers, hand edits, mobile, Gmail, prereq closes) with zero leaks, zero infinite loops, preserved `Ctrl+Z` undo, and ≤ 0.5 s walk landings. Instant JS moves in Obsidian become an optional Phase 3 after fixing JS task-move's 9,500-file scan. |
| **A5** | Implicit: `#ref` reading tasks, `^prj` surfacing, and closed tasks in idea notes | (1) `#ref` tasks in an idea note keep `parent: "[[<host>]]"` on the ref note while updating the managed embed to `![[ideas/<stem>_ideas#^ref-...]]`; (2) closed tasks in an idea note archive directly into `<host>`'s `done/<stem>_done.md`; (3) `<host>`'s `^prj` `#hide` surfacing, `#prj_is_blocked` inheritance, and `bob projects cancel` cascade include its paired idea note. | Prevents breaking `decisions:reference-parent-is-projected-eagerly` (10 live prioritized `#ref` tasks in `sase`+`bob`), prevents orphaned tasks on project cancel (`decisions:project-cancel-takes-its-work`), prevents spurious `done/ideas/...` archives, and prevents `^prj` from falsely surfacing on projects whose backlog is mostly prioritized. |
| **A6** | Requirement 2: *"add an excellent new glossary memory strand for 'idea note'"* | Add `sase/memory/glossary/idea-note.md` **and** update the residence-exceptions sentence in `glossary:area-note` (and `glossary:project-note`) + record a new `decisions:` strand. | Keeps Bob's glossary internally consistent (today `glossary:area-note` explicitly enumerates every residence exception outside areas/projects). |

---

## 5. Complete System Design: Intuitive, Reliable, and Beautiful

### 5.1 Conceptual Model

An **Idea Note** is the **Someday/Future drawer** paired 1-to-1 with a busy area or project note — the exact forward-looking counterpart to its `done/` archive:

```text
   ideas/sase_ideas.md            sase.md               done/sase_done.md
  ┌───────────────────┐     ┌──────────────────┐     ┌─────────────────────┐
  │  PARKED FUTURE    │     │   ACTIVE WORK    │     │   CLOSED HISTORY    │
  │  type: [[ideas]]  │ ──► │ type: [[project]]│ ──► │   type: [[done]]    │
  │  parent: [[sase]] │ ◄── │ ideas: P2        │     │   parent: [[sase]]  │
  │  P2–P4 future [?] │     │ Ready/Next/WIP   │     │   Archived [x]/[-]  │
  └───────────────────┘     └──────────────────┘     └─────────────────────┘
     prioritize / roll          unblock (any)           bob task archive
```

- **Mental model:** Tasks never lose their home (`sase`). Moving to `ideas/sase_ideas.md` changes *storage locality* for performance and calm — NOT ownership, Root Parent, Stats attribution, hue, task type, clock policy, reference parent, or project lifecycle membership.
- **Morning review stays in the fast host note:** Because `bob task reconcile` unblocks and returns due ideas in the same pass before Bryan opens Obsidian, `]s` TICKLER landings happen inside `sase.md` (~28 KB), not `ideas/sase_ideas.md`.

### 5.2 File Format, Path Convention & Pairing Contract

#### Path & Basename Rules
- **Canonical path:** `ideas/<parent-rel>/<stem>_ideas.md` (mirroring `done/<parent-rel>/<stem>_done.md`). For vault-root `sase.md` → `ideas/sase_ideas.md`; for `bob.md` → `ideas/bob_ideas.md`.
- **Path predicate:** `is_idea_note_path(path)` checks that the first normal path component is exact lowercase `ideas` (case-sensitive, matching `done_archive::is_archive_path`).
- **Basename collision guard:** Before creating `ideas/<stem>_ideas.md`, Bob verifies no other living note shares the `<stem>_ideas` basename (case-insensitive). On `sase.md` today, `bob ideas check` / `bob ideas sync` detects existing `sase_ideas.md` (`[[notebook]]`) and refuses safely with a teaching hint:
  > `sase_ideas.md (notebook) shares the basename of ideas/sase_ideas.md — rename the notebook (e.g. sase_zorg_ideas.md) or set an explicit idea_note path before syncing.`
  *(Alternative if Bryan prefers zero notebook renames: use `ideas/<stem>_backlog.md` as the canonical filename, which has zero collisions anywhere in the vault today. We recommend keeping `<stem>_ideas.md` to match the "idea note" noun and renaming the 3 dormant zorg notebooks — `sase_ideas.md` has `last_note: null` since Feb 2026 — while making the refusal fail-closed either way.)*

#### Frontmatter Schema
On the host area/project note (`sase.md`):
```yaml
---
type: "[[project]]"
parent: "[[dev]]"
status: wip
ideas: P2                       # Authored setting (P1 | P2 | P3 | P4 | true | off)
idea_note: "[[ideas/sase_ideas]]"  # Derived by Bob on creation (owner: ideas)
done_tasks: "[[done/sase_done]]"
---
```
- **`ideas:`** (role: `loose` / authored setting in `props_contract_v1`, editable via `=` Area/Project Settings):
  - `off` or absent: disabled. If a paired `idea_note` still exists with open tasks, `bob ideas sync` drains them back to the host cleanly (or warns if non-empty before removing `idea_note`).
  - `true`: enabled using global default `ideas.default_min_priority` from `config.yml` (recommended default: `P2`; Bryan can set `P1` globally if he prefers all priorities).
  - `P1` | `P2` | `P3` | `P4` (matched against configured `properties[].levels` labels, case-insensitive): per-note threshold — that level and lower priorities migrate (e.g., `P2` migrates P2, P3, P4; `P1` migrates P1–P4).
- **`idea_note:`** (role: `derived`, owner: `ideas`, exactly like `done_tasks` has owner `task archive`): written automatically by Bob when `ideas/<stem>_ideas.md` is first created.

On the paired idea note (`ideas/sase_ideas.md`):
```yaml
---
parent: "[[sase]]"
type: "[[ideas]]"
---

# SASE Ideas

## Tasks
[`🔴 13 P1`](#SASE%20Ideas#Tasks#P1) · [`🟡 16 P2`](#SASE%20Ideas#Tasks#P2) · [`🔵 59 P3`](#SASE%20Ideas#Tasks#P3)

### P2

- [?] #task ... [priority:: medium] [scheduled:: 2027-01-04] ^foo
  - 🗓️ **SCHEDULE LOG**
    - ...

### P3

- [?] #task ... [priority:: low] [scheduled:: 2027-01-19] ^bar
```
- `parent` and `type` are `identity` (read-only in `bob props`, matching `track` / `done` rules).
- **Metadata-first reciprocal pairing (`IdeaPairIndex`):** Reuses the exact architecture of `src/native/collect_done/pair.rs` (`Bound` / `Missing` / `Refused` / `Orphan`), cached in `vault_cache` under namespace `idea-pairs`. Contradictory claims, competing claimants, non-area/project parents, or finished projects fail closed without guessing.

### 5.3 The State Invariant & Exhaustive Entry-Point Coverage

#### Formal Residence Invariant (Proven Loop-Free)

For every valid active bound pair `(H, I)` with threshold `min_level` and effective date `today`:

1. **Eligible for Outbound (`H → I`):** A top-level `#task` block `T` in `H`'s `## Tasks` section migrates to `I` iff **all** hold:
   - `T` is open (`status_recognized && status_type.is_open()`) and **not** `^prj`;
   - `T` has a single valid configured `[priority::]` whose rung is `>= min_level` (i.e. equal or lower priority than threshold, e.g. P2/P3/P4 for `P2`);
   - `T` has a single valid `[scheduled:: YYYY-MM-DD]` strictly after `today` (`scheduled > today`);
   - `T` is **not** in an active commitment lane (`[*]` Next, `[/]` In Progress) and has **no** live Task Link under today's open Pomodoros (or active Snoozed row);
   - `T` is **not** recurring (`[repeat::]` / `🔁`) and has **no** active running `#agent` claim (`#agent` with an open live run; completed Agent Log history is fine and moves along with `plan_agent_residence`);
   - `T` is **not** inside a fenced code block or HTML/Obsidian comment.
   - *(Note on hard `[due::]` deadlines: a task with `[due::]` is a real deadline, not a soft someday idea; either exclude `[due::]` matching `bob task reroll` rule 6, or allow if future-scheduled. We recommend excluding `[due::]` — deadlines deserve to stay visible in the host note.)*
2. **Eligible for Inbound (`I → H`):** A top-level `#task` block `T` in `I` migrates back to `H` iff **all** hold:
   - `T` is open (`status_recognized && status_type.is_open()`);
   - After Blocked derivation (`scheduled`, `dependsOn`, and parent-project blocking), `T` is **no longer Blocked** (effective status is Ready `[ ]`, Next `[*]`, or In Progress `[/]`, with zero remaining blocking reasons — including `[unblocked:: today]` written by reconcile when eligible);
   - **OR** `H` disabled `ideas: off` (drain all open tasks back to `H`).
3. **Closed tasks (`[x]` / `[-]`) in `I`:** Stay in `I` briefly (or under `### Done & Canceled`) and are archived directly into `H`'s `done/<stem>_done.md` by `bob task archive` — never bounced through `H`.
4. **Loop-freedom proof:** Every outbound task has `scheduled > today`, which derives `[?]` Blocked. Every inbound task is non-Blocked (`scheduled <= today` or absent, and no open deps/project block). Because `scheduled > today` and `non-Blocked` are strictly disjoint, a task can **never** oscillate between `H` and `I` without an intervening user action or midnight rollover.

#### Exhaustive Coverage Matrix — Every Prioritization Method (Requirement 1)

| # | Prioritization / Roll Method | Surface | Code Path | How Covered |
| --- | --- | --- | --- | --- |
| 1 | `Space` → `1`–`4` (single task in host) | Obsidian | `nav-hotkeys/580` `setBulletPriorityValue` | Instant single-file settle (`Ctrl+Z` safe) → swept on next `bob tick` / `bob ideas sync` (Phase 3: optional instant JS move) |
| 2 | `N<Space>` → `1`–`4` (counted batch) | Obsidian | `nav-hotkeys/560` `applyCountedRecommendedRoll` / counted priority | Same — instant single-file settle → swept by reconcile |
| 3 | `Space` → `1`–`4` on a Task Link / transclusion (e.g. from today's daily note) | Obsidian | `nav-hotkeys/500` `transclusion-and-link-picker` | Prunes today's Pomodoro link + sets `[?]` + priority/schedule → swept by reconcile |
| 4 | `Alt+P` / `Space` → `Ctrl+Enter` (single, counted, or Task Link roll/decay/assign) | Obsidian | `nav-hotkeys/681`, `390`, `560`, `570` | Preserves `≤ 0.5 s` walk landing (`decisions:walk-landings-take-half-a-second`) → swept by reconcile |
| 5 | `Space` → `Enter` (Schedule) → pinned 🎲 priority roll row | Obsidian | `nav-hotkeys/360`, `400` | Sets future rolled schedule → swept by reconcile |
| 6 | Decay Card `Alt+F` → `Enter` (Ready→P1, P1→P2, …, P4 roll) or explicit P-level pick | Obsidian | `nav-hotkeys/548` `applyFreshnessDecayCardStep` | Calls `setBulletPriorityValue` → swept by reconcile |
| 7 | Inbox Routing (`Space`→`1`–`4` / `Alt+P` from an inbox file routed to `sase`) | Obsidian | `nav-hotkeys/655` `runInboxRoutedCommit` | Lands in `sase` (or in Phase 2/3 routes straight to `ideas/sase_ideas.md`) → swept by reconcile |
| 8 | `bob capture "@sase ... %p<N>"` (CLI & Mac Capture, incl. templates & project-note bullets) | CLI / Mac | `bob-cli` `capture/plan.rs`, `capture/project_note.rs` | **Eager at birth:** when `%p<N>` resolves to a future rolled schedule meeting `H`'s threshold (and not `%s0` / `^prj` / `:id` Today link), `bob capture` writes the new task **directly into `ideas/sase_ideas.md`** (with `[?]` derived on reconcile or at write) and shows `💡 Idea → sase (ideas/sase_ideas.md)` in dry-run preview! |
| 9 | `bob capture -i sase` (inbox-routing an already-prioritized future task) | CLI / Mac | `bob-cli` `capture/batch.rs` | Eagerly redirects into `ideas/sase_ideas.md` if task already satisfies outbound predicate |
| 10 | `bob task reroll` (`bob randomize`) | CLI | `bob-cli` `randomize_plan.rs`, `randomize.rs` | **Eager in same commit:** due prioritized tasks re-rolled in `H` move straight to `I`; due tasks still in `I` stay in `I` (zero round-trip!) |
| 11 | `bob task move` / `Ctrl+Shift+M` / `@a+x > @sase` / `bob task restore -r` (moving an already-prioritized future task into `sase`) | CLI / Obsidian | `task_move`, `nav-hotkeys/640` | Swept by reconcile (or redirected by `bob task move` with notice) |
| 12 | Hand-editing `[priority:: ...]` + `[scheduled:: ...]` in Vim, Obsidian Mobile, or `vault-sync` merge | Manual / Mobile | Raw Markdown | **100% caught by reconcile invariant** (impossible for imperative hooks to catch!) |

#### Exhaustive Coverage Matrix — Every Unblocking Method (Requirement 3)

| # | Unblocking Method | Surface | Code Path | How Covered |
| --- | --- | --- | --- | --- |
| 1 | **Calendar date arrives (`scheduled <= today`)** (~95% of all unblocks!) | Background / CLI | `bob task reconcile` (`task_status_hooks/sync.rs`) | **Eager in same reconcile pass:** `[?]` → `[ ]` + `[unblocked:: today]` **and** moved `I → H` in one guarded write + commit before morning review! |
| 2 | `Alt+]` / `Alt+[` hand-unblock on `[?]` task in `I` | Obsidian | `task-status-cycler/180`, `190` | Retires future schedule + sets `[ ]` → swept `I → H` by reconcile (Phase 3: optional instant JS move) |
| 3 | `Space` → `Ctrl+D` (clear schedule) or `Space` → `Enter` → `0` (reschedule today/past) | Obsidian | `nav-hotkeys/421`, `580`, `500` | Recovers to `[ ]` → swept `I → H` by reconcile |
| 4 | `Ctrl+Shift+Enter` (pull into Today from `I` or link picker) | Obsidian | `block-id-prompt/070`, `140` | Retires future schedule + raises `[*]` Next → swept `I → H` by reconcile (repointing Today Pomodoro link `[[ideas/sase_ideas#^id]]` → `[[sase#^id]]`) |
| 5 | `bob capture` existing-task link (`@sase:id` / `@ideas/sase_ideas:id`, incl. dropping blocking deps per `decisions:capture-link-drops-blocking-deps`) | CLI / Mac | `capture_task_toggle/task_update.rs`, `capture/link_guard.rs` | **Eager in same capture batch:** retires future schedule / drops deps, raises `[*]`, moves task `I → H`, and writes Today link pointing directly at `[[sase#^id]]`! |
| 6 | Completing or canceling the last blocking prerequisite (`Ctrl+Enter`, `Alt+]`, Task Card `x`, `bob capture x`/`!`, `bob projects cancel`) | Obsidian / CLI | `task-status-cycler/135`, `nav-hotkeys/551`, `task_complete/recovery.rs`, `project_cancel/cascade.rs` | Dependent recovers to `[ ]` (+ `[unblocked:: today]`) → Rust `task_complete`/`project_cancel` moves `I → H` eagerly (or reconcile sweeps on next tick for Obsidian close) |
| 7 | Removing the last blocking dependency (`Space` → `b` / `Ctrl+Shift+B` or `⇧B`) | Obsidian | `nav-hotkeys/080`, `580`, `600` | Dependent recovers to `[ ]` → swept `I → H` by reconcile |
| 8 | Parent project `^prj` unblocks (`Space`→`Ctrl+D`, `Alt+]`, `Ctrl+Enter`, `bob projects sync`, `bob task reconcile`) | Obsidian / CLI | `projects/sync`, `task_status_hooks/sync.rs`, `nav-hotkeys/260` | Strips `#prj_is_blocked`; residents in `I` with no remaining own reason recover and return to `H` |
| 9 | Gmail reply/bounce lifts `#awaiting_reply` schedule hold | Background / CLI | `gmail/sync/hold.rs` | Lifts hold + writes `[unblocked:: today]` → swept `I → H` by reconcile (which `bob tick` pulls forward right after `gmail`!) |
| 10 | Hand-editing `[?]` → `[ ]` or deleting `[scheduled::]` in Vim, Mobile, or Git | Manual / Mobile | Raw Markdown | **100% caught by reconcile invariant** |

### 5.4 Subsystem Interaction Contract

Every subsystem in Bob must treat `NoteKind::Ideas` coherently — **transparent for ownership/policy, isolated for storage**:

1. **Home & Policy Inheritance (`pomodoro_homes`, `pomodoro_themes`, `stats`, `agent_instructions`, `questions`):**
   - `ideas/sase_ideas.md` has `type: "[[ideas]]"` (neither `Area` nor `Project`) and `parent: "[[sase]]"`.
   - `HomeResolver::resolve_note` (`src/native/pomodoro_homes/resolve.rs:486-520`) already walks `parent:` past non-area/project notes to the nearest area/project (`sase.md`). Thus **Root Parent, hue, `task_type`, `offclock`, `offclock_types`, `agent_instructions`, `questions`, and Stats attribution inherit automatically from `sase.md`** without duplicating any policy keys onto the idea note.
2. **Reference Residence (`ref_residence.rs`, `251-task-move-residence.js`, `bob ref scan`, `bob ref reparent`):**
   - Per `decisions:reference-parent-is-projected-eagerly`, moving a v2 `#ref` reading task (`sase.md` has 8 prioritized today) between `sase.md` and `ideas/sase_ideas.md` updates the reference note's **managed embed** to `![[ideas/sase_ideas#^ref-...]]` (so Obsidian renders the live reading task), while keeping frontmatter **`parent: "[[sase]]"`** (resolving an idea note's canonical residence to its paired host owner).
   - `bob ref scan` applies the same rule so it never "reverts" `parent:` to `[[ideas/sase_ideas]]`.
   - `bob ref reparent <REF> <NEW_HOME>` finds reading tasks living in idea notes and moves them to `<NEW_HOME>` (or `<NEW_HOME>`'s idea note if applicable).
3. **Project Lifecycle (`projects/surface.rs`, `project_dependencies/blocking.rs`, `project_cancel/membership.rs`):**
   - **`^prj` `#hide` surfacing:** `effective_unhidden_count` includes open non-hidden tasks in the project's paired `idea_note` so enabling `ideas:` on a project like `sase_art.md` (23/24 tasks prioritized) does not suddenly lose `#hide` and flood the `PROJECTS` review tier.
   - **Project blocking (`#prj_is_blocked`):** While `H`'s `^prj` is Blocked (scheduled or dependency-blocked), open tasks in `I` inherit `project_schedule` / `project_dependency` blocking and `#prj_is_blocked` just like residents of `H`, preventing an idea whose own date arrived from unblocking while its project is paused.
   - **Project cancel / reopen (`decisions:project-cancel-takes-its-work`):** `bob projects cancel` cascades into `H`'s paired `idea_note`, and `bob projects reopen` restores those untouched canceled rows.
4. **Task Archiving (`collect_done` / `bob task archive`):**
   - Closed (`[x]` / `[-]`) top-level `#task` blocks inside `ideas/sase_ideas.md` archive directly into `H`'s paired `done/sase_done.md` (never creating `done/ideas/sase_ideas_done.md`).
   - `bob task restore` restores into `H` (`sase.md`), never directly into `I`.
5. **Capture, Pickers & Thin Mac Client (`capture`, `capture-complete`, `note_catalog`, `bob-mac-capture`):**
   - **Not a standalone `@route` home:** `scan_capture_targets` excludes idea notes (just like `done/`). Typing `@ideas/sase_ideas` teaches *"ideas/sase_ideas.md is an idea note — capture to @sase instead"*.
   - **Transparent scoped task lookup:** Scoped task pickers on an enabled host (`@sase+`, `@sase:`, `@sase!`, `@sase~`, `@sase&`, `@sase*`) and vault-wide pickers (`+`, `:`, `\`, `((`, `capture-related`) include live open tasks from `ideas/sase_ideas.md` badged with `💡`, so Bryan never loses track of a SASE idea during capture.
   - **Go To Notes (`--goto notes`):** Lists `ideas/sase_ideas.md` with kind `ideas` (or `satellite`), title `SASE Ideas`, and `sase`'s hue.
   - **Bob Mac Capture (`decisions:mac-capture-is-a-thin-client`):** Requires **zero** capture-grammar Swift changes! It renders the preview cards, `💡` badge/detail, and target paths that `bob` returns verbatim.
6. **Reconcile, Tick, Nightly & Ordering (`task_status_hooks`, `tick`, `nightly`):**
   - Inside `bob task reconcile` (step 8 of `bob tick`, every 15m with dirty-input gate), idea-note migration runs **after** Blocked derivation/recovery and **before** final status grouping and guarded write — all in one lock acquisition and one atomic per-file batch!
   - Dedicated CLI command group **`bob ideas [list | check | sync]`** (mirroring `bob notebooks` and `bob areas`) supports `--dry-run`, `-f human|json`, `-o/--offline`, and one-shot initial migration when Bryan enables `ideas:` on `sase.md` or `bob.md`.
   - `bob nightly` runs `ideas` sync alongside `projects`/`notebooks`/`albums` as a safety net.
7. **Frontmatter Settings Contract (`bob props`, `decisions:card-editors-cover-authored-type-fields`):**
   - Add `ideas` to `src/native/props/contract/settings.rs` for both `NoteKind::Area` and `NoteKind::Project` (stage: `ideas_policy`, values: `off | P1 | P2 | P3 | P4 | true`) and register it in `src/native/props/editor_coverage.rs`.
   - Mark `idea_note` as `derived` (owner: `ideas`) on areas/projects, and mark `type` and `parent` as `identity` on `NoteKind::Ideas`.
   - Add `dry-run` `effects[]` reporting how many open tasks currently qualify to move out (or return when turning `off`).
8. **Walks, Freshness & Ready Cap (`walks`, `freshness`, `note_ready`):**
   - `ideas/sase_ideas.md` is excluded from `ready_cap` (`note_ready`).
   - Tasks in `ideas/sase_ideas.md` remain visible to `bob freshness` / `]s` if they somehow become Ready before reconcile runs (fail-open visibility, never silently hidden), and under normal operation `bob task reconcile` moves them back to `sase.md` on unblock so they walk as TICKLER rows in `sase.md`.

### 5.5 Beautiful UX & Visual Design

Following Bob's Property Card & Cabinet aesthetic (`docs/reference/plugins/area-and-project-cards.md`, `docs/reference/plugins/cabinets.md`):

#### 1. On the Host Area/Project Card (`sase.md`, `bob.md`) — Direct Idea Note Link & Per-Priority Counts
Addressing Bryan's 12:26 requirement directly, every host Area/Project Card with a paired idea note renders a **clickable link to the paired idea note** accompanied by **inline per-priority counts (`P1`–`P4`), strictly omitting any priority level not present in that file**:

- **Layout & zero-omission rule (O(1) DOM — no heavy cabinet duplicating 88 task rows!):**
  - Rendered as a crisp compact link row / pill group inside the card's policy/status strip using Lucide `lightbulb` in the host's hue, followed by the clickable note link and colored priority-count badges matching Bob's heat palette (`docs/randomize.md`: P1 red, P2 yellow, P3 blue, P4 dim):
    - **`sase.md` example (all P1–P4 migrated; `P4 = 0` omitted):**
      `💡 [[ideas/sase_ideas|sase_ideas]]` &nbsp; `P1 13` · `P2 16` · `P3 59`
    - **`sase.md` example (under recommended `ideas: P2`; `P1 = 0` & `P4 = 0` omitted):**
      `💡 [[ideas/sase_ideas|sase_ideas]]` &nbsp; `P2 16` · `P3 59`
    - **`bob.md` example (`P1: 2, P2: 32, P3: 37, P4: 2` — all four present):**
      `💡 [[ideas/bob_ideas|bob_ideas]]` &nbsp; `P1 2` · `P2 32` · `P3 37` · `P4 2`
    - **Empty idea note (0 open prioritized tasks):** renders the quiet link `💡 sase_ideas` with **no** `P1`–`P4` count badges.
    - **Queued-sweep indicator (under Reconcile-Owned mode):** when newly prioritized tasks in the host await the next `bob tick`, appends a muted `· 2 queued` chip (Shift-click or Command Mode action runs `bob ideas sync` immediately).
- **Zero-I/O, card-contract-compliant counting:** Per `docs/reference/plugins/area-and-project-cards.md`, Area/Project Cards **never spawn `bob` or read vault files synchronously on paint**. The link target comes from the confirmed frontmatter `idea_note:` (verified against live source + cache), and the `P1`–`P4` tallies come from filtering the warm Obsidian Tasks plugin cache for open `#task` rows whose `path === ideaNotePath` (matching `properties[].levels` from Bob's shared config snapshot — < 0.1 ms, zero file opens). When the Tasks cache is cold/unavailable, the link still renders and counts stay absent (never fabricated as zero).
- **One-key jump:** Clicking the link (or pressing a navigation command like `Ctrl+Shift+I` / picking the pinned `lightbulb` row in `Ctrl+=`) opens `ideas/sase_ideas.md`; inside `ideas/sase_ideas.md`, `Ctrl+-` (`open-parent-note`) already jumps straight back to `sase.md` via `parent: "[[sase]]"`.
- **`=` Area/Project Settings row:** **"Idea note"** row showing `Off` / `P1+ (all)` / `P2+` / `P3+` / `P4`, with live preview counts (`75 tasks qualify in sase.md`).

#### 2. On the Idea Note Itself (`ideas/sase_ideas.md`) — Dedicated **Idea Card**
- **Header tile:** Soft warm-tinted tile with Lucide `lightbulb` icon, **`IDEAS`** kicker, title **`SASE Ideas`**, and clickable parent breadcrumb **`dev › sase`** (carrying `sase`'s hue pip).
- **Live Priority Distribution Ribbon:** Compact colored priority chips matching Bob's priority palette (`docs/randomize.md` heat colors: P1 red, P2 yellow, P3 blue, P4 dim) plus a next-up readout:
  - **`🔴 13 P1 · 🟡 16 P2 · 🔵 59 P3`** &nbsp;&nbsp;|&nbsp;&nbsp; **`Next up: Tomorrow (2)`**
- **Properties cabinet (`-0`):** Standard card foot showing locked `parent` and `type` under **Managed**.
- **Passive fallback:** Source view, mobile, embeds, hover, and print degrade cleanly to readable Markdown.

#### 3. Priority-Rung Body Grouping (Turns a Wall of Blocked Tasks into a Curated Backlog)
In an ordinary area/project note, `task_status_groups` puts every prioritized task into one huge `### Blocked` bucket. In a `type: "[[ideas]]"` note, **`task_status_groups` / `taskSettle` groups `## Tasks` by priority rung instead** — `### P1`, `### P2`, `### P3`, `### P4` (skipping empty rungs), **sorted by `[scheduled::]` ascending** within each rung so the ideas resurfacing soonest sit cleanly at the top! A compact badge strip sits under `## Tasks`:
```markdown
## Tasks
[`🟡 16 P2`](#SASE%20Ideas#Tasks#P2) · [`🔵 59 P3`](#SASE%20Ideas#Tasks#P3)
```
Opening `ideas/sase_ideas.md` becomes genuinely pleasant — scannable by priority horizon and surfacing date — rather than an undifferentiated dump of 88 `[?]` lines.

#### 4. CLI Output (Consistent with `bob areas` / `bob notebooks` / `bob task reroll`)
- `bob ideas list`: compact table of enabled hosts, threshold, idea counts by rung, next-due date, queued outbound/inbound counts, and pairing health.
- `bob ideas sync --dry-run`: unified preview showing outbound (`sase.md → ideas/sase_ideas.md`) and inbound (`ideas/sase_ideas.md → sase.md`) moves, link repairs, ref embeds, and agent notes.
- `bob task reconcile`: adds one quiet summary line when ideas moved (`💡 ideas: 3 moved out · 2 returned to host`).

### 5.6 Ready-to-Commit Glossary Memory Strand (Requirement 2)

Target file: `sase/memory/glossary/idea-note.md` (written via `/sase_memory_write` during implementation; do not write directly during research):

```markdown
---
title: Idea Note
aliases:
  - idea note
  - ideas note
  - ideas file
summary: >-
  A paired satellite Markdown file (`ideas/<stem>_ideas.md`, `type: "[[ideas]]"`)
  holding prioritized future-scheduled tasks migrated out of a large area or project
  note to keep the host note small and fast, returning each task automatically when it
  unblocks.
---

A Bob vault satellite Markdown file with frontmatter `type: "[[ideas]]"` and
`parent: "[[<host>]]"`, stored under `ideas/` (canonically `ideas/<stem>_ideas.md`),
that holds parked, prioritized future-scheduled `#task` blocks on behalf of a configured
[[area-note]] or [[project-note]] (such as `sase.md` or `bob.md`). It is the
forward-looking counterpart to a `done/` archive (`Future ↔ Present → Past`), reducing
the host note's byte and line count so editor, plugin, and capture operations in the
host stay fast.

Idea notes are opt-in per host via the authored frontmatter setting `ideas:` (`P1`–`P4`,
`true`, or `off`, editable in Area/Project Settings `=`), paired reciprocally through
the Bob-owned derived key `idea_note: "[[ideas/<stem>_ideas]]"`. Moving a task into an
idea note changes storage locality only — never ownership: [[root-parent]], hue,
[[task-type]], off-clock defaults, `agent_instructions`, Stats attribution, `#prj_is_blocked`
inheritance, project cancel cascades, `^prj` `#hide` surfacing, and v2 [[reference-note]]
frontmatter `parent:` all resolve through the host note, while closed tasks archive
directly into the host's `done/` archive.

Residence is governed by one loop-free state invariant enforced by `bob task reconcile`
and `bob ideas sync` (and applied eagerly at birth by [[capture]] `%p<N>` and during
`bob task reroll`): an open, top-level, non-`^prj`, non-recurring `#task` in the host
with a configured priority at or below the host's threshold and a strictly future
`[scheduled::]` date moves to the idea note (repairing block links, `[id::]`/`[dependsOn::]`,
reference embeds, and bound agent notes vault-wide); whenever any open task in the idea
note ceases to be Blocked — by date arrival, schedule clearing, prerequisite completion,
dependency removal, Today linking, Gmail hold lift, or hand edit — it returns to the
host note. Idea notes are not standalone `@route` capture destinations and are distinct
from [[notebook]] notes (which hold no checkboxes). In Obsidian, the host card displays a clickable link to the paired idea note with inline per-priority counts (`P1`–`P4`, omitting levels with zero tasks), and the idea note renders an Idea Card over priority-rung sections (`### P1`–`### P4`, sorted soonest-scheduled-first).
```

**Companion glossary updates required during implementation:**
- Update `glossary:area-note` ("The only exceptions are…") to include paired [[idea-note]]s alongside `^gtd`, [[event-task]] rows, and `done/` archives.
- Mention optional `ideas:` / [[idea-note]] pairing briefly in `glossary:project-note`, `glossary:area-card`, and `glossary:project-card`.

---

## 6. Governing Architecture Decisions Cited

Every governing decision consulted from `roster:decisions` and how this design complies:

- `decisions:notebook-routes-write-notes`: Notebooks hold zero checkboxes — directly motivates making Idea Notes a separate `type: "[[ideas]]"` satellite species instead of writing tasks into existing `sase_ideas.md` / `dev_ideas.md` / `gtd_ideas.md` notebooks.
- `decisions:walk-landings-take-half-a-second`: Walk landings must stay ≤ 0.5 s median / ≤ 1.0 s worst — motivates keeping Obsidian `Alt+P` / `Space` / Decay gestures single-file instant in Phase 1–2 and gating any Phase 3 eager JS move on replacing `planAndWriteTaskMoveFiles`'s 9,500-file scan.
- `decisions:task-status-is-derived` & `decisions:task-lanes-are-sticky`: Blocked is derived from inputs (`scheduled`, `dependsOn`, project blocking) and `bob task reconcile` is authoritative — motivates the declarative state-invariant mover rather than fragile imperative hooks.
- `decisions:unblocked-tasks-resurface-as-ticklers` & `decisions:unblocked-tasks-are-offered`: Reconcile writes `[unblocked:: today]` on Blocked→Ready recovery and moves the task back to the host in the same pass, so TICKLER review lands in the fast host note.
- `decisions:task-decay-is-one-ladder` & `decisions:rotten-keeps-use-priority-decay`: Decay Card steps (Ready → P1 → … → P4) write priority + rolled future schedule, naturally entering the outbound invariant with zero special cases.
- `decisions:reference-parent-is-projected-eagerly`: Moving a `#ref` reading task updates the reference's managed embed to the idea note while projecting frontmatter `parent:` to the host owner (never the idea note).
- `decisions:projects-block-from-prj-line` & `decisions:subprojects-inherit-project-blocking`: Tasks in a project's paired idea note inherit `#prj_is_blocked` from the host project's `^prj` line.
- `decisions:project-cancel-takes-its-work`: `bob projects cancel` cascades into open tasks in the paired idea note, and reopen restores them.
- `decisions:card-editors-cover-authored-type-fields`: Authored `ideas:` setting ships with its `=` Area/Project Settings editor and `editor_coverage.rs` entry; `idea_note:` is `derived`.
- `decisions:note-ready-cap-counts-the-lane`: Idea notes carry no `ready_cap`; unblocked tasks return to the host and count under the host's Ready cap.
- `decisions:lane-sections-follow-the-lanes`: Host notes keep their configured lane sections (`Review`/`In Progress`/`Next`); idea notes use priority-rung sections (`P1`–`P4`).
- `decisions:mac-capture-is-a-thin-client` & `decisions:capture-task-directives-are-line-owned`: `%p<N>` eager birth routing and `@sase+`/`@sase:` scoped lookup live in `bob-cli`; Bob Mac Capture requires no Swift grammar changes.
- `decisions:capture-link-drops-blocking-deps`: Capturing an existing-task link (`@sase:id`) on a blocked task in an idea note drops its prereqs, retires its future schedule, and returns it to the host in one batch.
- `decisions:off-clock-follows-tag-then-note-default`, `decisions:off-clock-note-defaults-filter-by-task-type`, `decisions:question-answers-file-under-their-root`: Idea notes stay transparent in `HomeResolver` walks via `parent: "[[<host>]]"`.
- `decisions:task-move-never-advances-the-walk` & `decisions:answering-advances-the-walk`: If optional Phase 3 adds eager JS moves on review answers (`Alt+P`, `Space`), review answers must continue advancing the walk (not parking it like `Ctrl+Shift+M`).
- `decisions:sync-merges-task-blocks` & `decisions:bob-cli-releases-ride-a-daily-train`: Guarded writes, `bob_sync.lock`, and release-train versioning (`!` if any JSON contract breaks) apply unchanged.

---

## 7. Recommended Implementation Roadmap & Immediate Quick Wins

### Quick Win 0 (Zero Code, Today — Immediate ~18–19% Size Reduction)
- Set `archive_keep: 5` (or tighten `archive.keep_days`) on `sase.md` and `bob.md` to trim the 34 / 27 recently closed tasks (~186 / 166 list items, ~18–20 KB each).
- Rename the dormant zorg notebook `sase_ideas.md` → `sase_zorg_ideas.md` (and `dev_ideas.md` / `gtd_ideas.md` if ever enabling those) so canonical `ideas/sase_ideas.md` has an unambiguous basename.

### Phase 1: Rust Core, State Invariant & CLI (`bob-cli`)
1. **Note species & pairing (`src/native/ideas/`):** Add `NoteKind::Ideas` (`type: "[[ideas]]"`, `ideas/` path rule), `IdeaPairIndex` (metadata-first reciprocal pairing modeled on `collect_done/pair.rs`, cached in `vault_cache`), basename-collision & orphan diagnostics, and `bob ideas [list | check | sync]` with `--dry-run`, `-f human|json`, `-o/--offline`.
2. **Frontmatter contract (`src/native/props/`):** Add authored `ideas:` setting (`off | P1..P4 | true`) to Area/Project settings contract + `editor_coverage.rs`, and `derived` `idea_note:` + `identity` `type`/`parent` on `NoteKind::Ideas`.
3. **Reconcile integration (`src/native/task_status_hooks/`):** Compose the outbound/inbound residence sweep into `bob task reconcile` (reusing `task_move` link repair, `[id::]`/`[dependsOn::]` rewrite, `plan_agent_residence`, and `ref_residence` owner projection) in one guarded write + commit.
4. **Eager Rust entry points:**
   - `bob capture`: route new `%p<N>` tasks qualifying for `H`'s threshold straight into `I`; return tasks `I → H` when existing-task links unblock them; include `I`'s tasks in scoped `@H+`/`@H:`/`@H!` pickers with `💡` badge; exclude `I` as a direct `@route`.
   - `bob task reroll`: move re-rolled tasks `H → I` in the same commit; keep already-in-`I` tasks in `I`.
   - `bob task complete` / `bob projects cancel`: return unblocked dependents `I → H` and cascade project cancel/reopen into `I`.
5. **Cross-cutting invariants:** Update `ref_residence` & `bob ref scan` (owner-projected `parent:`), `projects/surface.rs` (`^prj` `#hide` count), `project_dependencies` (`#prj_is_blocked` inheritance), `collect_done` (archive closed `I` tasks straight into `H`'s `done/`), `task_status_groups` (priority-rung `### P1`–`### P4` sorting for `NoteKind::Ideas`), and `note_catalog` (`--goto notes`).
6. **Memory & docs:** Add `sase/memory/glossary/idea-note.md`, update `glossary:area-note` & `glossary:project-note`, record the `decisions:` strand, and add `docs/ideas.md`.

### Phase 2: Beautiful Obsidian UI (`bob-plugins`)
1. **Host Card Idea Link & `=` Settings stage:** Add the clickable paired idea-note link with inline non-zero `P1`–`P4` heat-colored counts (read from the warm Tasks cache, omitting absent levels, plus `· K queued` badge when tasks await sweep) to Area/Project Cards, wire `ideas` into the `=` Settings editor, and add the **"Open paired idea note"** navigation command.
2. **Idea Card:** Add the `IDEAS` Property Card species (`lightbulb` tile, `dev › sase` breadcrumbs, live Priority Distribution Ribbon, `Next up` readout, `Properties` cabinet).
3. **JS `taskSettle` parity:** Teach `bob-ledger-tools` `taskSettle` priority-rung grouping (`### P1`–`### P4`, soonest-scheduled-first) for `type: "[[ideas]]"` notes, pinned by shared golden vectors.
4. **Ref residence JS twin:** Update `251-task-move-residence.js` to keep owner-projected `parent:` for idea notes under the shared vector fixture.

### Optional Phase 3 (Only If Needed After Living with Phase 1–2): Fast Indexed Eager JS Move
1. **Prerequisite optimization (high standalone value for `Ctrl+Shift+M` & Inbox Routing!):** Replace `planAndWriteTaskMoveFiles`'s all-9,547-file sequential read with a reverse-link-indexed candidate set (`metadataCache.resolvedLinks` + `unresolvedLinks` + Tasks `dependsOn` cache + host `done/` archive + open dirty buffers + bound `ref/`/`agents/` notes), dropping JS move latency from ~1.5–4 s to < 30 ms, and port `plan_agent_residence` to JS.
2. **Optional eager JS hooks:** Wire fast JS auto-move into `setBulletPriorityValue`, `applyRecommendedRollWrite`, and direct unblock gestures — with walk-advance preservation (`decisions:answering-advances-the-walk`) and explicit acceptance of losing 1-step `Ctrl+Z` undo on those cross-file moves.
3. **Separate high-ROI perf follow-up:** Independently optimize `taskAnatomyNoteModel` (incremental dirty-section caching) and `bob capture`'s remaining multi-pass full-note scan in `dry-run-note-edit`, so even large notes like `ideas/sase_ideas.md` stay snappy when opened.
