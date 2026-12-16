# Highest-Impact SASE Task Beads for `bob-cli`: Verification Audit & Sequential Epic Roadmap

**Date:** 2026-12-16
**Researcher:** `gem` (independent analysis)
**Verified Checkouts:**
- `bob-cli` (primary): `edd11bf3c` (`origin/master`)
- `bob-plugins` (linked): `6f216e07` (`origin/master`)
- `bob-mac-capture` (linked): `5248f317` (`origin/master`)

---

## 1. Executive Summary

An exhaustive audit of all **499 active task beads** in the `bob-cli` SASE bead store (`483` ready, `15` snoozed, `1` open; `153` bug, `40` ci, `39` flake, `227` feature, `39` memory, `1` untyped) reveals a critical trap: **ranking purely by `+1` corroboration count or `ci` task type produces a deeply broken worklist.** Specifically:

- **12+ high-visibility `ci`/`bug` beads (accounting for 35+ `+1`s)** are **already fixed on HEAD** and only remain open because earlier landers respected `close_stale_beads = no` or lacked a sweep (`bob-cli-hs` `+6`, `bob-cli-tf` `+6`, `bob-cli-fo` `+4`, `bob-cli-vh` `+4`, `bob-cli-rq` `+3`, `bob-cli-s4` `+2`, `bob-cli-s7` `+1`, `bob-cli-sc` `+1`, `bob-cli-x6` `+1`, `bob-cli-ss`, `bob-cli-t0`, `bob-cli-vc`). We empirically re-verified these in tests and source code.
- **24+ active task beads live outside the `bob-cli` / `bob-plugins` / `bob-mac-capture` codebases** (`sase` upstream, `chezmoi`/host configuration on `apollo`/`athena`, or live `~/bob` vault data) and cannot be fixed by a `bob-cli` code epic.
- **Several high-impact Universal Note Snapshots performance/correctness beads (`bob-cli-zn`, `bob-cli-zo`, `bob-cli-zp`, `bob-cli-zl`, `bob-cli-103`) were filed minutes ago** by `bob-cli-z0.land`, whose landing tale is still active in `src/native/snapshots/` and `bob-plugins` snapshot sheets; touching them right now risks unnecessary merge conflicts.
- **Large (`L`) open-ended investigations** (`bob-cli-xp` 45-minute Ubuntu release-train CI hang, `bob-cli-fz` `+12` headless Chromium hangs, `bob-cli-tg` `+3` warm `capture-session --stdio`, `bob-cli-sv` Reading-view DOM renderer) trigger `#plan` handoffs and stall a sequential phase chain; they belong in dedicated epics.

### Recommended Round Scope & Sizing

We recommend a **12-phase sequential epic addressing and closing 20 verified task beads** across `bob-cli` and `bob-plugins` (7 `small` phases, 5 `medium` phases, **zero `large` phases**, and zero 35-minute macOS CI waits inside the sequential train).

- **Why 12 phases / 20 beads?** The immediately preceding sequential cleanup epic (`bob-cli-x9`, landed 2026-12-13) ran 10 sequential `small`/`medium` phases cleanly in ~16 hours with high regression-test rigor. Twelve sequential phases is the upper edge of that proven envelope while capturing **20 beads** by pairing strictly same-file/same-harness/duplicate beads (never bundling unrelated subsystems). If the planner prefers a strictly 10-phase train matching `bob-cli-x9`, this strictly ordered list cuts cleanly after **Phase 10 (17 beads)** without reordering a single item.
- **Execution ordering strategy:**
  1. **Wave 1 (Phases 1–5, Beads #1–#10):** Repair live `just check` failures (`zc`, `ul`/`uq`), stop silent `CARGO_TARGET_DIR` binary poisoning (`wx`/`zw`), eliminate the **63+ corroborated `bob-plugins` `npm test` flake hits** (`3w`/`m1`/`ej`/`rh`), and break the **5,999/6,000-word `json-outputs.md` cliff** (`s2`). Doing Wave 1 first guarantees every subsequent phase runs on trustworthy, unpoisoned, green gates on both `athena` and `apollo`.
  2. **Wave 2 (Phases 6–8, Beads #11–#15):** Eliminate **silent user data loss, list corruption, and a hard Rust panic** in daily vault operations (`xc`/`xd` in unattended `bob task reconcile`, `xa`/`xb` in direct cancel prune, `xe` UTF-8 byte-slice crash in `bob periods brief`).
  3. **Wave 3 (Phases 9–12, Beads #16–#20):** Restore a **100%-broken daily Obsidian gesture** (`ye` Same-note Task Split), close the **Obsidian ~12 ms save-gap race** across single-note `bob` commands (`y4`), stop **4–5 `bob` subprocesses spawning on every Obsidian note switch** (`ri`/`p2`), and fix **silent wrong evening dates in `bob query`** (`yn`).
- **Lander responsibility:** Phase workers write failing-before regression tests, land minimal fixes, and record verification evidence on their phase beads without closing task beads prematurely. **The epic lander verifies every fix end-to-end (including `bob plugins sync` deployment parity for `bob-plugins` phases) and closes all 20 task beads** via `sase bead close <id> --note "<failing-before and passing-after evidence>"`. Per `decisions:bob-cli-releases-ride-a-daily-train`, no phase edits `Cargo.toml` versions or `CHANGELOG.md`.

---

## 2. Methodology & Prioritization Rubric

### Backlog Composition (2026-12-16 Snapshot)

| Dimension | Breakdown |
|---|---|
| **Active task beads** | **499 total** (`483` ready, `15` snoozed, `1` open) |
| **By `task_type`** | `feature`: 227 · `bug`: 153 · `ci`: 40 · `flake`: 39 · `memory`: 39 · untyped: 1 |
| **By `size`** | `small`: 202 · `large`: 173 · `medium`: 113 · `xsmall`: 11 |
| **Estimated repo target** | `bob-cli`: ~300 · `bob-plugins`: ~114 · `bob-mac-capture`: ~60 · `sase` upstream: 12 · host/`chezmoi`: 10 · live vault data: 3 |
| **Active non-task plans** | 17 (`bob-cli-z0` actively finishing its landing tale today; 16 older open/in-progress plans) |

### Verification Protocol

Every candidate in the top shortlist (and every excluded high-`+1` CI/bug bead) was checked directly against the live checkouts:
1. Inspected exact source files and line numbers in `bob-cli` (`edd11bf3c`), `bob-plugins` (`6f216e07`), and `bob-mac-capture` (`5248f317`).
2. Ran targeted live tests (`bob-plugins` unit tests for `s4`, `rq`, `vh`; `bob-cli` `tools/docs` pytest checks for `hs`/`fo`; exact `bob_docs.markdown.count_words` word counts across all three repos; GitHub Actions status via `gh run list`).
3. Checked `sase bead` manual `related` links, dependencies, `close_history` reopenings, and governing `decisions:` strands (`decisions:consumption-keeps-notes-and-recorded-time`, `decisions:bob-cli-releases-ride-a-daily-train`, `decisions:task-log-entries-are-stamped-at-write`, `decisions:note-snapshots-freeze-the-print-source-set`).

### Scoring Rubric (25-Point Scale)

Each cohesive candidate phase was scored 1–5 on five axes:
1. **Severity (Sev):** `5` = silent user data loss, hard crash/panic, 100%-broken core workflow, or silent false-green test/build poisoning; `4` = hard CI/docs blocker or continuous daily desktop performance drag; `3` = moderate UX defect or intermittent flake.
2. **Frequency / Blast Radius (Freq):** `5` = daily/hourly on every desktop host or 10+ corroborated agent hits; `4` = regular daily use or multiple subsystems/agents; `3` = situational or single workflow.
3. **Boundedness & Verification Certainty (Bound):** `5` = exact root cause verified in code, `small` or crisp `medium`, deterministic regression test, no open design ambiguity; `4` = crisp fix with at most one small reviewer choice; `<=3` = exploratory/large (excluded from sequential round).
4. **Sequential Leverage (Lev):** `5` = directly unblocks or protects subsequent phases in this epic and every future agent run; `3` = standalone product improvement.
5. **Freshness / Non-Collision (Fresh):** `5` = confirmed live on HEAD with zero overlap against active `bob-cli-z0` landing work.

**Phase-Cohesion Rule:** Multiple beads share a single sequential phase **only** when they touch the exact same file, function, test harness, or are confirmed duplicates of the exact same failing test node. Unrelated subsystems never share a phase.

---

## 3. Ranked List of Task Beads (Work In This Order)

### Master Execution Table (20 Verified Task Beads → 12 Sequential Phases)

| Rank | Bead ID | Phase | Repo | Type | Size | `+1` | Score | Concise Defect Summary |
|---:|---|---:|---|---|---|---:|---:|---|
| **1** | `bob-cli-zc` | 1 | `bob-cli` | `ci` | `medium` | +1 | 24/25 | Deterministic `albums::prose_rules` proptest failure (`b HostRequired`) breaks `just check` on clean `master` |
| **2** | `bob-cli-wx` | 2 | `bob-plugins` | `bug` | `small` | +2 | 25/25 | `scripts/docs-check.sh` builds its `bob-cli` cache clone into caller's `CARGO_TARGET_DIR`, causing silent false-green tests and stale `docs-gen` |
| **3** | `bob-cli-zw` | 2 | `bob-plugins` | `flake` | `small` | 0 | 25/25 | Concurrent `bob-plugins docs:check` runs race on the same shared `~/.cache/bob-plugins-docs/bob-cli/target/docs` tree |
| **4** | `bob-cli-ul` | 3 | `bob-cli` | `ci` | `medium` | +5 | 23/25 | `pandoc 3.1.3` on `apollo` rejects `commonmark_x+alerts`, failing 24 lib/CLI tests on every `just check` |
| **5** | `bob-cli-uq` | 3 | `bob-cli` | `ci` | `small` | 0 | 23/25 | `tall_callouts` note-snapshot test panics with `.expect()` when `pdftotext` is missing on `apollo` |
| **6** | `bob-cli-3w` | 4 | `bob-plugins` | `flake` | `small` | +36 (r2) | 24/25 | Stage ranker perf test & Node 20 `process.cpuUsage()` seam test still run in parallel `test:unit` and flake under load |
| **7** | `bob-cli-m1` | 4 | `bob-plugins` | `flake` | `small` | +13 | 24/25 | `test-navigation-dependencies-stage-performance.cjs` still samples cold wall-clock `hrtime` for 200/400/1000-task ratio |
| **8** | `bob-cli-ej` | 4 | `bob-plugins` | `flake` | `small` | +11 (r1) | 24/25 | Reopened `task-link-marks-live` 1,000-line viewport 25 ms CPU gate still runs inside parallel `test:unit` instead of serial `test:perf` |
| **9** | `bob-cli-rh` | 4 | `bob-plugins` | `flake` | `small`* | +3 | 24/25 | Exact duplicate test node of reopened `bob-cli-ej` (`test-ledger-tools-task-link-marks-live.cjs:1176`) |
| **10** | `bob-cli-s2` | 5 | `bob-cli` | `ci` | `small` | +13 (r1) | 23/25 | `docs/reference/json-outputs.md` sits at **5,999 / 6,000 words** (1 word of headroom), repeatedly redding `just docs-check` |
| **11** | `bob-cli-xc` | 6 | `bob-cli` | `bug` | `small` | 0 | 22/25 | Unattended `bob task reconcile` silently deletes indented continuation paragraphs under blocked or canceled task links |
| **12** | `bob-cli-xd` | 6 | `bob-cli` | `bug` | `small` | 0 | 22/25 | Unattended `bob task reconcile` silently deletes authored prose lines (and their Pomodoros) when a completed task link is a duplicate |
| **13** | `bob-cli-xa` | 7 | `bob-cli` + `bob-plugins` | `bug` | `medium` | 0 | 21/25 | Direct cancel (`prune_daily`) silently deletes authored child notes under Pomodoro links, disagreeing with reconcile and `decisions:consumption-keeps-notes-and-recorded-time` |
| **14** | `bob-cli-xb` | 7 | `bob-cli` + `bob-plugins` | `bug` | `small` | 0 | 21/25 | Cancel prune (`remove_token_and_normalize_gap`) turns `- [[a]], [[b]]` into `-, [[b]]`, breaking the list item and stopping live link counting |
| **15** | `bob-cli-xe` | 8 | `bob-cli` | `bug` | `small` | 0 | 21/25 | `bob periods brief` panics (exit 101) via raw byte slice `stamp[..4]` on any Work Log italic lead with an early multi-byte UTF-8 character |
| **16** | `bob-cli-ye` | 9 | `bob-plugins` | `bug` | `small` | 0 | 22/25 | Same-note Task Split in Obsidian **always rolls back** since 2026-11-25 because `stagedTaskText` retains its trailing `\n` |
| **17** | `bob-cli-y4` | 10 | `bob-cli` | `bug` | `medium` | 0 | 21/25 | Single-note plugin-invoked `bob` commands (`props update`, `records update/show`, `albums update`, etc.) read notes as empty during Obsidian's ~12 ms save gap |
| **18** | `bob-cli-ri` | 11 | `bob-plugins` | `bug` | `medium` | +1 | 21/25 | Five `bob-ledger-tools` catalog data services spawn 4–5 `bob` subprocesses on every Obsidian `file-open` / `active-leaf-change` |
| **19** | `bob-cli-p2` | 11 | `bob-plugins` | `bug` | `medium` | 0 | 21/25 | Same `bob-ledger-tools` workspace-event lanes retry failing `bob` commands with no failure cache or backoff (~7.4 spawns/s storm) |
| **20** | `bob-cli-yn` | 12 | `bob-cli` | `bug` | `small` | 0 | 21/25 | Native `bob query` `date("today")`, `date("now")`, and `file.ctime/mtime/cday` use UTC instead of Bob-local time (returns tomorrow after 19:00 EST) |

*\*`bob-cli-rh` carries size `large` in the tracker from initial filing before triage identified it as the exact same test node as reopened `bob-cli-ej`; its actual fix is part of Phase 4 (`medium`).*

---

## 4. Detailed Phase-by-Phase Breakdown & Verification Evidence

### Wave 1 — Verification & Gate Integrity First (Phases 1–5)

#### Phase 1 — `bob-cli-zc` (Rank #1 · `bob-cli` · `medium`)
- **Problem:** `native::albums::prose_rules::tests::an_accepted_write_breaks_nothing` fails deterministically on saved counterexample seeds in clean `master` (`src/native/albums/prose_rules.rs:1277`, panic `"b HostRequired"`). Already hit independently by **two agents in the last 24 hours**: `bob-cli-yz.1` (seed `cc d15588048ded03c04e8e13b45522473d39e52e5fcb10e60183ebd5896a280a27`) and `bob-cli-z0.7` (`+1` today with a second failing seed).
- **Verified code:** At `src/native/albums/prose_rules.rs:1275-1287`, `let touched = edits.iter().any(|line| line.starts_with(&stem));` classifies a record as `touched` even when the generated edit writes identical text to `before` (a no-op edit on fold `b`), while a sibling edit places anchor `c`. Either the property's `touched` definition must mean "record actually changed from `before` to `after`", or `ProseRules::check` misclassifies an unchanged fold preceding a newly placed anchor.
- **Fix & verification:** Reproduce both recorded seeds first; verify whether the contract bug is in `ProseRules::check` or the property predicate, fix the root cause, commit the regression seeds under `proptest-regressions/native/albums/prose_rules.txt` (or add explicit unit tests for both minimal cases), and confirm `just check` passes.

#### Phase 2 — `bob-cli-wx` + `bob-cli-zw` (Ranks #2–#3 · `bob-plugins` · `small`)
- **Problem:** `bob-plugins/scripts/docs-check.sh` maintains a shared cache clone at `${XDG_CACHE_HOME:-$HOME/.cache}/bob-plugins-docs/bob-cli` and runs `just docs-check` inside it (`lines 153-157`).
  - **`wx` (`+2`, hit 3 times in 5 days: `wm.3`, `1mm--code` Dec 14, `iv--code` Dec 15):** The subshell inherits the caller's `CARGO_TARGET_DIR`. Because SASE workspaces share a per-workspace `CARGO_TARGET_DIR` and Cargo dep-info is workspace-relative, building `bob` from the `master` cache clone overwrites `$CARGO_TARGET_DIR/debug/bob` and `libbob_cli-*.rlib` with `master` code and stamps them newer than the agent's edits — making `cargo` report the workspace **Fresh**, so subsequent `just check` integration tests and `just docs-gen` silently run against `master` instead of the agent's code!
  - **`zw` (filed today by `bob-cli-z0.land`, manually linked to `wx`):** Concurrent `npm run docs:check` invocations from two workspaces share `$cache_cli/target/docs`, triggering `shutil` `File exists` / `No such file` failures in `test_compatibility.py`.
- **Verified code:** `sase/repos/linked/bob-plugins/scripts/docs-check.sh:38-39, 153-157` sets only `BOB_DOCS_BOB_PLUGINS_DIR` and neither isolates `CARGO_TARGET_DIR` nor isolates/locks the cache clone's build/docs output directory.
- **Fix & verification:** When using the managed cache clone, export an isolated `CARGO_TARGET_DIR` (under `$cache_root/target` or a per-run/locked dir) and isolate or serialize `target/docs` assembly (e.g., `flock` around cache refresh + per-run docs output or per-run worktree/target dir). Add a self-test proving (a) running `docs-check.sh` never writes into the caller's `CARGO_TARGET_DIR`, and (b) two concurrent `docs-check.sh` runs succeed without clobbering each other.

#### Phase 3 — `bob-cli-ul` + `bob-cli-uq` (Ranks #4–#5 · `bob-cli` · `medium`)
- **Problem:** Every `just check` run on `apollo` fails **25 tests deterministically**:
  - **`ul` (`+5`):** `apollo` runs `pandoc 3.1.3`, which rejects the `commonmark_x+alerts` reader extension (`src/native/highlights_ref/callouts.rs:555` and the note-snapshot/ref pandoc call sites). `athena` passes only because it has `pandoc 3.1.11.1`. There is no runtime capability probe for `+alerts` support.
  - **`uq`:** `src/native/highlights_ref/note_snapshot/profile.rs:1743-1748` (`tall_callouts_and_embeds_break_across_pages_with_all_text_present`) spawns `Command::new("pdftotext").expect("extract framed text")`, panicking with `ENOENT` on `apollo` (which lacks `poppler-utils`). A sibling test in the exact same file (`profile.rs:1544-1549`) already probes `pdftotext -v` and skips cleanly with a printed reason!
- **Fix & verification:** Add a cached pandoc capability check (e.g., probing `pandoc --list-extensions=commonmark_x` for `alerts`, degrading gracefully or skipping the alerts-only assertion with an explicit message when unsupported while keeping all non-alerts coverage active) and gate the `pdftotext` block in `tall_callouts_and_embeds_break_across_pages_with_all_text_present` on `pdftotext -v` (keeping the in-process `lopdf` assertions running unconditionally). Add unit tests using a fake `BOB_PANDOC_COMMAND` / missing-tool PATH stub so both paths are proved on `athena` and CI.

#### Phase 4 — `bob-cli-3w` + `bob-cli-m1` + `bob-cli-ej` + `bob-cli-rh` (Ranks #6–#9 · `bob-plugins` · `medium`)
- **Problem:** These four beads account for **63+ corroborated `bob-plugins` `npm test` failures**, turning landings red across unrelated epics:
  - **`3w` (`+36`, reopened twice; failed 5 times since `n5.5`):** `scripts/test-navigation-dependencies-stage-entry-and-view.cjs` still runs in parallel `test:unit` (`package.json:11`), not serial `test:perf` (`--test-concurrency=1`, `package.json:10`). Worse, its seam test at line 624 (`"ranker cpu clock charges cpu work, not descheduling"`) parks for 50 ms via `Atomics.wait` and asserts `< 16 ms CPU`, but on Node 20 (where `process.threadCpuUsage` is absent) it falls back to process-wide `process.cpuUsage()`, charging V8/libuv/parallel-test threads' CPU during the 50 ms sleep!
  - **`ej` (`+11`, reopened once) + `rh` (`+3`):** Literally **the exact same test node**! `ej`'s original wall-clock test was fixed deterministically in `h8.1`, and all 7 reopen hits on `ej` plus all 3+ hits on `rh` (latest Dec 14) come from `scripts/test-ledger-tools-task-link-marks-live.cjs:1176` (`"a viewport-limited build over a 1,000-line note stays fast"`), which still runs inside parallel `test:unit` (`package.json:11`) instead of serial `test:perf`!
  - **`m1` (`+13`):** `scripts/test-navigation-dependencies-stage-performance.cjs:64-89` is in `test:perf`, but still samples **cold wall-clock `process.hrtime.bigint()`** (`small = timed(200)`, `medium = timed(400)`, `large = timed(1000)`) and asserts `medium.ms < Math.max(60, small.ms * 6)`.
- **Fix & verification:**
  1. Move the `stage-entry-and-view` ranker perf tests (`3w`) and `task-link-marks-live` 1,000-line viewport perf test (`ej`/`rh`) into dedicated `*-performance.cjs` files executed under serial `npm run test:perf` (`--test-concurrency=1`), keeping functional unit tests in `test:unit`.
  2. Fix the `3w` clock-seam test so it accounts for `process.threadCpuUsage` availability (when only process-wide `process.cpuUsage` exists, run isolated in `test:perf` and verify the spin-vs-park separation without parallel-thread pollution).
  3. Convert `m1` (`test-navigation-dependencies-stage-performance.cjs`) from cold single-shot wall clock to warmed min-of-N CPU-work measurement (matching `task-wikilink-index-perf-support.cjs`), preserving its 200/400/1000 scaling regression guard.
  4. Verify full `npm test` passes under concurrent host load (e.g., 3x consecutive `npm run test:perf` + full `npm test`). Closes all four beads (`3w`, `m1`, `ej`, `rh`).

#### Phase 5 — `bob-cli-s2` (Rank #10 · `bob-cli` · `small`)
- **Problem:** `docs/reference/json-outputs.md` is at **5,999 / 6,000 words** (verified via `bob_docs.markdown.count_words`). With **+13 corroborations and 1 reopening**, it is the single most frequently tripped docs-CI gate in `bob-cli`: literally any epic adding two words to a JSON contract breaks `just docs-check`, forcing repeated 5-word emergency trims (`4a2d5944`, etc.).
- **Verified code:** Lines 38–440 of `docs/reference/json-outputs.md` are a single massive section (`## Capture and protocol helpers`, ~65% of the entire 609-line file), while lines 441–609 cover all other command groups (`Plan`, `Period notes`, `Note properties`, `Task types`, `Tasks`, `References`, `Other`).
- **Fix & verification:** Read `sase memory read docs.md` before editing. Split `## Capture and protocol helpers` into a dedicated sibling reference page (e.g., `docs/reference/capture-json.md`), register it in `mkdocs.yml` / nav and cross-link prominently from `json-outputs.md` (preserving any incoming anchor links/redirects checked by `bob-docs`). Target `< 3,500` words on both pages so neither hits the 6,000-word cap again for months. Verify `just docs-check` passes with zero broken links, anchor regressions, or budget warnings.

---

### Wave 2 — Silent User Data Loss, Vault Corruption & Hard Crashes (Phases 6–8)

#### Phase 6 — `bob-cli-xc` + `bob-cli-xd` (Ranks #11–#12 · `bob-cli` · `small`)
- **Governing Decision:** `decisions:consumption-keeps-notes-and-recorded-time` (consuming or retiring Task Links must keep authored notes and never silently discard user prose).
- **Problem:** Both live defects sit in the exact same function (`src/native/task_status_hooks/structure.rs::plan_structural_changes`) and run **unattended** via scheduled `bob task reconcile`:
  - **`xc`:** The canceled-link pass and blocked-link consumption preserve a link-only bullet only when a child *list item* survives. An indented continuation paragraph under the bullet is not a list item, so unattended reconcile deletes both the bullet and the user's paragraph.
  - **`xd`:** Completed-link deduplication deletes a childless bullet whenever all its links are completed and already appear in the destination entry — without checking `bullet.dedicated`. A prose line like `- wrote it up in [[tasks#^done]]` is silently deleted, and if it was the last child of a planned `Later` Pomodoro, the Pomodoro itself is removed too.
- **Verified code:** Manually linked in the bead store (`Same planner function (plan_structural_changes), so the fixes can collide`). Both were reproduced at `e697024a` by `bob-cli-x9.land` and remain unchanged at `edd11bf3c`.
- **Fix & verification:** Treat any nonblank indented continuation line under a consumed/canceled link bullet as an authored note in both passes (still removing when only blank lines remain); guard duplicate completed-link line removal (and audit `plan_duplicate_line_removals`) with `bullet.dedicated` so prose lines survive. Update the rule table in `docs/task-status-hooks.md`. Write failing-before unit/CLI regression tests for both cases and verify `just check` + `just docs-check`.

#### Phase 7 — `bob-cli-xa` + `bob-cli-xb` (Ranks #13–#14 · `bob-cli` + `bob-plugins` vectors · `medium`)
- **Governing Decision:** `decisions:consumption-keeps-notes-and-recorded-time`.
- **Problem:** Both defects live in `src/native/task_cancel/prune.rs` and its shared vector suite `tests/fixtures/task_cancel/vectors.json` (mirrored into `bob-plugins`):
  - **`xa`:** `prune_daily` removes a dedicated canceled-task link bullet with its entire subtree (`subtree_end: bullet.end_line`), silently deleting authored child notes during Task Card cancel, cancel-label (`bob task relate -l "duplicate of"`), and project cancel (`project_cancel/cascade.rs`). Since `bob-cli-x9.2` fixed `reconcile` to keep notes, direct cancel and reconcile now silently disagree on the exact same vault shape.
  - **`xb`:** `remove_token_and_normalize_gap` (`src/native/task_cancel/prune.rs:305-330`) executes `if left_space { prefix.trim_end() }`, trimming the space that belongs to the Markdown list marker `- `. Removing `[[tasks#^alpha]]` from `  - [[tasks#^alpha]], [[tasks#^beta]]` produces `  -, [[tasks#^beta]]`, breaking the list item so the surviving live link `[[tasks#^beta]]` stops counting toward Next / In Progress!
- **Planner note on `xa`:** In `bob-cli-x9`, the reviewer chose `direct_cancel_notes = no` strictly to avoid expanding `x9.2`'s scope into `prune_daily` + `bob-plugins`. The planner should surface a brief confirmation decision (`direct_cancel_notes = yes` default, matching `decisions:consumption-keeps-notes-and-recorded-time`); even if declined, `bob-cli-xb` lands unconditionally.
- **Fix & verification:** Reuse reconcile's non-destructive gap rule (`link_removal`) in `remove_token_and_normalize_gap` so list markers never lose their space; give `prune_daily` the keep-notes rule (including indented paragraphs per Phase 6) while keeping `task_merge/plan.rs` unchanged; sync `tests/fixtures/task_cancel/vectors.json` byte-for-byte to `bob-plugins` and update `bob-plugins` cancel callers + `docs/projects.md` / `docs/task-status-hooks.md`. Verify `just check`, `just docs-check`, `npm test`, and `bob plugins sync`.

#### Phase 8 — `bob-cli-xe` (Rank #15 · `bob-cli` · `small`)
- **Problem:** A single Work Log bullet anywhere in the vault whose italic lead contains a multi-byte UTF-8 character within its first 4 bytes (e.g. `- *the—italic lead* then prose` or an emoji) causes `bob periods brief` to **panic with exit 101** (`end byte index 4 is not a char boundary`), producing zero output for the entire period review.
- **Verified code:** `src/native/periods/brief.rs:2107-2117` (`dated_entry_text`) literally executes:
  ```rust
  if stamp.len() < 10
      || !stamp[..4].chars().all(|ch| ch.is_ascii_digit())
      || stamp[..4].parse::<i32>().is_err()
  ```
- **Fix & verification:** Validate the stamp through `parse_task_log_stamp` (`src/native/task_log_stamp.rs`, which the Rotten Log reader already uses safely), treating non-stamps as undated text; audit all other byte-index slices in `src/native/periods/brief.rs`. Add failing-before unit tests covering em-dash (`—`) and emoji in bytes 0..4. Verify `just check`.

---

### Wave 3 — 100%-Broken Gestures, Save-Race Reliability, Daily Desktop Perf & Timezone Correctness (Phases 9–12)

#### Phase 9 — `bob-cli-ye` (Rank #16 · `bob-plugins` · `small`)
- **Problem:** **Every same-note Task Split gesture in Obsidian has been 100% broken since 2026-11-25** (`0e8c70b7f`). Splitting a bullet into a task in the same note always rolls back and displays `"Split task anchor could not be resolved; the split was rolled back"`.
- **Verified code:** `sase/repos/linked/bob-plugins/plugins/bob-navigation-hotkeys/src/653-plugin-task-split.js:833-841`:
  ```js
  const stagedLines = taskSplitLines(after);
  const stagedTaskLine = Math.max(0, (plan.cursor.line || 1) - 1);
  const stagedTaskText = String(stagedLines[stagedTaskLine] || "");
  ```
  `taskSplitLines(after)` preserves each line's trailing `\n`. `navTaskSettleLineBlockId(stagedTaskText)` fails its trailing `^id` regex because of `\n`, and `navResolveSettledTaskAnchor` compares `stagedTaskText` (with `\n`) against split lines (without `\n`), always returning `null` and triggering immediate rollback.
- **Fix & verification:** Strip line ending via `taskSplitStripEnding` before computing `blockId` and passing `text` to `navResolveSettledTaskAnchor`; add a failing-before gesture test exercising `applyTaskSplitSameNote` through `applyNavSettledEditorWrite`; run `npm run build`, `npm test`, and `bob plugins sync`.

#### Phase 10 — `bob-cli-y4` (Rank #17 · `bob-cli` · `medium`)
- **Problem:** Obsidian saves notes in place by truncating the file to 0 bytes and then writing the new content (~12 ms window measured by `bob-cli-xt.11`). Any plugin-invoked `bob` command reading during that window sees an empty file and spuriously refuses the user's hotkey (`frontmatter fingerprint does not match expect`).
- **Verified code:** `src/native/saved_note.rs` (added in `2b25178d`) already solves this cleanly by retrying brief empty reads, and is wired into `bob prose`, `bob snapshots`, `note_snapshot/source_set`, and `bob props show` (`src/native/props/cli.rs:532`). However, `bob props update` (`src/native/props/cli.rs:756, 824`), `bob records` (`src/native/records/cli.rs:944, 1304, 3165`), `bob albums update`, and sibling single-note plugin-invoked commands still call raw `fs::read_to_string`.
- **Fix & verification:** Enumerate every single-note `bob` subcommand invoked by `bob-plugins` (leaving whole-vault walks untouched); route their initial note reads through `saved_note::read_to_string`, taking care that lock-held re-reads still detect real concurrent edits while avoiding unnecessary 150 ms waits on legitimately empty notes. Add regression tests simulating the truncate-then-write 30 ms gap (matching the bead's `bob props update` repro) for `props update`, `records update`, and `albums update`. Verify `just check`.

#### Phase 11 — `bob-cli-ri` + `bob-cli-p2` (Ranks #18–#19 · `bob-plugins` · `medium`)
- **Problem:** Continuous desktop performance drag and failure-mode subprocess storms inside `bob-ledger-tools`:
  - **`ri` (`+1`):** All five catalog data services register `workspace.on("file-open")` and `workspace.on("active-leaf-change")` handlers (`241ag-plugin-areas-data-service.js:328`, `241ab-plugin-projects-data-service.js:710`, `241a-plugin-notebook-data.js:855`, `241m-plugin-album-data-service.js:695`, `241j-plugin-bank-data.js:589-590`). Because inline catalog painters and cabinets subscribe for the plugin's entire lifetime, **every single note switch in Obsidian spawns 4–5 `bob` subprocesses (`areas list`, `projects list`, `notebooks list`, `albums list`, `bank`)** even between plain notes with no catalogs, competing with Reading paint budgets and causing late repaints.
  - **`p2`:** On the exact same workspace-event refresh lanes (plus `gmail list`), failed `bob` invocations have zero failure cache or exponential backoff: when `bob` is missing, upgrading, or returning an error, ordinary editing triggers **~7.4 doomed subprocess spawns/second** (755 spawns measured in 102 s).
- **Planner note:** Include one concise reviewer decision for `ri`: default to **vault-event-driven invalidation** (revalidate catalog services on relevant vault `modify`/`create`/`delete`/`rename` events + explicit refresh/mutation hooks, dropping unconditional `file-open`/`active-leaf-change` forced revalidates), paired with **bounded failure backoff** (e.g., cooldown/exponential backoff cleared on next vault edit or explicit refresh) for `p2`.
- **Fix & verification:** Remove unconditional workspace-switch forced refreshes across all five services, wire shared bounded failure backoff across the catalog/report services, add deterministic unit tests proving (a) switching between plain notes spawns 0 `bob` processes, (b) catalog-relevant vault edits still trigger refresh, and (c) failing `bob` commands back off instead of retrying on every event. Run `npm run build`, `npm test`, and `bob plugins sync`.

#### Phase 12 — `bob-cli-yn` (Rank #20 · `bob-cli` · `small`)
- **Problem:** Native `bob query` computes `date("today")`, `date("now")`, and `file.ctime` / `file.mtime` / `file.cday` in **UTC** instead of Bob-local time. Every evening after **19:00 EST** (`America/New_York`), `bob query` queries using `date("today")` silently return **tomorrow's date**, disagreeing with both Obsidian Dataview and `bob-cli`'s own `src/native/dataview/temporal.rs` (which already uses Bob-local timezone). This affects both interactive CLI use and agents running `/bob_query`.
- **Verified code:** `src/native/dataview/functions/scalar.rs:63, 67` calls `Utc::now().date_naive()` and `Utc::now().to_rfc3339_opts(...)`; `src/native/dataview/index.rs:1209` converts file timestamps via `DateTime::<Utc>::from(value)`.
- **Fix & verification:** Route `date_from_text` (`"today"`, `"now"`) and `system_datetime` / `file.cday` through the Bob-local timezone helper (honoring `BOB_NOW` and configured timezone, matching `src/native/dataview/temporal.rs`). Add failing-before tests pinned via `BOB_NOW` at `2026-12-16T20:30:00-05:00` (where UTC is already `2026-12-17`) verifying `date("today")`, `date("now")`, and `file.cday` return `2026-12-16`. Verify `just check`.

---

## 5. Planner & Lander Execution Blueprint

### Sequential Chain & Cut-Line Flexibility

```
Phase 1 (zc) ─▶ Phase 2 (wx, zw) ─▶ Phase 3 (ul, uq) ─▶ Phase 4 (3w, m1, ej, rh) ─▶ Phase 5 (s2)
   ─▶ Phase 6 (xc, xd) ─▶ Phase 7 (xa, xb) ─▶ Phase 8 (xe) ─▶ Phase 9 (ye) ─▶ Phase 10 (y4)
   ─▶ Phase 11 (ri, p2) ─▶ Phase 12 (yn)
```

- **Optional 10-phase cut line:** If the planner wants a strictly 10-phase train matching `bob-cli-x9`, cut cleanly after Phase 10 (17 beads closed) and push Phases 11–12 (`ri`/`p2`, `yn`) to the top of Round 2.
- **Reviewer decisions for the planner (at most 2, plus optional stale sweep):**
  1. `direct_cancel_notes` (`yes` recommended / `no`): Confirm Phase 7 updates `prune_daily` (`bob-cli-xa`) to keep authored child notes per `decisions:consumption-keeps-notes-and-recorded-time` (if `no`, Phase 7 fixes only `bob-cli-xb` and skips closing `xa`).
  2. `catalog_revalidate` (`vault_events` recommended / `visible_only`): Confirm how Phase 11 (`bob-cli-ri`) replaces unconditional note-switch revalidation.
  3. *(Optional)* `close_stale_beads` (`no` default, matching `bob-cli-x9` / `yes`): Whether the epic lander should also verify and close the 12 already-fixed CI/bug beads cataloged in §6.1.

### Epic Lander Verification & Bead-Closure Contract

Per the swarm goal, **phase workers do NOT close the 20 task beads**; instead:
1. Each phase worker writes a failing-before regression test, applies the smallest fix, runs the repo gate (`just check` / `just docs-check` for `bob-cli`; `npm run build && npm test && npm run docs:check && bob plugins sync` for `bob-plugins`), and records commit SHA + failing-before/passing-after evidence on its phase bead.
2. **The epic lander agent** performs full integration verification across `bob-cli` and `bob-plugins`:
   - Verifies every phase commit and confirms `just check`, `just docs-check`, `bob-plugins` `npm test` (including `test:perf`), and `npm run docs:check` are green on the combined tree.
   - Verifies `bob plugins sync` deployed bundles match repo builds for Phases 4 (if any runtime changes), 7, 9, and 11.
   - Confirms zero edits to `Cargo.toml` versions or `CHANGELOG.md` (`decisions:bob-cli-releases-ride-a-daily-train`).
   - Closes each verified task bead individually with concrete evidence:
     ```bash
     sase bead close <bead-id> --note "Verified on bob-cli <sha> / bob-plugins <sha> (phase <id>): <failing-before & passing-after summary>"
     ```
     *(Special attention: Phase 4 closes all four of `bob-cli-3w`, `bob-cli-m1`, `bob-cli-ej`, and `bob-cli-rh` — noting that `rh` is a duplicate of reopened `ej`.)*

---

## 6. Verified Exclusions & Follow-On Backlog

### 6.1 Already Fixed / Stale High-Visibility Beads (Do Not Spend Implementation Phases)

These 12 beads appear high-priority in raw `sase bead list` queries (carrying **35+ `+1`s** combined), but live verification confirms they are already resolved on HEAD:

| Bead ID | `+1` | Type | Live Verification Evidence on HEAD (`2026-12-16`) |
|---|---:|---|---|
| `bob-cli-hs` | +6 (r1) | `ci` | `tools/docs/tests/test_contracts.py` passed (`b6a96243` refreshed `README_TABLE_SHA256`; re-verified today: 10/10 pass in 0.50 s) |
| `bob-cli-tf` | +6 | `ci` | `48400385` fixed all 3 `collapsible_if` sites; lint job green on CI (`49048423670` and `49719447596`) |
| `bob-cli-fo` | +4 (r1) | `ci` | `8a9ec685` + `122c7fcf` added missing `search_smoke.yml` queries; `test_capture_token_coverage.py` passed today |
| `bob-cli-vh` | +4 | `ci` | `bob-plugins 968ebec2` fixed YAML excursion wait; ran `test-ledger-tools-property-editor-write-safety.cjs` today: **17/17 pass** |
| `bob-cli-rq` | +3 | `ci` | `bob-cli-rz.1` updated test; ran `test-ledger-tools-cabinets-chrome.cjs` today: **11/11 pass** |
| `bob-cli-s4` | +2 | `ci` | Ran `test-ledger-tools-cabinets-navigation.cjs` today: **6/6 pass** |
| `bob-cli-s7` | +1 | `ci` | `src/native/meetings/tests.rs:820` now calls `guard_now()` (`0ce0766a`); date time-bomb eliminated |
| `bob-cli-sc` | +1 (r1) | `ci` | `ba7339f2` fixed `/idle-agenda/` link target; mounted docs gate green |
| `bob-cli-x6` | +1 | `ci` | `f28ff13b` + `ac58066d9` regenerated `docs/reference/glossary.md` |
| `bob-cli-ss` | 0 | `ci` | `79633645` removed unused capture-language code; clippy lint green on master |
| `bob-cli-t0` | 0 | `ci` | `bob-mac-capture 0c099dc0` + `bob-cli 15eadfba` fixed Swift build and rustfmt; macOS CI green (`497114...`) |
| `bob-cli-vc` | 0 | `ci` | `9645fe88` relaxed page assertion to `[page, page_end]` range (`bob-cli-va.land` note #1) |

*(Additional older bug beads flagged as likely fixed by `bob-cli-x9.land` for optional re-check: `tp`, `j7`, `pu`, `l6`, `mv`. `bob-cli-np` `+3` is partly fixed — `cabinets`/`album`/`beats`/`card-foot` set short `TMPDIR`, while `bank-ui-e2e` and several sibling runners still pass `os.tmpdir()` which inherits long SASE `$TMPDIR`.)*

### 6.2 Deferred Due to Active `bob-cli-z0` Landing Tale (Top Priority for Immediate Next Round)

`bob-cli-z0` ("Universal note snapshots") is currently `in_progress` with an active landing tale modifying `src/native/snapshots/` and `bob-plugins` snapshot sheets (note #6 posted 2026-12-16 08:31 EST). These freshly filed, high-impact beads should lead **Round 2** immediately after `bob-cli-z0` closes:

- **`bob-cli-zn`** (`bug`, `medium`): Every `bob snapshots keep` and `bob snapshots list` reads and SHA-verifies **every kept file of every subject** in the store (`src/native/snapshots/history.rs:541`). Already 134/150 ms with 1 album and 236 ms with 80 versions — a ticking linear-growth latency bug.
- **`bob-cli-zo`** (`bug`, `medium`): `bob ref create` keep-first adds **+912 ms** on a 76-record album (vs 500 ms budget) because `SourceStore::vault_notes()` (`classify.rs:465`) lacks a shared `RequestScope`, causing 75 full-vault walks.
- **`bob-cli-zl`** (`bug`, `medium`) & **`bob-cli-103`** (`bug`, `medium`) & **`bob-cli-101`** (`bug`, `small`) & **`bob-cli-zz`** (`bug`, `small`) & **`bob-cli-zy`** (`bug`, `small`): Snapshot reread `_N` refusal, keep-vs-intake clock skew join mismatch, unsaved-edit diff blindness, and prose version sheet stale-answer race.

### 6.3 Strong Next-Round Candidates (Ranks #21–#32)

All verified live and bounded (`small`/`medium`), ready for Round 2 right behind the `z0` snapshot follow-ups:

1. **`bob-cli-y1`** (`+1`, `bug`, `small`, `bob-cli`): Guarded JSON envelopes refuse escaped emoji / UTF-16 surrogate pairs (`src/native/albums/update/protocol.rs:1362`) and misreport `[envelope_duplicate_key]`.
2. **`bob-cli-xm` + `bob-cli-xn`** (`bug`, `medium` each, `bob-cli` + `bob-plugins`): `bob bank check` suggests masked `••••`/comma needles that fail on import (`check_subscriptions.rs:775,916`), and Obsidian's Bank Subscription create form **never finds its candidate** (`248h-plugin-bank-subscription-linker.js:69` compares `Number(null) === line` against `.bob/bank`).
3. **`bob-cli-gz` (`+6`) + `bob-cli-gd` (`+5`) + `bob-cli-xo` (`+1`, 18% fail rate)** (`flake`, `small` each, `bob-cli`): Top 3 `bob-cli` `just check` flakes — 250 ms wall-clock assertion in `capture_pomodoros_agenda.rs:2815` (hit today), 8 unpinned `__complete` CLI test files, and `warm_task_facts` 4 ms kernel ctime tick (`tasks/index.rs:598`, failed 54/300 runs).
4. **`bob-cli-rs` (`+5`) + `bob-cli-zb`** (`feature`, `small`, `bob-plugins`) and **`bob-cli-wt` (`+2`) + `bob-cli-x4`** (`feature`, `small`, `bob-mac-capture`): Zero-headroom docs pages sitting at the exact 6,000-word cliff (`bob-ledger-tools.md` 6000, `bob-navigation-hotkeys.md` 5998, `plugin-apis.md` 9120/8000, `capture-panel.md` 6000, `keyboard.md` 6000, `refs.md` 5999).
5. **`bob-cli-xu`** (`flake`, `small`, `bob-mac-capture`): CI `Test` step 1200 s watchdog (`.github/workflows/ci.yml:72`) kills healthy 930–1110 s `swift test` runs on slow hosted runners.
6. **`bob-cli-x7`** (`bug`, `small`, `bob-cli`): Vault-note snapshots leave `> ` on fenced code lines inside quotes/callouts (`obsidian.rs:1410`), corrupting both PDFs and `bob ref code` copy payloads.
7. **`bob-cli-yk` + `bob-cli-yl`** (`bug`, `small`/`medium`, `bob-cli` + `bob-plugins`): Cycler Done on unclosed `[cancelled::` drops `[completion::]` + authored text (`022-task-close-fields-twin.js:38`), and Cancelling a Done task leaves stale `[completion::]` beside `[cancelled::]`.
8. **`bob-cli-o7` + `bob-cli-o8`** (`bug`, `small` each, `bob-plugins`): Copy/command chips on nested list bullets never render in Live Preview (`050-live-preview.js:137`), and `copyChipSerialize` picks fences that indented ```` ``` ```` lines close early.
9. **`bob-cli-xz`** (`bug`, `medium`, `bob-cli`): Single-record `bob records update` emits `inverse_ops` that `bob` refuses on empty strings or legacy choice values, breaking Record Card / Beats Undo.
10. **`bob-cli-ym` + `bob-cli-yo`** (`bug`, `medium` each, `bob-cli`): Native `bob query` rejects unquoted Dataview `date(...)`/`dur(...)` literals and emits a spurious file-link `id` column in `TABLE WITHOUT ID ... FLATTEN` JSON rows.
11. **`bob-cli-pg` (`+4`) + duplicate `bob-cli-z7` + `bob-cli-vi` (`+4`) + `bob-cli-rf` (`+4`)** (`flake`, `small`): Next tier of `bob-plugins`/`install_ui` timing flakes (`z7` should be deduplicated into `pg`).
12. **`bob-cli-ut`** (`bug`, `small`, `bob-cli`), **`bob-cli-yg`** (`bug`, `small`, `bob-cli`), **`bob-cli-z2`/`z3`/`xg`/`xh`/`xj`** (`bob-cli` capture editor/strict parity), **`bob-cli-z5`** (`xsmall`, `render.rs:3583` `front.clone()` warning), **`bob-cli-x1`** (`small`, `SASE_AGENT_ID` deploy provenance).

### 6.4 Dedicated Epics / `large` Investigations Excluded from Sequential Cleanup

These are genuinely important, but too open-ended or profiling-heavy for a single-phase sequential cleanup train:
- **`bob-cli-xp`** (`flake`, `large`): Release train's full Ubuntu CI job intermittently hangs to the 45-minute limit with no retained log (`BlobNotFound`) — requires iterative `ci/full/**` branch instrumentation.
- **`bob-cli-fz`** (`+12`, `flake`, `large`): Headless Chromium intermittently hangs on `apollo` and orphans browsers without CDP timeouts — needs cross-harness CDP lifecycle redesign.
- **`bob-cli-tg`** (`+3`, `feature`, `large`): Warm read-only `bob capture-session --stdio` for Mac Capture keystroke lanes.
- **`bob-cli-sv` / `bob-cli-gi`** (`bug`, `large`): Reading-view `LINKS`/`BLOCKS` chips and ledger marks broken in real Obsidian.
- **`bob-cli-wo`** (`bug`, `large`): `bob ref create` dry run taking ~95 s on a 600-page local PDF.
- **`bob-cli-u9` (`+1`) / `bob-cli-ne` (`+1`)** (`feature`, `large`): Mac `bob tick` no-change refs full scan & per-PDF unchanged-skip cache.
- **`bob-cli-zp`** (`bug`, `large`): Snapshot sheet 420–640 ms vs 300 ms budget on 76-record album (re-measure after `zn`/`zo` land).
- **Real-Obsidian e2e baseline failures (`bob-cli-m6` `+3`, `m7` `+3`, `nq` `+2`, `nr` `+1`, `ns` `+1`, `qr` `+1`, `s5`, `t7`–`tc`, `tw`, `tx`)**: Multi-day interactive Electron/Obsidian e2e stabilization campaign (start by fixing `bob-cli-ox` `+1` Settings-window focus trap + remaining `bob-cli-np` `+3` `TMPDIR` runners first!).

### 6.5 Out-of-Repo / Host-Local / Live-Vault / Snoozed Beads Excluded

- **`sase` upstream repository (not `bob-cli`):** `bob-cli-cv` (`+1`), `bob-cli-jn` (`+2`), `bob-cli-36` (`+3`, orphan skill on `apollo`), `bob-cli-gy`, `bob-cli-jl`, `bob-cli-jm`, `bob-cli-sj`, `bob-cli-vd`, `bob-cli-ve`, `bob-cli-y` (`+1`), `bob-cli-uz`.
- **Host / `chezmoi` configuration (not `bob-cli`):** `bob-cli-ew` (`+3`), `bob-cli-wv` (`+1`), `bob-cli-ax`, `bob-cli-ie`.
- **Live `~/bob` vault manual data/gitignore edits:** `bob-cli-cd` (`+5`, reopened), `bob-cli-kz` (`+1`), `bob-cli-ip`.
- **Intentionally `snoozed` beads (15):** `6q`, `aa`, `ah`, `cp`, `e3`, `i8`, `jd`, `ku`, `kv`, `lf`, `nc`, `ny`, `qd`, `si`, `zi` (all explicitly deferred to soak/trial wake dates).
