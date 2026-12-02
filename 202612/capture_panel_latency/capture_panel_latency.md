# Capture Panel Latency: Consolidated Research and Recommended Plan

> **Research query:** The capture panel is too slow — especially completion (tasks via
> `+`, task types via `#` or `=`) and the preview of the new tasks and task links a
> capture will add — so what is the best way to make it faster, alongside an excellent
> decision memory that keeps future agents mindful of performance when working on the
> capture panel? Is this a good idea, would a different approach be better, which
> requirement adjustments are justified (clearly called out), and what is the
> recommended solution?

![Infographic titled Make capture feel instant: remove the worst stalls, reuse vault facts, let useful answers land, earn a warm session with evidence, back the decision memory with tests, and provisional warm Mac p95 targets](capture_panel_latency_infographic.png)

## Bottom line

**Yes, do this work — and the single most important correction to the request is that
"completion and preview are slow" is not one problem.** It is four stacked problems, in
descending order of measured cost, and they need different fixes:

1. **[Two algorithmic bugs in bob make specific lanes pathological.](#tier-0-pathological-algorithmic-costs-in-bob-cli)** A quadratic
   mention scan makes any preview touching a note that already contains block links
   (`@sase new`, `@bob new`, any `@note+id`/`@note:task` draft) cost **1.0–1.7 s per
   keystroke on the Mac**. And every capture commit **deletes** the drawer and
   relation-label caches outright, so the first post-commit keystroke pays a
   **2.75 s** full-vault parse — amplified to a measured **[7.4 s livelock](#figure-cache-livelock)** because
   each new keystroke SIGTERMs the in-flight parse before it can rewrite the cache.
2. **[Every vault-scale completion lane rebuilds the world in a fresh process per
   keystroke.](#tier-1-structural-per-keystroke-world-rebuild-in-bob-cli)** `+`, `:`, `/`, `@` cost 134–201 ms warm on the Mac; `&`, `~`, `!`,
   `*`, `((`, `[[` cost 250–837 ms and ship up to **2.75 MB of JSON (5,701 rows,
   mostly closed `done/` archives)** per picker open. Process spawn is **not** the
   cause: `bob --version` is ~7 ms and type completion ~10–17 ms everywhere.
3. **[The Mac panel's scheduling makes every cost visible and often doubles it.](#tier-2-mac-scheduling-and-presentation-in-bob-mac-capture)**
   Every keystroke blanks the preview to a spinner before the 50 ms debounce even
   starts; a sigil-alias rewrite re-enters the debounce (a 125–144 ms dead gap); fast
   typing issues a second unfiltered completion fetch; in-flight lanes are killed and
   respawned so slow lanes never land while typing; and a 60–90 ms `@MainActor`
   SwiftUI rebuild queues every result behind UI layout — which is why a 10 ms `#`
   menu *measures* 61–71 ms in live signposts and *feels* like 200+ ms via an alias.
4. **[An accepted performance rule has already failed silently, which settles how the
   decision memory must be written.](#the-decision-memory)** `decisions:similar-tasks-are-a-settled-heads-up`
   fixed a 50 ms Mac p95 gate for `capture-related` (measured 43.5 ms in October);
   today the lane measures **250–549 ms (5–11× over)** and nothing noticed. A
   decision that is prose-only does not keep agents honest; it must ship with
   mechanical CI guards and a benchmark.

**Recommended shape (detailed in [the recommended solution](#recommended-solution)):** a four-phase epic — measure on the Mac, fix
bob's root causes (no contract changes), fix Mac scheduling and presentation, and only
then, gated on re-measured Mac p95, add a warm read-only `bob capture-session` sidecar.
Keep bob the only grammar throughout. Write one decisions-web record with numeric Mac
budgets and structural invariants, filed together with Phase 1's evidence and enforced
by scan-count/scaling CI tests, not prose.

![One keystroke blanks the preview, waits 50 milliseconds, parses, then either walks every open task for a plus snapshot or dry-runs a pomodoro start that recomputes plan budget.](today_live_loop.svg)

*Figure 1 (carried from the grk report, Mermaid CLI 12.0.0, 583×716 px, fit 100%) —
Where one keystroke's time goes today: the panel blanks the card, debounces 50 ms,
parses, then fans out to completion and a full dry-run preview, each a fresh `bob`
process that may rebuild vault-wide facts. The `#` menu itself is already fast; the
snapshot and preview lanes are the hundreds-of-milliseconds paths.*

## What the evidence establishes

*Agreements, lead-verified.*

Five researchers measured independently — on Bryan's actual M1 Mac with live signposts
and controlled benchmarks (gem), over SSH on the Mac plus gdb sampling on apollo (cld),
on apollo against the live vault (grk, lead), and on isolated synthetic fixtures with
syscall tracing (cdx, mus). Their numbers agree once normalized (apollo ≈ 2–3× the Mac;
debug builds and fixtures are upper bounds). The convergent findings:

### Tier 0 pathological algorithmic costs in bob-cli

*Tier 0 — pathological, algorithmic (bob-cli).*

- `task_relations/mentions.rs` is quadratic three ways, verified in source by the lead:
  `comment_spans(&refs, &fenced, line_index)` re-walks lines `0..=line_index` for every
  scanned line (O(L²) per file); `id_counts_for` re-parses the entire target note per
  block link; `malformed_dependency_child` scans to end-of-file per task. On top of
  that, `plan_mention_mirrors` (`capture/relations_mentions.rs:60`) triggers whenever a
  *written note already contains* `#^` anywhere — even when the draft adds zero links —
  then scans every written note **and** every note they link to, twice (pre/post
  image), including `done/bob_done.md` (2,679 lines) and `done/sase_done.md`, and scans
  `extra_targets` as sources only for `tracked_pairs` to discard them.
- **Proof the fix is cheap and safe:** cld's ~100-line measurement patch (summarized in
  `capture_panel_latency__cld.md` Appendix B, full diff in
  `capture_panel_performance__cld_measurement.diff`) computes each derivation once per
  file and took the same link preview from **3,386 ms to 156 ms (21.7×) with
  byte-identical JSON** on apollo; a sibling memoization in
  `capture_dependency_tasks::dependency_graph` cut the `~` lane 32%, also
  byte-identical. Projected Mac: ~1.66 s → ~75 ms. `scan_mentions` is shared with
  `task reconcile`, so the fix also shortens the lane that holds `bob_sync.lock`
  longest.
- Commit-time cache destruction, verified in source by the lead: `capture/commit.rs:91-92`
  calls `relation_labels::invalidate_scan` and `capture_drawers::invalidate_drawer_catalog`
  on **every** commit, and both are `fs::remove_file` of the whole cache; then
  `capture_parse.rs:142` loads the drawer catalog **unconditionally** on every parse,
  with a 60 s TTL that re-stats the vault even when warm. gem's live signposts caught
  the consequence: parse p95 **1,703 ms**, max 2,477 ms, and the 17-kill/7.4 s
  post-commit livelock. cdx independently isolated the same loader as unnecessary work
  on plain drafts (a plain parse needs none of it).

[The livelock diagram](#figure-cache-livelock) traces how commit-time cache deletion and
kill-and-respawn stop the drawer cache from landing while typing, and how proposed
targeted invalidation and latest-wins scheduling would remove both causes.

<div id="figure-cache-livelock">

```mermaid
---
title: "Why can typing after commit prevent recovery?"
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 24
    wrappingWidth: 195
---
flowchart TD
  subgraph FIX["Proposed: repair both causes"]
    direction TB
    PATCH["`**Capture commit**<br/>Patch or mark touched entries stale`"]
    LAZY["`**Next parse**<br/>Lazy load; serve stale snapshot`"]
    QUEUE["`**Newer draft**<br/>Keep newest pending; preserve in-flight read`"]
    PATCH -.->|next keystroke| LAZY
    LAZY -.->|typing during in-flight read| QUEUE
  end
  subgraph TODAY["Today: cache destruction and restart"]
    direction TB
    DELETE["`**Capture commit**<br/>Deletes whole caches`"]
    PARSE["`**Next parse**<br/>Rebuilds drawer catalog`"]
    KILL["`**Newer draft**<br/>Kills in-flight parse`"]
    DELETE -->|next keystroke| PARSE
    PARSE -->|typing before cache rewrite| KILL
    KILL -->|restart; cache still absent| PARSE
  end
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class DELETE,PARSE,KILL risk
  class PATCH,LAZY,QUEUE outcome
  class PATCH,LAZY,QUEUE proposed
  style TODAY fill:none,stroke:#C0392B
  style FIX fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_After commit, repeated cancellation can prevent cache recovery; the proposal patches touched entries and preserves in-flight reads._

</div>

### Tier 1 structural per-keystroke world rebuild in bob-cli

*Tier 1 — structural, per-keystroke world rebuild (bob-cli).*

- `capture_link_tasks::discover` (`+`, `:`, `/`) runs `scan_capture_targets` — loading
  the 6.6–6.9 MB `snapshot-facts.json`, statting ~6,265 files, reading ~250 record
  notes — then (lead-verified) `continue`s past every `Record | Notebook` target it
  just paid to classify, then re-reads every eligible note body. 134–201 ms warm Mac;
  248–271 KB / 608–609 rows per response.
- `capture_dependency_tasks::discover` (`&`, `~`, `!`, `*`, `((`) and
  `capture_links::NoteIndex::read` (`[[`) bypass `vault_cache` entirely, reading
  6,100–7,500 files sequentially; `&`/`~`/`((` serialize all 5,701 tasks (~5,100 of
  them closed archive rows) into 2.38–2.75 MB JSON per picker open; `[[` reads 6,128
  files to return 20 rows. This is already filed as bead `bob-cli-sl` (READY, large),
  which records the design dilemma: completion is read-only for the vault cache by
  policy (`SnapshotCachePolicy::ReadOnly`, lead-verified at `capture_targets.rs:375`),
  so a completion-only namespace can never warm itself — someone writable must
  populate it.
- `capture --dry-run` on task-link drafts additionally re-runs full `Catalog::load`
  paths (uncached `scan_root_areas` reads all ~686 root notes; `load_for_keys` /
  `scan_root_areas_for_keys` already exist but are not used on this path), builds two
  uncached `CloseVault`s for `plan_budget`, opens the Tasks plugin config 9×, and
  walks `NoteCatalog` — 236 ms / 2,269 file opens for one preview (gem), 815 Markdown
  opens across 202 files in cdx's isolated fixture vs **3 opens** for a plain new-task
  preview. The `=name` (Pomodoro start) preview runs the budget engine per keystroke:
  146 ms Mac, 320–455 ms apollo (lead-confirmed).
- `capture-related` runs both `scan_capture_targets` and `ArchivePairIndex::read_vault_cached`
  (13,564 statx calls): 250–549 ms vs its accepted 50 ms gate.

### Tier 2 Mac scheduling and presentation in bob-mac-capture

*Tier 2 — Mac scheduling and presentation (bob-mac-capture).*

- Spinner-blank before debounce on every edit *and caret move* (`previewState = .loading`
  + `clearPreviewOutputs()` at schedule time; the view comment says "every keystroke
  replaces the rendered card with a spinner").
- Alias rewrite → `scheduleAnalysis` without `debounceNanoseconds: 0`: a measured
  125–144 ms dead gap on every `/`→`#`, `,`→`+`, `;`→`:`, `=`→`~` gesture.
- Kill-and-respawn: a newer request SIGTERMs the in-flight lane, so a lane slower than
  the typing interval never completes while typing (and, post-commit, prevents the
  drawer cache from ever landing — the livelock above).
- Double `captureComplete`: ten call sites refetch the unfiltered pool at token start
  when the user typed past the sigil, doubling the 140–350 ms lanes.
- `@MainActor` wall: `CapturePanelModel` is a 26,827-line model with 94 `@Published`
  properties observed by an 8,291-line view; `applyParse` stalls the main actor
  60–90 ms, and completion results (and signpost measurement closures) queue behind it.
- Panel show (`panel-order`) is 186–303 ms; `RefsLibrary.handleWatcherChange()` runs a
  1.9–2.5 s `bob ref list` + Spotlight sweep on vault writes **while hidden**,
  violating the pattern `decisions:hidden-walk-marks-refresh-on-show` set, and
  post-submit fires refs/agenda/walk/targets/templates refreshes simultaneously on an
  8 GB machine.
- What already works and must be preserved as the pattern to extend: the `@` route
  cache (`CaptureTargetsCache`), the `//` note-goto snapshot (`NoteGotoSnapshotStore`),
  local picker filtering, the settled similar-tasks lane, the idle agenda's
  stale-while-revalidate, and type-expansion's debounce skip.

### What is explicitly not the problem

**Explicitly not the problem:** process spawn (~7 ms), type/name menu computation in
bob (10–17 ms warm), and JSON decode for small payloads. The 2026-08 thin-client
decision's "~5 ms dry-run" cost model is what aged out — its reopen clause ("spawn
latency measured on the Mac breaks live preview") has effectively fired, but for
per-process *world rebuild* and algorithmic reasons, not spawn.

## Critique of the request

**Is it a good idea? Yes, unambiguously.** The capture panel is the highest-frequency
interactive surface in Bob; the worst costs are real, measured, and fixable — one is a
~100-line, 20× algorithmic fix with byte-identical output. The instinct to pin the
result in decision memory is also right, and the `capture-related` regression proves
it's needed.

**Would I take a different approach? Same goal, different order and a sharper
deliverable for the memory.** The request as written invites three failure modes the
swarm unanimously warns against: tuning the wrong layer (optimizing the already-10 ms
`#` completer, or shaving debounce under a 1.7 s preview), jumping to a daemon/FFI
transport first (fixes none of the top bottlenecks, adds resident RAM and an
invalidation story on an 8 GB machine that was at 3.6–5.75 GB swap during
measurement), and writing an exhortation-style memory that history shows regresses
silently.

## Adjusted requirements

*Changes to the request, called out.*

1. **[ADJUSTED — metric]** "Make it faster" becomes **[numeric Mac p95 budgets for
   whole interactions](#provisional-mac-budgets)**, measured on the reference Mac (8 GB M1), release `bob`, real
   vault: keystroke→menu rows painted, picker open→rows painted, picker filter
   keystroke, last-edit→preview settled, hotkey→panel painted, post-commit first
   parse, submit→hide. Apollo/athena numbers are floors, never acceptance.
2. **[ADJUSTED — scope]** Not just `+`/`#`/`=` and preview: **every keystroke lane**
   (`@`, `/`, `:`, `&`, `~`, `!`, `*`, `((`, `[[`, `^`), the alias rewrite handoff,
   post-commit parse, panel show, `capture-related`, and hidden-panel background
   refreshes that steal the same CPU/disk.
3. **[ADDED — perceived latency]** The panel never replaces a valid card or rows with
   a spinner while a newer answer computes: hold the last good answer, mark it
   updating, swap on arrival. A held card must not authorize a stale submit or
   rewrite; footer/preview truth guards stay.
4. **[ADJUSTED — the memory]** [One **decisions-web** record](#the-decision-memory) (on-demand roster; never
   `type: core`) containing budgets **plus structural invariants plus named CI
   gates** — filed *with* Phase 0/1's measured evidence, not before, because records
   are immutable once accepted and must cite checkable evidence. "Keep performance in
   mind" prose is explicitly rejected; the related-lane regression is the
   counterexample.
5. **[ADDED — non-goals]** No Swift grammar or ranking; preview stays the same planner
   as submit (no approximation, no skipping `plan_budget` to look fast); type
   expansion's visible/parser-safe/unique-prefix and similar-tasks' settle+calibration
   semantics unchanged; JSON grows additively; no `Cargo.toml`/`CHANGELOG.md` edits;
   `!` marks any contract break (`decisions:bob-cli-releases-ride-a-daily-train`).
6. **[ADJUSTED — transport]** Daemon/FFI/session is a [measured escalation behind a
   go/no-go gate](#phase-3-gated-warm-read-only-session), not a plan item. It reopens the thin-client record's transport
   clause only; one semantic implementation always remains.

## Provisional Mac budgets

*Re-baseline in [Phase 0](#phase-0-measure) before freezing.*

| Interaction (Mac, warm, real vault, p95) | Today | Budget |
| --- | ---: | ---: |
| Hotkey → panel painted (`panel-order`) | 186–303 ms | ≤ 60 ms |
| Type/name menu keystroke → rows painted | ~70–260 ms perceived | ≤ 50 ms |
| Picker first open → rows painted (vault-scale sigils) | 230–470+ ms | ≤ 100 ms (goal ≤ 16 ms from warm snapshot) |
| Picker filter keystroke (local) | ~1 frame | ≤ 16 ms (unchanged) |
| Last edit → preview settled (ordinary/new-task) | flicker + 70 ms–1.7 s | ≤ 150 ms |
| First parse after a commit | 2,754 ms | ≤ 25 ms |
| `capture-related` (settled) | 250–549 ms | ≤ 50 ms (existing accepted gate) |
| Default completion payload | up to 2.75 MB | < 300 KB |
| Processes per keystroke per lane | up to 2 (+ kills) | ≤ 1, latest-wins |

## Recommended solution

One epic, four phases. Phase 1 and Phase 2 are independent after Phase 0 and can run as
parallel trains (bob-cli daily train; Mac via exact-SHA macOS CI).

### Phase 0 measure

*Phase 0 — Measure (small; both repos).* Ship `scripts/dev/bench_capture` (or a
`capture` suite in `bench_scans`): fixed drafts per lane, p50/p95, peak RSS, payload
bytes, runnable on the Mac over SSH and on athena; record a baseline artifact. Mac
side: add the missing signpost spans (per-context completion tags, `apply-parse-ui`
around `applyParse`, the token-start refetch, keystroke→paint) and check in gem's
`log show` extraction script. Settle the [budgets table](#provisional-mac-budgets) against this baseline.

### Phase 1 bob-cli root causes

*Phase 1 — bob-cli root causes (biggest wins; zero contract changes).*

1. Linearize `mentions.rs` (comment spans once per file; id-count memo per target;
   malformed-dependency owners in one pass; `dependency_graph` split/fence once per
   note; mention *sources* limited to written notes) — landing cld's measurement patch
   properly, with the mention vectors, reconcile parity suites, and byte-identity
   goldens. Edit-scope `plan_mention_mirrors`: short-circuit when the draft delta adds
   or removes no `#^` links; never scan `extra_targets` as sources.
2. Stop deleting caches on commit: patch or mark-stale only the written paths in the
   drawer and relation-label caches. Make `capture-parse` load the drawer catalog
   lazily (only for drafts that can produce the drawer warning — cdx's needs-check)
   and serve a stale snapshot rather than blocking a keystroke on the 60 s TTL sweep.
   Same for the theme-cache 60 s sweep inside `#`/`=` completion.
3. Narrow and share catalog work per request: `load_for_keys`/`scan_root_areas_for_keys`
   on the preview path, one `Catalog`, one Tasks-plugin-config read, one snapshot
   shared across builders, a small lazy request context (cdx) that preserves
   staged-batch overlays.
4. Completion lanes: skip `Record`/`Notebook` bodies in `discover` and the related
   corpus; skip `done/` wherever only open tasks are needed; open-first payloads for
   `&`/`~`/`((` with an additive closed-history expansion; dedupe `capture-related`'s
   double vault walk (back under its 50 ms gate); give `capture_link_tasks::discover`
   a drawer-style fingerprinted disk snapshot, resolving `bob-cli-sl` and the
   read-only-cache-never-warms asymmetry.
5. CI guards, extending the existing counter pattern (`FULL_ROOT_SCAN_COUNT`,
   `THEME_CATALOG_LOADS`, `catalog_walks`): zero drawer loads on plain drafts; ≤2 reads
   on first post-commit parse; zero record/notebook/`done/` opens on open-task lanes;
   N vs 4N scaling tests (< ~6×) for `scan_mentions`, `dependency_graph`, and dry-run;
   payload caps; warm/cold/bypass semantic-equivalence tests.

Expected from Phase 1 alone: link preview ~1.7 s → under ~100 ms on the Mac, the
post-commit stall eliminated, `+`-family lanes materially cheaper, `capture-related`
back inside its gate, and `task reconcile` faster as a side effect.

### Phase 2 Mac scheduling and presentation

*Phase 2 — Mac scheduling and presentation (one bob-mac-capture train).*

1. Hold the last good preview/rows with an explicit updating state; never
   spinner-blank per keystroke; caret-only moves never clear outputs.
2. Alias rewrite hands off with zero debounce; replace kill-and-respawn with
   leading-edge latest-wins (send immediately when idle; while in flight, keep only
   the newest draft; don't SIGTERM merely because a newer draft exists).
3. One completion request per gesture: request token-start candidates in the first
   call (parse already reports the picker need) or filter locally; stop the double
   fetch at all ten sites.
4. Narrow the `@MainActor` surface: split hot keystroke state out of the 94-property
   monolith into scoped observable sub-models; decode and index off the main actor
   with generation guards.
5. Make `RefsLibrary` obey the hidden-lazy rule (`decisions:hidden-walk-marks-refresh-on-show`),
   stagger post-submit refreshes, and cut `panel-order` (skip redundant
   `setFrame(display: true)` when content metrics are unchanged).
6. Extend the existing app-memory snapshot stores to open tasks (`+`/`:`/`/`) and task
   types (`#`/`=`), refreshed by the existing watcher/submit/show triggers —
   presentation-level reuse of what bob returned, which the thin-client decision
   explicitly permits.
7. Audit Return-while-parsing so a fast Return is queued, not dropped, once lanes are
   fast.

### Phase 3 gated warm read-only session

*Phase 3 — gated: warm read-only `bob capture-session --stdio`.* Re-run the Phase 0
suite on the Mac. If vault-scale lanes still miss their budgets **and** the remainder
is attributable to per-process setup (walk + stat + cache decode) rather than
algorithms or UI: implement the session as a new frozen `capture-*` sibling (additive
per `cli_rules`): JSON-lines requests carrying the existing argv, responses carrying
the exact bytes the CLI would print, per-request cancel, read lanes only, memoized
vault facts invalidated by FSEvents/inotify plus revalidation on show/submit/day/wake,
identity-token restart on executable replacement, idle exit, measured RSS bound, and
fallback to spawning. **Submit stays a fresh `bob capture`** behind its existing
stale-preimage guards. Gate: byte-parity suite across both transports on every golden
fixture. This partially supersedes the thin-client record's "daemon judged premature"
alternative and the similar-tasks record's "in-app index" escalation — a new decision,
never an edit. (cld expects this phase will be needed for `&`/`~`/`((`-class lanes;
gem expects Phases 1–2 suffice. The gate decides; both outcomes are recorded either way.)
[The session-gate diagram](#figure-session-gate) traces the go/no-go branches,
escalating to a warm read-only session only if Mac p95 still misses after Phases 1–2
and per-process setup explains the remainder. [The session-boundary
diagram](#figure-session-boundary) separates the two routes: proposed session reads
return exact CLI stdout bytes with a spawning fallback, while submit stays a fresh
`bob capture` behind stale-preimage guards.

<div id="figure-session-gate">

```mermaid
---
title: "When should capture gain a warm session?"
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 225
---
flowchart TD
  AGAIN["`**Re-measure Mac p95**<br/>After Phases 1–2`"]
  MISS{{"`**Budgets still missed?**`"}}
  SETUP{{"`**Is setup the cause?**`"}}
  STAY["`**No session escalation**<br/>Gate not met`"]
  SESSION["`**Proposed warm session**<br/>Read lanes only`"]
  AGAIN -->|evaluate| MISS
  MISS -->|No| STAY
  MISS -->|Yes| SETUP
  SETUP -->|No: algorithms or UI| STAY
  SETUP -.->|Yes: walk, stat, cache decode| SESSION
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class AGAIN focus
  class MISS,SETUP decision
  class STAY,SESSION outcome
  class SESSION proposed
```

_After algorithm, cache, and panel fixes, only Mac 95th-percentile budget misses caused by per-process setup justify a warm read-only session._

</div>

<div id="figure-session-boundary">

```mermaid
---
title: "How would a session keep submit safe?"
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 18
    wrappingWidth: 210
---
flowchart TD
  ROUTE{{"`**Read or submit?**`"}}
  SESSION["`**Proposed bob session**<br/>Existing capture arguments`"]
  SPAWN["`**Spawn fallback**<br/>Existing command`"]
  RESULT["`**Mac read response**<br/>Exact CLI stdout bytes`"]
  SUBMIT["`**Fresh bob capture**<br/>Stale-preimage guards`"]
  ROUTE -.->|Read only| SESSION
  ROUTE -->|Submit| SUBMIT
  SESSION -.->|Read response| RESULT
  SESSION -.->|Fallback to spawning| SPAWN
  SPAWN -->|Read response| RESULT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class SESSION,SPAWN focus
  class ROUTE decision
  class RESULT,SUBMIT outcome
  class SESSION proposed
```

_The proposed session serves read lanes with CLI-equivalent bytes and spawning fallback; submit remains a fresh command with stale-preimage guards._

</div>

### What not to do

**Do not:** port grammar or ranking to Swift; approximate the preview or skip
`plan_budget`; tune debounce as the fix; build a machine-wide daemon or FFI first;
key response caches on draft text alone (misses caret/date/settings/source edits —
dangerous for replacement ranges and auto-apply); silently truncate completion
inventories; write the memory as core; edit versions/changelogs.

## The decision memory

*File in [Phase 1](#phase-1-bob-cli-root-causes), with evidence.*

One decisions-web strand via `/sase_memory_write` from the approved plan. Proposed
keyword: **`capture-keystrokes-have-latency-budgets`**. Roster line: *"Capture panel
keystroke lanes have measured Mac p95 budgets; per-keystroke work never scales with the
vault or with tasks × lines; caches are patched, never deleted; the panel holds, never
blanks; capture plans show bench before/after and CI scan-count/scaling gates catch
regressions."*

> **Applies to.** Bob Mac Capture's live loop (scheduling, presentation, lanes) and
> every bob-cli `capture-*` read lane it calls per keystroke or settle
> (`capture-parse`, `capture-complete`, `capture-rewrite`, `capture --dry-run`,
> `capture-related`, `capture-targets`), their backing caches/scanners, commit-time
> invalidation, and any future capture feature or session transport on those lanes.
>
> **Claim.**
> 1. **Budgets.** On the reference Mac (8 GB M1), release bob, real vault, warm, p95:
>    the table from the implementing plan's Phase 0 baseline (provisional values in the
>    consolidated research's [provisional Mac budgets](#provisional-mac-budgets)), measured by `scripts/dev/bench_capture` plus the Mac
>    signpost report. First-use, warm, and invalidated paths are distinct results.
> 2. **Nothing per keystroke scales with the vault.** Vault-wide facts come from warm
>    validated state (disk snapshots, app snapshot stores, or a session's memory),
>    rebuilt at most once per vault change, never per call; broad scans never read
>    `Record`/`Notebook`/`done/` bodies the lane will discard.
> 3. **Nothing scales with tasks × lines.** Per-file derivations (fences, comment
>    spans, block-ID counts, parent/owner maps) are computed once per file.
> 4. **Caches are patched, never deleted.** A commit updates or marks stale the
>    entries it touched; no vault mutator removes a whole-vault fingerprint cache.
> 5. **Hold, never blank; never starve.** The last good card/rows stay visible as
>    updating until a newer answer for the current draft lands; lanes run
>    latest-wins; at most one request per lane per keystroke; stale visuals never
>    authorize a write. Hidden panels mark dirty and refresh on show.
> 6. **Every capture change states its lane cost.** A plan adding a lane, a
>    vault-wide input, or a larger payload names the lane and shows bench
>    before/after; a budget miss or >20% bench regression blocks landing unless a new
>    decision records the trade.
> 7. **The boundary stays thin.** Speed comes from algorithms, warm state, and
>    scheduling — never a second grammar or Swift-side semantics
>    ([[decisions:mac-capture-is-a-thin-client]]).
>
> **Why.** Measured 2026-12-02 (five-report swarm + lead verification): spawn is 7 ms
> but each vault-scale lane rebuilt vault facts per keystroke (134–837 ms Mac); a
> quadratic mention scan priced link previews at 1.7 s and fell ~20× with per-file
> derivation and byte-identical output; commits deleted whole caches, producing a
> 2.75 s post-commit parse and a 7.4 s kill-respawn livelock; and the related lane's
> accepted 50 ms gate had silently become 250–549 ms because no test enforced it.
> Rejected: debounce-only tuning; a prose reminder without gates (the regression is
> the counterexample); core-memory placement (paid every turn; the decisions roster is
> already mandatory before capture work); daemon/FFI-first (fixes none of the top
> bottlenecks, adds resident RAM and invalidation risk on 8 GB); Swift grammar
> (re-creates the Hammerspoon duplication).
>
> **Cost.** A benchmark, scan-count counters, and scaling tests to maintain; Mac
> signpost measurement per capture change; budgets can block or reshape features; the
> conditional session adds a lifecycle and parity suite if its gate fires.
>
> **Reopens when.** Budgets still miss on the Mac after the algorithmic, cache, and
> scheduling phases (authorizes the session transport under the thin-client record's
> clause); the reference Mac or vault scale changes materially (re-baseline); or Bryan
> explicitly accepts a slower lane for a feature.
>
> **Evidence.** This consolidated report and the five swarm reports; the Phase 0
> baseline artifact; the Phase 1 commits, bench before/after, and parity/scaling tests
> (add exact references at acceptance).

Keep runbook detail (bench commands, thresholds, signpost names) in `docs/develop/`
and the Mac diagnostics docs, linked from the record — records are not runbooks.

## Risks and open questions for the plan

- **Apollo ≠ Mac.** Every acceptance number must come from the Mac; this report's
  Linux numbers are floors/ratios. [Phase 0](#phase-0-measure) exists to close the one remaining gap
  (in-app keystroke→paint percentiles under real typing).
- **Stale pickers.** Fingerprinted snapshots and app stores can briefly miss a task
  just captured elsewhere; mitigate with the agenda's filtered vault events +
  refresh-after-submit, and show-time revalidation. Submit's stale-preimage abort
  remains the safety net — a stale session can at worst show a stale preview, never
  write one.
- **Held-card truth.** Holding draft N's card while the editor shows N+1 is what
  today's spinner (crudely) avoids; the updating state must be visually explicit and
  must never let footer/preview describe the old plan as current, nor re-enable a
  consumed submit.
- **Quiet `=` preview trade.** Deferring the plan-budget dry-run to a settle lane
  delays budget/conflict warnings by the settle interval — the same trade
  similar-tasks already accepted; complete typed names still preview immediately.
- **macOS CI is the only Swift gate.** Phase 2 and the Phase 3 client ride exact-SHA
  macOS CI (`scripts/dev/macos-ci-check` / `/sase_monitor`); nothing Swift lands
  uncompiled.
- **Memory pressure.** Any resident state (app snapshots, session RSS ~60–100 MB
  est.) must be measured on the 8 GB Mac; one-shot `+` peak RSS is already 54 MB.

## Where the reports disagreed and the resolution

- **Are signposts retrievable on the Mac?** cld reported `log show --signpost` returned
  nothing and treated keystroke-to-paint as unmeasurable; gem extracted **911 signpost
  events from the last 24 h** using `log show --last 24h --signpost --info --predicate
  'subsystem == "org.bobs.bob-mac-capture"'`, with timestamps that line up with Bryan's
  typing session right before this request. Resolution: the data is retrievable with
  the right predicate; [Phase 0](#phase-0-measure) should ship gem's extraction as a checked-in script
  (`scripts/dev/capture-perf-report`) so nobody re-litigates this.
- **Is a warm session/daemon needed at all?** cld argues Phases 1–2 cannot bring the
  140–350 ms world-build lanes under a 50–100 ms Mac budget and sketches a
  `bob capture-session --stdio` sidecar; gem/cdx/grk/mus all make it strictly
  conditional, and gem projects warm app-side snapshots get picker opens under one
  frame without it. Resolution: **conditional, with an honest expectation note.** The
  [gate](#phase-3-gated-warm-read-only-session) is re-measured Mac p95 after Phases 1–2. If it fires, cld's session design
  (same `capture-*` argv in, exact CLI stdout bytes out, byte-parity suite, read lanes
  only, submit stays a fresh `bob capture`) is the agreed shape — it is the strongest
  of the five escalation sketches because the app's decoders and the test oracle don't
  change.
- **App-side caches vs Rust-side caching.** cld warns every Swift cache needs its own
  invalidation story and is testable only via macOS CI; gem counters that the app
  already has the exact pattern wired to `VaultTargetWatcher` and the thin-client
  decision explicitly allows caching what bob returned. Resolution: do both cheap
  ends — bob-side disk snapshots (drawer-style, fingerprinted) for discovery, which
  also speed every CLI/agent caller and resolve `bob-cli-sl`; plus extending the two
  existing app stores to open tasks and task types, which is small because the
  watcher, invalidation triggers (filtered vault events, post-submit, show), and
  reconcile-on-refresh idiom already exist.
- **Which lane is "the worst".** cdx's fixtures showed modest `+` numbers while cld/gem
  measured 140–200 ms on the real vault — fixture density, record notes, and `done/`
  archives explain the gap; real-vault numbers govern. All agree the link-bearing
  preview is the worst per-keystroke lane; gem adds that the single worst *moment* is
  post-commit parse, which no one else caught because it needs live-session traces.

## Source reports and verification

*Lead synthesis, 2026-12-02. Inputs: five independent swarm reports in this directory
(`__cdx`, `__cld`, `__grk`, `__mus`, `__gem`), the decisions roster plus the governing
records, and the lead's own verification pass: every load-bearing source claim below was
re-checked against bob-cli `3acab485`, and the headline timings were independently
re-measured on apollo against the live `~/bob` vault (link-bearing preview 3.4–3.7 s,
`+` completion 320–380 ms warm, `=f` dry-run 320–380 ms, `#` type completion ~10 ms,
spawn <10 ms — all matching the swarm's numbers).*

- `capture_panel_latency__cdx.md` — isolated-fixture syscall audits (815-open link
  preview vs 3-open plain preview), drawer-loader isolation, request-context design,
  freshness/invalidation safeguards, acceptance-criteria rigor.
- `capture_panel_latency__cld.md` — Mac+apollo lane table, gdb attribution of the
  mention-scan quadratics, the 21.7× byte-identical measurement patch (Appendix B +
  sidecar diff), the `capture-session` design sketch, bead/docs cross-references.
- `capture_panel_latency__grk.md` — live-vault lane economics (`+` snapshot vs filter,
  `=` plan-budget preview), requirement-adjustment table, lane/settle precedents from
  accepted decisions, the carried Figure 1.
- `capture_panel_latency__mus.md` — contract map of the panel's per-keystroke process
  fan-out, the `ReadOnly`-never-warms cache asymmetry, `--all-tasks` always-on
  finding, additive bulk-endpoint option.
- `capture_panel_latency__gem.md` — live Mac signpost percentiles (911 events), the
  post-commit cache-deletion livelock, `@MainActor`/alias-double-debounce/double-fetch
  Swift findings, hidden `refs-refresh` storms, per-sigil Mac benchmark table, CI
  counter-test blueprint.
- Lead verification (this report): source confirmation of commit-time cache deletion,
  unconditional drawer load, `comment_spans` quadratic, `plan_mention_mirrors`
  over-trigger and discarded sources, `ReadOnly` policy, record/notebook discard in
  `discover`, and the counter-test pattern; live-vault re-timings on apollo matching
  cld/grk/gem within noise; decisions roster plus
  `decisions:mac-capture-is-a-thin-client` and
  `decisions:similar-tasks-are-a-settled-heads-up` read in full; beads `bob-cli-sl`
  and `bob-cli-s9` confirmed.
