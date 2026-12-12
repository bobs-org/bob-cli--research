# Ten verified bug task beads for one sequential fix epic

> **Research query:** Which of this project's task beads correspond to real bugs? Review them and produce a ranked list of at most 10 task beads that should be fixed by the epic the planner agent creates, which should run each phase in sequence (i.e. one after the other).

![Infographic titled Ten Verified Bugs, verdict build: 798 task beads reviewed, 108 ready bug beads, and 10 selected fixes listed in phase order from x3 to qs, with execution safeguards and the beads to exclude or substitute](task_bead_bug_fix_epic_infographic.png)

## Bottom line

**Verdict: build.** Create the epic. Ten `ready` bug beads [below](#ranked-list) are
confirmed real — most by two or more independent researchers, every
[disputed call re-verified by the lead](#disagreements-resolved-by-the-lead) — and each
fits one bounded sequential phase.

Run the ten phases strictly one after another in the rank order below, with an explicit
dependency from every phase to its immediate predecessor (do not rely on numbering or
prose to prevent concurrent execution).

All ten were `status: ready` with `task_type: bug` (x3 is typed `ci`-shaped but is a
true failure, see [rank 1](#phase-1-turns-master-green)) when re-read on 2026-12-12;
[re-check status and ownership](#risks-and-ground-rules-for-the-planner) before creating
phase beads.

## Ranked list

Rank order = phase order.

| Rank | Bead | Size | Defect | Confirmation |
| ---- | ------------- | --------- | ------------------------------------ | ------------------------------ |
| [1](#phase-1-turns-master-green) | `bob-cli-x3` | S | Three stale book-birth tests keep master CI and the daily release train red | cld; lead re-verified CI logs and commit order at HEAD |
| [2](#phase-2-makes-reconcile-keep-authored-notes) | `bob-cli-v8` | M | `bob task reconcile` silently deletes authored notes under a canceled task's link bullet | all four; two scratch repros; lead re-verified code at HEAD |
| [3](#phase-3-bounds-rotten-log-walks-and-picks-the-newest-reason) | `bob-cli-rx` | S | `bob periods brief` Rotten Log walkers cross sibling logs: wrong keep counts and oldest reason reported as latest | cdx + cld repros; grk source; 77/133 live Rotten Logs exposed |
| [4](#phase-4-treats-a-lone-notebook-as-an-incomplete-note) | `bob-cli-ws` | M | Lone `@notebook` header falsely errors `notebook_holds_no_tasks` on a benign accepted route | all four; three independent live repros |
| [5](#phase-5-completes-task-list-child-lines) | `bob-cli-pe` | M | Task-list child lines get no `&`/`*`/`~`/`@` completion and no parse needs, though execution accepts the finished form | cdx, grk, cld live repros |
| [6](#phase-6-keeps-healthy-gmail-rows-when-one-thread-fails) | `bob-cli-ic` | S | One unreadable saved thread fails the entire `bob gmail list -r` listing | cdx fake-transport repro; cld repro; grk source |
| [7](#phase-7-makes-the-log-recall-clock-and-cache-honest) | `bob-cli-ua` | M | Log Recall uses the host clock, ignores `BOB_NO_CACHE`, and caches day-clamped facts keyed only by mtime/size | cdx executed repro; mus code confirmation |
| [8](#phase-8-preserves-the-actual-overwrite-render-input) | `bob-cli-u7` | S | Ref overwrite preserves pre-asset-preparation Markdown as the stored write-once source | cdx source dataflow proof; cld confirms cause |
| [9](#phase-9-stabilizes-subscription-needles) | `bob-cli-vx` | M | Bank subscription suggestions embed per-payment IDs, so each monthly charge gets its own suggestion and pasted records miss later charges | cld live repro (4 charges → 4 suggestions); mus code confirmation |
| [10](#phase-10-restores-the-today-mark-in-reading-view) | `bob-cli-qs` | L (rescope to M) | Today 🍅 never attaches to tasks in real-Obsidian Reading view | cld real-Obsidian repro with localized cause; grk + mus corroborate the defect |

If the epic must shrink, cut from the bottom. Substitutes, in order, are listed under
[Near misses](#near-misses).

## Risks and ground rules for the planner

- **Sequencing.** One active implementation phase at a time; each phase carries an
  explicit dependency on its predecessor; each phase writes its failing regression
  first, then the smallest fix satisfying the existing contract, then the repo gates
  (`just check` for bob-cli).
- **Release train.** Never edit `Cargo.toml` versions or `CHANGELOG.md`; mark any real
  CLI/JSON contract break with `!` (`decisions:bob-cli-releases-ride-a-daily-train`).
  Prefer additive JSON changes.
- **Cross-repo.** Phase 10 lives in bob-plugins (edit the linked repo, rebuild, deploy
  via `bob plugins sync`, verify in real Obsidian). Any capture-JSON shape change in
  phases 4-5 requires a matching bob-mac-capture change watched to green on the
  exact-SHA macOS run.
- **Active epics.** Fifteen plans are in progress. Overlaps to name in the plan:
  `bob-cli-87`/`bob-cli-d2` (ref create; phases 1 and 8), `bob-cli-3j` and `bob-cli-w6`
  (capture-adjacent; phases 4-5).
- **Freshness.** Line numbers cite bob-cli `9ce4b7f3`-`f28ff13b`, bob-plugins
  `27ad994a`, bob-mac-capture `b2e9b35e`; they will drift. Re-read each bead and confirm
  it is still `ready` and unowned before creating its phase.
- **Closure discipline.** Reference the existing bead IDs in the epic; do not file
  duplicates and do not close any bead from this research alone — closure evidence is
  the failing-before/passing-after regression on the implemented SHA plus the phase's
  behavioral acceptance.

## Phase details

### Phase 1 turns master green

**`bob-cli-x3` (lead-verified).** The last completed master CI run (48870604167) and the
nightly Release run (48926996429) both fail on exactly three tests, on Ubuntu and macOS:
`native::highlights_ref::tests::book_birth::missing_books_note_births_a_project_and_is_byte_stable`
(`src/native/highlights_ref/tests/book_birth.rs:79`),
`highlights::book_state::progress_moves_state_and_the_current_chapter`
(`tests/cli/highlights/book_state.rs:187`), and
`highlights::scan_integration::v2_two_births_share_one_parent_and_settle`
(`tests/cli/highlights/scan_integration.rs:97`).

Commit `e567457e` deliberately changed the generated born `^prj` line to a titled form;
the lead confirmed the three test files were last touched by the older `fc1d5a4c` and by
nothing since, so HEAD `f28ff13b` is still red (a CI run on it was in progress at
research time and will fail the same way).

**Fix the tests, not the product.** This must be phase 1: no later phase can pass
`just check`, and the release train (`decisions:bob-cli-releases-ride-a-daily-train`) is
blocked until the exact SHA is green.

Note the in-progress epic `bob-cli-87` (ref snapshots) touches the same module family;
[coordinate rather than race it](#risks-and-ground-rules-for-the-planner).

### Phase 2 makes reconcile keep authored notes

**`bob-cli-v8`.** Unanimous top product pick. In a scratch vault, a Pomodoro bullet
linking a canceled task with an authored child note was wholly deleted by
`bob task reconcile`, which reported only the removed canceled reference (reproduced
independently by cdx and cld; grk and mus confirmed the mechanism).
[The reconcile-notes diagram](#figure-reconcile-notes) sets today's whole-subtree
deletion beside the proposed behavior, which branches on whether the bullet has authored
notes.

<div id="figure-reconcile-notes">

```mermaid
---
title: "Reconcile: what survives a canceled-task link?"
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 16
    wrappingWidth: 170
---
flowchart TD
  subgraph FUTURE["Proposed: preserve authored notes"]
    direction TB
    P["`**Canceled-task link**<br/>Bullet to reconcile`"]
    Q{{"`**Has authored notes?**`"}}
    KEEP["`**Keep authored notes**<br/>Link becomes plain text`"]
    DROP["`**Remove bullet**<br/>No authored notes`"]
    P -.->|proposed check| Q
    Q -.->|Yes| KEEP
    Q -.->|No| DROP
  end
  subgraph TODAY["Today: whole-subtree deletion"]
    direction TB
    A["`**Canceled-task link**<br/>Bullet with authored notes`"]
    B["`**Delete whole bullet**<br/>Authored notes disappear`"]
    A -->|reconcile removes| B
  end
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,B risk
  class P,Q decision
  class KEEP,DROP outcome
  class P,Q,KEEP,DROP proposed
  style TODAY fill:none,stroke:#C0392B
  style FUTURE fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_Proposed reconciliation preserves authored notes and turns their link into plain text; bullets without authored notes are still removed._

</div>

The lead re-verified at HEAD: `src/native/task_status_hooks/structure.rs:208-241` still
comments "Cancellation owns the complete list-item subtree" and runs
`deleted_lines.extend(bullet.line_index..bullet.end_line)` with no keep-notes handling.
`decisions:consumption-keeps-notes-and-recorded-time` rejects this cleanup; the closed
sibling `bob-cli-7q` fixed blocked-link consumption and this canceled-reference pass is
the remaining hole.

**Caveats from cld and cdx:** the deletion is currently documented behavior
(`docs/task-status-hooks.md`, `bob task reconcile --help`) and existing tests assert
whole-row deletion, so plan this as an
[intended behavior change](#open-questions-and-recommended-defaults) that updates docs,
help, and those test expectations.

**Acceptance:** authored child notes survive (link becomes plain text per the existing
keep-notes precedent in `task_cancel::prune` /
`apply_blocked_consumption_with_options`), a note-less bullet is still removed, recorded
closed time is preserved, direct cancel and reconcile agree, and a second reconcile is a
no-op.

### Phase 3 bounds Rotten Log walks and picks the newest reason

**`bob-cli-rx`.** Reproduced twice: cdx saw two Rotten entries plus a sibling Work Log
entry reported as three keeps with the Work reason; cld saw one keep plus a two-entry
Schedule Log reported as "kept 3×" with the oldest schedule reason.

In `src/native/periods/brief.rs` (~2009 and ~2157), `rotten_entries_as_of` and
`rotten_log_reason` set `in_rotten` on `ROTTEN LOG` and never clear it at a sibling log,
and "latest reason" is last-seen while Rotten Logs are newest-first.

**Live exposure (cld):** 77 of 133 vault Rotten Logs can show the wrong latest reason
and 37 can be miscounted; these briefs feed AI-drafted period reviews.

**Acceptance:** sibling Work/Schedule/Cancel/Reopen logs never count, following tasks
never leak in, the newest as-of-period reason wins, timestamped and legacy date-only
rows both work.

**Governing:** `decisions:task-block-anatomy`,
`decisions:task-log-entries-are-stamped-at-write`. Brief extraction only — no freshness
or decay policy change.

### Phase 4 treats a lone notebook as an incomplete note

**`bob-cli-ws`: lone `@notebook` is an incomplete note, not an error.** Live-reproduced
identically by cdx, grk, and mus: `bob capture-parse -f json -- '@python'` returns
`mode: notebook_note`, empty `needs`, and an error diagnostic `notebook_holds_no_tasks`;
`@python note` is clean.

The header parses as an empty task list and hits `notebook_task_route_error`
(`src/native/capture_language/notebook.rs`); `awaits_first_notebook_note` in
`capture_complete/auto_apply.rs` already special-cases the false error so route
acceptance can proceed — the workaround proves the defect. Mac Capture surfaces the
error the moment a user accepts a notebook row.

**Fix:** report a benign pending-note need; delete the workaround only after parity
tests cover its callers (direct route, menu-selected route, scope expansion, trailing
newline, subsequent items), and keep refusing genuine checkbox/task lines aimed at
notebooks.

**Governing:** `decisions:notebook-routes-write-notes`.

### Phase 5 completes task-list child lines

**`bob-cli-pe` (keep adjacent to phase 4).** Live-reproduced by cdx, grk, and cld: with
the cursor on a child line such as `  - note &wo` under a task-list item,
`capture-complete` returns `context: null` with no candidates and `capture-parse`
reports no needs, yet the finished form (`&work:wo`) executes correctly in dry-run.

**Cause:** `completion_field_at_with`
(`src/native/capture_language/completion.rs:~2588`) drops nested lines with no earlier
first-level authored item; a task-list item's own leading line is not counted, so every
child looks like an orphan. A related guard lives in
`tokens.rs::parent_task_selector_tokens`.

**Acceptance:** `&`, `*`, `~`, and `@` complete on admitted children; incomplete forms
report needs; complete forms keep execution parity; real orphans still refuse.

Run directly after [phase 4](#phase-4-treats-a-lone-notebook-as-an-incomplete-note) —
both change capture-language parse/completion and share one verification context.

**Watch:** Obsidian and Bob Mac Capture both consume this JSON; if the shape changes,
the Mac repo needs a matching change and a green exact-SHA macOS run. The in-progress
`bob-cli-3j` is shell completion, a different surface, and `bob-cli-w6` (queued capture
refs) is adjacent — name both in the plan so workers do not collide.

### Phase 6 keeps healthy Gmail rows when one thread fails

**`bob-cli-ic`.** cdx reproduced end-to-end with the repo's
`tests/gmail_support/fake_gog.py`: one healthy thread plus one 404 made
`bob gmail list -a -r -f json` exit 1 with only a global `not_found` error — the healthy
row vanished. cld reproduced the same blanking; grk confirmed the cause:
`src/native/gmail/list.rs` calls `search_peek::remote_message_count(...)?` inside the
per-row loop. [The Gmail partial-failure diagram](#figure-gmail-partial-failure) traces
how one unreadable thread hides the healthy row today, and how the recommended contract
would keep it beside an explicit row failure.

<div id="figure-gmail-partial-failure">

```mermaid
---
title: "One unreadable Gmail thread: what survives?"
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 16
    wrappingWidth: 170
---
flowchart TD
  subgraph FUTURE["Proposed: isolate thread unavailability"]
    P["`**Saved threads**<br/>One healthy, one unreadable`"]
    Q{{"`**Can this thread load?**`"}}
    GOOD["`**Healthy row**<br/>Keep readable data`"]
    BAD["`**Explicit row failure**<br/>Never invent zero messages`"]
    RESULT["`**Partial success; exit 0**<br/>Healthy rows plus failures`"]
    P -.->|proposed per-thread check| Q
    Q -.->|Yes| GOOD
    Q -.->|No: thread unavailable| BAD
    GOOD -.->|include both result types| RESULT
    BAD -.->|include both result types| RESULT
  end
  subgraph TODAY["Today: the reproduced failure"]
    A["`**Saved threads**<br/>One healthy, one unreadable`"]
    B["`**Thread lookup fails**<br/>404 propagates from row loop`"]
    C["`**Global error; exit 1**<br/>Healthy row disappears`"]
    A -->|listing encounters| B
    B -->|aborts listing| C
  end
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,B,C risk
  class P,Q,BAD decision
  class GOOD,RESULT outcome
  class P,Q,GOOD,BAD,RESULT proposed
  style TODAY fill:none,stroke:#C0392B
  style FUTURE fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_For per-thread unavailability, the proposed contract keeps healthy rows, reports explicit row failures, and exits 0 on partial success._

</div>

**Fix:** distinguish per-thread unavailability from global setup/auth failure, keep
readable rows, expose an
[explicit per-row failure](#open-questions-and-recommended-defaults) without inventing a
zero new-message count, and leak no body or credential into diagnostics.

mus's hesitation was only evidence strength (no live gog grant), which cdx's transport
repro resolves.

### Phase 7 makes the Log Recall clock and cache honest

**`bob-cli-ua`.** cdx executed both faults: with `BOB_NOW=2020-01-01`,
`bob logs list -l schedule -f json` returned `last_used` equal to the host's real day,
and with `BOB_NO_CACHE=1` it still wrote a `log-history/catalog-v3-*.json` cache.

mus independently confirmed the code: `src/native/log_history/scan.rs` (~86-137) uses
`Local::now()` rather than `bob_env::current_datetime()`, and cache hits reuse a
`NoteScan` keyed only by mtime/size while `parse.rs` clamps legacy dates to the scan day
— so an unchanged note's cached clamp cannot advance after midnight.

**Fix:** persist date-independent facts, apply day/ranking math after load using Bob's
clock and timezone, honor the bypass, adopt the shared vault-cache
identity/admission/retention conventions, and sweep stale catalogs (1,568 files cited on
athena). Keep legacy date-only compatibility
(`decisions:task-log-entries-are-stamped-at-write`); do not rewrite old entries.

### Phase 8 preserves the actual overwrite render input

**`bob-cli-u7`.** cdx's source dataflow proof, acknowledged by cld: in
`src/native/highlights_ref/create.rs`, `overwrite_vault_note` clones
`snapshot.projected_markdown` (~2823) before `note_snapshot::assets::prepare` rewrites
it (~2917), then stages the stale clone as the write-once source (~2994); ordinary
creation prepares assets before preserving. Result: the saved reference source differs
from the rendered input whenever asset preparation changes the Markdown, impairing later
copy/re-render.

**Acceptance:** same-day overwrite of a note with an image saves the prepared bytes;
create and overwrite agree; old content-addressed stores stay intact; reuse/collision
checks hold.

**Governing:** `decisions:reference-sources-are-preserved-write-once`.

Before starting this phase, confirm the in-progress `bob-cli-87` and `bob-cli-d2` epics
have neither claimed nor already fixed this path; if claimed, pull the
[first substitute](#near-misses) instead.

### Phase 9 stabilizes subscription needles

**`bob-cli-vx`.** cld reproduced live: four monthly Google Cloud charges imported into a
scratch bank produced four separate suggestions, each with a paste-ready match embedding
a per-payment code (`Google Cloud 4l2t4`); pasting one creates a record that misses
every other month.

mus confirmed the call site: `candidate_needle`
(`src/native/bank/check_subscriptions.rs:673`) returns the full payee including the
payment code, and `merchant_key` grouping splits on the same code.

This is the least certain fix of the ten: codes like `KLCW` contain no digits, so
digit-stripping is insufficient.

**Default:** prefer emitting no suggestion over an over-broad needle.

**Acceptance:** the four charges yield one suggestion matching all four; two different
merchants never merge.

### Phase 10 restores the Today mark in Reading view

**`bob-cli-qs`: Today 🍅 in Reading view (only bob-plugins phase, last).** The repo's own
`obsidian-snooze-marks-e2e.cjs` fails its `reading-tomato-regression` check in real
Obsidian (cld, under a virtual display). grk and mus both corroborated the defect as
real but deprioritized it as "unlocalized"; cld then localized the cause, which is why
it makes the ten: the Tasks plugin (8.6.0) replaces each task's list item after Bob
paints it, the copy drops Bob's 🍅, nothing repaints, and `todayMarkRowSkipped` skips
Tasks-rendered rows — invoking Bob's paint function manually afterwards showed the mark
on all three expected rows. [The Today-mark repaint diagram](#figure-today-mark-repaint)
shows the losing order: Bob paints, Tasks replaces the list item, and nothing repaints;
the proposed fix would repaint after Tasks renders.

<div id="figure-today-mark-repaint">

```mermaid
---
title: "Why is the Today mark lost?"
config:
  sequence:
    actorMargin: 24
    messageMargin: 20
    noteMargin: 8
    diagramMarginX: 10
    wrap: true
    width: 150
---
sequenceDiagram
  autonumber
  participant B as Bob mark painter
  participant T as Tasks plugin
  participant R as Reading-view task row
  B->>R: Paint Today mark
  T->>R: Replace list item, copy drops mark
  alt Today: skip guard excludes Tasks-rendered rows
    Note over B,R: Nothing repaints, mark stays missing
    B->>R: Manual repaint in the repro
    Note over R: Mark visible on<br/>all three<br/>expected rows
  else Proposed: repaint after Tasks renders
    B-->>R: Repaint Today mark
    Note over B,R: Acceptance: existing real-Obsidian check<br/>passes without being weakened
  end
```

_The proposed fix repaints after Tasks renders; acceptance requires the existing real-Obsidian regression check._

</div>

**Fix** in `bob-ledger-tools/src/276-plugin-today-marks-reading.js`, mirroring how
`267-plugin-date-marks-tasks.js` and `279-plugin-task-theme-tasks.js` already handle
Tasks-rendered rows.

The bead is filed large; with the cause localized, rescope to medium.

**Acceptance:** the existing e2e check passes without being weakened, verified in real
Obsidian (fake-DOM unit tests did not catch this).

Work in the bob-plugins linked repo and deploy with `bob plugins sync`; never edit
`~/bob` plugin files directly.

If the localized cause does not hold, timebox the phase and swap in the
[first substitute](#near-misses).

## Open questions and recommended defaults

1. **[v8](#phase-2-makes-reconcile-keep-authored-notes) documented behavior.** The
   subtree delete is documented; treat the fix as an intended behavior change: keep
   authored notes, drop note-less bullets, update `docs/task-status-hooks.md`, the
   `--help` text, and the tests that assert whole-row deletion.
2. **[ic](#phase-6-keeps-healthy-gmail-rows-when-one-thread-fails) partial-failure
   contract.** Default: emit all healthy rows plus explicit per-row failure entries
   (additive JSON fields), exit 0 on partial success, and document the choice. Additive
   fields avoid a `!` contract break.
3. **[ws](#phase-4-treats-a-lone-notebook-as-an-incomplete-note) workaround removal.**
   Default: remove `awaits_first_notebook_note` only after parity tests cover its
   callers; otherwise leave it in place in the same phase.
4. **[vx](#phase-9-stabilizes-subscription-needles) matching breadth.** Default: no
   suggestion beats an over-broad needle; never merge distinct merchants.
5. **[u7](#phase-8-preserves-the-actual-overwrite-render-input) ownership.** Default:
   proceed only after confirming `bob-cli-87`/`bob-cli-d2` haven't claimed the overwrite
   path; otherwise [substitute](#near-misses).
6. **[qs](#phase-10-restores-the-today-mark-in-reading-view) approach.** Default:
   repaint after Tasks renders, mirroring the two sibling painters; acceptance is the
   unweakened existing e2e check. Timebox; substitute on failure.
7. **[x3](#phase-1-turns-master-green) direction.** Default: update test expectations to
   the titled `^prj` form (the product change in `e567457e` was deliberate).
8. **Already-fixed bead cleanup.** Default: the planner adds a triage note (not a phase)
   recommending closure with
   [evidence for `tp` and reverification for `j7`](#disagreements-resolved-by-the-lead)
   plus cld's close-candidates (`pu`, `vh`, `l6`, `tf`, `ss`, `rq`, `t0`, `np`, `mv`,
   `ul`). Research alone must not close beads; each closure needs its own verification.

## Near misses

Substitutes, in order:

1. `bob-cli-ri` — 7 `bob` processes per Obsidian note switch (49 processes over 7
   switches, ~1.6 s CPU per round; cld measured with a logging wrapper). Real and
   quantified; cut only because it is performance rather than correctness and
   single-source. First substitute.
2. `bob-cli-wx` — plugin docs-check inherits the caller's Cargo target dir, letting the
   wrong binary pass as fresh (cdx reproduced the shared-target mechanism with a
   two-package experiment). Real; build tooling rather than product. Related
   `bob-cli-ug` must not be auto-closed from it.
3. `bob-cli-ut` + `bob-cli-m9` — album YAML parity (indentless sequences refused by the
   span writer / silently dropped by `index_facets` parsing; both reproduced by cdx).
   These two must travel together in one phase: do not unblock the writer while the
   read-side guard still can't see authored facets.
4. `bob-cli-jp`, `bob-cli-t3` — capture-rewrite transfer guard skip and `%f`/`%o`
   parse-vs-execute disagreement (grk live repros).
5. `bob-cli-sv`, `bob-cli-oy` — LINKS/LINKED FROM rows raw in Reading view (rescoped:
   BLOCKS/DEPENDS ON now render); Esc closing the whole Task Card from two sub-stages
   (cld real-Obsidian repros; for `oy`, `decisions:q-and-ctrl-bracket-mirror-esc`
   applies).
6. `bob-cli-m2`, `bob-cli-u4`, `bob-cli-u6`, `bob-cli-x1` — album `index_by` raw keys,
   tab-indented-paragraph PDF garble, `-S` exit-code contract, deploy provenance env var
   (mus code confirmations).
7. `bob-cli-cd` — `bob-emoji` plugin files tracked in the vault (+5 corroborations, grk
   live-confirmed). Real, but a cross-host vault git mutation: a one-host
   `git rm --cached` deletes the files on other hosts at their next pull. Run it as its
   own coordinated athena/apollo/mac operation (the original close note is the runbook),
   not as a phase of this code epic.

Also real but unbounded: `bob-cli-wl` (two daily notes renamed to `k.md`/`j.md`, trigger
unknown — the most worrying exclusion; needs its own investigation first), `bob-cli-k4`
(stale Gmail reply drafts; large compose state machine), `bob-cli-g2`, `bob-cli-wn`,
`bob-cli-ke`. `bob-cli-qz` did not reproduce for cld and needs a fresh repro.

## Disagreements resolved by the lead

- **`bob-cli-x3` gating vs hygiene.** grk filed it under CI hygiene; cld called it
  blocking. The lead confirmed from CI logs that master and the nightly Release are red
  on exactly those three tests on both OSes, and from commit topology that HEAD still
  carries the stale expectations. cld is right: it gates every phase and the release
  train. Included as phase 1.
- **`bob-cli-j7` (`.md`-suffixed parent links).** grk and mus ranked it #2 from the
  unchanged low-level helper (`projects/scan.rs:1047-1061` never strips `.md`); cdx's
  scratch sync showed both link forms resolving, and cld marked it fixed at HEAD. The
  lead traced the consumer: parent resolution now flows through
  `note_index.resolve(...)` (`projects/mod.rs:308`, `sync_engine.rs:641`), and the
  resolver strips `.md`/`.MD` (`src/native/vault_links.rs:488`). The headline defect is
  fixed; the stale helper still feeds minor consumers (e.g. display grouping in
  `sync.rs:407`, closed-stem filtering in `surface.rs:177`). **Excluded.** Recommend
  narrowing the bead to the residual low-level consumers and reverifying, not planning a
  phase from its current description.
- **`bob-cli-tp` (Mac Gap Note card).** mus ranked it #3 from the bob-cli serialization
  side alone; cdx, grk, and cld independently found the Mac-side fix already on
  bob-mac-capture master (`b05e8c2f`, 2026-12-03:
  `decodeIfPresent(Bool.self, forKey: .running) ?? false`, with missing-key regression
  cases). **Excluded; close the bead** (resolution: already fixed) rather than
  re-implementing.
- **`bob-cli-ic` evidence strength.** mus kept it out for lacking a live repro; cdx's
  fake-transport reproduction and cld's independent repro settle it. Included.
- **`bob-cli-qs` scope.** Two researchers called it too large/unlocalized; cld's
  root-cause work rescopes it. Included last, with a timebox-and-substitute escape
  hatch.

## Evidence and provenance

Lead researcher consolidation, 2026-12-12. Inputs: four independent swarm reports
(`__cdx`, `__cld`, `__grk`, `__mus` in this directory) plus the lead's own verification
pass on bob-cli master `f28ff13b` and live GitHub CI. The four researchers worked
without reading each other; between them they audited the full 798-task bead corpus (108
ready `bug` beads), live-reproduced the strongest candidates in scratch vaults, real
Obsidian, and a fake Gmail transport, and cross-checked claimed mechanisms in today's
source.

- Peer reports: `task_bead_bug_fix_epic__cdx.md`, `__cld.md`, `__grk.md`, `__mus.md`
  (this directory; grk's figure files kept alongside under their original names).
- Lead verification (2026-12-12, workspace at `f28ff13b`): GitHub CI runs 48870604167,
  48926996429, 48984953972; `git merge-base --is-ancestor` ordering of `fc1d5a4c` vs
  `e567457e`; `src/native/task_status_hooks/structure.rs:208-241`;
  `src/native/projects/scan.rs:1041-1061`, `projects/mod.rs:295-315`,
  `projects/sync_engine.rs:625-655`, `src/native/vault_links.rs:488`; `sase bead read`
  on the ten ranked beads plus `tp` and `j7` (all `ready`);
  `sase bead list -t plan -s in_progress`.
