# Make the capture panel’s live loop fast, then pin the budget in a decision

Researcher: `grk`. Independent swarm report. Do not treat this as the synthesis.

- **Question:** The capture panel is too slow, especially completion (`+` tasks, `#` types, `=` names) and live preview of new tasks and task links. What is the best way to speed it up, should we add a decision that keeps future agents honest about performance, is the request a good idea, and which requirement changes are justified?
- **Evidence:** bob-cli `src/native/capture_parse.rs`, `src/native/capture_complete/{engine,candidates,task_types,cli}.rs`, `src/native/capture_link_tasks.rs`, `src/native/capture/{mod,budget,plan}.rs`, `src/native/capture_drawers.rs`, `src/native/pomodoro_themes/mod.rs`; Bob Mac Capture `Sources/BobMacCapture/CapturePanelModel.swift`, `CapturePanelView.swift`, `CapturePickerState.swift`, `Sources/CaptureCore/{BobProcessClient,CaptureTargetsCache}.swift`; `docs/capture.md`, `docs/completion.md`, `docs/task-types.md`; Mac docs `capture-panel.md`, `capture-previews.md`, `task-pickers.md`, `protocol.md`; glossary Capture / Capture Panel / Capture Alias; `decisions:mac-capture-is-a-thin-client`, `decisions:similar-tasks-are-a-settled-heads-up`, `decisions:idle-capture-mirrors-walk-attention`, `decisions:idle-capture-shows-ledger-agenda`, `decisions:capture-type-expansion-types-the-lead`, `decisions:bob-cli-releases-ride-a-daily-train`; prior research `research:202608/bob_mac_capture_replacement`, `research:202610/capture_similar_tasks_band`, `research:202611/bob_obsidian_mac_latency`; `cli_rules.md`.
- **Date of evidence:** 2026-12-02. bob-cli `3acab485` (`bob 0.6.0`), Bob Mac Capture `54b02898`, capture grammar 41. Timings: apollo against `~/bob`, 5–7 samples after one warmup, `p50` nearest rank.
- **Figures:** Mermaid CLI `@mermaid-js/mermaid-cli@12.0.0`, PDF-mirroring config, DejaVu Sans.

| Figure | Size | Fit |
| --- | --- | --- |
| Today: one keystroke | 583.172 × 716 px | 100.0% |
| Proposed: split lanes | 648.555 × 406 px | 100.0% |

## Bottom line

**Yes: speed the panel up. Do not start with a daemon, a Swift grammar, or a fake preview.**

The thin-client rule in `decisions:mac-capture-is-a-thin-client` is still right. What aged out is its 2026-08 cost model: `bob capture --dry-run` at about 5 ms. On apollo today, against the live vault:

| Live call | p50 | p95 / max | Payload | What it actually does |
| --- | --- | --- | --- | --- |
| `bob --version` | 7.4 ms | 7.5 ms | 10 B | Spawn floor |
| `capture-parse -- 'Buy milk'` | 17.9 ms | 21.1 ms | 178 B | Grammar plus policies |
| `capture-complete … -- 'Buy milk #f'` | 16.7 ms | 20.6 ms | 2.3 KB | 7 type rows |
| `capture-complete … -- '=f'` | 15.2 ms | 15.3 ms | 568 B | 1 start-name row |
| `capture-complete … -- '+'` | **373 ms** | **387 ms** | **254 KB** | **608 open tasks** |
| `capture-complete … -- 'Buy milk +'` | **465 ms** | 574 ms | 254 KB | Same snapshot |
| `capture --dry-run -- 'Buy milk'` | 22.1 ms | 23.0 ms | 894 B | New-task plan |
| `capture --dry-run -- 'Buy milk #fix'` | 51.2 ms | 53.4 ms | 1.3 KB | Typed new task |
| `capture --dry-run -- '='` | **407 ms** | 437 ms | 1.9 KB | Start plus **plan_budget** |
| `capture --dry-run -- '=f'` | **455 ms** | 500 ms | 1.5 KB | Same, while the name is still being typed |
| `capture-targets` | 427 ms | 433 ms | 27 KB | 109 routes |

Spawn is fine. The live loop is not. One keystroke blanks the preview, waits 50 ms, runs `capture-parse`, then starts `capture-complete --all-tasks` and a full `capture --dry-run` on two more subprocesses. `#` and `=` are cheap menus hitched to an expensive preview. `+` is a 608-task vault walk packed into 254 KB of JSON, paid again every time the picker opens.

The Mac is slower than apollo. `research:202611/bob_obsidian_mac_latency` already measured spawn at 6–15 ms on the 8 GB M1 and scanning commands at 0.25–1.5 s. Treat the apollo numbers as a floor.

**Recommended shape:** keep bob as the only grammar; split the live loop into a fast completion lane and a settle-gated preview/snapshot lane; hold the last honest card instead of spinning; cache the open-task catalog the way routes and drawers are already cached; write one decisions-web record with numeric Mac p95 budgets. A resident daemon or FFI is the reopen already written into `decisions:mac-capture-is-a-thin-client`, not the first patch.

![One keystroke blanks the preview, waits 50 milliseconds, parses, then either walks every open task for a plus snapshot or dry-runs a pomodoro start that recomputes plan budget.](today_live_loop.png)

**Caption.** The `#` menu is already fast. The `+` snapshot and the `=` start preview are the hundreds-of-milliseconds paths, and the spinner starts before either of them runs.

## Verdict: this is a good idea

The capture panel is the highest-frequency interactive surface in Bob. Every later capture feature — drawers, records, notebooks, similar-tasks, type expansion, plan budget, event conflict — landed on this same per-keystroke subprocess loop. None of those features was wrong. Together they invalidated the 5 ms dry-run assumption that made “spawn bob every time” the cheap answer in August.

A decision is the other half of the request, and it is the half that actually lasts. Similar-tasks already has a 50 ms Mac p95 gate (`decisions:similar-tasks-are-a-settled-heads-up`). Walk attention already has its own lane so a whole-vault scan cannot stall the idle agenda (`decisions:idle-capture-mirrors-walk-attention`). Type catalogs already have a +5 ms p95 budget (`docs/task-types.md`). The live loop has no such rule, which is why the next capture epic will make this slow again.

Do it. Change the requirements below before writing a plan.

## Justified requirement changes

Each row changes the request as written.

| # | Request said | Adjust to | Why |
| --- | --- | --- | --- |
| R1 | “Make the capture panel faster” | Numeric Mac p95 budgets for the live loop, measured with the existing `CaptureSignpost` intervals (`parse`, `completion`, `rewrite`) plus a new `preview` interval | Without a number, “faster” is unfalsifiable and the next feature eats the win |
| R2 | Completion of tasks when using `+` is slow | Speed **first-open snapshot** of the Parent Task picker; local filtering after the snapshot is already instant | `task-pickers.md` already filters locally. `Buy milk +` is `needs: ["task_parent"]` and skips dry-run. The 373–465 ms is `capture_link_tasks::discover` walking 109 targets and 608 open tasks |
| R3 | Completion of task types when using `#` or `=` is slow | Treat `#` and `=` **menus** as already-fast catalog reads (15–17 ms). The `#` feel is 50 ms debounce plus a 51 ms dry-run on a valid `Buy milk #f`. The `=` feel is a **407–500 ms start preview** that still runs while the name is incomplete | `=f` parse has `needs: []` and `mode: pomodoro_start`, so `pickerNeed` does **not** quiet the dry-run. `plan_budget` is present on that JSON and absent on `Buy milk` |
| R4 | Preview of new tasks / task links | Keep preview **truthful** (same `CaptureBatchPlanner` as submit). Defer it on a settle lane. Do not approximate it in Swift | Thin-client forbids a second planner. A lying preview is worse than a late one |
| R5 | (unstated) Blank the preview on every keystroke | **Hold** the last ready card, stale-while-revalidate, matching similar-tasks | `CapturePanelView` documents the current policy: “Every keystroke replaces the rendered card with a spinner.” Height is held; content is not |
| R6 | Add excellent decision memory | One **decisions-web** record, roster-visible, body on demand. Not `type: core`. Not a second grammar | Core memory is paid on every turn. Capture-panel work already must consult the decisions roster |
| R7 | (implied: one speed epic) | Sequence cheap UX, then caches, then an additive `capture-live` sibling. Daemon/FFI only if Mac p95 still misses | `decisions:mac-capture-is-a-thin-client` already names daemon/FFI as the reopen. Starting there repeats the 2026-08 debate with worse evidence |
| R8 | (unstated: measure anywhere) | **Phase 0 on the Mac.** Apollo numbers in this report are a floor | August replacement research already warned that athena/apollo budgets are not the MacBook. November latency research confirmed the 8 GB M1 multiplies every scan |
| R9 | (unstated: ship how) | Additive JSON. New protocol sibling `bob capture-live` if needed. Never a subcommand under `bob capture`. No `Cargo.toml` / `CHANGELOG.md` edits. Mark a contract break with `!` | `cli_rules.md`, `decisions:bob-cli-releases-ride-a-daily-train` |

## What the live loop actually is

The capture panel is Bob Mac Capture’s pre-warmed `NSPanel` ([glossary:Capture Panel](glossary:capture-panel)). It is a thin client ([glossary:Capture](glossary:capture), `decisions:mac-capture-is-a-thin-client`): spans, candidates, rewrites, and previews come from `bob capture-*` JSON. Submit is one `bob capture`. The app may filter or rank what bob returned. It must not decide syntax.

`CapturePanelModel.scheduleAnalysis` is the hot path (`debounceNanoseconds = 50_000_000`, 0 for type-expansion contexts):

1. Cancel the previous analysis and live preview.
2. Set `previewState = .loading` and `clearPreviewOutputs()` **before** the debounce sleep. The comment says this keeps the footer and the card describing the same draft.
3. Sleep 50 ms (0 ms when the last completion context was `task_type` / `pomodoro_start_name` / `pomodoro_past_name`).
4. `bob capture-parse` (lane `parse`).
5. If `pickerNeed` is set (`task_parent`, `task_link`, `active_task`, …), skip the dry-run and show a calm browse hint.
6. Otherwise start `bob capture --dry-run [--no-clip]` (lane `preview`) **and** `bob capture-complete --all-tasks --cursor BYTE` (lane `completion`).
7. Similar-tasks (`bob capture-related`, 350 ms settle) and Gmail peek run on their own lanes. Route `@` completion can use `CaptureTargetsCache` without a complete call.

`BobProcessClient` spawns the resolved `bob` binary directly, 20 s timeout, one process per lane, stdout drained while the child runs because `task_link` / `task_parent` bodies are hundreds of KiB. There is no login shell. Signposts already wrap `parse`, `completion`, and `rewrite`.

`capture-parse` is not a pure in-memory grammar. Every invocation loads URL routing, a record policy (lexical preflight on ordinary drafts), a notebook policy, `load_drawer_catalog` (60 s disk TTL), priority-level config, Gmail URL spans, and caret-goto only in `task_goto` mode. That is why parse sits at 18–21 ms rather than at the 7 ms spawn floor.

## Where the time goes

### `+` is a snapshot, not a per-letter complete

A lone `+` is `mode: pomodoro_adjust` (extend +5 m). Parent-task completion is the prose-terminal form `Buy milk +` (`mode: incomplete`, `needs: ["task_parent"]`). The Mac already skips dry-run there and, once the picker is open, filters Bob’s snapshot locally (`task-pickers.md`, same pattern as `:` and `^`).

The slow call is the snapshot itself:

```rust
// src/native/capture_complete/candidates.rs
pub(super) fn task_parent_candidates(...) {
    let discovered = capture_link_tasks::discover(bob_dir);
    let candidates = capture_link_tasks::rank(&discovered.tasks, query) ...
}
```

`discover` scans every capture target, `fs::read_to_string` on each inbox/area/project note, parses open tasks, and joins today’s ledger. Empty query keeps all 608 rows (rank: “an empty query scores every field set at zero”). The JSON is 254 KB. `capture-targets` is the same order of magnitude (427 ms) and the Mac already caches it. The open-task catalog has no equivalent cache.

Fast typing before the picker mounts cancels the in-flight complete and starts another 400 ms walk. After the snapshot lands, letters in the filter field are instant. Speeding `+` means making **one** discover cheap and sticky, not ranking faster.

### `#` is a fast menu plus an unnecessary dry-run

`Buy milk #f` parse: `mode: task`, `needs: []`, a `task_type` span. `task_type` is **not** a `pickerNeed`, so preview runs. Complete is 17 ms (configured types via `Catalog::load_for_completion`, which already avoids a full area sweep). Dry-run of `Buy milk #fix` is 51 ms. Sequential parse + complete + dry-run on apollo: **85 ms p50**. Add the 50 ms debounce on the first letter.

A lone `#f` is a doomed draft (`type_marker_needs_task`) that still pays the loop. Type expansion skips debounce and still waits on sequential parse-then-complete.

### `=` is a fast menu plus a plan-budget dry-run

`=f` parse: `mode: pomodoro_start`, `needs: []`, spans `pomodoro_start` + `pomodoro_name`. Complete is 15 ms. Dry-run is **455 ms** and the JSON carries `plan_budget`. `Buy milk` dry-run does not. `append_plan_budget` compares today’s Pomodoros section before and after and, when it changed, runs `plan_budget::off_clock::compute_for_daily_in_vault` twice. Quiet-preview for `pomodoro_name` only covers the incomplete `=<X>#` form, not `=f`.

So “`=` completion is slow” is mostly “starting a Pomodoro previews through the budget engine on every letter.”

### New-task preview is already cheap

`Buy milk` dry-run is 22 ms. That path does not need a hero optimization. It needs to **stop disappearing** behind a spinner for 50 ms of debounce plus 18 ms of parse.

### Patterns that already work

- **Idle agenda** caches `capture-pomodoros --tasks` in app memory and revalidates; the app never reads the vault (`decisions:idle-capture-shows-ledger-agenda`).
- **Walk marks** use a separate lane so a whole-vault `bob walks` cannot stall the agenda (`decisions:idle-capture-mirrors-walk-attention`).
- **Similar-tasks** settle 350 ms, hold on-screen rows, and keep preview p95 unchanged (`decisions:similar-tasks-are-a-settled-heads-up`). Mac release p95 was 43.5 ms against a 50 ms gate.
- **Route completion** uses `CaptureTargetsCache`; the protocol explicitly allows the app to filter what bob returned.
- **Drawer catalog** has a 60 s disk TTL (`DRAWER_SNAPSHOT_TTL_SECS`).
- **Type catalog** has a +5 ms p95 budget on apollo (`docs/task-types.md`).
- **Shell completion** targets 75 ms / 150 ms deadline (`docs/completion.md`).

The live loop ignored those patterns.

## Critique of the request as a plan

Good instincts, underspecified execution.

**What is right.** The panel is too slow. Completion and preview are the right symptoms. A decision is the right lasting artifact. Thin-client stays; the 2026-08 reopen clause (“spawn latency measured on the Mac breaks live preview”) has in fact been hit, just not by spawn.

**What would go wrong if taken literally.**

1. **Daemon first.** Zero spawn is a 7 ms win on apollo. `+` and `=` are 400 ms of vault work. A warm process without a cached catalog still walks 608 notes. You would build C ABI, macOS packaging, and a crash story to save the wrong 7 ms.
2. **Swift-side grammar or preview.** That is the Hammerspoon `task_capture.lua` failure mode, rejected in `decisions:mac-capture-is-a-thin-client`.
3. **One “make capture fast” epic.** `#` menus, `+` snapshots, `=` start previews, and spinner UX are different bugs. Bundle them only under a budget decision; ship them as sequenced trains.
4. **Core-memory sermon.** A `type: core` performance essay is paid on every agent turn, including walks, gcal, and docs. The decisions roster is already the gate before capture-panel work.
5. **Treating this as the November Obsidian-on-Mac report.** That report is about renderer load, plugin JS, and concurrent vault scans after save. Related (the M1 is still 8 GB; scans still hurt) and a different loop. Do not wait on Obsidian exclusions to fix `scheduleAnalysis`.

**A different approach I would take.** Write the decision first (so the plan has a number), measure Phase 0 on the Mac with signposts, then ship UX holds and quiet-preview for `#`/`=` **before** any cache or new endpoint. Those two Mac-only changes do not need a bob-cli train and will make the panel feel faster the same day. Then cache `discover`, then consider `bob capture-live`.

## Alternatives

| Option | What it is | Keep? |
| --- | --- | --- |
| A. Hold last preview + quiet `#`/`=` dry-run | Mac-only. Spinner goes away. `=f` no longer starts a 400 ms budget plan per letter | **Yes, first** |
| B. Split lanes | Fast: parse + complete. Settle 150–350 ms: dry-run and first `+` snapshot. Same pattern as similar-tasks and walk marks | **Yes, with A** |
| C. Cache open-task catalog | Disk TTL like drawers, invalidated on mtime / vault events; Mac may keep the last picker snapshot like `CaptureTargetsCache` | **Yes, for `+` / `:`** |
| D. Additive `bob capture-live` | One spawn returns parse + optional completion + optional preview, sharing policies and catalogs | Yes, after A–C, if Mac p95 still misses. New `capture-*` sibling, never under `bob capture` |
| E. Slimmer picker JSON | 254 KB / 608 rows is Swift-parse cost on top of the walk | Yes, later, additive field omission |
| F. Skip `plan_budget` on dry-run | Makes start preview lie about caps | **No** |
| G. Approximate preview in Swift | Second planner | **No** |
| H. Resident daemon / FFI / `staticlib` | Transport change, one semantic implementation | **Only if A–E miss the Mac budget.** This is the existing reopen |
| I. Re-implement grammar in Swift | August’s rejected alternative | **No** |

![Hold the last honest cards, answer type and name menus on a fast lane, and settle-gate the cached plus snapshot and the truthful dry-run.](proposed_live_loop.png)

**Caption.** Completion stays a catalog read. Vault walks and plan-budget previews wait until typing pauses. The dashed nodes are proposed; bob remains the only grammar.

## Decision memory to write

Use `/sase_memory_write` from an approved plan. One decisions-web strand, not a core note.

**Keyword:** `capture-live-loop-stays-interactive`

**Roster one-liner:** Capture panel completion and preview have Mac p95 budgets and independent lanes; a new live-loop spawn must measure or take a settle-gated lane; transport may change, grammar may not.

**Applies to.** Bob Mac Capture’s live analysis; bob-cli `capture-parse`, `capture-complete`, `capture --dry-run`, and any later `capture-live` sibling.

**Claim.**

1. **Budgets (Mac, release build, live vault, p95).** Type and Pomodoro-name menus ≤ 50 ms after debounce. Parent/Task-Link picker **first-open** snapshot ≤ 80 ms. Ordinary new-task dry-run ≤ 100 ms. Pomodoro-start dry-run may exceed 100 ms only on a settle-gated lane that does not block the name menu. Spawn stays a direct `bob` exec (no login shell).
2. **Lanes.** Parse + completion are the fast lane. Preview, similar-tasks, walks, and first picker snapshots may not share it. A feature that needs a vault-wide scan on the live loop takes its own settle-gated lane or does not ship.
3. **Hold.** The last ready preview and completion cards stay on screen until a newer response for the current draft arrives. Loading spinners are for first open and hard failures, not for every keystroke.
4. **Truth.** Preview is `bob capture --dry-run` through the same planner as submit. Clients filter and rank; they do not invent spans, replacements, or planned writes.
5. **Measure.** Every capture-panel change that adds or keeps a subprocess on the live loop records Mac p95 under `CaptureSignpost` (`parse`, `completion`, `preview`). Apollo-only numbers do not close the budget.
6. **Reopen.** If those budgets still miss on the Mac after caches and `capture-live`, change **transport** (daemon, FFI, in-process library) under `decisions:mac-capture-is-a-thin-client`. Do not add a second grammar.

**Why this beats the alternatives.** Core memory is too expensive. A docs-only note is not on the roster agents must read before capture work. Numeric budgets plus the existing lane pattern (similar-tasks, walk marks, agenda cache) are already house style. Rejected: daemon-first, Swift grammar, fake preview, “be careful about performance” with no number.

**Cost.** Capture features that would have ridden the live loop now need a lane or a cache. Mac CI remains the measurement gate. JSON stays additive.

**Reopens when.** Measured Mac p95 misses after A–E; a second frontend needs an in-process library; or Bryan wants preview to become approximate.

Cite `decisions:mac-capture-is-a-thin-client` (this hits its reopen, then keeps its one-grammar rule), `decisions:similar-tasks-are-a-settled-heads-up`, `decisions:idle-capture-mirrors-walk-attention`, `decisions:bob-cli-releases-ride-a-daily-train`.

Do **not** also write `sase/memory/capture_panel_perf.md` as core. If a measurement recipe is needed, a short `type: reference` note is enough, linked from the decision.

## Recommended solution

### Phase 0 — Mac measurement (no product change)

On the MacBook, with the panel visible, record signpost p50/p95 for `parse`, `completion`, and a new `preview` interval while typing `Buy milk`, `Buy milk #f`, `=f`, and `Buy milk +`. Compare to the apollo table. This is the budget baseline. August’s replacement research called this Phase 0 and we skipped living with its athena numbers for four months.

### Phase 1 — Mac UX, same JSON (one bob-mac-capture train)

1. **Hold last preview.** Stop setting `.loading` and clearing outputs at schedule time. Adopt the similar-tasks hold: keep the ready card, swap when the new dry-run for this draft arrives, fail only when the new call fails.
2. **Quiet `#` and `=` while the menu is the point.** Extend `pickerNeed` (or a sibling “defer preview”) to `task_type` when the type is still incomplete **or** when a type/name menu is open, and to `pomodoro_start` / `pomodoro_past` while the name span is still being typed. Show the menu from `capture-complete`. Run dry-run after 150–350 ms without edits, or when the name/type is a complete configured token.
3. **Do not cancel a good `+` snapshot** on filter-seed keystrokes. Fetch empty-query once; seed the filter from the draft; refresh on vault events the way `CaptureTargetsCache` already does.

Expected feel: `#` and `=` menus at parse+complete (~35 ms + debounce on apollo; still well under 100 ms if the Mac is 2×). `=` letters no longer wait on plan budget. Preview of `Buy milk` stops flickering.

### Phase 2 — Cache the open-task catalog (bob-cli train, then Mac)

Give `capture_link_tasks::discover` a drawer-style disk snapshot: mtime + size fingerprints, TTL on the order of 60 s, rebuild on miss. `capture-complete` for `task_parent` / `task_link` / `task_goto` reads the snapshot. Invalidate from the same filtered vault events the agenda already watches.

Optional additive slimming: omit unused picker fields when a flag or schema bump allows. 254 KB decode is real, secondary to the 400 ms walk.

No `!` unless the JSON shape of rows changes.

### Phase 3 — Additive `bob capture-live` only if Phase 1–2 miss the Mac budget

New frozen sibling (`cli_rules.md`): `bob capture-live --cursor BYTE --format json [--preview|--no-preview] -- <draft>`. One process, one policy load, returns `{ parse, completion?, preview? }`. Skip preview server-side when parse reports a quiet need. Mac decodes additively; older bob keeps three spawns.

This saves a spawn (7 ms) and duplicate parse-policy work (~10 ms). It does not replace Phase 2.

### Phase 4 — Transport reopen, not a plan item

Daemon, FFI, or `staticlib` only if Phase 1–3 still miss Mac p95. Exactly one semantic implementation. Record it as a new decision that cites `decisions:mac-capture-is-a-thin-client`.

### What not to do

- Do not port capture grammar to Swift.
- Do not skip `plan_budget` on dry-run to make `=` look fast.
- Do not add a live-loop subprocess without a signpost and a lane.
- Do not edit `Cargo.toml` versions or `CHANGELOG.md`.
- Do not wait on Obsidian plugin slimming from `research:202611/bob_obsidian_mac_latency` to ship Phase 1.

## Risks and limits

- **Apollo ≠ Mac.** Every budget in the decision is a Mac number. This report’s table is a floor, collected on the rendezvous host.
- **Stale picker rows.** A 60 s task catalog can miss a task Bryan just captured in Obsidian. Mitigate with the same filtered FSEvents the agenda uses, plus always-refresh after a successful submit (already an agenda trigger).
- **Held preview vs footer truth.** Holding a card for draft N while the editor is on N+1 is the thing today’s spinner avoids. Dim the stale card or tag it “updating”; do not show a Capture footer that describes the old plan as current.
- **Quiet `=` preview** delays event-conflict and budget warnings until settle. That is the same trade similar-tasks already accepted. Complete names (`=fix` after expansion) can still preview immediately.
- **macOS CI** remains the Swift gate. Phase 1 is Mac-only and must go through it.

## Sources

- `decisions:mac-capture-is-a-thin-client` — one grammar; daemon/FFI is the reopen.
- `decisions:similar-tasks-are-a-settled-heads-up` — settle-gated lane, hold rows, 50 ms Mac p95.
- `decisions:idle-capture-mirrors-walk-attention` — expensive scans get their own lane.
- `decisions:idle-capture-shows-ledger-agenda` — app-memory cache, bob owns facts.
- `decisions:capture-type-expansion-types-the-lead` — 0-debounce expansion still waits on parse+complete.
- `decisions:bob-cli-releases-ride-a-daily-train` — additive JSON, no version edits.
- `research:202608/bob_mac_capture_replacement` — 5 ms dry-run assumption, measured off-Mac.
- `research:202610/capture_similar_tasks_band` — 4.7 ms spawn, 21 ms open-task scan, 43.5 ms related p95 on Mac (October vault).
- `research:202611/bob_obsidian_mac_latency` — 8 GB M1, spawn 6–15 ms, scans 0.25–1.5 s.
- Live vault timings, 2026-12-02, apollo, `BOB_DIR=~/bob`, bob `3acab485`.
