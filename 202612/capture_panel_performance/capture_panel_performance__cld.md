# Capture Panel Performance — Where the Time Goes and How to Make Typing Feel Instant (cld)

*Researcher `cld`, 2026-12-02. Independent swarm report; measured on the Mac
(`mac`, the 8 GB M1 that runs Bob Mac Capture) and on apollo against the live `~/bob`
vault (7,660 Markdown notes, 32.9 MB) with bob 0.6.0 at bob-cli `3acab485` and
bob-mac-capture `origin/master` as of today.*

## Bottom line

The capture panel is slow for **three stacked reasons**. Each needs a different fix, so
"make completion and preview faster" should be planned as one epic with separate
phases, not as one change:

1. **Algorithmic hot spots in bob (the biggest single win, and cheap).** Previewing a
   draft that links an existing task (`Call the bank @sase+<id>`, the "task links that
   will be added" case) costs **1.66 s per keystroke on the Mac** (3.4–3.5 s on
   apollo). Every sample of it sits in `task_relations::mentions::scan_mentions`, which
   re-scans the whole note from line 0 for every line of every task (`comment_spans`),
   re-parses the target note for every link (`id_counts_for`), and walks the rest of the
   file once per task (`malformed_dependency_child`). Those scans are
   O(tasks × lines) over notes such as `done/bob_done.md` (2,679 lines). A ~100-line
   measurement patch that computes each of them once per file took the same preview
   from **3,386 ms to 156 ms (21.7×) with byte-identical JSON**. The `~` relation picker
   has a sibling quadratic in `capture_dependency_tasks::dependency_graph`; fixing it cut
   that lane by 32%, also byte-identical.
2. **Every vault-scale lane rebuilds the vault from scratch, in a fresh process, on
   every keystroke.** `+`, `@`, `/`, `&`, `~`, `capture-related` and the `=name` preview
   each spawn a new `bob` that walks and stats ~6,300 files, decodes a 6.9 MB
   `snapshot-facts.json` envelope, and rebuilds the snapshot, album registry and note
   index before doing the small piece of work the keystroke needed. That fixed cost is
   **~140 ms on the Mac when warm** (`capture-targets` alone is 139 ms) and 250–350 ms
   for `&`, `~` and `capture-related`. Spawn itself is not the problem: `bob --version`
   is 7 ms and type completion is 12 ms. The `capture-related` lane now runs at
   **250 ms against its accepted 50 ms gate**
   (`decisions:similar-tasks-are-a-settled-heads-up` recorded 43.5 ms), and nothing
   caught the 5× regression.
3. **The panel's scheduling makes every cost visible and sometimes doubles it.** Each
   keystroke and each caret move clears the preview to a spinner; the analysis waits
   50 ms, then runs parse, then preview and completion; a picker opened after fast
   typing fetches its candidates twice; and an in-flight preview is killed and
   respawned on every key. A 1.7 s preview therefore never lands while you type, and
   even a 37 ms preview flickers to a spinner and back on each key. The `~` and `&`
   pickers also ship **2.4–2.5 MB of JSON (5,701 rows) per open**, which the app
   decodes (~40 ms on the Mac) and indexes on the main thread.

**Recommendation (details at the end).** Run four phases:

- **Phase 0, measure:** a capture-lane benchmark and in-app keystroke-to-paint
  timings.
- **Phase 1, bob-only:** linearize the per-task rescans and add complexity gates to CI.
  No contract changes.
- **Phase 2, Mac-only:** never blank the preview, schedule latest-wins instead of
  kill-and-respawn, and fetch picker candidates once.
- **Phase 3:** a warm, read-only `bob capture-session` sidecar. It speaks the existing
  `capture-*` argv and JSON over a pipe and keeps vault facts in memory, invalidated by
  vault events. Submit stays a fresh `bob capture`.

The decision memory should hold measured latency budgets plus enforceable rules, and be
written when Phase 1 lands its numbers, not before. A rule with no gate has already
failed once here.

![Today every vault-scale keystroke pays for a fresh process and a full rebuild of vault facts; the proposal answers from a warm read-only session that vault events invalidate, while submit stays a fresh bob capture.](capture_panel_performance__cld_keystroke.svg)

*Figure 1 — Today every vault-scale keystroke (`+ @ / & ~`, `capture-related`, a
link-bearing or `=name` preview) pays for a fresh process and a full rebuild of vault
facts. The proposal answers from a warm read-only session that vault events
invalidate; submit stays a fresh `bob capture`. Source:
`capture_panel_performance__cld_keystroke.mmd`.*

---

## 1. Method and caveats

- **Mac:** MacBook Pro M1, 8 GB, macOS, reached over Tailscale SSH. During the run it had
  3.6 GB of 4 GB swap in use, load average 5.5, on battery, and the app was running
  (66 MB RSS). Commands ran with `DATE` unset to match the app's sanitized environment
  (`BobEnvironment.swift`). Values are medians of 3–5 warm runs of the installed
  `~/.cargo/bin/bob`.
- **apollo:** a 16-core Linux VM shared with other agents (load average 12–14 during the
  builds). Values are medians of 5–7 runs. apollo is 2–3× slower than the Mac per call,
  so **use the Mac numbers for budgets**.
- **Profiling:** perf is blocked on apollo (`perf_event_paranoid=4`). I sampled with gdb
  instead: stop the process at a staggered delay and take a backtrace. The binary
  carries symbols. Samples identify where the time goes; they do not give exact
  percentages.
- **Patch experiment:** a release build of `3acab485` (baseline) against the same commit
  with the measurement patch in Appendix B. Outputs were compared with `cmp`. The patch
  was reverted, and nothing was committed.
- **App side:** I read `bob-mac-capture` at `origin/master`; a helper mapped the
  keystroke pipeline and I verified its load-bearing claims myself. I **could not
  measure in-app keystroke-to-paint latency**: the Mac has only Command Line Tools (no
  `xctrace` or Instruments), and the app's signposts are not persisted
  (`log show --signpost` returned nothing for the last two days). App-side figures below
  are therefore derived: measured subprocess time plus documented delays. Phase 0 exists
  to close this gap.
- **Swift decode cost:** measured on the Mac with a small `swiftc -O` program that
  decodes the real `~` and `+` payloads into a simplified `Decodable` model, through the
  same String → trim → Data path the app uses. The real models are richer, so treat
  these as lower bounds.

## 2. What each lane costs today

### 2.1 Per-call cost of the `bob` commands the panel spawns

| Lane (spawned per keystroke unless noted) | Example draft | Mac | apollo | Payload |
| --- | --- | ---: | ---: | ---: |
| spawn floor (`bob --version`) | — | 7 ms | 9 ms | — |
| `capture-parse` | `Call the bank +` | 10 ms | 26 ms | ~0.4 KB |
| `capture-rewrite` (on `= + ~ …`) | `Call the bank +` | — | 15 ms | — |
| `capture-complete`, type `#` | `Fix the thing #b` | 12 ms | 22 ms | 1 KB |
| `capture-complete`, Pomodoro name `=` | `=b` | 11 ms | 23–46 ms | — |
| `capture --dry-run`, plain task | `Call the bank about the fee` | 11 ms | 21 ms | 1.7 KB |
| `capture --dry-run`, routed | `Call the bank @gtd` | 10 ms | 24 ms | — |
| `capture --dry-run`, typed | `Fix the thing #build` | 37 ms | 48 ms | — |
| `capture --dry-run`, Pomodoro start | `=build` | **146 ms** | 425 ms | — |
| `capture --dry-run`, **link to an existing task** | `Call the bank @sase+<id>` | **1,660 ms** | 3,496 ms | 1.7 KB |
| `capture-complete`, `+` parent/link picker | `Call the bank +` | **153 ms** | 456 ms | 608 rows, 254 KB |
| `capture-complete`, `@` route | `Call the bank @g` | 141 ms | 455 ms | — |
| `capture-complete`, `/` Go To | `/` | 145 ms | 485 ms | 259 KB |
| `capture-complete`, `&` dependency | `Call the bank &` | **263 ms** | 520 ms | 2.4 MB |
| `capture-complete`, `~` relation | `Call the bank ~` | **353 ms** | 857 ms | 5,701 rows, 2.5 MB |
| `capture-related` (settled, 350 ms) | `Call the bank about the fee` | **250 ms** | 679 ms | — |
| `capture-targets` (show, vault events) | — | 139 ms | 449 ms | — |
| `capture-pomodoros --tasks` (show) | — | 72 ms | — | — |
| `walks` (show) | — | 319 ms | — | — |

Swift `JSONDecoder` on the Mac (lower bound): 2.5 MB `~` payload **39.5 ms**; 254 KB `+`
payload 6.4 ms.

What the table says:

- **Type completion (`#`, `=`) is already fast in bob** (11–12 ms on the Mac, close to
  the spawn floor). If those menus feel slow, the cost is in the panel's pipeline or the
  main thread, not in the completer (§2.3). That needs in-app measurement before anyone
  "optimizes" bob for it.
- **Every vault-scale lane sits at 140–350 ms on the Mac.** That cost is the world build,
  not the feature (§2.2).
- **One lane is pathological.** The existing-task link preview takes 1.66 s on the Mac.

### 2.2 Where the time goes inside bob

**Link preview: quadratic mention scan.** Eight of eight gdb samples of
`capture --dry-run -- "Call the bank @sase+<id>"` were inside
`capture::relations_mentions::plan_mention_mirrors` → `tracked_pairs` →
`task_relations::mentions::scan_mentions`. Most were in `comment_spans` /
`inline_code_spans`; one was in `id_counts_for` → `block_ids_in_markdown`. Three costs
are in the source (`src/native/task_relations/mentions.rs`):

- For every task and every line of its block, `comment_spans(&refs, &fenced, line_index)`
  re-walks lines `0..=line_index` to find `%%` comment state. That is O(lines²) per
  file.
- For every block-link span, `id_counts_for(target_file, id)` re-runs
  `block_ids_in_markdown` over the **entire target note**.
- For every task, `malformed_dependency_child` scans **to the end of the file** (it
  `continue`s instead of breaking at the block end) and calls
  `nearest_parent_list_item` on each indented line.
- `plan_mention_mirrors` runs this twice (pre-image and post-image) over every written
  note **and every note those notes link to**. For `sase.md` that pulls in
  `done/sase_done.md` (2,058 lines) and `done/bob_done.md` (2,679 lines). It also scans
  all of those files as *sources*, although `tracked_pairs` then keeps only pairs whose
  source is a written note.
- I/O is negligible: 197 `openat`s and about 10 ms of syscalls. This is pure CPU.

`scan_mentions` is shared with reconcile (`task_status_hooks/relations.rs:1133`), so the
fix also shortens `task reconcile`, the lane the Obsidian latency work found holding
`bob_sync.lock` the longest.

**`~` / `&` pickers.** These lanes run `capture_dependency_tasks::discover`, which
`read_to_string`s **every** note including `done/` with no vault cache (already filed
as `bob-cli-sl`, READY). The `~` lane then runs `dependency_graph`, which re-splits the
note into lines and recomputes `fenced_lines` over the whole note **for every task with
a block ID**: O(tasks × lines) again.

**Every vault-scale lane: the world build.** gdb samples of `+` completion and
`capture-related` sat in
`capture_targets::scan_capture_targets_inner_with_cache_policy` →
`VaultSnapshot::load_with_cache_policy`, spread across:

- `collect_markdown`: the directory walk, with 6,265 `statx` calls and 147 directories
  opened, some twice.
- `vault_cache::load_namespace_lenient` / `load_valid_envelope`: decoding the 6.9 MB
  `snapshot-facts.json`.
- `Fingerprint::from_path`, `rebuild_from_facts`, `AlbumRegistry::from_snapshot` and
  `NoteIndex::from_paths`.
- Even `drop_in_place<VaultSnapshot>`: freeing the snapshot at exit.

The vault cache helps (warm `+` is 316 ms on apollo against 502 ms with
`BOB_NO_CACHE=1`), but its floor is still a full walk, stat and decode per process.
`docs/develop/vault-cache.md` already concedes this: "Capture-related misses its 50 ms
budget", and "Task-link completion is uncached (`bob-cli-sl`)". By policy, completion is
read-only for the cache, so a lane that only completion uses can never warm its own
cache (the dilemma `bob-cli-sl` records).

The app already caches `capture-targets` in memory (`CaptureTargetsCache`) for `@`
routes. Yet `+` completion makes bob rebuild those same targets in a fresh process on
every keystroke.

### 2.3 What the panel adds around each call

The pipeline (cited from `bob-mac-capture`):

- Every edit **and caret move** schedules an analysis. Before that analysis sleeps, the
  model sets `previewState = .loading` and calls `clearPreviewOutputs()`
  (`CapturePanelModel.swift:22024-22029`). The view then shows a `ProgressView`; a code
  comment notes that "every keystroke replaces the rendered card with a spinner"
  (`:580-603`).
- After a **50 ms debounce** (`:2101`), `capture-parse` runs. Then, in parallel, the
  preview (`capture --dry-run`) and the completion (`capture-complete --all-tasks`) run.
  Completion also waits for any pending `capture-rewrite`, which fires immediately on
  `: ^ + | , . ; - = ~ \ /` (`:22098-22104`; `CapturePanelController.swift:1400-1497`).
- **Lanes kill and respawn.** A newer request in the same lane sends SIGTERM to the old
  process (`BobProcessClient.swift:2700-2718`). A lane slower than the typing interval
  therefore never completes while you type: it burns CPU and shows a spinner.
- **The picker can fetch twice.** When you have typed past `+` before the picker opens,
  the model calls `capture-complete` again at the token start
  (`CapturePanelModel.swift:11458-11460`; likewise for `^`, block IDs, task links and
  dependency pickers). That doubles the 153–353 ms cost.
- **Inline menus respawn per character.** The `#` type menu, `=` names, sections and
  drawers re-run parse and complete on every character; only picker cards filter locally
  (`updatePickerFilter`, `:13126-13155`).
- **Return interacts with all of this.** A Return pressed before the current draft's
  parse lands is dropped, except for caret Go To (`:5714-5722`). A submit attached to an
  accepted completion waits for the whole analysis, including the preview
  (`submitAfterCurrentAnalysis`, `:5547-5595`). Slow lanes therefore also delay or drop
  submits.
- **Decode and apply.** Decoding runs off the main thread, but applying parse
  highlighting and building the picker index run on the `@MainActor` model
  (`:25154-25314`, `:10303-10372`). For `~` that is 5,701 rows per open.
- **Instrumentation is thin.** Signposts exist for `parse`, `completion`, `preview`,
  `rewrite` and `capture-related`, but not for the token-start refetch. Nothing records
  keystroke-to-paint time, and no latency budget is documented for the panel.

Derived keystroke-to-answer times on the Mac (measured bob time plus documented delays;
main-thread and render time excluded):

| Gesture | Path | ≈ Mac |
| --- | --- | ---: |
| First `#` of a type | debounce 50 + parse 13 + complete 12 | ~75 ms + render |
| Next type letter (menu open) | debounce skipped; parse + complete | ~25 ms + render |
| `+` picker open | rewrite ~10 → debounce 50 → parse 10 → complete 153 (→ refetch 153) → decode | **~230–390 ms** |
| `~` picker open | … → complete 353 → decode ≥40 → index 5.7 k rows | **~470 ms+** |
| `=build` preview | debounce 50 + parse 10 + preview 146, card blank meanwhile | ~200 ms per key |
| Link-draft preview | debounce 50 + parse 10 + preview 1,660, killed by each key | **~1.7 s after the last key** |

## 3. Experiment: fixing the quadratics

The patch is in Appendix B. It makes three changes in `mentions.rs` and one in
`capture_dependency_tasks.rs`:

- Compute `%%` comment spans for all lines in **one pass per file**.
- Memoize block-ID counts **per target note**.
- Collect the owners of malformed Depends-On children in **one pass per file**. This
  only parses lines that are malformed dependency lines, which are rare.
- Split and fence each note **once** in `dependency_graph`.

Results, measured on apollo against a release build of the same commit:

| Lane | Baseline | + comment/id fix | + dependency-owner fix | Output |
| --- | ---: | ---: | ---: | --- |
| link preview `@sase+<id>` | 3,386 ms | 322 ms | **156 ms** | byte-identical |
| `~` relation completion | 587 ms | **400 ms** | (n/a) | byte-identical |
| `&` dependency completion | 367 ms | 392 ms | (n/a) | byte-identical (no change, noise) |

Projected to the Mac by the same ratio, the link preview drops from 1,660 ms to roughly
**75 ms**. That is a projection: I cannot run a Linux build on the Mac. I ran no unit
tests on the patch. The implementing phase must run the existing mention vectors
(`mn_vectors_match_rust_occurrence_pairs`) and the reconcile parity suites, and add a
scaling test (§6, Phase 1).

Further cheap wins the samples point to, not yet measured:

- Scan only *written* notes as mention **sources**; link targets need only ID counts.
- Stop the remaining whole-file walks in `links_children_of`.
- Read `note_tasks::read_settings` / Gmail config once per process; it showed up inside
  sub-bullet planning.

## 4. Options for the structural cost (the world build)

Phase 1 removes the pathological lane, but `+`, `@`, `/`, `&`, `~`, `capture-related` and
`=name` previews would still pay 140–350 ms on the Mac for each keystroke. Four ways to
remove that cost:

| | **A. Cold-path diet** | **B. App-side caches per context** | **C. Warm `bob capture-session`** | **D. FFI / staticlib** |
| --- | --- | --- | --- | --- |
| What | Binary envelope instead of 6.9 MB JSON, lazy per-lane facts, one inventory walk, skip exit-time drops | Prefetch draft-independent candidate lists on show (as with `CaptureTargetsCache` and the agenda); compose with parse | One long-lived read-only `bob` child per panel, same `capture-*` argv in, same stdout JSON out; facts kept in memory | Link bob into the app over a C ABI |
| Vault-scale lane on Mac (est.) | ~60–100 ms (walk+stat alone is ~34 ms on athena per `vault-cache.md`) | ~0 on hit, full cost on miss | ~5–30 ms | ~5–30 ms |
| Correctness risk | Low | Medium: one invalidation story **per context**, in Swift | Medium: one invalidation story, in Rust, testable on Linux | Low semantics, high build risk |
| Swift work | None | Large and growing (every new vault-scale context) | One transport plus lifecycle | Large (C header, `aarch64-apple-darwin` cross-build) |
| Contract churn | None | New draft-independent endpoints per context | None (argv and bytes unchanged) | New C API |
| Thin-client decision | Fine | Fine, but drifts toward app-side semantics | Explicitly allowed: "reopening can change the transport (a daemon, FFI), never add a second grammar" | Rejected before |

I recommend **C, after A's cheap parts**:

- **It fits the tooling.** Swift lands only through macOS CI because agent hosts have no
  Swift toolchain, so every app-side cache (option B) is expensive to build and to keep
  correct. A session puts all caching in Rust, where agents can test it.
- **It is a well-trodden shape.** This is the Language Server Protocol pattern: a thin
  editor asks one semantic authority for completion, diagnostics (spans), code actions
  (rewrites) and previews, and that authority keeps the workspace index warm. The
  single-grammar rule survives unchanged.
- **It removes the policy dilemma.** The session's memory *is* the cache. Completion
  stays read-only on disk, and `bob-cli-sl`'s "which writer populates the facts"
  question goes away for the panel.
- **Spawn was never the problem.** The thin-client decision rejected a daemon because a
  spawn "measured about 5 ms". That is still true (7 ms), but the per-spawn world build
  is not cheap. Its stated reopen condition ("spawn latency measured on the Mac breaks
  live preview") has effectively fired, for a different reason than it anticipated.
- **Option A alone cannot meet a 50 ms budget on the Mac.** Walk, stat, spawn and decode
  leave no headroom, and the vault grows. Its cheap parts (exit without dropping the
  snapshot, a single inventory walk) are still worth doing because they also speed every
  scanning command.

**Session design sketch** (for the planner, not a spec):

- **Command:** `bob capture-session --stdio`, a new frozen-sibling `capture-*` name.
  This is additive, as `cli_rules` requires; nothing is nested under `bob capture`.
- **Protocol:** JSON lines. A request is
  `{"id": n, "argv": ["capture-complete", "--all-tasks", "-c", "15", "-f", "json", "--", "…"]}`
  plus a `{"cancel": n}` message. A response is `{"id": n, "exit": 0, "stdout": "…",
  "stderr": "…"}` carrying **the exact bytes the CLI prints**. App decoders do not
  change, and every response is diffable against the spawned CLI in tests.
- **Scope:** read-only lanes only (`capture-parse`, `-complete`, `-rewrite`,
  `--dry-run`, `-related`, `-targets`, `-pomodoros`, `walks`). **Submit stays a fresh
  `bob capture` process.** Its existing "note changed on disk since planning → abort"
  check stays the safety net, so a stale session can at worst show a stale preview,
  never write one.
- **Warm state:**
  - The `VaultSnapshot`, capture targets, the dependency-task discovery, the related
    corpus and the type/theme catalog, each memoized per vault generation.
  - Config and "today" are re-checked per request (cheap).
  - Invalidation: FSEvents on macOS and inotify on Linux (the `notify` crate) mark dirty
    paths. A full revalidation runs on panel show, after every submit, and on wake or
    day change, mirroring the agenda's stale-while-revalidate rules.
- **Lifecycle:**
  - The app starts the session on panel show (and pre-warms it at launch), restarts it
    when the executable's identity changes (the app already computes `identityToken`),
    and falls back to spawning per call on any session failure.
  - The session exits after an idle timeout.
  - Memory: one-shot peak RSS for `+` is 54 MB (29 MB for parse), so expect ~60–100 MB
    resident on the 8 GB Mac. Measure it.
- **Lanes:** run concurrently on threads sharing an `Arc` snapshot; cancellation is
  per request.
- **Gate:** a parity suite that runs every golden `capture-*` fixture through both
  transports and requires byte-identical stdout.

## 5. Critique of the plan

**Is this a good idea?** Yes. The capture panel is the most-used Bob surface on the Mac,
the worst costs are fixable (one is a 20× algorithmic fix), and Bryan's instinct to
lock in the result with a decision is right. I would change four things about how the
request is framed.

1. **"Completion and preview are slow" covers three different problems** (§ Bottom
   line). Without measurement, one tends to tune the wrong layer:
   - shaving the Swift debounce does nothing for a 1.66 s preview;
   - building a daemon first leaves the quadratic in place, and it would still cost
     ~1.6 s, now inside the session;
   - "optimizing" the `#` type completer in bob is pointless at 12 ms.

   Fix the layers in order of cost to value: algorithm, then scheduling and
   presentation, then transport.
2. **A decision memory without enforcement will not keep performance in mind.** This
   repo already proves it. `similar-tasks-are-a-settled-heads-up` states "The related
   lane's p95 on the Mac is at most 50 ms", measured at 43.5 ms in October; today it is
   250 ms on the Mac, and only a footnote in `vault-cache.md` noticed. The memory must
   come with a benchmark that measures the lanes, CI gates that are independent of
   machine speed (scaling ratios, operation counts), and a rule that capture plans show
   before/after numbers.
3. **Perceived latency is half the problem**, and the request does not name it. A
   preview that blanks to a spinner on every key feels slow even when bob answers in
   11 ms. Holding the last good preview costs nothing in bob.
4. **Write the decision after the numbers exist.** Decision records must cite checkable
   evidence and are immutable once accepted. Write the budgets after Phase 0/1 measure
   them on the Mac, and record the session (if adopted) as its own decision that partly
   supersedes the thin-client record's "daemon judged premature" alternative.

### Adjusted requirements (my changes, flagged)

- **[ADJUSTED — scope]** Cover every keystroke lane, not just `+`, `#`, `=` and preview:
  `@`, `/`, `&`, `~`, `((`, `^`, the settled `capture-related` lane, and
  `=name`/`x=` previews. They share the same world-build cost.
- **[ADDED — perceived latency]** The panel never replaces a valid preview or completion
  with a spinner while a newer answer computes. It holds the last good answer, marks it
  as updating, and swaps when the new answer lands.
- **[ADDED — numeric success criteria, measured on the Mac]** p95, warm, real vault:
  - type-menu keystroke to rows painted: ≤ 50 ms;
  - picker open to rows painted: ≤ 100 ms;
  - picker filter keystroke: ≤ 16 ms (local, as today);
  - preview settled after the last key: ≤ 150 ms;
  - `capture-related`: ≤ 50 ms (the existing gate);
  - no lane spawns more than one process per keystroke.

  Re-baseline these in Phase 0 before freezing them into the decision.
- **[ADDED — enforcement]** A capture-lane benchmark (`scripts/dev/bench_capture`, or a
  `capture` suite in `bench_scans`) with fixed drafts per lane, runnable on the Mac over
  SSH. Plus CI scaling tests: a synthetic note with N and 4N tasks must take less than
  ~6× as long (catches quadratics on any host). Plus in-app keystroke-to-paint signposts
  and a rolling p50/p95 in Settings › Diagnostics (metadata only).
- **[ADDED — non-goals]** No grammar or JSON schema changes and no Swift-side semantics.
  The `capture-*` contract may only grow additively. Submit latency is out of scope but
  must not regress.
- **[ADJUSTED — memory timing]** The decision memory lands with Phase 1's evidence, not
  first. If the plan follows the memory routing rules, it can default its memory decision
  to `true` by quoting Bryan's request ("As a part of this change, we should add an
  excellent decision memory that helps make sure that future agents keep performance in
  mind when working on the capture panel.").

**Would I take a different approach?** Not a different goal: a different order and a
different deliverable for the memory. I would not start with a daemon or with Swift
tuning; I would start with the measured quadratic (hours of work, 20×) and the
benchmark. I would also make the memory a *budget plus rules plus gate* record rather
than an exhortation.

## 6. Recommended solution

One epic, four phases. Phases 1 and 2 are independent and can run in parallel; Phase 3
depends on Phase 0's benchmark.

**Phase 0 — Measure (small; bob-cli + Mac).**

- Add the capture-lane benchmark: every lane in §2.1 with fixed drafts, run on the Mac
  and on athena, reporting p50/p95, peak RSS and payload bytes. Record a baseline
  artifact.
- In the app: add keystroke-to-paint signposts per lane, a signpost for the token-start
  refetch, and a Diagnostics readout. Ask Bryan for one `log stream --signpost` session
  while typing real drafts, to settle the open question of where `#`/`=` menu time goes
  in the app.

**Phase 1 — bob algorithmic fixes (medium; bob-cli only, no contract change).**

- Land the Appendix B linearizations properly:
  - comment spans once per file;
  - ID counts per target;
  - malformed-dependency owners once per file;
  - `dependency_graph` split and fence once per note;
  - mention sources limited to written notes.
- Give `discover` the cached facts (`bob-cli-sl`), or defer that to Phase 3, which
  subsumes it.
- Remove repeated inventory walks inside one process, and exit without dropping large
  snapshots (`std::process::exit` after flushing output, or `mem::forget` on the
  CLI path).
- Add CI scaling tests for `scan_mentions`, `dependency_graph` and capture
  `--dry-run`.
- Run the mention vectors, the reconcile parity suites, and a golden byte-identity check.
- Expected: the link preview goes from ~1.7 s to ~75 ms on the Mac, `~` gets ~30%
  faster, and reconcile gets faster as a side effect.

**Phase 2 — Panel scheduling and presentation (medium; Mac only).**

- Hold the last good preview and rows while updating; never spinner-swap per key.
  Caret-only moves never touch the preview.
- Replace the fixed 50 ms debounce plus kill-and-respawn with **leading edge and latest
  wins**: send immediately when the lane is idle; while a request is in flight, keep
  only the newest draft and send it when the request returns. Do not SIGTERM a request
  merely because a newer one arrived. This stops slow lanes from starving.
- Ask for picker candidates at the token start in the **first** request (the parse
  already reports the picker need), so the refetch disappears.
- Keep `@`-route answers from `CaptureTargetsCache`, and add the same snapshot reuse for
  re-opening the same picker scope within one panel session. That is reuse of what bob
  returned, which the thin-client decision allows.
- Audit Return-while-parsing (`:5714-5722`) so a fast Return is queued rather than
  dropped once lanes are fast.

**Phase 3 — Warm read-only session (large; bob-cli first, then Mac).**

- Implement `bob capture-session --stdio` per §4, with a byte-parity suite against the
  spawned CLI, FSEvents/inotify invalidation, and revalidation on show, after submit and
  on day change.
- Then the app transport: start on show, restart on identity change, fall back to
  spawning.
- Go/no-go: if Phases 1 and 2 already meet the budgets on the Mac, stop. I expect they
  will not for `+`, `@`, `/`, `&`, `~` and `capture-related` (140–350 ms of world build
  per call today).
- Write a new decision that partly supersedes `mac-capture-is-a-thin-client` (its
  rejected "resident daemon" alternative) and replaces the "in-app index" escalation in
  `similar-tasks-are-a-settled-heads-up`.

**Optional Phase 4 — Picker payload diet.**

- Measure whether the 2.4–2.5 MB `~`/`&` payloads still matter once they come over a
  warm pipe.
- If they do, drop redundant per-row fields and cache decoded rows per vault generation,
  or move to server-side top-K with a query per filter keystroke. That last option is a
  behavior change to the local-filter contract in `docs/task-pickers.md`.

### Proposed decision record (draft — file it in Phase 1 with real numbers)

Keyword `capture-keystrokes-have-latency-budgets`. Roster line: *"Capture panel
keystroke lanes have measured Mac latency budgets; per-keystroke work never scales with
the vault or with tasks × lines; capture plans show bench before/after and CI gates
catch regressions."*

> # Capture Keystrokes Have Measured Latency Budgets
>
> **Applies to.** Bob Mac Capture's capture panel (scheduling, presentation) and every
> bob-cli `capture-*` read lane it calls per keystroke or settle (`capture-parse`,
> `capture-complete`, `capture-rewrite`, `capture --dry-run`, `capture-related`), plus
> any future capture feature that adds work to those lanes.
>
> **Claim.**
> 1. **Budgets.** On the reference Mac (8 GB M1) against the real vault, warm, p95:
>    a type-menu keystroke paints rows within 50 ms; a picker opens within 100 ms and
>    filters within one frame; the live preview settles within 150 ms of the last key;
>    `capture-related` answers within 50 ms. bob-side, a `capture-*` read call costs at
>    most 25 ms for draft-local lanes and 50 ms for vault-scale lanes (measured by
>    `scripts/dev/bench_capture`; numbers set from the Phase 0/1 baseline).
> 2. **Nothing per keystroke scales with the vault.** Vault-wide facts come from warm,
>    validated state (the capture session's memory or the vault cache), rebuilt at most
>    once per vault change — never per call.
> 3. **Nothing scales with tasks × lines.** Per-file structures (fences, comment spans,
>    block-ID counts, parent maps) are derived once per file, never once per task or per
>    link.
> 4. **Never blank, never starve.** The panel holds the last good preview and rows until
>    a newer answer lands; a slow lane runs latest-wins, not kill-and-respawn; one
>    keystroke spawns or sends at most one request per lane.
> 5. **Every capture change states its lane cost.** A plan that adds a capture lane, a
>    vault-wide input to an existing lane, or a larger payload names the lane and shows
>    bench before/after. A budget miss or a >20% bench regression blocks landing unless
>    a new decision records the trade.
> 6. **The boundary stays thin.** Speed comes from algorithms, warm state, and
>    scheduling — never from a second grammar or Swift-side semantics
>    ([[decisions:mac-capture-is-a-thin-client]]).
>
> **Why.** Measured 2026-12-02 (`research:202612/capture_panel_performance/…`): spawn
> costs 7 ms, but each vault-scale lane rebuilt vault facts per call (140–350 ms on the
> Mac); a quadratic mention scan made link previews cost 1.66 s per keystroke and fell
> to ~1/20 with per-file derivation and byte-identical output; and the related lane's
> accepted 50 ms gate had silently become 250 ms because no gate measured it. Rejected:
> **debounce tuning only** (hides nothing a 1.7 s lane costs); **app-side caches per
> context** (one Swift invalidation story per picker, CI-only to verify); **FFI**
> (already rejected); **a memory rule without a bench and CI gate** (the related-lane
> regression is the counterexample).
>
> **Cost.** A benchmark and scaling tests to maintain; Mac measurements need the lid open
> (roost); budgets can block or reshape features; the session adds a long-lived process
> and an invalidation story.
>
> **Reopens when.** The reference Mac changes, the vault grows past ~2× today's size
> (re-baseline), or Bryan explicitly accepts a slower lane for a feature.
>
> **Evidence.** This research; the Phase 1 commits and bench artifact; the parity and
> scaling tests.

Notes on the memory itself:

- Keep it a **decision** (on-demand roster, consulted before capture plans per
  `decisions:decision-rules-are-read-at-planning-time`), not core memory: the CI gates
  carry the enforcement, so it need not cost every turn.
- Put the how-to (benchmark commands, thresholds file, signpost names) in
  `docs/develop/` and the Mac `docs/diagnostics.md`, and link to it from the record.
  Records are not runbooks.

## Appendix A — Reproduce

```bash
# Mac (sanitized env like the app): medians of warm runs
unset DATE; B=$HOME/.cargo/bin/bob
D="Call the bank +"; $B capture-complete --all-tasks --cursor ${#D} --format json -- "$D"
$B capture --dry-run --no-clip --format json -- "Call the bank @sase+<existing-id>"
D="Call the bank ~"; $B capture-complete --all-tasks --cursor ${#D} --format json -- "$D" | wc -c
# Linux sampling without perf: stop the process at a delay and take a backtrace
gdb -q -batch -ex 'handle SIGSTOP stop print' -ex run -ex 'bt 40' --args bob capture --dry-run ... &
sleep 0.3; kill -STOP "$(pgrep -n -f '^.*bob capture')"
```

## Appendix B — Measurement patch (not committed; for the Phase 1 implementer)

A summary of the diff against `3acab485` that produced §3's numbers:

- **`src/native/task_relations/mentions.rs`**
  - Added `all_comment_spans(lines, fenced) -> Vec<Vec<Range>>`, a single forward pass
    that yields, for every `i`, exactly what `comment_spans(lines, fenced, i)` returns.
  - `scan_mentions` builds it once per file and indexes into it.
  - Added a `target_id_counts: BTreeMap<PathBuf, BTreeMap<String, usize>>` memo that
    replaces `id_counts_for`.
  - Added `malformed_dependency_owners: BTreeSet<usize>`, built once per file from
    non-blank, unfenced lines where `parse_dependency_line` is `Malformed`, mapped
    through `nearest_parent_list_item`. Then `malformed_dependencies =
    has_task_tag(source_line) && owners.contains(&task.line_index)`. This is equivalent
    because a parent from `nearest_parent_list_item` is always shallower and earlier
    than its child.
- **`src/native/capture_dependency_tasks.rs`** (`dependency_graph`)
  - Read each note once up front.
  - Memoize `(lines, fenced_lines)` per note instead of recomputing per task.

The outputs of the three changed lanes were `cmp`-identical to the baseline. The full
diff (101 added and 14 removed lines) is attached as
`capture_panel_performance__cld_measurement.diff`. It was written for measurement, not
review: it leaves the old helpers in place behind `#[allow(dead_code)]` and has no new
tests.

## Appendix C — Decisions and work consulted

- `decisions:mac-capture-is-a-thin-client`: the transport may change, the grammar may
  not; its "daemon premature at 5 ms spawn" rationale.
- `decisions:similar-tasks-are-a-settled-heads-up`: the 50 ms related-lane gate (broken
  today), and the "in-app index" escalation.
- `decisions:idle-capture-shows-ledger-agenda`, `hidden-walk-marks-refresh-on-show`: the
  precedent for in-memory stale-while-revalidate keyed on filtered vault events.
- `decisions:capture-expands-unique-type-prefixes`,
  `capture-type-expansion-types-the-lead`: the type menu depends on bob's `auto_apply`
  per keystroke, which is why bob must stay in the loop and be fast, rather than the
  app filtering locally.
- `decisions:bob-cli-releases-ride-a-daily-train`: changes ship through the daily train.
  A session is an additive CLI surface, not a `!` break.
- Beads:
  - `bob-cli-s9` (the Obsidian latency epic; its scope does not cover the panel's
    keystroke lanes);
  - `bob-cli-sl` (task-link discovery uncached, READY; subsumed by Phase 3 or done in
    Phase 1);
  - `bob-cli-5v` (an earlier fix to eager vault reads in capture).
- Prior research: `202611/bob_obsidian_mac_latency/` (Mac memory pressure; "spawn itself
  is only 6–15 ms" — confirmed here at 7 ms).
