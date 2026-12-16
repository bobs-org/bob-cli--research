# Highest-impact bob-cli task beads for one sequential fix epic (cld)

> **Research query:** Identify the highest-impact sase task beads for bob-cli and rank
> them in the order they should be worked. The planner turns the list into an epic whose
> phases run strictly one after another; the epic lander verifies the fixes and closes
> the beads.

**Researcher:** cld · **Date:** 2026-12-16 · **Evidence SHAs:** bob-cli `edd11bf3`,
bob-plugins `6f216e07`, bob-mac-capture `5248f317`, installed `bob 0.9.1+34.g36c7ed8`
(25 commits behind bob-cli HEAD; none of them touch the reconcile/cancel code tested
below).

## Bottom line

**Build a 10-phase epic that closes 20 beads (19 fixes plus 1 duplicate).** The work
falls into three groups:

1. **Silent data loss in the live vault (phases 2–3, four beads).** `bob task reconcile`
   deletes authored text: an indented paragraph under a canceled or blocked link, and a
   whole prose line whose completed link is a duplicate. I reproduced both today in a
   scratch vault with the installed `bob`. Cron runs `bob tick` every 5 minutes on the
   vault, and its `tasks` step runs `bob task reconcile`
   (`src/native/tick/catalog.rs:194`). So this deletion happens unattended and leaves no
   trace. Direct cancel has two more defects of the same kind: it deletes authored notes,
   and it breaks a list item. All four violate the accepted
   `decisions:consumption-keeps-notes-and-recorded-time`.
2. **The recurring tax on every agent's gates (phases 1, 4–6, 8–10, fourteen beads plus
   one duplicate).** In December alone, ready `ci`/`flake`/docs-headroom beads collected
   about 75 independent +1s:
   - `s2` alone has 13. `bob-cli-3w` has 36 over its lifetime.
   - **Doc word caps.** Eleven source reference pages across the three repos sit at
     5998–6000 of 6000 words. Agents now trim pages before they can add anything, and
     some leave contracts undocumented: yz.3 could not add two capture JSON contracts.
   - **Test flakes.** Load-sensitive or badly isolated tests keep failing the full
     `just check` and `npm test` runs.
   - **Stale binary in shared builds (`wx`).** bob-plugins `docs:check` builds bob-cli
     into the caller's shared `CARGO_TARGET_DIR`. A later `just check` can then pass
     against an old `bob` binary.
3. **One broken user feature (phase 7).** Every same-note Task Split rolls back. I
   reproduced the anchor resolving to `null`.

Master CI is green (run 49719447596 at `02f9dc36`: lint, ubuntu, macOS, and package all
passed), so no phase has to fix a red build first. Three highly corroborated `ci` beads
(`tf`, `fo`, `x6`) are already fixed. I re-checked each one today, and the lander should
close them as stale rather than give them phases. See
[Lander's stale-close list](#landers-stale-close-list).

## Ranked list

Rank order is work order. Phase 1 comes first even though it is not the biggest harm: it
stops false-green `just check` runs, and every later phase relies on those runs to verify
its fix.

| Rank | Phase | Bead | Type · size | Repo(s) | Defect | Verification today |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 1 | `bob-cli-wx` | bug · S | bob-plugins | `scripts/docs-check.sh` runs `just docs-check` in its cache clone with the caller's `CARGO_TARGET_DIR`. bob-cli's `debug/bob` and `libbob_cli` get relinked from the clone, so a later `just check` can pass against a stale binary, or fail 13 tests | Code read (`docs-check.sh` exports nothing, runs `just docs-check` in the cache clone); two independent +1 repros (false green on 12-14, 13 false failures on 12-15) |
| 2 | 2 | `bob-cli-xd` | bug · S | bob-cli | Reconcile deletes an authored prose line whose completed link is already in the destination entry | **Reproduced**: `- Prose line I wrote mentioning [[tasks#^dup]] and more words` under a later open entry disappears completely |
| 3 | 2 | `bob-cli-xc` | bug · S | bob-cli | Reconcile deletes an indented paragraph under a canceled or blocked link bullet, because only child *list items* count as notes | **Reproduced**: `My indented paragraph about gone that I wrote.` is deleted along with the canceled link bullet |
| 4 | 3 | `bob-cli-xb` | bug · S | bob-cli (+ bob-plugins vectors) | Cancel prune turns `- [[a]], [[b]]` into `-, [[b]]` | Code-traced in `remove_token_and_normalize_gap` (`src/native/task_cancel/prune.rs:305-335`): the left trim eats the list marker's space |
| 5 | 3 | `bob-cli-xa` | bug · M | bob-cli + bob-plugins | Direct cancel (Task Card, cancel labels, project cancel cascade) deletes a link bullet together with its authored subtree, so reconcile and cancel disagree about the same bullet | Code-confirmed: `prune_daily` runs `deleted_lines.extend(matched.bullet_line..matched.subtree_end)` (`prune.rs:167`) with no keep-notes branch. **Needs Bryan's confirmation** (see [open questions](#open-questions-with-recommended-defaults)) |
| 6 | 4 | `bob-cli-s2` | ci · S→M | bob-cli | `docs/reference/json-outputs.md` is at **5999/6000** words. Each new JSON row needs a trim first, and yz.3 had to leave two contracts out of the page | Measured with `bob_docs.markdown.count_words` at `edd11bf3`: 5999. 13 +1s, all in December |
| 7 | 5 | `bob-cli-rs` | feature · S | bob-plugins | `docs/bob-navigation-hotkeys.md` is at **5998/6000**. It went over the cap three times (6077, 6026, then trimmed back) | Measured: 5998 at `6f216e07`. 5 +1s |
| 8 | 6 | `bob-cli-s6` | flake · L→S | bob-cli | Diagram swap tests share `bob-cli-diagrams-swap-native-<pid>`, so parallel tests delete each other's `results.json` | Code-confirmed (`diagrams.rs:1291-1305` path is name + pid only). Six `highlights_ref` test modules use the same pid-only helper: `return_links`, `diagrams`, `stamp`, `table_layout`, `create`, `image_guard` |
| 9 | 6 | `bob-cli-u1` | flake · L→S | bob-cli | A callouts filter test receives another test's output: `bob-callouts-{pid}-{nanos}` collides between libtest threads | Same root-cause family as `s6` (from the bead's +1 audit) |
| 10 | 6 | `bob-cli-xo` | flake · S | bob-cli | `warm_task_facts_rehydrate_clock_and_dependency_state` depends on ctime advancing within a 4 ms kernel tick | Test still present (`src/native/dataview/tasks/index.rs:555`). Reproduced in 1 of 3 full-lib runs by yz.3 |
| 11 | 6 | `bob-cli-gd` | flake · S | bob-cli | `__complete` CLI tests run on the 150 ms production deadline and return empty output under suite load | Still live: `stats.rs`, `stats_clock.rs`, `albums_update.rs`, `snooze.rs`, `help.rs`, `completion/zsh_adapter.rs` call `__complete` without `bob_completion_command()` |
| 12 | 7 | `bob-cli-ye` | bug · S | bob-plugins | Every same-note Task Split rolls back ("Split task anchor could not be resolved") because the staged task text keeps its `\n` | **Reproduced** through the harness: `navResolveSettledTaskAnchor(after, {text: "…^ping-alice\n"})` returns `null`. The stripped form resolves to line 3. Code at `653-plugin-task-split.js:833-841` is unchanged |
| 13 | 8 | `bob-cli-gz` | flake · S | bob-cli | `september_shaped_vault_finishes_fast` asserts wall-clock `< 250` ms | Assertion still at `capture_pomodoros_agenda.rs:2825`. Most recent failure was at 261 ms (12-15) |
| 14 | 8 | `bob-cli-hr` | flake · S | bob-cli | `ref_library` extra-pass vs additive wall-clock ratio (`<= additive * 20`) | Assertion still at `src/native/ref_library/tests.rs:1118` |
| 15 | 8 | `bob-cli-rf` | flake · S | bob-cli | The `install_ui` live PTY test misses the 80 ms `compiling dependencies 87/235` frame under the 100 ms frame throttle (`just check-scripts`) | 4 +1s, 3 of them in December. CI passes it, so it fails only on loaded hosts |
| 16 | 9 | `bob-cli-3w` | flake · S | bob-plugins | The seam test "ranker cpu clock charges cpu work, not descheduling" charges a 50 ms `Atomics.wait` park at 17–32 ms CPU under load | Test still at `test-navigation-dependencies-stage-entry-and-view.cjs:629`. Node 22.14 has no `process.threadCpuUsage`, so the fallback `process.cpuUsage` counts the whole process. **36 +1s** |
| 17 | 9 | `bob-cli-rh` | flake · L | bob-plugins | Task-link marks "viewport-limited build over a 1,000-line note stays fast" exceeds its 25 ms CPU limit when run inside the parallel unit stage | 3 December +1s. Isolated reruns pass 37/37 |
| 18 | 10 | `bob-cli-vi` | flake · S | bob-plugins | Nav-groups tree index: 8,000 files exceed the 30 ms best-of-5 CPU budget (measured 31.0–32.4 ms) under host load | 4 December +1s |
| 19 | 10 | `bob-cli-m1` | flake · S | bob-plugins | Dependency-stage 200/400/1000 growth ratio takes one cold `hrtime` sample per size | Still cold wall-clock (`test-navigation-dependencies-stage-performance.cjs:67-91`). 13 +1s |
| 20 | 10 | `bob-cli-pg` (+ `bob-cli-z7` duplicate) | flake · S | bob-plugins | `api.taskLinks` typed-keystroke p95 ≤ 12 ms and session-open ≤ 50 ms budgets miss under load | `z7` (filed 12-16) describes the same node as `pg`. Fold it in and close it as a duplicate |

**Cut line.** Phases 1–6 are the core (12 beads). If the epic must shrink, cut from the
bottom: phase 10, then 9, then 8. Keep phase 7, which is small and is the only remaining
user-facing defect.

## Phase plan

Every phase:

1. Confirm the bead is still `ready` and unowned.
2. Write the failing regression first, or for flakes, show the race or load sensitivity
   deterministically.
3. Apply the smallest fix that meets the existing contract.
4. Run the repo gates: `just check` for bob-cli; `npm test`, `npm run build:check`, and
   `bob plugins sync` (when `src/` changes) for bob-plugins.

### Phase 1: keep docs-check from poisoning the caller's build (`wx`)

When `scripts/docs-check.sh` runs against the **managed cache clone** (not a
caller-supplied `BOB_CLI_DIR`), it should give the clone a private target directory, for
example `$cache_root/target`. When `BOB_CLI_DIR` is the caller's own checkout, the shared
dir is fine.

**Acceptance:** after a bob-cli source edit, `npm run docs:check` in bob-plugins followed
by `just check` in bob-cli rebuilds the edited lib. A regression script proves that the
caller's `$CARGO_TARGET_DIR/debug/bob` mtime and hash are unchanged by docs:check.

This goes first because phases 3–5 and 7–10 touch bob-plugins and may run `docs:check`.
Until it lands, any such phase must `touch src/lib.rs` before its final bob-cli
`just check`.

### Phase 2: reconcile keeps authored text (`xd`, `xc`)

Both bugs are in `src/native/task_status_hooks/structure.rs`.

- **`xd`:** in `plan_structural_changes`, delete a duplicate completed-link bullet only
  when it is `dedicated` (the guard already exists for canceled lines). On a line with
  other text, keep the line. Recommended default: strike the link in place, matching the
  retirement elsewhere on the same line. Check `plan_duplicate_line_removals` for the
  same gap.
- **`xc`:** in both the canceled-link pass and blocked-link consumption, count any
  nonblank indented continuation line as an authored note. Keep the bullet and turn the
  link into the task's plain text, using the existing keep-notes branch. Remove the
  bullet only when nothing but blank lines would be lost.

**Acceptance:** my two scratch shapes ([Method](#method-and-evidence)) become CLI tests
in `tests/cli/task_status_hooks/structure.rs`. The tests also check that:

- the dry run and the live write agree;
- a second reconcile changes nothing;
- note-less bullets are still removed;
- the `removed_canceled_references` JSON is unchanged in shape.

Update the rule table in `docs/task-status-hooks.md` and the `bob task reconcile --help`
sentence "A bullet holding only such links is removed when no child list item survives".
That change in wording is intended.

Governing decisions: `decisions:consumption-keeps-notes-and-recorded-time`, which
rejects "remove a link-only bullet with its full subtree", and
`decisions:task-block-anatomy`.

### Phase 3: direct cancel keeps notes and the list marker (`xb`, `xa`)

- **`xb`:** `remove_token_and_normalize_gap` must never trim into the list marker's own
  space. Reuse reconcile's `link_removal` rule in `structure.rs`, which does not have
  this bug.
- **`xa`:** give `prune_daily`'s callers the keep-notes rule that reconcile already
  uses: surviving notes keep the bullet, and the link becomes the task's plain text. The
  callers are `task_cancel/mod.rs` (Task Card cancel, cancel labels) and
  `project_cancel/cascade.rs`.
- Leave `task_merge/plan.rs` alone, as the bead says.
- Add vectors to `tests/fixtures/task_cancel/vectors.json`. Copy the file byte for byte
  to `plugins/bob-navigation-hotkeys/scripts/fixtures/task_cancel/vectors.json` and make
  `scripts/test-navigation-task-cancel-vectors.cjs` pass. That means passing `keepNotes`
  from the JS cancel callers and checking the JS prune for the `xb` marker bug.
- Update `docs/projects.md` and `docs/task-status-hooks.md`, which currently document the
  difference.

**Acceptance:** cancel and reconcile produce identical bytes for the same bullet, the
`- [[a]], [[b]]` vector keeps `- [[b]]`, the plugins are synced, and the project-cancel
cascade (`decisions:project-cancel-takes-its-work`) still prunes note-less links.

### Phase 4: give json-outputs real headroom (`s2`)

Split `docs/reference/json-outputs.md` by command family. Moving the capture-family
contracts (`capture`, `capture-parse`, `capture-complete`, `capture-session`) to their
own reference page is the split the bead's +1s keep suggesting. Restore at least 300
words of headroom on each resulting page. Keep every heading anchor other pages link to,
or update the links.

Then add the two contracts yz.3 could not fit:

- the `task_type` completion row's optional `rewrite {replacement, cursor_after, label,
  message}`;
- the `edge #<tag> type_not_configured` capture-parse `DiagnosticRewrite`.

**Acceptance:** `just docs-check` passes every gate, and both pages report ≥ 300 words
of headroom.

### Phase 5: give bob-navigation-hotkeys real headroom (`rs`)

In bob-plugins, move one self-contained family (the `n` link walk or the Section Map) to
its own reference page linked from the hotkeys page, keeping anchors. Run
`npm run docs:gen`, `npm run docs:check` (which runs bob-cli docs-check through the
phase 1 fix), and `bob plugins sync`.

**Acceptance:** ≥ 300 words of headroom, and both docs gates are green.

### Phase 6: isolate bob-cli tests that share state (`s6`, `u1`, `xo`, `gd`)

- **`s6` / `u1`:** make every pid-only or pid+nanos test `TempDir` helper in
  `src/native/highlights_ref/` unique per call, with a process-wide counter or
  `tempfile`. Six modules carry the pid-only helper; callouts carries the nanos variant.
- **`xo`:** change the rewritten file's size or its old mtime so the cache fingerprint
  changes without depending on ctime.
- **`gd`:** route the listed `__complete` tests through `bob_completion_command()`.
  Leave any test that intentionally exercises the production deadline (check `help.rs`
  and `completion/zsh_adapter.rs`) pinned explicitly and documented.

**Acceptance:** this is test-only. Run `cargo test --workspace` with
`RUST_TEST_THREADS=16` three times back to back on a loaded host with zero failures in
these nodes, and include a demonstration that the two `swap_native` callers no longer
share a directory.

### Phase 7: same-note Task Split anchors the new task (`ye`)

Strip the line ending (`taskSplitStripEnding`) before the block-ID lookup and the
identity text in `applyTaskSplitSameNote`. Add a gesture test that drives the full
same-note split through a settled write. The existing "same-note split applies in one
undoable transaction" test stops at `applyEditorContentTransaction`, which is why it
missed this. Run `npm run build`, `npm test`, and `bob plugins sync`, then confirm once
in real Obsidian.

**Acceptance:** the split lands, the cursor sits on the new task, there is one undo
group, and no rollback notice appears.

### Phase 8: replace bob-cli wall-clock budgets with load-insensitive checks (`gz`, `hr`, `rf`)

Follow the bead guidance and keep meaningful coverage. Prefer work-count assertions,
with the neighbouring read-count test in `capture_pomodoros_agenda` as precedent. Use
best-of-N CPU or warmed medians, or move a deliberate latency benchmark out of the
default suite. For `rf`, make the PTY transcript test check phase order instead of
depending on a specific throttled frame.

**Do not just raise limits.** Each budget must still fail on a deliberate 3× slowdown,
proven by an injected-delay probe the way `3w`'s previous fix did.

### Phase 9: bob-plugins unit-stage CPU guards (`3w`, `rh`)

- **`3w`:** the seam test is only valid when `process.threadCpuUsage` exists. On the
  `process.cpuUsage` fallback, either skip the parked-sleep half with a reason or assert
  `parkedCpu < spinCpu` rather than an absolute 16 ms.
- **`rh`:** move the viewport CPU guard into the serial `test:perf` stage, or measure it
  through `scripts/cpu-work-perf-support.cjs` with warm-up and best-of samples.

**Acceptance:** three consecutive full `npm test` runs at host load ≥ 15 with these nodes
green, and an injected slowdown still fails both nodes.

### Phase 10: bob-plugins serial perf stage under host load (`vi`, `m1`, `pg`; close `z7` as a duplicate)

- **`m1`:** warm up, then take the best-of or median of several samples per size, and
  keep the growth assertion.
- **`vi` / `pg`:** these already run serially, so the noise comes from other agents on
  the host, not from this suite. Adopt one shared policy in `cpu-work-perf-support.cjs`.
  Recommended default: run a short calibration spin in the same process, and on a miss
  re-measure once and scale the budget by the observed host slowdown, capped at 2×. The
  failure message must report the raw samples, the calibration, and the load.
- Keep `bob-cli-vq` (host-normalized editor ceilings) and `bob-cli-w5` out of scope
  unless the shared helper covers them for free.

## Ground rules for the planner and lander

- **Strictly sequential.** Each phase gets an explicit dependency on its predecessor, and
  only one implementation phase runs at a time.
- **Release train.** Never edit `Cargo.toml` versions or `CHANGELOG.md`
  (`decisions:bob-cli-releases-ride-a-daily-train`). No phase here changes a CLI/JSON
  contract shape. Phase 4 only moves documentation, and phase 2's JSON output stays
  additive at most.
- **Cross-repo.**
  - Phases 1, 3, 5, 7, 9, and 10 touch bob-plugins: edit the linked repo, run
    `npm ci` first in a fresh checkout, and run `bob plugins sync` after `src/` changes.
  - No phase touches bob-mac-capture. That is deliberate: Mac changes need the exact-SHA
    macOS CI watch, which is why `wt` is a near miss.
- **Active epics.**
  - `bob-cli-z0` (universal note snapshots) is landing right now, and it touches
    `highlights_ref` and snapshot code. Phase 6's temp-dir edits in `highlights_ref`
    tests are test-only, but they must rebase on z0's latest master.
  - The twelve snapshot bugs filed on 12-16 (`101`, `102`, `103`, `zk`–`zz`) are z0
    follow-ups. They are deliberately excluded so this epic does not race z0.
  - `bob-cli-w6` (capture refs) does not overlap.
- **Freshness.** Line numbers cite the SHAs at the top and will drift. Re-read each bead
  before creating its phase.
- **Closure discipline.** Reference the existing bead IDs and do not file duplicates.
  - Close a fix bead only with failing-before/passing-after evidence on the implemented
    SHA, plus the phase acceptance.
  - Close `z7` as a duplicate of `pg`, with a note.
  - Record any flake fix's post-fix full-suite runs on the bead.

## Lander's stale-close list

These beads rank high on +1 count but are already fixed. Each phase-free bead should be
closed only after the lander reruns the listed check on the landing SHA. Each check
takes under a minute.

| Bead | Why it is stale | Re-check (passed for me at `edd11bf3`) |
| --- | --- | --- |
| `bob-cli-tf` (ci, 6 +1s) | `48400385` collapsed all three `collapsible_if` sites | Master CI `lint` job succeeded on run 49719447596. Or run `just lint` |
| `bob-cli-fo` (ci, 4 +1s) | `8a9ec685` and `122c7fcf` added the missing literals, and the later slash-picker recurrence is gone | `uv run --project tools/docs python -m pytest tools/docs/tests/test_capture_token_coverage.py -q` → 2 passed |
| `bob-cli-x6` (ci) | `f28ff13b` regenerated the glossary page | `uv run --project tools/docs bob-docs gen -c` → "generated contract content is up to date" |

The x9 lander also flagged `vh`, `tp`, `mv`, `ss`, `t0`, `rq`, `l6`, `pu`, and `j7` as
"looks fixed" with per-bead re-check steps. The lander may close any of them whose
re-check is cheap and passes, but must not block the landing on them.

## Near misses (in substitute order)

| Bead | Why it was not selected this round |
| --- | --- |
| `bob-cli-wt` (feature · S, 2 +1s) | Mac docs `capture-panel.md`, `keyboard.md`, and `protocol.md` sit at 6000/6000, and `capture-previews.md` and `refs.md` at 5999. This is the same tax as `s2`/`rs`, but bob-mac-capture pushes need the exact-SHA macOS CI watch. **First substitute.** |
| `bob-cli-xf` (bug · S) | Ended-period briefs count Rotten Log step/stay/drop rows as keeps (a live W49 example shows 5 keeps against 4 real ones). It is documented behavior, so Bryan has to confirm the intended meaning first |
| `bob-cli-xe` (bug · S) | `periods brief` panics on a multibyte character early in a Work Log lead. It is latent: briefs for last-week, W48, W49, 2026-Q4, and 2026 all ran clean on the live vault today |
| `bob-cli-y4` (bug · M) | Plugin-run bob commands can read a note as empty during Obsidian's truncate-then-write save. Real, but scoping it means listing every plugin-invoked command |
| `bob-cli-jg` / `bob-cli-tg` | `capture-related` is 5–11× over the 50 ms Mac p95 (a live Mac p95 of 498 ms). High user impact, but the work is large and has to start with profiling. It deserves its own epic |
| `bob-cli-ul` (ci · M) | pandoc 3.1.3 lacks `alerts`. It is hidden on athena and apollo by a newer pandoc on PATH, but the code still has no version probe |
| `bob-cli-cd` (bug · S) | `bob-emoji` plugin files are still tracked in vault Git. The fix needs a gated, coordinated untrack across athena, apollo, and the Mac |
| `bob-cli-ew` (bug · S) | Mac hostname drift breaks the `gcal`/`gmail`/`tick` writer pins. It needs Bryan to set `scutil HostName` on the Mac, which is not repo work |
| `bob-cli-36` (memory · S) | An orphaned `sase_artifact` SKILL.md on apollo teaches `-n`. The fix is deleting files on the host. Not present on athena |
| `bob-cli-yk` / `bob-cli-yl` | Close-writer edge cases with no root-cause write-up yet |

## Open questions with recommended defaults

1. **`xa` scope.** For epic x9, Bryan answered `direct_cancel_notes = no`, so x9 only
   documented that cancel and reconcile differ. **Recommended default: yes, do it now.**
   Since `c137627b`, reconcile keeps notes, so direct cancel is now the only writer that
   deletes them, contrary to `decisions:consumption-keeps-notes-and-recorded-time`. The
   planner should ask once with `/sase_questions`. If the answer is no, phase 3 shrinks
   to `xb` alone.
2. **`xc` rule.** Should an indented continuation paragraph count as an authored note?
   **Recommended default: yes.** Any nonblank indented line the pass would delete is
   kept. Only blank lines are dropped.
3. **`xd` on a mixed line.** Should the link be struck in place or moved with the line?
   **Recommended default: strike in place.** That is the least surprising result, and the
   line is not a dedicated link bullet.
4. **Perf policy (phases 8–10).** Should the epic use one bounded, calibration-scaled
   retry or move nodes to opt-in perf runs? **Recommended default: the calibration-scaled
   single retry, capped at 2×.** Coverage stays in the default `npm test`, and a 3×
   regression still fails.

## Method and evidence

- **Inventory.** `sase bead list -t task -s all -n 0 -f json` returned 892 task beads:
  484 ready or open, 15 snoozed, and 393 closed. The ready ones are 212 features, 153
  bugs, 40 ci, 39 memory, 39 flakes, and 1 untyped. I ranked candidates by:
  - corroboration (+1 count and December +1s);
  - severity (data loss, then gate breakage, then broken feature, then latency);
  - blast radius (unattended automation, and every agent's gates);
  - confirmed liveness at HEAD.
- **Prior round.** All ten beads from the 2026-12-12 bug epic (`bob-cli-x9`) are closed.
  Several of this round's bugs (`xa`–`xf`) are follow-ups that x9's phases proposed. None
  of them repeats an x9 bead.
- **December corroboration.** +1s on ready beads since 2026-12-01: 40 ci, 28 flake,
  14 feature (mostly `rs`/`wt` docs headroom), 13 bug, 3 memory.
- **Reconcile reproduction.** I built a scratch vault with the Tasks status settings from
  `tests/cli/support.rs::blocked_tasks_settings_json` and ran
  `BOB_DAY_FILE=… bob task reconcile -f json -b <vault>`:
  - **`xc`:** `- [[tasks#^gone]]` with the indented line
    `My indented paragraph about gone that I wrote.` → both lines removed. The JSON
    reports only `removed_canceled_references[action=removed]`.
  - **`xd`:** `- [ ] Current (0900-0930)` / `- [[tasks#^dup]]`, then `- [ ] Later` /
    `- Prose line I wrote mentioning [[tasks#^dup]] and more words` → the prose line is
    deleted. The same happens when the earlier entry is a closed `- [x] Morning`.
- **Unattended exposure.** `cronctl list` shows `bob-tick */5 * * * * … bob tick`, and
  `bob tick`'s `tasks` step runs `task reconcile --retry-timeout 120 -f json`.
- **Task Split reproduction.** Using `scripts/navigation-hotkeys-harness.cjs` helpers,
  `navResolveSettledTaskAnchor` with the staged text (trailing `\n`, empty block ID)
  returns `null`. The stripped text with block ID `ping-alice` returns `line: 3`.
- **Docs caps.** These are `bob_docs.markdown.count_words` counts.
  - bob-cli: `json-outputs` 5999, `capture-syntax` 6000, `configuration` 6000,
    `vault-format` 5998.
  - bob-plugins: `bob-ledger-tools` 6000, `bob-navigation-hotkeys` 5998,
    `task-status-cycler` 5973.
  - bob-mac-capture: `capture-panel` 6000, `keyboard` 6000, `protocol` 6000,
    `capture-previews` 5999, `refs` 5999.
  - The reference cap is 6000 and is an error (`tools/docs/bob_docs/lint.py:55`).
  - Phases 4–5 fix only the two pages whose beads carry the evidence. Pages at the cap
    without a bead are follow-up material, not this epic's scope.
- **Flake liveness.** Every selected flake's assertion or helper is still present at the
  cited lines. bob-plugins `node_modules` was absent in my checkout, so I did not rerun
  the plugin perf suites. Their status rests on the +1 evidence: four or more December
  reproductions each for `3w` and `vi`, and three each for `rh` and `s6`.
