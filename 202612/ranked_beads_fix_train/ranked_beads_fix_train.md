# Ranked task beads for one sequential fix train (consolidated)

> **Research query:** Which sase task beads in bob-cli are the highest-impact ones to
> fix, and in what order should they be worked? Rank them for one epic whose phases are
> worked sequentially, with the epic lander verifying the fixes and closing the task
> beads, and judge how many beads to address and close this round.

![Infographic of the proposed bob-cli fix train: one epic with 10 sequential phases and 18 task beads, grouped into making the checks trustworthy, protecting notes and task history, and phases to trim first, ending with the lander verifying before closing](ranked_beads_fix_train_infographic.png)

## Bottom line

**Verdict: build.** Create **one epic with
[10 strictly sequential phases](#ranked-work-list) closing 18 task beads**, plus a
[lander checklist](#lander-contract) that closes roughly a dozen more verified-stale
beads with re-check evidence. Every phase depends on its predecessor; one implementation
phase runs at a time; the **epic lander alone** verifies the integrated fixes and closes
the original task beads. The plan should follow the shape of closed epic `bob-cli-x9`
(ten sequential small/medium phases, landed cleanly on 2026-12-13); 10 phases is inside
that proven envelope.

Four of five researchers converged on the same core: a **silent data-loss cluster in the
daily ledger** (`xa`/`xb`/`xc`/`xd`), a **hard panic in `bob periods brief`** (`xe`), a
**100%-broken Obsidian gesture** (`ye`), and **close-writer field loss** (`yk`/`yl`).
Two researchers independently verified the **false-green `just check` poisoning**
(`wx`/`zw`) and the **deterministic-on-seed proptest failure** (`zc`) that would
undermine the train's own verification if left for later. The remaining phases pay down
the **recurring agent tax**: the 6,000-word docs cliff (`s2`, 13 +1s) and the
most-corroborated test flakes (`3w` +36, `m1` +13, plus bob-cli test-isolation nodes).

## Ranked work list

Phase order = work order.

| Phase | Bead(s) | Type · size | Repo(s) | Defect (verified) |
| --- | --- | --- | --- | --- |
| 1 | `bob-cli-wx` (+2), `bob-cli-zw` | bug · S, flake · S | bob-plugins | `scripts/docs-check.sh` builds its bob-cli cache clone into the **caller's `CARGO_TARGET_DIR`**, so a later `just check`/`docs-gen` silently runs master code (two reproductions, one false-green `just check`); concurrent runs also race on the shared cache `target/docs` tree. Give the managed clone an isolated per-run target dir and lock/isolate docs output. |
| 2 | `bob-cli-zc` (+1) | ci · M | bob-cli | `albums::prose_rules::an_accepted_write_breaks_nothing` fails deterministically on **two saved seeds** (`b HostRequired`, `d HostInvalid`); neither regression file is committed (verified: no `proptest-regressions/native/albums/`). Replay both seeds, root-cause property-vs-`ProseRules::check`, fix, commit the seeds. |
| 3 | `bob-cli-xd`, `bob-cli-xc` | bug · S, S | bob-cli | Unattended `bob task reconcile` (cron `bob tick` every 5 min) **deletes authored text**: a prose line whose completed link is a duplicate (`plan_duplicate_line_removals` never checks `bullet.dedicated`; can also delete a second live link and the emptied Pomodoro), and any indented continuation paragraph under a canceled/blocked link (only child *list items* count as notes). Both reproduced by two researchers in scratch vaults. `src/native/task_status_hooks/structure.rs`. |
| 4 | `bob-cli-xb`, `bob-cli-xa` | bug · S, M | bob-cli + bob-plugins vectors | Direct cancel: `remove_token_and_normalize_gap` (`task_cancel/prune.rs:305`) trims into the list marker, turning `- [[a]], [[b]]` into `-, [[b]]` so the survivor stops counting toward Next; and `prune_daily` deletes the link bullet **with its whole authored subtree** (Task Card cancel, cancel labels, project cascade), disagreeing with reconcile and `decisions:consumption-keeps-notes-and-recorded-time`. `xa` needs reviewer confirmation ([Q1](#open-questions-with-recommended-defaults)); `xb` lands unconditionally. Sync `tests/fixtures/task_cancel/vectors.json` byte-for-byte to bob-plugins and pass `keepNotes`+display text at the JS cancel sites. |
| 5 | `bob-cli-xe` | bug · S | bob-cli | `bob periods brief` panics (exit 101, `byte index 4 is not a char boundary`) on any Work Log italic lead with a multi-byte char in its first 4 bytes (`periods/brief.rs::dated_entry_text` slices `stamp[..4]`). Validate via `parse_task_log_stamp` as the Rotten Log reader already does; audit sibling byte slices. |
| 6 | `bob-cli-ye` | bug · S | bob-plugins | **Every same-note Task Split rolls back** since 2026-11-25: `applyTaskSplitSameNote` (`653-plugin-task-split.js:833-841`) keeps the staged line's trailing `\n`, so the anchor never resolves. Reproduced through the harness by two researchers (cdx narrowed: a file with no final newline happens to work). Fix with the existing `taskSplitStripEnding`; add a full-gesture test through a settled write; confirm once in live Obsidian. |
| 7 | `bob-cli-yk`, `bob-cli-yl` | bug · S, M | bob-plugins + bob-cli | Close-field twins (`022-task-close-fields-twin.js`, nav `016` copy, Rust `task_close_fields`): Done on an unclosed `[cancelled:: oops` strips through the next `]`, silently dropping the new completion date, authored text, and even a following field (reproduced via cycler harness); and a Cancelled close leaves a stale `[completion::]` that Tasks/Dataview still read as a done date (`yl`, reviewer [Q2](#open-questions-with-recommended-defaults)). Update both twins, the vectors, and Rust together. |
| 8 | `bob-cli-s2` (+13, ↺1) | ci · S | bob-cli docs | `docs/reference/json-outputs.md` measured at **5999/6000 words** today; the cap is a hard `just docs-check` error, so every JSON-contract addition starts with an emergency trim, and yz.3 left two capture contracts undocumented. Split the capture/protocol family (~65% of the page) to its own reference page, keep/update anchors, restore ≥300 words of headroom per page, then add the two missing contracts. Read `sase memory read docs.md` first. |
| 9 | `bob-cli-3w` (+36, ↺2), `bob-cli-m1` (+13) | flake · S, S | bob-plugins | The two most-corroborated gates in the project. `3w`: the ranker CPU seam test charges a 50 ms `Atomics.wait` park via process-wide `process.cpuUsage()` when `process.threadCpuUsage` is absent — make it thread-CPU-aware (skip or assert `parkedCpu < spinCpu` on the fallback) and run perf nodes in the serial stage. `m1`: replace cold single-shot `hrtime` samples with warmed best-of-N, keeping the 200/400/1000 growth assertion. **No blind budget raises**: an injected 3× slowdown must still fail. Opportunistically covers `ej`/`rh` if the same helper fixes their viewport node. |
| 10 | `bob-cli-s6` (+3), `bob-cli-u1` (+1), `bob-cli-xo` (+1), `bob-cli-gd` (+5) | flake · L,L,S,S | bob-cli | Test-only isolation: six `highlights_ref` modules share pid-only temp dirs (parallel tests delete each other's `results.json`); callouts' pid+nanos variant collides too; `warm_task_facts` depends on ctime moving within a 4 ms kernel tick; unpinned `__complete` CLI tests run on the 150 ms production deadline. Route through unique temp dirs / `bob_completion_command()`; change size-or-mtime instead of ctime. **Rebase on z0's latest master** — z0's landing touches `highlights_ref`/snapshots. |

### Cut line

Cut from the bottom: phase 10 first, then 9, then 8. Phases 1–7 are the
irreducible core (gate integrity + data loss + panic + broken gesture + close-writer
loss). **First substitutes** if a phase falls out: `bob-cli-rs` (+5, nav-hotkeys docs
page measured 5991/6000 today) and the remaining flakes (`gz`, `hr`, `rf`, `vi`,
`pg`+dup `z7`).

## Resolved disagreements between the reports

1. **"Master CI is red" (mus) is stale.** mus ranked `tf`, `hs`, `fo` (and `ul`) as
   phase 1–4 blockers. I verified today at `edd11bf3c`: fix commits `48400385c` (tf
   clippy), `8a9ec685e`+`122c7fcf9` (fo), `b6a962435` (hs), `f28ff13b1` (x6) are all on
   master; the latest completed master CI run (49719447596) succeeded, today's release
   train shipped, and `pytest tools/docs/tests/test_capture_token_coverage.py
   test_contracts.py` passes 10/10 in 0.5 s. These beads get **lander stale-closes, not
   phases** (gem verified twelve of them individually; see the
   [lander checklist](#lander-contract)).
2. **`bob-cli-ul` (pandoc 3.1.3) liveness is disputed.** mus/gem say every apollo
   `just check` fails 24–25 tests; cld says a newer pandoc on PATH now hides it on both
   hosts; cdx confirmed athena's pandoc 3.1.11.1 cannot establish either way. The code
   still has no version probe, so the defect is real but possibly dormant. **Defer to
   round 2 behind an apollo re-check** rather than spend a phase on it blind. Same for
   its sibling `uq` (missing `pdftotext` panic).
3. **`ej` vs `rh`.** gem calls them the exact same failing test node; the bead store
   shows `ej`'s reopen evidence does point at the viewport node `rh` tracks, but `rh` is
   sized **large**, records a *post-mitigation* recurrence (epic `f5` already added CPU
   warm-up/best-of sampling), and says the cause is not established. Do **not** give
   them a phase. If phase 9's shared-helper work makes that node deterministic, the
   lander may close them with evidence; otherwise they stay open.
4. **Flake scope.** cld proposed 12 flake beads across 5 phases; cdx/grk proposed zero.
   Middle ground: two flake phases — the two most-corroborated bob-plugins gates
   (`3w`, `m1`) and the test-only bob-cli isolation set (`s6`, `u1`, `xo`, `gd`) — and
   push the rest (`gz`, `hr`, `rf`, `vi`, `pg`+dup `z7`) to round 2.
5. **Order: gate integrity vs data loss first.** cdx opened with data loss; cld/gem
   opened with gate integrity. Gate integrity wins: `wx` means a later phase's green
   `just check` can silently test master instead of the phase's code, and `zc` randomly
   reddens `just check` (two independent seeds in 24 h). Both are small and protect
   every subsequent phase. Until phase 1 lands, any phase that runs bob-plugins
   `docs:check` must `touch` an edited bob-cli source before its final `just check`.

[The checks-first diagram](#figure-checks-first) traces each risk to its proposed phase:
a docs check that can make `just check` run master code, and a prose test failing on
two saved seeds.

<div id="figure-checks-first">

```mermaid
---
title: "Why repair the checks before tackling data loss?"
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  DOC["`**Plugin docs check**<br/>Builds cached bob-cli in<br/>the caller’s target directory`"]
  TEST["`**Prose property test**<br/>Two saved seeds<br/>reproduce a failure`"]
  PASS["`**Misleading pass**<br/>just check may test master<br/>instead of local changes`"]
  FAIL["`**Intermittent failure**<br/>The seed can determine<br/>whether just check fails`"]
  TEMP["`**Interim step**<br/>Touch edited bob-cli source<br/>before the final just check`"]
  ONE["`**Proposed phase 1**<br/>Isolate each build and<br/>protect docs output`"]
  TWO["`**Proposed phase 2**<br/>Replay both seeds, fix the<br/>cause and commit the seeds`"]
  DOC -->|"can cause"| PASS
  TEST -->|"can cause"| FAIL
  PASS -->|"until phase 1 lands"| TEMP
  PASS -.->|"proposed fix"| ONE
  FAIL -.->|"proposed fix"| TWO
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class DOC,TEST,TEMP focus
  class PASS,FAIL risk
  class ONE,TWO outcome
  class ONE,TWO proposed
```

_The proposal tackles misleading passes and seed-dependent failures first so later phases can trust their checks._

</div>

## Epic shape and ground rules

- **Phases run strictly one after another** with explicit dependencies; phase bead
  descriptions start with their slug prefix (for example `wx-docs-check-isolation: `).
- **Phase workers** write the failing-before regression first, apply the smallest fix
  meeting the existing contract, run the repo gates (`just check` + `just docs-check`
  for bob-cli; `npm run build:check`, `npm test`, `npm run docs:check`, and
  `bob plugins sync` after `src/` changes for bob-plugins), and record SHAs plus
  before/after evidence **on their phase bead**. They create no task beads; discovered
  work becomes `PROPOSED FOLLOW-UP:` notes.
- **Release train:** never edit `Cargo.toml` versions or `CHANGELOG.md`
  (`decisions:bob-cli-releases-ride-a-daily-train`, `decisions:release-bumps-merge-back`).
  No phase changes a CLI/JSON contract shape; phase 8 moves documentation and phase 3's
  JSON stays additive at most. Mark any unavoidable contract break with `!`.
- **Cross-repo:** phases 1, 4, 6, 7, 9 touch bob-plugins — edit the linked repo (open
  via `/sase_repo`), run the focused harnesses
  (`test-navigation-task-cancel-vectors.cjs`, `test-task-close-fields-twin.cjs`,
  `test-navigation-task-split-gesture.cjs`), and deploy with `bob plugins sync`,
  verifying deployed bytes. No phase touches bob-mac-capture (its pushes need the
  exact-SHA macOS CI watch).
- **Active-epic safety:** `bob-cli-z0` (universal note snapshots) is still landing. The
  twelve fresh snapshot follow-up beads (`zn`, `zo`, `zp`, `zl`, `101`–`103`,
  `zk`–`zz`) are **excluded** so this train does not race z0; phase 10 rebases on z0's
  master before touching `highlights_ref` tests. `w6`, `qq`, `ms`, `9k` and the other
  13 in-progress plans do not overlap this scope.
- **Capture-adjacent edits** (phase 4's shared caller in `capture/project_deps.rs`)
  must state lane cost per `decisions:capture-keystrokes-have-latency-budgets`.
- Line numbers in all five reports cite the evidence SHAs listed under
  [method and provenance](#method-and-provenance) and will drift; **each phase
  worker re-reads its bead(s) first** (`sase bead read <id> -r`).

### Governing decisions to cite in the plan

`decisions:consumption-keeps-notes-and-recorded-time` (phases 3–4),
`decisions:task-block-anatomy` (3–4), `decisions:project-cancel-takes-its-work` (4),
`decisions:task-log-entries-are-stamped-at-write` (5),
`decisions:task-lines-carry-birth-and-close-minutes` (7),
`decisions:bob-cli-releases-ride-a-daily-train` + `decisions:release-bumps-merge-back`
(all), `decisions:capture-keystrokes-have-latency-budgets` (4).

## Lander contract

1. **Per fix bead:** tie a failing baseline on the parent SHA to the fix commit, the
   passing command, and resulting bytes/editor state; run combined cancellation +
   blocked-consumption + completed-duplicate cases in one day file; compare dry-run
   predictions to writes; run reconcile twice and require stable bytes, truthful
   receipts, preserved recorded time, and no duplicate live identities. Close each
   verified task bead individually:
   `sase bead close <id> --note "Verified on bob-cli <sha> / bob-plugins <sha>: <failing-before and passing-after>"`.
   Leave declined, partial, or unverified work open with a note on what is missing.
   Close phase beads as phases finish; close the epic last. Never sweep.
2. **Integrated gates:** `just check` and `just docs-check` on the combined tree; full
   `npm test` (including the serial perf stage) three consecutive times on a loaded
   host for the flake phases; `bob plugins sync` parity for phases 1, 4, 6, 7, 9; a
   real-Obsidian confirmation of the Task Split gesture.
3. **Stale-close checklist** (pending reviewer
   [Q5](#open-questions-with-recommended-defaults)): gem re-verified twelve
   high-visibility beads as already fixed on HEAD, and cld/my own checks confirmed the
   cheap ones today — `hs`, `tf`, `fo`, `vh`, `rq`, `s4`, `s7`, `sc`, `x6`, `ss`, `t0`,
   `vc`. Each close must rerun the listed re-check on the landing SHA (each is under a
   minute; commands are in the gem report §6.1 and cld's stale-close table) and quote it
   in the close note. Also close `bob-cli-z7` as a duplicate of `bob-cli-pg` (same
   taskLinks timing node, filed 12-16). The x9 lander's "looks fixed" list (`tp`, `mv`,
   `ss`, `t0`, `rq`, `l6`, `pu`, `j7`) may be closed where the re-check is cheap and
   passes, but must not block the landing.
4. **`ej`/`rh`:** close only if phase 9's helper demonstrably fixes the viewport node
   (three loaded full-suite runs green plus an injected-slowdown failure); otherwise
   leave open — `rh` is a post-mitigation recurrence with no established cause.

[The closure-evidence diagram](#figure-closure-evidence) separates the three paths to a
close: fixes tied to failing baselines, approved stale candidates rechecked on the
landing commit, and loaded-suite proof for `ej`/`rh`.

<div id="figure-closure-evidence">

```mermaid
---
title: "When may the epic lander close a task bead?"
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 13
    wrappingWidth: 260
---
flowchart TD
  FIX["`**Planned fix**<br/>Worker shows failure<br/>on the parent commit`"]
  STALE["`**12 stale candidates**<br/>Reviewer approval<br/>required`"]
  VIEW["`**Viewport pair**<br/>Phase 9 helper must<br/>fix the viewport test`"]
  VERIFY["`**Integrated checks**<br/>Tie fix commit to passing<br/>command and result`"]
  RERUN["`**Landing commit**<br/>Rerun the check and<br/>quote the passing result`"]
  LOAD["`**Full suite under load**<br/>Pass three times in a row<br/>and fail on a 3× slowdown`"]
  Q{{"`**Proof complete<br/>for this bead?**`"}}
  CLOSE["`**Eligible to close**<br/>Cite evidence for<br/>this bead individually`"]
  OPEN["`**Leave open**<br/>Note what is missing`"]
  FIX -.->|"lander verifies"| VERIFY
  STALE -.->|"if approved"| RERUN
  VIEW -.->|"require both results"| LOAD
  VERIFY -.->|"planned fix"| Q
  RERUN -.->|"stale candidate"| Q
  LOAD -.->|"ej or rh"| Q
  Q -.->|"Yes"| CLOSE
  Q -.->|"No or declined"| OPEN
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FIX,STALE,VIEW,VERIFY,RERUN,LOAD focus
  class Q,OPEN decision
  class CLOSE outcome
  class FIX,STALE,VIEW,VERIFY,RERUN,LOAD,Q,CLOSE,OPEN proposed
```

_Under the proposal, the lander applies one evidence rule per bead and records what is missing for declined or unverified work._

</div>

## Open questions with recommended defaults

1. **`direct_cancel_notes`** — extend keep-notes to Task Card cancel, cancel labels,
   and the project-cancel cascade (`xa`)? **Default: yes.** Since `c137627bd` reconcile
   keeps notes, direct cancel is the last writer that deletes them, contrary to the
   accepted consumption decision; x9's `no` was a ten-bead budget cut, not a standing
   decision. If no: phase 4 shrinks to `xb`, and `xa` stays open as documented behavior.
2. **`cancel_clears_completion`** (`yl`) — a Cancelled close strips `[completion::]` in
   Rust and both JS twins (and Done over `[cancelled::]` clears the cancelled field in
   both engines)? **Default: yes.** If no: phase 7 shrinks to `yk`.
3. **`xc` rule** — any nonblank indented continuation line the pass would delete counts
   as an authored note (blank-only subtrees still removed)? **Default: yes.**
4. **`xd` mixed line** — strike the duplicate link in place, preserving the sentence,
   unrelated links, and children (vs deleting or moving the line)? **Default: strike in
   place**; delete whole lines only for truly dedicated link-only rows. Keep
   `removed_duplicate_lines` truthful for actual deletions; report preserved edits
   additively if needed. This revises the documented rule in
   `docs/task-status-hooks.md:141–161`; update docs, JSON example, and the
   contradictory full-line tests together.
5. **`close_stale_beads`** — may the lander close the twelve verified-stale beads with
   re-check evidence? **Default: yes** (x9 chose `no`, and three of five researchers
   burned effort re-litigating them this round; evidence-backed closes stop that tax).
6. **Perf-gate policy** (phases 9–10) — one shared policy in the perf helpers:
   warm-up + best-of-N CPU measurement, serial stage for perf nodes, and at most one
   calibration-scaled retry capped at 2×, with raw samples and host load in the failure
   message. **Default: adopt it**; an injected 3× slowdown must still fail every gate.

[The reconcile-text diagram](#figure-reconcile-text) splits the two proposed phase 3
defaults into branches: mixed lines versus dedicated duplicate rows, and nonblank
indented text under canceled or blocked links versus blank-only subtrees.

<div id="figure-reconcile-text">

```mermaid
---
title: "Proposed rules for preserving daily notes"
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart LR
  subgraph DUP["Duplicate completed link"]
    direction TB
    A{{"`**Dedicated link-only row?**`"}}
    KEEP["`**Strike only the link**<br/>Keep prose, other links<br/>and children`"]
    DELETE["`**Delete the row**<br/>Count the actual deletion`"]
    A -.->|"No"| KEEP
    A -.->|"Yes"| DELETE
  end
  subgraph NOTES["Text under a canceled or blocked link"]
    direction TB
    B{{"`**Any nonblank<br/>indented text?**`"}}
    SAVE["`**Keep the text**<br/>Count it as a note`"]
    PRUNE["`**Remove the subtree**<br/>It contains only blanks`"]
    B -.->|"Yes"| SAVE
    B -.->|"No, blank only"| PRUNE
  end
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class A,B decision
  class KEEP,SAVE outcome
  class DELETE,PRUNE muted
  class A,B,KEEP,DELETE,SAVE,PRUNE proposed
  style DUP fill:none,stroke:#6B7280
  style NOTES fill:none,stroke:#6B7280
```

_The proposed rules preserve mixed lines and nonblank continuations while allowing deletion of dedicated duplicate rows and blank-only subtrees._

</div>

## Explicitly out of scope this round

The round-2 queue, in rough priority:

- **z0 snapshot follow-ups** (`zn`, `zo`, `zl`, `103`, `101`, `zz`, `zy`, `zp`…): lead
  the next round the moment z0 closes; gem verified the latency numbers.
- **`ul` + `uq`** (apollo pandoc/pdftotext): re-check on apollo first; the probe-based
  fix is well specified in the gem/mus reports if still live.
- **Remaining flakes:** `gz`, `hr`, `rf` (bob-cli wall-clock), `vi`, `pg` (+`z7` dup)
  via the phase-9 shared policy; `fz` (+12, Chromium hangs) needs its own epic.
- **Product bugs:** `y4` (Obsidian save-gap race; route plugin-invoked single-note
  commands through the existing `saved_note` helper — well scoped by gem/mus),
  `ri`/`p2` (4–5 `bob` subprocess spawns per note switch and a 7.4 spawns/s failure
  storm), `yn` (`bob query` UTC-vs-local dates), `xm`/`xn` (bank check/create),
  `xf` (brief keep counts, needs Bryan's intent), `xz`/`y0` (Undo), `y1` (escaped
  emoji), `xg`/`xh`/`xj` (capture parity leftovers), `o7`/`o8`, `ym`/`yo`.
- **Docs headroom siblings:** `rs` (first substitute), `wt`/`x4` (Mac pages at
  6000/6000, need the macOS CI watch), `zb`, plus capped pages with no bead
  (follow-up material, not this epic's scope).
- **Large investigations:** `xp` (release-train Ubuntu hang — instrumented `ci/full/**`
  branch), `jg`/`tg` (capture-related 5–11× over Mac p95 budget — own profiling epic),
  `wo`, `sv`/`gi`, the real-Obsidian e2e campaign.
- **Host/vault ops, not repo code:** `cd` (vault git tracks `bob-emoji`; needs a gated
  three-host untrack), `ew` (Mac hostname), `36` (orphaned skill on apollo), `gy`,
  `jj`, and the sase-upstream beads (`cv`, `jn`, …).
- **Features and memory beads** (212 + 39 ready): out of scope for a fix train.

## Method and provenance

**Date:** 2026-12-16 · **Lead researcher:** research.61 (consolidating cdx, cld, grk,
mus, gem plus own verification)
**Evidence SHAs:** bob-cli `edd11bf3c`, bob-plugins `6f216e074`, bob-mac-capture
`5248f317`, installed `bob 0.9.1+34.g36c7ed8`

- Inventory (consistent across researchers): 892 task beads; 483–484 ready/open
  (152–153 bug, 212 feature, 40 ci, 39 flake, 39 memory, 1 untyped), 15 snoozed; 16
  in-progress plans; all ten x9 beads closed.
- My own verification today: fix-commit presence and master CI status (`gh run list`),
  `tools/docs` pytest gates (10/10 in 0.5 s), `bob_docs.markdown.count_words`
  (json-outputs 5999, capture-syntax 6000, configuration 6000), absence of committed
  `prose_rules` proptest seeds, audited reads of `zc`, `wx`, `ej`, `rh`, `yl`, and
  liveness/status of all 18 recommended beads (all ready/unowned).
- Per-researcher strengths, for phase workers who want the deep vectors: **cdx** has
  the richest reproduction shapes and fixture guidance for phases 3–7 (including the
  live-link control where a second task's link disappears, and CRLF/no-final-newline
  edge cases); **cld** has the cron-exposure trace, docs word counts, and stale-close
  commands; **grk** has the per-bead code citations and the x9 lineage; **gem** has the
  stale-bead verification table (§6.1), the `wx`/`zw` and `zc` detail, and the round-2
  candidates (`ri`/`p2`, `yn`, `y4`); **mus** has the `ul` remediation sketch — its
  top-of-list CI claims are superseded by the
  [verification above](#resolved-disagreements-between-the-reports).
