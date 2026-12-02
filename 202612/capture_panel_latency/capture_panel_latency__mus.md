# Capture panel completion + preview latency: research (`__mus`)

- Question: the capture panel is too slow — specifically completion (`+`, `#`, `=`, …) and preview (new tasks / task links) — and what change + decision memory would fix it without breaking the thin-client contract.
- Verdict up front: yes, fix it, but do **not** frame it as "make two commands faster in isolation." The bottleneck is architectural (many cold `bob` spawns per keystroke, each re-walking the vault), so the winning fix is a **panel-oriented performance budget + batched transport**, with micro-optimizations first and a daemon/FFI only if budgets still miss on the Mac. Keep `mac-capture-is-a-thin-client`; its own reopen clause already anticipates this.
- Method: read `bob-cli` capture/completion/preview code and Mac docs in this checkout, read the decisions roster, and timed debug `bob` on synthetic 320-note and 1,500-note vaults. All timings below are debug-binary on Linux (`CARGO_TARGET_DIR` build, 363 MiB `debug/bob`); treat absolute ms as an upper bound and relative costs as the finding.

## 1. How the panel works today (why "two slow commands" understates it)

Bob Mac Capture owns presentation and orchestration; `bob` owns grammar, completion, previews, and writes. This is `decisions:mac-capture-is-a-thin-client` ("Bob is the only authority for the grammar"), implemented as direct `Process` argv spawns from `CaptureCore` with GUI-safe env (`docs/develop/mac-capture/architecture.md:11`).

Per visible keystroke the panel can run **up to 3–5 separate `bob` processes**, each cold:

| Trigger | `bob` command | Debounce / lane | Source |
|---|---|---|---|
| every edit (highlighting) | `capture-parse --format json` | immediate-ish; spans drive editor palette | `docs/reference/mac-capture/capture-panel.md:73`, `src/native/capture_language/` |
| completion contexts (`+`, `#`, `=`, `[[`, `((`, `@route…`, `%`, `:`, `!`, `~`, …) | `capture-complete --all-tasks --cursor BYTE --format json -- <draft>` | 50 ms for `#`, 60–80 ms for `[[`/`((`, menu viewport 5 rows | `docs/reference/mac-capture/capture-panel.md:175`, `docs/reference/mac-capture/wikilink-completion.md:34`, `src/native/capture_complete/cli.rs:47` (`--all-tasks`), `src/native/capture_complete/engine.rs:320` (`build_result_inner`) |
| live preview | `capture --dry-run [--no-clip] --format json -- <draft>` | debounced edits; `--no-clip` omitted only when accepted `capture-parse` reports a `%c` span on compatible grammar | `docs/reference/mac-capture/capture-panel.md:519`, `docs/reference/mac-capture/capture-previews.md:51`, `src/native/capture/mod.rs:437` (`capture()`), `src/native/capture/cli.rs:723` (`dry_run_arg`) |
| settled similar tasks | `capture-related --format json -- DRAFT` | once after 350 ms without edits, own cancellable lane, one-flight + one follow-up | `docs/develop/mac-capture/architecture.md:15`, `docs/reference/mac-capture/protocol.md:407` |
| rewrites / agenda / targets | `capture-rewrite`, `capture-pomodoros --tasks`, `capture-targets` | rewrite lane; agenda shared lane with stale-while-revalidate; targets cached at launch/panel-open, invalidated on filtered vault events | `docs/develop/mac-capture/architecture.md:15`, `docs/develop/mac-capture/architecture.md:19` |

Key detail: completion **always** passes `--all-tasks` from the panel (`docs/reference/mac-capture/capture-panel.md:194`), even for cheap contexts like `#type`. Preview always runs the full `capture` planner (`plan_with_pull_in` → `capture()` at `src/native/capture/mod.rs:437`), including routing, pull-in, `plan_budget`, theme refs, `open_notes`, jump, mail-close guards — then discards the write because `dry_run` is set (`src/native/capture/mod.rs:465`, `src/native/capture/mod.rs:491`, `src/native/capture/mod.rs:537`).

Timeout/retry envelope: every call bounded by `BobProcessClient.defaultTimeout` (20 s) with reap + `cancelActiveProcess()` on quit; guard flags retry once without the flag (`docs/develop/mac-capture/architecture.md:23`, `docs/reference/mac-capture/diagnostics.md:27`).

Relevant governing records consulted (roster + bodies): `decisions:mac-capture-is-a-thin-client`, `decisions:capture-expands-unique-type-prefixes`, `decisions:capture-type-expansion-types-the-lead`, `decisions:similar-tasks-are-a-settled-heads-up`, `decisions:idle-capture-shows-ledger-agenda` / `decisions:hidden-walk-marks-refresh-on-show`, `decisions:decision-rules-are-read-at-planning-time`, `decisions:bob-cli-releases-ride-a-daily-train`. Glossary: `capture`, `capture-panel`, `day-strip`/`stats-strip` not needed; completion contexts are `CompletionContext` in `src/native/capture_language/`.

## 2. Where the milliseconds go (code walk)

1. **Process spawn + startup on every keystroke.** No daemon, no persistent helper. Each `bob` invocation pays Rust startup, clap parsing (`src/native/capture_complete/cli.rs:21` `run()`), config loads (`config::load_type_leads_config`, `UrlRoutingPolicy::load` at `src/native/capture/mod.rs:421`), and `BOB_DIR` resolution (`src/native/env.rs:230`). The thin-client record itself notes the original assumption: "`bob capture --dry-run --format json` measured about 5 ms on athena, not the Mac" (`sase memory read decisions:mac-capture-is-a-thin-client`). That 5 ms number is stale for today's planner and for Mac hardware + a real vault.
2. **Vault walks per invocation.** Route completion calls `scan_capture_targets_with_notebooks_for_completion()` (`src/native/capture_complete/candidates.rs:30`), which does `read_sorted_root_directory` + `VaultSnapshot::load_read_only` + `AlbumRegistry::from_snapshot` (`src/native/capture_targets.rs:296`). Snapshot load walks every `.md`, reads frontmatter facts through `vault_cache` (`src/native/notebooks/snapshot.rs:117`), and rebuilds cross-note classification. Sections (`src/native/capture_sections.rs:190` `fs::read_to_string`), drawers (`src/native/capture_drawers.rs:542`, `src/native/capture_drawers.rs:2085`), task lists (`candidates.rs:961` `read_target` + `note_tasks::scan`), parent/dependency/link catalogs (`candidates.rs:1433`, `candidates.rs:2231`, `candidates.rs:2347`), and wikilink indexes (`engine.rs:226` `wikilink_field_result`, `engine.rs:165` `wikilink_task_result`) each re-read note bytes. `read_target` (`src/native/capture_complete/candidates.rs:3662`) is a fresh `fs::read_to_string` per completion — no in-memory note cache across spawns.
3. **Read-only cache policy never warms.** Completion and snapshot loads for completion deliberately use `SnapshotCachePolicy::ReadOnly` (`src/native/capture_targets.rs:262`, `src/native/capture_targets.rs:287`, `SnapshotCachePolicy::ReadOnly` at `src/native/capture_targets.rs:375`, `VaultSnapshot::load_read_only` at `src/native/notebooks/snapshot.rs:131`). `vault_cache::load_namespace_lenient_read_only` reuses valid entries but never persists misses (`src/native/vault_cache.rs:176`, test at `src/native/vault_cache.rs:1732` `completion_read_only_suppresses_cache_mutation_but_keeps_results`). So the hottest path (typing) cannot warm the cache it reads; only writable paths (`capture-targets`, real `capture`) do. First keystroke after any vault change is effectively cache-cold by design.
4. **`--all-tasks` forces the expensive branch even when unneeded.** `CompleteRequest { all_tasks: true, … }` (`src/native/capture_complete/engine.rs:42`, `src/native/capture_complete/cli.rs:47`) threads into `include_missing_task_rows` (`engine.rs:440`) and the `task`/`task_parent`/`task_link` candidate builders. Cheap menus (`#type`, `%directive`, `=x` empty) still pay process + snapshot + policy setup before branching to their cheap builder (`task_types.rs:44` `build()`, `directives.rs`, `engine.rs:100` template gate). There is no "cheap-context fast path" that skips the vault walk entirely.
5. **Preview recomputes everything per draft.** `capture --dry-run` runs the same `plan_with_pull_in` (`src/native/capture/pull_in.rs:8`), budget (`append_plan_budget`), theme refs, `open_notes`, jump, inbox-route, move-choice, successor/relation offers as submit — per debounced edit — even when the draft changed by one character and the route/template/clip evidence did not. Clip history, record/album resolution, and notebook policy are re-derived each time. The Mac already debounces and single-flights ("one refresh flies at a time with at most one follow-up"), but a slow dry-run still blocks the follow-up behind it.
6. **`capture-related` is a second full-vault matcher.** Draft mode re-scores the draft against recent/open tasks (`src/native/capture_related.rs:30`, `draft::draft_related`). Correctly gated behind 350 ms settle + fire-time gate (visible panel, no modal owner), but on large vaults it contends with the next preview/complete spawn.
7. **Ranking/filtering happens server-side per keystroke.** Route ranking (`rank_route_targets` at `candidates.rs:128`), task ranking (`rank_open_tasks` at `candidates.rs:1491`, `rank_task_group` at `candidates.rs:1512`), and fuzzy match kinds are recomputed from the full scanned list on every keystroke. The one exception proves the rule: the link picker already filters `bob`'s snapshot locally (`docs/develop/mac-capture/architecture.md:19` "the link picker filters `bob`'s snapshot locally"), and targets/templates/agenda are cached app-side. Completion candidates are not.

## 3. Measurements (synthetic vaults, debug binary — relative, not absolute)

Method: `debug/bob` built in this workspace (`Finished dev profile`), two synthetic vaults (320 notes and 1,500 minimal project notes with 2 tasks each). Each cell is one `BOB_DIR=<vault>` spawn; "warm" is the immediate second run.

320-note vault (cold → warm):

- `capture-parse` ("hello"): ~48 ms → ~37 ms.
- `capture-complete --cursor 1` (`@`, 321 route rows, ~32 KiB JSON): ~54 ms → ~102 ms first-sample noise, steady ~55 ms.
- `capture-complete` (`Fix #b`, 7 type rows): ~119 ms → ~58 ms.
- `capture --dry-run` (`Do thing @proj-001`): ~64 ms.
- `capture-related` (`Do thing new task here`): ~88–108 ms.
- `capture-targets`: instant on empty vault; see 1,500-note numbers below.

1,500-note vault (cold, then immediate warm):

- `capture-parse`: 185 ms → 61 ms (cache + page cache help, but first keystroke pays ~3×).
- `capture-complete @` (1,500 route rows, ~155 KiB JSON): 250 ms → 190 ms.
- `capture-complete Fix #b` (cheap type menu): 85 ms → 78 ms — i.e. even the cheapest menu costs ~80 ms debug on this vault before any vault-size-sensitive work.
- `capture --dry-run`: 71 ms → 83 ms.
- `capture-targets`: 350 ms → 310 ms (~258 KiB JSON).

What this proves and what it does not:

- Proves: per-keystroke fixed overhead (spawn + config + snapshot open) dominates cheap contexts, and route/targets scale with vault size even in debug. A panel that fires parse + complete + dry-run per edit pays ~200–500 ms of debug-binary subprocess time per keystroke on a 1.5k-note vault; release will be faster but the 50–80 ms debounce budget (`capture-panel.md:82`, `wikilink-completion.md:34`) is already consumed by one spawn, let alone three overlapping ones plus `capture-related`.
- Does not prove Mac wall-clock: needs a Mac + release `bob` + Bryan's real vault (likely larger than 1.5k notes with big daily notes, attachments excluded from scans but still walked). Recommend the implementation plan require Mac-side `BOB_MAC_CAPTURE_RENDER_DIR`-style timing or `protocol.md` timeout diagnostics on release builds before/after.
- Caveat: synthetic notes are minimal (frontmatter + 3 tasks). Real notes have drawers, sections, tasks with block IDs, notebooks/albums/records registries, and daily Pomodoro entries — all of which make `VaultSnapshot`, `AlbumRegistry::from_snapshot`, section/drawer scans, and dry-run planning more expensive than above.

## 4. Critique: is this a good idea? What would I change?

Yes — latency on the hotkey-to-capture path is the right thing to optimize; a slow panel taxes every capture and invites workarounds (typing outside the panel, batching later). But the request as written has three risks:

1. **"Completion and preview" in isolation invites two local optimizations that do not fix typing feel.** Making `task_candidates` 20% faster while still spawning three cold processes per keystroke leaves the panel slow. The plan must budget the **whole panel interaction** (hotkey → first paint, keystroke → highlight + menu + preview settled, submit → hide), not two commands.
2. **Breaking the thin client by accident.** The fastest "fix" — parsing grammar or ranking in Swift — is explicitly rejected by `decisions:mac-capture-is-a-thin-client` and would re-create the Hammerspoon duplication. Any caching/filtering on the Mac must stay presentation-only (filter what `bob` returned, never decide syntax). The decision's reopen clause is now relevant: "Spawn latency measured on the Mac breaks live preview … can change the transport (a daemon, FFI), never add a second grammar." Measure on the Mac first; only then change transport.
3. **Correctness cliffs around type expansion, similar-tasks calibration, and preview fidelity.** `decisions:capture-expands-unique-type-prefixes` + `decisions:capture-type-expansion-types-the-lead` (auto-apply after one live key, undo/Backspace peel semantics) and `decisions:similar-tasks-are-a-settled-heads-up` (band only after settle + calibrated bars) are tuned against current timing. Naively making completion instant or preview eager (e.g. preview on every keystroke without settle, or auto-apply without "visible, parser-safe, unique prefix") will cause flicker, premature commits, or over-eager duplicate warnings. Keep those gates; make the work behind them cheaper.

**Requirement adjustments (explicit):**

- [ADJUST-1] Scope the goal as panel-interaction budgets, not "faster completion + faster preview." Require: keystroke → highlight settled, keystroke → completion menu settled, keystroke → preview settled, hotkey → first paint, submit → hide. Each gets a p50/p95 budget on a named reference vault + release `bob` on the Mac.
- [ADJUST-2] Add: no Swift grammar/ranking. Mac may cache, filter, debounce, cancel, and virtualize; `bob` remains the only authority for spans, candidates, replacements, `cursor_after`, previews, and writes. Cite `decisions:mac-capture-is-a-thin-client` in the plan.
- [ADJUST-3] Add: preserve settle/calibration semantics. Similar-tasks stays 350 ms post-settle + calibrated bars; type auto-apply stays visible/parser-safe/unique-prefix + peel; preview stays dry-run-identical to submit (modulo `--no-clip`). Faster must mean "same answers, sooner," plus stale-reply dropping by generation.
- [ADJUST-4] Add: contract stability. No `Cargo.toml` version edits, no `CHANGELOG.md` edits (`decisions:bob-cli-releases-ride-a-daily-train`); JSON changes additive with `decodeIfPresent`; `schema_version` mismatches still reject; `!` marks any CLI/JSON break.
- [ADJUST-5] Add: measurement gate. Land a reproducible bench (reference vault generator + `hyperfine`-style harness for parse/complete/dry-run/related + Mac-side lane timings) before claiming victory; run it on the Mac on release builds. Do not accept "feels faster."
- [ADJUST-6] Narrow: do not bundle unrelated capture features. Perf-only train; no new contexts, pickers, or preview cards in the same change.

## 5. Options (trade-offs)

| Option | What changes | Wins | Costs / risks |
|---|---|---|---|
| A. Cold-path micro-opts (no transport change) | Writable/lean snapshot for completion; per-context early exits (skip vault walk for `#type`/`%`/`=x` empty); smaller route payloads; reuse `VaultSnapshot` within one invocation across parse-adjacent builders; cap/trim candidate lists server-side | Smallest blast radius; keeps protocol; immediate p50 help for cheap menus | Does not remove spawn cost; gains plateau on large vaults |
| B. Panel-state batch endpoint | New `capture-panel-state --cursor …` returning parse spans + completion + dry-run preview (+ related anchor) from **one** vault walk | Kills 2–3 spawns per keystroke; one debounce/lane instead of three; natural place for generation IDs + stale-dropping | New protocol surface (additive); Mac must adopt + fall back to old commands for older `bob`; needs `schema_version` discipline |
| C. Long-lived helper (daemon / `bob serve`) | One warm process holds snapshot + watches vault; panel sends line-deltas over stdio/socket | Removes spawn + enables incremental caching; biggest ceiling | Largest change; lifecycle, signing, host pin, cancellation, and CI questions; must still be one semantic implementation (per thin-client reopen clause) |
| D. Mac-side orchestration only | Longer/coalesced debounces, cancel stale, lazy preview (preview only on pause/route-complete), local filtering of last full candidate set, virtualized lists | No `bob` change; quick relief for flicker/jank | Masks but does not fix server cost; risks stale menus if filtering diverges from `bob` ranking |
| E. Document + status quo | Publish budgets, add timings to diagnostics, defer | Zero risk | Panel stays slow; tax on every capture |

A fourth comparator the lead should keep in mind: the codebase already trusts app-side caching for targets/templates/agenda (`architecture.md:19`) and local filtering for the link picker. Extending that pattern (cache + filter what `bob` returned) is safe; inventing a parallel ranker is not.

## 6. Recommended solution (phased, thin-client-preserving)

**Phase 0 — budgets + harness (ship first, gates everything else).**

- Define panel budgets on a checked-in reference vault (e.g. 2k notes + 1 year of daily notes, generated deterministically) measured with release `bob` on the Mac: e.g. keystroke→highlight p95, keystroke→menu p95, keystroke→preview p95, hotkey→paint p95. Record the rig (machine, vault hash, `bob` SHA) alongside the numbers.
- Add a `just bench-capture-panel`-style harness timing `capture-parse`, `capture-complete --all-tasks` across representative cursors (`@`, `+`, `#`, `=`, `[[`, `((`, `:`, `!`, `@route#`, `@route+id#`), `capture --dry-run` across single/batch/template/clip/relation drafts, and `capture-related`. Fail CI on regression over a threshold.
- Require Mac lane timings (parse/complete/preview/related generations, stale-drop counts) in diagnostics during the trial.

**Phase 1 — stop paying vault price for cheap keys (no protocol break).**

- Let completion use a writable/lean snapshot or at least persist the snapshot facts it already validated (fix the `ReadOnly` never-warms asymmetry at `capture_targets.rs:375`); alternatively split "cheap contexts need no vault walk" (`#type`, `%directive`, `=x` empty, `snooze`) from "vault contexts" early in `build_result_inner` (`engine.rs:320`) before `VaultSnapshot` load.
- Trim the hot payloads: paginate/cap route candidates with stable order + `hidden_count`-style continuation (the `!` picker already reports `hidden_count`; reuse the pattern), and avoid re-serializing 150–260 KiB route lists per keystroke when the query did not change the set.
- Reuse one snapshot within a single invocation across route/section/drawer/task builders instead of re-walking per builder; keep `read_target` + `note_tasks::scan` but share the directory inventory.
- Keep behavior identical: same candidates, same `replacement`/`cursor_after`, same `initial_selection`, same `auto_apply`/`lead` semantics.

**Phase 2 — one round-trip per keystroke (additive bulk endpoint).**

- Add `capture-panel-state` (name TBD in plan; keep `capture-parse`/`capture-complete`/`capture --dry-run` working): input draft + cursor (+ cheap flags Mac already sends), output `{ parse, complete, preview, related_anchor?, generation }` computed from one walk, with `schema_version` and additive fields only.
- Mac uses it when the executable advertises it, else falls back per `protocol.md` compatibility table. This preserves the daily-train release rule and old-`bob` interop.
- This is where stale-generation handling, single-flight, and "preview only when parse/route evidence changed" belong — server computes once, app drops late generations.

**Phase 3 — only if Phases 0–2 miss budgets on the Mac: warm transport.**

- Invoke the thin-client reopen clause explicitly: benchmark on the Mac proves spawn breaks preview → authorize a daemon/FFI transport study (`bob serve` stdio or `staticlib` behind a C ABI), with exactly one grammar implementation and the same JSON semantics. Do not start here; Phases 0–2 may suffice and are an order of magnitude cheaper to ship and support.

**What not to do:** move grammar/ranking into Swift, cache-and-filter with a divergent ranker, preview without dry-run fidelity, or weaken the 350 ms similar-tasks settle / type-expansion safety gates to hit a number.

## 7. Proposed decision memory (for the plan to adopt, not yet recorded)

> Title (slug TBD, e.g. `capture-panel-has-latency-budgets`): **Capture panel interactions have latency budgets; `bob` stays the only grammar.**
>
> Applies to: bob-cli (`capture-parse`, `capture-complete`, `capture --dry-run`, `capture-related`, `capture-targets`, snapshot/vault-cache), Bob Mac Capture (panel lanes, debounces, caches).
>
> Claim: every capture-panel interaction ships against a named p50/p95 budget measured with release `bob` on the Mac on the checked-in reference vault: keystroke→highlight, keystroke→completion menu, keystroke→preview, hotkey→first paint, submit→hide. `bob` remains the only implementation of grammar, candidates/replacements, previews, and writes; the app may cache, filter, debounce, cancel, virtualize, and drop stale generations but never decides syntax or ranking. Completion cheap contexts (`#type`, `%`, empty `=x`/snooze) must not pay a vault walk; vault contexts share one snapshot per invocation (and per bulk call once `capture-panel-state` exists); JSON stays additive with `schema_version` rejection; `!` marks any CLI/JSON break; no `Cargo.toml`/`CHANGELOG.md` edits in the train.
>
> Why: per-keystroke cold spawns (parse + `--all-tasks` complete + dry-run + settled related) each re-walk the vault; debug timings on 1.5k synthetic notes already show ~60–350 ms per spawn (route/targets worst), dwarfing the 50–80 ms completion debounces and forcing queued stale work behind a single-flight lane. Prior art already caches targets/templates/agenda app-side and filters the link-picker snapshot locally — extend that, not a second grammar (cf. `decisions:mac-capture-is-a-thin-client`, whose reopen clause anticipates a transport change only after Mac-measured spawn breakage).
>
> Cost: perf harness + reference vault maintenance; bulk endpoint + fallback matrix; cache-invalidation discipline (filtered vault events, never `.git/`/attachments/dot-path-only batches); CI regression thresholds.
>
> Reopens when: budgets miss on the Mac after Phases 1–2 (authorizes warm-transport study), or a new panel interaction needs its own budget, or reference-vault drift makes budgets unrepresentative.
>
> Record with: budgets table + rig, harness command, and the Mac-measured before/after that triggered any transport change. Cite as `decisions:<slug>` in the implementing plan per `decisions:decision-rules-are-read-at-planning-time`.

Plan citation expectation: the implementing `/sase_plan` cites `decisions:mac-capture-is-a-thin-client`, `decisions:similar-tasks-are-a-settled-heads-up`, `decisions:capture-type-expansion-types-the-lead`, `decisions:bob-cli-releases-ride-a-daily-train`, plus the new record once accepted. Memory writes go through `/sase_memory_write`; this report only proposes the text.

## 8. Gaps, risks, and follow-ups

- No Mac wall-clock yet: all timings are Linux debug builds on synthetic vaults. The plan must re-measure release `bob` on the Mac on a real-scale vault before choosing Phase 3.
- Real-vault shape unknown to this researcher: daily-note Pomodoro entries, drawer/section density, notebook/album/record counts, and template/clip usage all shift which builder dominates. Instrument per-context server timing (behind a flag) rather than guessing.
- `capture-related` calibration risk: making it faster must not make it eager; keep the 350 ms settle + bars and the fire-time gate (no modal owner).
- Watch `vault_cache` invalidation + `SnapshotCachePolicy` change carefully: persisting completion-derived facts must not let a read-only surface poison the writable snapshot; keep the lenient/strict + `ob::try_admit_cache_write` discipline (`vault_cache.rs:98`, `snapshot.rs:135`).
- Suggested task beads for the lead (not filed from this swarm report): (a) reference-vault generator + bench harness, (b) completion cheap-path split, (c) snapshot-sharing refactor, (d) bulk endpoint proposal, (e) Mac lane instrumentation. File via `/sase_new_task` outside the swarm.

*Report: researcher `mus`. Sources: `src/native/capture_complete/{cli.rs:21,engine.rs:320,candidates.rs:30,task_types.rs:44}`, `src/native/capture/{mod.rs:437,pull_in.rs:8,cli.rs:723}`, `src/native/capture_targets.rs:296`, `src/native/notebooks/snapshot.rs:117`, `src/native/vault_cache.rs:176`, `src/native/capture_related.rs:30`, `docs/reference/mac-capture/{capture-panel.md:73,protocol.md:233,diagnostics.md:27}`, `docs/develop/mac-capture/architecture.md:11`.*
