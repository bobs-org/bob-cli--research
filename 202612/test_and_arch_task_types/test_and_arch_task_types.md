# TEST and ARCH task types: ship both, config-only, with ARCH on a dated trial

> **Research query:** Are the new task types proposed by the `^test-and-arc` task in
> `~/bob/bob.md` needed, and are they named appropriately (renames allowed only if the
> names stay short and the case is strong)? Critique the plan and whether a different
> approach would be better, clearly call out any justified requirement adjustments, and
> end with a recommended implementation.

![Infographic summarizing the TEST and ARCH task type research and its recommended solution](test_and_arch_task_types_infographic.png)

## Bottom line

**Verdict: build. Ship both types now, as a config-only edit in chezmoi — no bob-cli, bob-plugins, or
Bob Mac Capture code, no release train.** Two requirement changes are justified by the
vault's own data and are [called out explicitly below](#requirement-adjustments): rename **`ARC` → `ARCH`**, and
**drop the `Improve` lead** (ARCH gets no lead, like CHORE and MEET). TEST keeps its
name and its requested `E2E test` lead. [TEST is unconditionally justified](#is-test-needed); ARCH ships
as a **[dated trial](#is-arch-needed)** with a one-command reversal (`bob types rename ARCH BUILD`) if it
goes unused by the review date (~2027-01-08). Do **not** add `CLEAN` in or after this
change.

The target end state, after typing one key each:

```text
#t  →  #test E2E test ▌     stored as [type:: TEST],  pomodoro — TEST,  aqua
#a  →  #arch ▌              stored as [type:: ARCH],  pomodoro — ARCH,  orange
```

## What the task asks

`bob.md` `^test-and-arc` (created 2026-12-08, inspired by `^re-parent-capture`):

> Add `#TEST` (verify feature/fix) and `#ARC` (improve architecture) task types!
> — `#t` should expand to `#TEST E2E test ` and `#a` should expand to `#ARC Improve `!

The only committed requirements are two new types with those glosses and the two
one-key expansions. Colors, boundaries, migration, and the open "Add new `#CLEAN` task
type!" task are unspecified but belong to the same vocabulary decision.

## Unanimous findings

These findings are shared by [all five researchers](#lead-researcher-verification-and-provenance),
independently verified. Every researcher probed the live or a temp-config `bob` (0.8.0) and reached the same
conclusions. These are settled:

1. **The requested machinery already shipped.** `types:` is the closed, user-owned
   vocabulary and `capture.type_leads` the per-type title phrase
   (`decisions:pomodoro-names-are-configured-types`, `docs/task-types.md` PT12). A
   unique prefix of one configured type auto-applies after one key
   (`decisions:capture-expands-unique-type-prefixes`) and types the lead
   (`decisions:capture-type-expansion-types-the-lead`). `#t` and `#a` are free today
   (current initials: B C F M P R W; reserved clock tags block only `o`/`u`). The day
   TEST and ARCH exist in config, both expansions fire — `bob capture --dry-run
   '#test …'` today literally prints "add TEST under `types:`" as the fix.
2. **This is a chezmoi edit, not a bob feature.** Edit
   `home/dot_config/bob/config.yml` in the chezmoi repo (open with `/sase_repo`; never
   edit `~/.config/bob/config.yml` directly), then apply per chezmoi `AGENTS.md`
   (`chezmoi update -a --force`) on apollo, athena, and the Mac.
   `decisions:bob-cli-releases-ride-a-daily-train` is not triggered: no `Cargo.toml`,
   no `CHANGELOG.md`, no `!`. Mac Capture is a thin client
   (`decisions:mac-capture-is-a-thin-client`) and renders bob's `auto_apply` + `lead`
   as-is; greps of bob-plugins and Mac sources found **no hardcoded type lists**
   anywhere. Strict validation drops the whole `types:` block on any error, so the
   edit must be exact.
3. **The marker is lowercase.** `#t` expands to `#test …`, storing `[type:: TEST]`;
   Obsidian type ink projects `#TEST`. The task's `#TEST E2E test ` spelling is
   cosmetic; matching it would require code changes for no benefit.
4. **`CLEAN` must not ship as a type.** Verified live: adding CLEAN kills `#c`'s
   one-key CHORE expansion (CHORE needs `#ch`, CLEAN `#cl`) and has no free palette
   slot (it hashed onto WRITE's violet in cld's probe). Code cleanup is ARCH; vault or
   admin cleanup is CHORE.
5. **Do not revive a verify status.** `[^]` (`^needs-verify-status`) was cancelled
   2026-11-02. The surviving design is a **separate task** plus the already-configured
   `verified by` complete label (completes the source, `dependents: move`). TEST names
   the task on the receiving end. Statuses stay derived/sticky
   (`decisions:task-status-is-derived`, `decisions:task-lanes-are-sticky`).
6. **No mass backfill.** History stays; retype a handful of open tasks only
   (step 5 of the [recommended solution](#recommended-solution)). Hiding a type later removes it from Recent only
   (`decisions:theme-hide-is-recent-only`) — it still blocks prefix uniqueness and
   still appears in stats, so the real reversal is a config removal or a
   `bob types rename` fold.
7. **Neither type is `plan.exempt`.** Verification and architecture are delivery work:
   they count as Worked, get hues, and mint Pomodoro names.

## Is TEST needed

**Yes — the strongest-evidenced type add available.**

- **Steady demand.** ~46–49 explicit verification tasks since June 2026 (census
  methods differ slightly across reports; all find ~7/month, every month). Roughly
  **two-thirds literally start "E2E test"** (28–33 of them; next: "Verify" ~10,
  "Test" ~4).
- **Misfiled today.** Verification tasks inherit BUILD from `dev.md` or get hand-typed
  FIX — 3 of 4 December verification tasks carry `[type:: FIX]` (e.g. ``E2E test `%c`
  directive improvements! [type:: FIX]``), corrupting FIX's "did something fail?"
  signal. Verification time is currently invisible inside BUILD and FIX.
- **It is a distinct human mode.** ~47% of recent worked minutes carry agent/research
  delegation sub-notes: BUILD is mostly orchestrating agents, while TEST is Bryan
  hands-on in Obsidian, the Mac panel, or the terminal accepting shipped behavior. A
  `— TEST` bucket lets acceptance passes batch (verify three agent-landed features in
  one sitting) and gives the `verified by` target a kind, a color, and a lead.
- **The slot was already reserved.** `research:202610/work_kind_pomodoro_theme_set`
  held VERIFY as the first optional seventh kind, deferring mainly because
  `plan.max_themes: 3` penalized mixed days — and daily type budgets were retired on
  2026-11-02 (`docs/plan.md`: "Types are listed, never budgeted"). The objection no
  longer exists.
- **The `E2E test` lead is empirically the best lead in the system.** 61–66%
  historical hit rate vs. ~49% for `FIX: Fix`, the current best. With the lead
  peeling atomically on one Backspace, break-even is ~10%; at the measured rate it
  saves ~5 keystrokes per capture.

## Is ARCH needed

**Yes, as a trial — the one researcher dissent, recorded.**

Four of five researchers said add it now (as an experiment); gem said defer it. Both
sides' evidence is real:

**For adding now:** ~58 strictly structural open/closed tasks since late October
(verbs: Migrate 20, Rename 8, Remove 7, Replace 5, Split 4, plus Clean up / Unify /
Generalize / Consolidate), ~2.75% of worked minutes, and a standing architecture
program (11 `sase_better_*` notes, `bob_split_big_files`, "Clean up and consolidate
shared logic / libraries!") — all indistinguishable from feature work in Stats while
filed as BUILD (or mis-typed FIX). `#a` is free, and reversal is one verified command:
`bob types rename ARCH BUILD` folds the history back in a single commit (the FIXES →
FIX precedent).

**For deferring (gem):** 14 of 15 recent structural worked units ran the exact same
agent-dispatch workflow as BUILD, so ARCH separates a *stats dimension*, not a *human
mode*; the boundary with BUILD is fuzzy (the inspiring `^re-parent-capture` is itself
UX design, not architecture); and adding both types exhausts the 8-hue palette and
overflows the Mac `#` menu by one row.

**Resolution: add it now.** Bryan asked for it; the cost asymmetry favors trying
(config line + last palette slot + a one-row menu scroll, vs. a second decision
round-trip later), and the reversal is cheap and verified. But it ships with a kill
gate (step 7 of the [recommended solution](#recommended-solution)), and the boundary must be written down at the config site, because a
type that needs mood to disambiguate decays into noise.

## Disagreements resolved

| Issue | Positions across reports | Resolution | Why |
| --- | --- | --- | --- |
| ARC now vs. defer | now: cdx, cld, grk, mus · defer: gem | **Now, as a dated trial** | Requested by Bryan; reversal verified cheap (`bob types rename`); gem's costs are real but small and mitigated by the kill gate |
| `ARC` vs. `ARCH` | ARCH: cdx, mus, gem · keep ARC: cld, grk (both "ARCH fine") | **ARCH** | `ARC` is a homonym (geometry, story arc, archive); `ARCH` is the standard shorthand, 4 chars like PLAN/READ/MEET/TEST, same one-key `#a`. The rename condition ("short, feel strongly") is met — three researchers felt strongly, none objected |
| TEST lead | keep `E2E test`: cld, grk, gem · change to `Test`: cdx, mus | **Keep `E2E test`** (as requested) | 61–66% historical hit rate, the best of any lead; break-even ~10%; one-Backspace atomic peel makes misses cheap. The "bakes in a scope" objection is priced in: delete it when untrue |
| ARCH lead | `Improve`: grk, mus · `Simplify`: cld · `Refactor`: cdx · none: gem | **No lead** (like CHORE and MEET) | `Improve` is actively wrong: 0 of 58 structural tasks start with it, while ~85% of the 26–32 historical "Improve …" titles are UX/feature polish — the lead would teach ARCH to mean BUILD. No verb dominates Bryan's structural vocabulary (`Refactor` and `Simplify` each appear 0 times). Fallback if a definitional cue is wanted later: `Simplify` |
| Colors | TEST aqua + ARCH orange: cdx, cld, gem · swapped: grk, mus | **TEST aqua, ARCH orange** | TEST shares days with BUILD (yellow) and FIX (red), both warm, so it takes the cool free hue; ARCH is rarer, so orange's warmth and overlap with warning/overdue chrome cost less. One-line edit to swap |
| 9 types in the Mac `#` menu | "12 rows, fits": cld, grk · "8-row viewport, scrolls": gem | **Both true; accept the scroll** | Lead-verified: `CapturePanelView.swift:46` `taskTypeVisibleRows = 8` (bob-cli's 12-row cap is a different layer). At 9 configured types the *empty* `#` menu scrolls by one row; typed prefixes and one-key expansion are unaffected. Optional follow-up: bump the constant to 9 in bob-mac-capture (one line, needs the exact-SHA macOS CI watch) — not part of this change |

Census-number spreads across reports (46 vs. 49 verification tasks; 61% vs. 66% E2E
prefix; 1.1% vs. 1.2% refactor commits) are regex-method differences, not conflicts;
ranges are used above.

## Requirement adjustments

Explicit deltas from the task as written:

1. **ADJUSTED — `ARC` → `ARCH`.** Gloss unchanged; marker `#arch`; same `#t`-style
   one-key `#a`.
2. **ADJUSTED — `#a` expands to `#arch ▌` with no lead,** not `#ARC Improve `. The
   vault data shows `Improve` would define ARCH as BUILD (0/58 structural hits, ~85%
   polish hits). Leads are per-type opt-in; CHORE and MEET already omit theirs.
3. **ADJUSTED — markers are lowercase** (`#test`, `#arch`); the stored field
   `[type:: TEST]` and type ink `#TEST` carry the ALL-CAPS identity. No code change.
4. **ADJUSTED — scope is config + verification only.** No bob-cli/Swift/JS code, no
   grammar bump, no release. Acceptance: after chezmoi applies, the two expansions
   fire and `bob types list` shows 9 configured with no collision warnings.
5. **ADDED — `#t`/`#a` are today's convenience, not a contract.** Uniqueness is
   evaluated against the configured vocabulary; any future T-type (TUNE, TRIAGE) or
   A-type (AUDIT, ADMIN) silently degrades the shortcut to two keys. Do not write the
   one-key behavior into acceptance criteria.
6. **ADDED — resolve the open "Add new `#CLEAN` task type!" task as part of this
   decision: don't add CLEAN** (kills `#c`, no palette slot, meanings covered by
   ARCH/CHORE). Close or supersede it with a link to `^test-and-arc`.
7. **ADDED — write one-line boundaries as YAML comments** beside the new `types:`
   entries (see the YAML in step 1 of the [recommended solution](#recommended-solution)), and consider linking `^test-and-arc` to `^theme-descs`
   (`bob_better_type_descs`), which this change makes more valuable.
8. **ADDED — pair TEST with `verified by`.** cld verified the single-capture flow:
   `#t <what> @route ~~route:feature|"verified by"` creates the typed TEST task,
   completes the feature, and moves its dependents in one capture.
9. **ADDED — review gate ~2027-01-08** with explicit kill criteria (step 7 of the [recommended solution](#recommended-solution)).

## Recommended solution

1. **Edit chezmoi `home/dot_config/bob/config.yml`** (open the repo with
   `/sase_repo`), keeping alphabetical order; this is the complete target state of the
   two blocks:

   ```yaml
   capture:
     type_leads:
       BUILD: Build
       FIX: Fix
       PLAN: Plan
       READ: Read
       TEST: E2E test
       WRITE: Write

   types:
     ARCH: orange   # reshape how it works, not what it does: unify, consolidate, migrate, split
     BUILD: yellow
     CHORE: magenta
     FIX: red
     MEET: blue
     PLAN: auto
     READ: green
     TEST: aqua     # verify shipped behavior by hand: E2E, acceptance, bug bash
     WRITE: violet
   ```

   Update the `types:` header comment to note the palette is now 8/8 full — the next
   type shares a hue. Older bob builds ignore unknown `capture` keys, so hosts on
   yesterday's train degrade gracefully.
2. **Commit and apply** per chezmoi `AGENTS.md` (`chezmoi update -a --force`) on
   apollo, athena, and the Mac.
3. **Verify (~5 minutes):**

   ```bash
   bob types list      # 9 configured; TEST aqua · config · lead "E2E test"; ARCH orange · config; no theme_hue_collision
   bob capture-complete -c 2 -f json -- '#t'   # auto_apply TEST, replacement "#test ", lead insertion "E2E test "
   bob capture-complete -c 2 -f json -- '#a'   # auto_apply ARCH, replacement "#arch ", no lead
   bob capture --dry-run -- '#test E2E test re-parent from capture panel'   # [type:: TEST]
   bob capture --dry-run -- '#arch Unify shared capture libraries'          # [type:: ARCH]
   ```

   Then one Mac panel pass: `#t` → `#test E2E test ▌` (Backspace peels the lead
   atomically, then the marker; Return stays consumed while the lead is untouched);
   `#a` → `#arch ▌`; `#c` still one-keys to CHORE. Expect the *empty* `#` menu to
   scroll by one row at 9 types — known and accepted (see [disagreements resolved](#disagreements-resolved)).
4. **Resolve the CLEAN task** ("Add new `#CLEAN` task type!"): close/supersede with a
   link to `^test-and-arc`, unless Bryan decides CLEAN means something neither ARCH
   (code structure) nor CHORE (vault/admin upkeep) covers — then write that boundary
   down first.
5. **Targeted retype, no mass backfill.** Hand-edit `[type:: TEST]` onto the ~4–5 open
   verification tasks (`bob ^e2e-extract-inline-prose`, `sase_pre_blog
   ^e2e-test-agent-history`, sase "E2E test new `%hold` directive!",
   `sase_more_agent_clis ^glm-5-3`, `sase_pre_blog ^verify-footprint`) and switch
   `bob_split_big_files`'s three `[type:: FIX]` fields to ARCH. **Gotcha (cld,
   verified):** a whole-item capture retype (`@route:id #test`) also *links the task
   into today* and strips future schedules — fine when working it now, wrong for
   blocked/scheduled tasks, so hand-edit those in Obsidian. Leave `done/` and hidden
   historical names (VERIFY, CLEANUP) alone.
6. **Use the types with the existing relation machinery:** capture the verifier as
   `#t … ~~route:feature|"verified by"`; when a TEST task finds a bug, file a FIX and
   keep the TEST task closable as an investigation. Same-session checks stay inside
   the BUILD/FIX task (or merge as `BUILD + TEST` under the agreement rules) — split a
   task only when it is independently scheduled or accepted.
7. **Review ~2027-01-08** (`bob types list -a`):
   - ARCH used on fewer than ~3 days → `bob types rename ARCH BUILD` (one commit,
     folds history) and free the orange slot.
   - The `E2E test` lead keeps getting deleted → change it to `Verify` or drop it.
   - ARCH tasks keep getting re-filed as BUILD/FIX → drop ARCH, keep TEST.
   - Both survive → consider the optional follow-ups: `taskTypeVisibleRows` 8 → 9 in
     bob-mac-capture; `task_type: ARCH` defaults on genuinely structural
     `sase_better_*` notes; a one-paragraph boundary in `docs/task-types.md` via the
     normal docs flow.

### Boundary cheat-sheet

Finish "at the end of this block I want ___":

| Want | Type | Not |
| --- | --- | --- |
| a working new capability (incl. UX polish, "Improve X") | BUILD | checking it (TEST); reshaping it (ARCH) |
| a repaired system — something failed | FIX | planned restructuring (ARCH); writing a missing test (TEST) |
| a verdict that shipped behavior works, by hand | TEST | writing automated tests (BUILD/FIX); debugging what the test found (FIX) |
| a simpler/clearer structure, behavior preserved | ARCH | new capability (BUILD); a design decision (PLAN); vault/admin tidying (CHORE) |

## Open questions, each with a recommended default

1. **Add ARCH now or defer?** Default: **now**, with the kill gate in step 7 of the [recommended solution](#recommended-solution). (Deferring —
   gem's position — is the fallback if Bryan prefers to keep one palette slot in
   reserve.)
2. **ARCH lead?** Default: **none**. If a definitional cue is wanted after a week of
   use, add `ARCH: Simplify`.
3. **TEST lead wording?** Default: **`E2E test`** as requested; revisit at review if
   deletions dominate.
4. **Colors?** Default: **TEST aqua, ARCH orange**; swap is a one-line edit if orange
   reads as "warning" on dark.
5. **Bump the Mac `#` menu viewport to 9 rows?** Default: **not in this change**;
   accept the one-row scroll, revisit at review (requires a bob-mac-capture ship with
   the macOS CI watch).
6. **CLEAN?** Default: **close/supersede the task, don't add the type.**
7. **Backfill?** Default: **targeted hand-edits only** (step 5 of the [recommended solution](#recommended-solution)); no history rewrite.
8. **Note defaults (`task_type: ARCH` on `sase_better_*`)?** Default: **no** in the
   first apply; revisit after a week of real `#a` use.

## Lead-researcher verification and provenance

Consolidated research for `~/bob/bob.md` `^test-and-arc`, 2026-12-08. Merges five
independent swarm reports (`__cdx`, `__cld`, `__grk`, `__mus`, `__gem`, all in this
directory) plus the lead researcher's own verification. Figures referenced by the grk
report live in `test_and_arc_task_types__grk_assets/`.

Independently verified for this consolidation (beyond trusting the swarm): the live
task text in `~/bob/bob.md`; current `bob types list` (7 configured, initials
B C F M P R W, leads on five); `taskTypeVisibleRows = 8` at
`bob-mac-capture Sources/BobMacCapture/CapturePanelView.swift:46` (gem's
single-sourced claim, now confirmed — the deciding fact between "accept scroll" and
"must bump viewport"); `bob types rename --help` (single verified Git commit across
past/today/future notes, templates, defaults, and fields; undo is `git revert`) — the
fact that makes the ARCH trial cheap; and the decisions roster (no governing decision
missed by the swarm). The five reports' own probes converged independently from
different methods (temp `BOB_CONFIG_FILE`, temp `XDG_CONFIG_HOME`, synthetic vault,
live completion calls), which is strong evidence the config-only path works exactly as
described.

Watch-item carried from cld: in the `verified by` dry run, the completed feature's
struck Task Link was reported as `moved BUILD → FIX (struck)` — probably intended
struck-link handling, but worth a glance the first time the real capture runs.

Governing decisions cited across reports: `capture-expands-unique-type-prefixes`,
`capture-type-expansion-types-the-lead`, `capture-reserves-clock-tags`,
`capture-sigils-say-where-what-how`, `mac-capture-is-a-thin-client`,
`pomodoro-names-are-configured-types`, `open-pomodoro-names-follow-task-links`,
`pomodoro-theme-is-one-component`, `theme-hue-is-config-pin-exempt-area-hash`,
`theme-hide-is-recent-only`, `theme-prefs-live-in-per-host-journal`,
`off-clock-note-defaults-filter-by-task-type`, `task-status-is-derived`,
`task-lanes-are-sticky`, `task-reqs-are-met-with-their-task`,
`bob-cli-releases-ride-a-daily-train`. Prior research:
`research:202610/work_kind_pomodoro_theme_set`,
`research:202610/task_types_from_pomodoro_themes`,
`research:202611/capture_type_lead_words`, `research:202612/capture_type_auto_apply`.
