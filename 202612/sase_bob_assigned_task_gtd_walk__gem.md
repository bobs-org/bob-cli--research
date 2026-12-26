# Research: Excluding Actively Agent-Assigned Tasks from the GTD Review Walk

**Bead:** `bob-cli-17u` (`sase_bob.md#^fix-sase-bob-task-freshness`)  
**Date:** 2026-12-26  
**Researcher:** `gem`  
**Repos inspected:** `bob-cli`, `bob-plugins`, `sase-bob`, `sase`, `bob-mac-capture` (plus live vault audit and attached `video-1.mp4`)

---

## 1. Executive Summary

Bryan's symptom — actively agent-assigned tasks appearing immediately in the `]s` GTD review walk as `PENDING · never confirmed` right after dismissing them from Today with `x*` — is real and pervasive: in a live vault audit on `2026-12-26`, **13 of 14** non-daily open `[/]` tasks are agent-linked, and **100% (6 of 6)** of the due rows in `bob freshness list` are agent-linked tasks with `fresh: null` (3 in `in_review`, 3 actively `running` in `pending`).

However, **the hypothesized root cause is factually incorrect, and the hypothesized fix would introduce serious architectural regressions while still failing on multi-day agents**:

1. **Nothing removes `[fresh::]` when an agent claims or is assigned a task.** Across `bob-cli`, `sase-bob`, `sase`, and `bob-plugins`, no claim or bind path ever strips `[fresh::]`. The actual cause in `video-1.mp4` is a 4-step interaction: newly captured tasks are born without `[fresh::]`; arming `#agent` does not stamp `[fresh::]`; `bob agents bind` raises `[ ]`/`[*]` to `[/]` within seconds via `sase-bob`'s fast lane without stamping; and then `x*` (`apply_startable` in `bob-cli`'s `capture_pomodoro_close/linked_tasks.rs`) returns early on tasks already in `[/]`, skipping `stamp_fresh` when closing Today.
2. **Patching `[fresh::]` (stamping on claim or `x*`, and stripping on return/failure) is the wrong layer:**
   - Stamping `[fresh::]` on claim or `x*` **still fails on Day 2** for every overnight run and multi-day Epic (`freshness.pending_interval: 1`), fails on non-`x*` delegation paths (Google Keep `##`, direct `%o:agent`, `bob agents redo`), violates the foundational invariant **"automation never stamps"** (`decisions:ready-is-freshness-gated`), and (for `x*`) would actually *suppress* same-day `REVIEW` walk visibility when the agent finishes.
   - Stripping `[fresh::]` when an agent returns or fails violates **`decisions:review-is-read-from-the-agent`** ("nothing is written to the task line when its agent returns") and **`decisions:servers-queue-note-writes`** (forcing ~30 server-queued task-line rewrites/day through `.bob/note-queue/` with sync lag and conflict risk), breaks `decisions:unblocked-tasks-resurface-as-ticklers`'s rule against clearing `[fresh::]`, corrupts `refreshed_today` / `[keeps::]` / `NEW` semantics, and is largely unnecessary because an unsuppressed unstamped/prior-day task *already* enters `REVIEW` immediately when its agent returns.
3. **Recommended Solution (Option C):** **Read-time suppression of actively-assigned agent tasks in the `PENDING` review-walk overlay** — mirroring `decisions:review-is-read-from-the-agent` and `decisions:review-walks-in-its-own-group`. When a due `PENDING` row's linked agent note is actively in SASE's court (`claimed`, `queued`, `running`, or a returned/failed/declined run with a pending `change_request` from `bob agents redo`) and no linked agent is waiting on Bryan or unreadable, the freshness evaluator drops the row from the `]s` queue (`tier = None`, `decide = false`).
   - **Zero task-line writes, zero new fields, zero note-queue ops, zero sync conflicts.**
   - **Only `bob-cli` and `bob-plugins` change** (kept in parity via shared conformance vectors in `tests/fixtures/freshness_in_review/vectors.json`). **`sase-bob`, `sase`, and `bob-mac-capture` require zero code changes.**
   - Keeps `WIP` (`PENDING`) lane counts and `w` walk caps truthful (`decisions:review-is-read-from-the-agent`).
   - Preserves `decisions:review-walks-in-its-own-group` Claim 4 for the rare same-day re-confirmation edge case (`]a` + `REVIEW` badge cover same-day returns on already-confirmed tasks; `]s` covers them the next morning).

---

## 2. Evidence & Root Cause Trace

### 2.1 What `video-1.mp4` Actually Shows

Inspecting `video-1.mp4` (9.9s, 2560×1546, keystroke subtitle stream: `]]`, `]]`, `]]`, `]]`, `^9`, `^9`):

- **Frames 00:00–00:04 (`]]` walk in `bob.md` and `sase.md`):** Bryan steps through `Review 1/5` through `Review 5/5`. Every landing is a `[/]` task linked to an actively running agent, with toast `PENDING (2/6..6/6) · never confirmed` and prompt `Still pending? Ctrl+Alt+F keep · Alt+N release · Ctrl+Shift+Enter today`:
  1. `bob.md` `^green-done-agent-icons` (`bob-cli-17t` · Running on apollo · created `08:13`, picked up `08:14`)
  2. `bob.md` `^wip-badge` (`bob-cli-17s` · Running on apollo · created `08:11`, picked up `08:12`)
  3. `bob.md` `^fix-performance-obsidian` (`bob-cli-17p` · apollo · Epic 1/6 · created `06:42`, picked up `06:43`)
  4. `sase.md` `^fix-apollo-errors` (`sase-24w` · Running on athena · created `05:19`, picked up `05:20`)
  5. `sase.md` `^fix-athena-errors` (`sase-24x` · Running on athena · created `05:19`, picked up `05:20`)
- **Frames 00:05–00:08 (`^9` to `2026/20261226.md`):** All five tasks are linked under two *closed* Pomodoros (`[x] (0705–0715) BUILD · bob` and `[x] (0715–0730) FIX · sase · bob`) and are no longer under any open Pomodoro (`is_today = false`).

### 2.2 Live Vault Audit (`2026-12-26`)

Read-only queries against `bob query`, `bob agents list -f json`, `bob freshness list -f json`, `bob plan -f json`, and `bob walks -f json` show all **14** non-daily-note open `[/]` tasks in the vault:

| Task | `today` | `fresh` | `keeps` | `created` | Agent state | Current `]s` tier |
| --- | --- | --- | --- | --- | --- | --- |
| `bob.md:42` (`^fix-unused-imports`) | `true` | `null` | `0` | `2026-12-26` | `bob-cli-17v: queued` | `None` *(hidden only by `today`)* |
| `bob.md:49` (`^green-done-agent-icons`) | `false` | `null` | `0` | `2026-12-26` | `bob-cli-17t: running` | **`pending`** *(bug)* |
| `bob.md:56` (`^wip-badge`) | `false` | `null` | `0` | `2026-12-26` | `bob-cli-17s: review_thin @09:22` | `in_review` *(finished since video)* |
| `bob.md:64` (`^fix-performance-obsidian`) | `false` | `null` | `0` | `2026-12-26` | `bob-cli-17p: running [Epic · 2/6]` | **`pending`** *(bug)* |
| `bob.md:73` (`^better-review-status`) | `false` | `2026-12-26` | `0` | `2026-12-25` | `bob-cli-16k: running [Epic · 8/9]` | `None` *(Bryan forced to stamp today while running)* |
| `job_2026_paperclip.md:37` | `true` | `2026-12-17` | `0` | `2026-12-17` | *(none — human task)* | `None` |
| `sase.md:114` (`^fix-zombie-answered-agent`) | `false` | `null` | `0` | `2026-12-26` | `sase-250: review @09:06` | `in_review` |
| `sase.md:121` (`^why-am-i`) | `false` | `2026-12-26` | `0` | `2026-12-26` | `sase-24y: review @05:53` | `None` |
| `sase.md:133` (`^fix-apollo-errors`) | `false` | `null` | `0` | `2026-12-26` | `sase-24w: running` | **`pending`** *(bug)* |
| `sase.md:139` (`^fix-athena-errors`) | `false` | `null` | `0` | `2026-12-26` | `sase-24x: review @09:08` | `in_review` *(finished since video)* |
| `sase_bob.md:33` (`^fix-sase-bob-task-freshness`) | `true` | `null` | `0` | `2026-12-26` | `bob-cli-17u: running` | `None` *(hidden only by `today`)* |
| `sase_bob.md:48` (`^keep-double-hash...`) | `false` | `2026-12-26` | `1` | `2026-12-24` | `bob-cli-15x: review` | `None` *(kept `1×` in WIP @05:49)* |
| `sase_bob.md:67` (`^canceled-task-stops...`) | `false` | `2026-12-26` | `1` | `2026-12-23` | `sase-249: dropped [Epic · 6/6]` | `None` *(kept `1×` in WIP @05:49)* |
| `sase_bob.md:125` (`^live-bob-task-bead-mirroring`) | `false` | `2026-12-26` | `1` | `2026-12-22` | `bob-cli-16u: review [Epic · 14/14] @06:26` | `None` *(kept `1×` in WIP @06:08 while still running!)* |

Two extra live-vault observations prove critical:

- **`bob-cli-16u` (`sase_bob.md:125`) exposes the multi-day + premature-keep vicious cycle:** Its Rotten Log shows `*2026-12-26 06:08* — Need to verify this still. · kept 1× in WIP`, stamping `[fresh:: 2026-12-26]` at `06:08` *while the Epic was still running*. Eighteen minutes later, at `06:26`, `bob-cli-16u` completed Epic 14/14 and transitioned to `state: review`. Because Bryan had been forced to stamp `[fresh:: 2026-12-26]` at `06:08`, the returned task then stayed **invisible in `]s`** (`walk=None`)! Had active agents been suppressed from `]s`, Bryan would never have stamped it at `06:08`, and at `06:26` it would have entered `]s` (`REVIEW`) automatically.
- **`dev-1r` (`state: held`, `reason: "launch unproven"`) and `dev-1e` (`state: queued`, `state_since: 2026-12-22`):** Real vault notes prove why `held` must **never** be suppressed (it represents a stuck launch that will not recover on its own) and highlight the need to consider long-stuck `queued` runs.

### 2.3 Exact Code Trace Across All Five Repositories

#### `bob-cli`
1. **Claim / Bind never removes `[fresh::]`:**
   - `src/native/agents/bind.rs` (`link_agent` L501–556, `rewrite_line` L851–879): removes only `#agent` tag spans and superseded agent-link spans, raises `[ ]`/`[*]` → `[/]` (`raise_checkbox`), inserts `[[agents/<YYYY>/<stem>|🤖 <name>]]` before trailing inline fields and `^id`, and appends one `🛠️ WORK LOG` pickup line. It never reads, stamps, or removes `[fresh::]`.
   - `src/native/note_queue/dispatch.rs` (`claimed` L464): invokes the exact same `bind::link_agent` when the enrolled Mac drains `.bob/note-queue/<host>.jsonl`.
   - `src/native/agents/{accept.rs,redo_cli.rs,drop_cli.rs,cli.rs}`: `update`, `redo`, and `drop` touch only the agent note; `accept` closes the task line without touching `[fresh::]`.
2. **Why `x*` left agent-claimed tasks unstamped (`fresh: null`):**
   - New tasks created without `%f`/`%f0` (or pulled from Google Keep `##`) are born with no `[fresh::]` (`decisions:fresh-confirms-at-birth`, `docs/freshness.md` §1).
   - Arming `#agent` via `bob capture` (`src/native/capture/batch.rs::apply_guarded_task_line_tags` L880–995 and `apply_existing_task_tag_and_sase` L1000–1130) does not call `stamp_fresh`.
   - With `sase-bob`'s fast lane (`sase-bob` `4f6c76c`), `bob agents bind` claims the task within ~1 minute of creation (e.g., `08:11`→`08:12`, `08:13`→`08:14`, `05:19`→`05:20`), raising `[*]` → `[/]` without stamping `[fresh::]`.
   - When Bryan later closes the Pomodoro with `x*`, `src/native/capture_pomodoro_close/linked_tasks.rs::apply_startable` (L642–693) executes:
     ```rust
     if !matches!(task.status_symbol, ' ' | '*') {
         return Ok(());
     }
     // ... sets '/' and calls freshness::stamp_fresh(&updated, close_date)
     ```
     For a normal non-agent `[*]` task, `apply_startable` raises `[*]` → `[/]` **and** stamps `[fresh:: today]` (L678). For an agent-claimed task that is **already `[/]`**, line 662 returns early without calling `stamp_fresh` (explicitly pinned by `linked_task_tests.rs::blocked_done_and_in_progress_bare_targets_are_not_started` L289 and documented in `docs/freshness.md` §5 as *"the `x` rows that set `[/]`"*). Closing the Pomodoro drops `is_today` to `false`, so the `[/]` task with `fresh: null` immediately enters `Tier::Pending` in `]s`.
   - To a user watching Obsidian, non-agent tasks dismissed with `x*` always end up with `[fresh:: today]` while agent-claimed tasks dismissed with `x*` end up with no `[fresh::]` — creating the exact illusion that the agent claim stripped `[fresh::]`.
3. **Current freshness evaluation and agent overlay:**
   - `src/native/freshness/state.rs`: `lane_due` (L682–695) is `true` for `Pending` when `fresh` is `None` or `today >= fresh + pending_interval` (Bryan's `pending_interval` is `1`). After `overlay_checklist`, `overlay_recurring`, and `overlay_gmail`, `overlay_in_review` (L551–560) checks `evaluated.tier == Some(Tier::Pending)`: if `row.agent` is `Some(WaitingAgent)`, it moves `tier` to `Some(Tier::InReview)`; every other agent state (`claimed`, `queued`, `running`, `held`, redo-pending, etc.) leaves `row.agent = None` and stays in `Tier::Pending`.
   - `src/native/walks/agents.rs`: `read_run` (L328–359) parses each linked agent note's frontmatter once into `Reading::Waiting`, `Reading::Settled`, or `Reading::Unreadable`. `waiting_on` feeds `]a` (`agent_walk`), `bob plan`'s `REVIEW` lane (`src/native/plan_budget/review.rs`), section placement (`src/native/lane_facts.rs`), and `freshness/scan.rs::review_rows_with` (L217–223).
   - `tests/fixtures/freshness_in_review/vectors.json`: vectors **`IR2`** (*"An agent in any other state leaves the task in PENDING"*, testing `claimed`, `queued`, `held`, `running`, `declined`, `unknown`, `accepted`, `dropped`) and **`IR3`** (testing `review`/`failed` + `change_request` staying in `pending`) explicitly codify the current behavior, and `src/native/freshness/in_review_tests.rs:109` asserts `without.pending_due == with.pending_due + with.in_review_due`.

#### `bob-plugins`
- **Obsidian Task Card Delegate / Tags also do not stamp `[fresh::]`:** `bob-navigation-hotkeys/src/319-task-card-delegate-model.js` (`taskCardDelegatePlanTagEdit` L745–815) and `353-picker-task-card-tags-commit.js` never invoke `stampLine`.
- **Freshness JS twin mirrors Rust:** `bob-ledger-tools/src/073-agent-walk-model.js` (`agentWalkWaitingAgent`), `180c-plugin-review-lane.js` (`reviewLaneRow`, `reviewLaneWaitingOf`), `112-freshness-in-review.js` (`freshnessApplyReviewOverlay`, `freshnessReviewAgentsMoved`), and `226-plugin-freshness-memo-build.js` (`freshnessRegroup` L257–266) apply the `REVIEW` overlay *after* the per-note freshness cache.
- **Critical cache-invalidation detail found in `112-freshness-in-review.js:78–85`:**
  ```js
  function freshnessReviewAgentsMoved(memo, waitingOf) {
    const evaluated = memo.evaluatedFullByIndex;
    return memo.rows.some((row, index) => {
      const { tier, agent } = evaluated[index] || {};
      if (tier !== "pending" && tier !== "in_review") return false;
      return !freshnessSameReviewAgent(agent, waitingOf(row).agent);
    });
  }
  ```
  When an active-agent `PENDING` row is suppressed (`tier` becomes `null`), `freshnessReviewAgentsMoved` **must** also track suppressed rows (e.g., via an `agentSuppressed` boolean on the evaluated object), otherwise a suppressed task whose agent transitions `running` → `review`/`failed`/`needs_you`/`held`/`dropped` would never trigger a background freshness memo rebuild!

#### `sase-bob`
- Inspected `src/bob_sase/{claim.py,bob_client.py,harvest.py,draft.py,reactions.py,cancel.py,intake.py}` and `docs/{dispatch.md,bob-contracts.md}`.
- `sase-bob` communicates with Bob exclusively through `BobClient` (`bob agents requests/anchor/bind/update/refuse/list/show/relink`, `bob questions answer`, `bob vault-sync status`). It **never** calls `bob freshness` or `bob walks`, and **never** touches `[fresh::]`.
- `sase-bob` already accurately writes all 12 `AgentState` values (`claimed`, `queued`, `held`, `running`, `needs_you`, `review`, `review_thin`, `declined`, `failed`, `unknown`, `dropped`) plus `observed_at` heartbeats (every 10 minutes on quiet running agents, `bbd386d`) to the agent note frontmatter.

#### `sase`
- Inspected `AGENTS.md`, `roster:decisions`, and all Bob-touching files (`src/sase/agent/{bead_binding.py,launch_bead.py,host_completion.py}`, `src/sase/bead/approved_launch.py`, `src/sase/bug_links.py`).
- `sase` owns bead lifecycle, turn-to-bead binding, launch admission, and host completion verdicts. It has zero knowledge of Bob task Markdown, `[fresh::]`, or GTD walks.

#### `bob-mac-capture`
- Inspected `AGENTS.md` and `Sources/CaptureCore/WalkAttention*.swift`.
- Pure thin client of `bob walks --format json` (`schema_version: 1`, `decisions:mac-capture-is-a-thin-client`). It renders whatever `walks[0]` (`s`) count/attention/tier Bob reports, requiring **zero Swift changes** and zero macOS CI cycles.

---

## 3. Critique of the Proposed Plan & Justified Requirement Adjustments

### 3.1 Critique of Part 1: "Don't remove `[fresh::]` on claim (or stamp `[fresh::]` on claim / `x*`)"

Because `bob agents bind` does not remove `[fresh::]`, "stop removing `[fresh::]`" is a no-op. Even adapting the idea to "stamp `[fresh:: today]` on claim or on `x*` for already-`[/]` tasks" fails on four independent counts:

1. **Multi-day runs & Epics still nag every morning:** With `freshness.pending_interval: 1`, a `[fresh:: 2026-12-26]` stamp expires at midnight on `2026-12-27`. Every overnight agent and multi-day Epic (`bob-cli-16k`, `bob-cli-17p`, `bob-cli-16u`) still enters `PENDING` on Day 2, forcing Bryan to press `Alt+F`, writing junk `🥀 ROTTEN LOG` entries, incrementing `[keeps::]`, and triggering the Decay Card (`WIP → Next`) on actively executing work. (Note that `decisions:task-decay-is-one-ladder` explicitly listed *"WIP grace proves too short for agent epics"* as a reopen trigger.)
2. **Misses every non-`x*` delegation path:** Direct capture (`@bob Fix foo %o:agent`), Google Keep `##` launches (`decisions:double-hash-launches-a-keep-note`), Obsidian Task Card Delegate / `#agent` tagging on unstamped/stale tasks, and `bob agents redo` never pass through `x*`.
3. **Violates "automation never stamps":** `decisions:ready-is-freshness-gated`, `decisions:unblocked-tasks-resurface-as-ticklers`, `decisions:fresh-confirms-at-birth`, and `docs/freshness.md` §5 all treat `[fresh::]` strictly as the date a *human* confirmed the task. Server-side stamps on `bob agents bind` would fabricate `refreshed_today` counts, depend on server-local date vs. Mac-local date across `.bob/note-queue/` lag, and expand `claim_task` v2's minimal task-line diff (`decisions:queued-claims-land-on-edited-tasks`).
4. **The `x*` trap:** If `x*` were modified to stamp `[fresh:: today]` onto an already-`[/]` agent-claimed task, then when that agent finishes or fails *later the same day*, `[fresh:: today]` would actually **hide the task from `]s` (`REVIEW`) for the rest of the day** (under `decisions:review-walks-in-its-own-group` Claim 4)! Keeping `x*` unchanged (not stamping already-`[/]` tasks) leaves `fresh: null` on agent-claimed tasks dismissed via `x*` — which means under read-time suppression they stay silent while running and **immediately pop into `]s` (`REVIEW`) the moment they return or fail**!

### 3.2 Critique of Part 2: "Remove `[fresh::]` when agents return results / fail"

Bryan explicitly invited disagreement (*"We should still probably remove this `fresh` property when agents return results / fails though, right?"*). **Strongly recommend against removing `[fresh::]` on return/failure**, for six reasons:

1. **Directly violates `decisions:review-is-read-from-the-agent` and `decisions:servers-queue-note-writes`:** `decisions:review-is-read-from-the-agent` specifically rejected writing `[R]` to task lines when agents return because ~30 returns/day would rewrite task lines that Bryan also edits during morning review, causing sync conflicts and duplicating a fact the agent note already holds. Because `athena` and `apollo` are in `notes.servers`, stripping `[fresh::]` on return/fail would require a brand-new `.bob/note-queue/` operation type, wait for Mac `vault-sync`, and risk conflict holds whenever Bryan edits or stamps the task concurrently.
2. **Violates `decisions:unblocked-tasks-resurface-as-ticklers`:** That decision explicitly rejected *"Clearing `[fresh::]`"* even for automatic unblock recovery, keeping `[fresh::]` strictly human-owned.
3. **Corrupts freshness metrics and semantics:** Stripping `[fresh::]` turns a previously confirmed task back into `never confirmed` (making it `NEW` if released to Ready via `Alt+N`), retroactively decrements `refreshed_today` if it had been confirmed today, and leaves `[keeps::]` attached to an unstamped line.
4. **Poor fit for reversible `needs_you` gates:** Agents enter `needs_you` (plan approval, questions), resume `running`, and later enter `review`/`failed`. Destructively wiping `[fresh::]` on transitions is irreversible and races with human `Alt+F`.
5. **Unnecessary for ~95% of runs under read-time suppression:** Look at the four real-world timelines when an agent transitions from active (`claimed`/`queued`/`running`) to waiting (`needs_you`/`failed`/`review`/`review_thin`):
   - **Case 1 (New task created today + `#agent`, dismissed via `x*` or Keep `##` or direct capture):** `fresh` is `null` → **immediately enters `]s` (`REVIEW`)** when active suppression lifts, with zero writes.
   - **Case 2 (Older task, `fresh < today`):** `today >= fresh + 1` → **immediately enters `]s` (`REVIEW`)** when suppression lifts, with zero writes.
   - **Case 3 (Multi-day run / Epic):** Because suppression stops forcing morning `Alt+F` keeps while running (preventing the `bob-cli-16u` failure mode), `fresh` stays `null` or `< today` → **immediately enters `]s` (`REVIEW`)** on completion, with zero writes.
   - **Case 4 (Task explicitly confirmed *earlier today* before delegation, then agent returns/fails later the *same* day):** Under `decisions:review-walks-in-its-own-group` Claim 4 (*"An agent that returns after the task was confirmed that day does not bring it back; `]a` covers it"*), **`]a` (Agent Walk)** + the **`REVIEW` badge** + Mac Capture's **`a` mark** alert Bryan immediately in real time, and `]s` picks it up tomorrow morning in `REVIEW`.
6. **Preserves `Alt+F` on `REVIEW` rows:** Bryan routinely uses `Alt+F` on `REVIEW` rows (e.g., `sase_bob.md:48` `"Need to verify this still."`) to stamp `[fresh:: today]` and dismiss them from `]s` for the rest of the day. Simply ignoring `[fresh:: today]` for `REVIEW` rows at read time would break `Alt+F` (since `[fresh::]` is date-only and cannot tell whether today's stamp happened before or after today's `state_since`).

### 3.3 Justified Adjustments to Requirements

To deliver Bryan's real intent cleanly and idiomatically, this report recommends **six explicit adjustments** to the original task notes:

| # | Original Assumption in Task Notes | Justified Adjustment | Rationale |
| --- | --- | --- | --- |
| **A1** | Fix by stopping `[fresh::]` removal on agent claim | **Suppress actively-assigned `PENDING` tasks at read time** in the freshness evaluator | Claim never removed `[fresh::]`; read-time suppression solves `x*`, Keep `##`, direct `%o:agent`, `redo`, and multi-day Epics with zero vault writes |
| **A2** | Scope implied as freshly claimed / `x*`-dismissed tasks | **Suppress all active-assignment states across any duration:** `claimed`, `queued`, `running`, and `review`/`review_thin`/`failed`/`declined` with non-empty `change_request` (`bob agents redo`) | Prevents multi-day Epics and pending redos from nagging every morning at `pending_interval: 1` and corrupting `[keeps::]` / Decay Cards |
| **A3** | Unspecified handling of stuck/stopped non-waiting states | **Do NOT suppress** `held`, `declined` (no `change_request`), `unknown`, `accepted`, `dropped`, bare `#agent`, or unreadable/damaged notes | `]a` ignores all of these; `]s` `PENDING` is Bryan's only safety net for stuck (`held`), refused (`declined`/`⚠️ AGENT:`), or broken runs |
| **A4** | Remove `[fresh::]` when agents return results or fail | **Do NOT mutate `[fresh::]` on return/failure;** let read-time suppression lift naturally | Immediately surfaces Cases 1–3 in `]s` (`REVIEW`) with zero writes; avoids ~30 note-queue writes/day; preserves `decisions:review-is-read-from-the-agent` and `decisions:review-walks-in-its-own-group` Claim 4 |
| **A5** | `x*` cited as trigger | **Leave `x*` (`apply_startable`) unchanged** for already-`[/]` tasks | Stamping `[/]` agent tasks during `x*` would set `[fresh:: today]` and *suppress* same-day `REVIEW` surfacing in `]s` when the agent finishes |
| **A6** | Scope check on lane badges / `w` walk | **Keep `bob plan` (`WIP`/`REVIEW` badges) and `w` walk unchanged** | Active agents are genuine WIP (`decisions:review-is-read-from-the-agent`: `REVIEW + PENDING == visible [/]`); only the `]s` GTD walk should skip them |

---

## 4. Comparison of Alternatives

| Dimension | Option A: Stamp on claim + strip `[fresh::]` on return/fail | Option B: Fix `x*` (`apply_startable`) to stamp `[/]` only | Option C *(Recommended)*: Read-time suppression of active agents in `PENDING` | Option D: Option C + same-day return resurfacing via `[fresh_at::]` vs `state_since` | Option E: Option C + `observed_at` staleness timeout (unsuppress `Checking`) |
| --- | --- | --- | --- | --- | --- |
| Fixes `x*` workflow (`video-1.mp4`) | Yes (day 1 only) | Yes (day 1 only, **breaks** same-day `REVIEW`!) | **Yes** (and preserves same-day `REVIEW`!) | **Yes** | **Yes** |
| Fixes multi-day Epics (`pending_interval: 1`) | **No** (reappears Day 2) | **No** (reappears Day 2) | **Yes** (silent for entire run) | **Yes** | **Yes** (while heartbeats arrive) |
| Fixes Keep `##`, direct `%o:agent`, `redo` | Partial (fails on `redo`, Day 2) | **No** | **Yes** | **Yes** | **Yes** |
| Task-line vault writes / sync conflict risk | High (~30+/day via note-queue) | Low (only on `x*`) | **Zero** | Medium (writes `[fresh_at::]` on human stamps; zero server writes) | **Zero** |
| Respects "automation never stamps / never clears `[fresh::]`" | **No** | Yes | **Yes** | **Yes** | **Yes** |
| Same-day return after earlier-today human stamp (Case 4) | Re-enters `]s` (at high cost) | Covered by `]a` today, `]s` tomorrow | Covered by `]a` today, `]s` tomorrow (`decisions:review-walks-in-its-own-group` Claim 4) | Re-enters `]s` immediately (reopens Claim 4) | Covered by `]a` today, `]s` tomorrow |
| Deterministic / non-flapping queue | Yes | Yes | **Yes** (date + state only) | **Yes** | **No** (flaps on 25m laptop sleep / sync lag; breaks manual `origin: bind` notes without `observed_at`) |
| Repos touched | `bob-cli`, `sase-bob`, `note_queue` | `bob-cli` | **`bob-cli`, `bob-plugins`** | `bob-cli`, `bob-plugins` (plus new inline field across placement/tidy/lints/docs) | `bob-cli`, `bob-plugins` (plus wall-clock timer invalidation in Obsidian) |
| Complexity | High | Low (wrong fix) | **Low–Medium** | Medium–High | Medium (subtle clock/timer edge cases) |

**Why Option C beats Option D today:** Option D (`[fresh_at::]` companion compared against agent `state_since`) is the *only* clean, write-free-on-return way to reopen `decisions:review-walks-in-its-own-group` Claim 4 if Bryan truly wants Case 4 tasks to re-enter `]s` on the same day. However, adding a new task-line inline field (`[fresh_at::]`) across Rust/JS placement, tidy, lints, and vectors is substantial machinery for a narrow edge case that **`]a` (Agent Walk)** already covers in real time — and that will become far rarer once Option C stops forcing Bryan to stamp running tasks with `Alt+F`. Option C is a clean foundation that does not foreclose Option D if Bryan later decides he wants Claim 4 reopened.

**Why Option C beats Option E:** Relying on `observed_at` (the 25-minute `Checking` window) makes `]s` membership wall-clock-dependent, causes tasks to flap into `]s` when the MacBook wakes from sleep or is offline for 30 minutes, does not apply to `claimed`/`queued` notes (`observed_at: null`) or manual `origin: bind` notes, and would force minute-tick rebuilds of Obsidian's freshness memo. Zombie runs (like `dev-1e`) belong in `sase-bob` harvest/doctor, `Agents Dash`, and the `Checking` chip — or, if desired later, as a non-gating `bob freshness` lint.

---

## 5. Recommended Solution Design (Option C)

### 5.1 Complete Agent-State Classification Table

Extend the single read-time frontmatter classifier shared by `bob-cli` (`src/native/walks/agents.rs`) and `bob-plugins` (`bob-ledger-tools/src/073-agent-walk-model.js`):

| Agent Note Condition (non-superseded: `next` empty) | Classification | `]a` (`agent_walk`) & `REVIEW` lane | Effect on due `PENDING` row in `]s` |
| --- | --- | --- | --- |
| `state: needs_you` (regardless of `change_request`, per `IR3`) | `Waiting(NeedsYou)` | Included (`needs_you`) | Moves to `in_review` (**REVIEW**) |
| `state: failed` with empty `change_request` | `Waiting(Failed)` | Included (`failed`) | Moves to `in_review` (**REVIEW**) |
| `state: review` or `review_thin` with empty `change_request` | `Waiting(Review)` | Included (`review`) | Moves to `in_review` (**REVIEW**) |
| `state: claimed`, `queued`, or `running` | **`Active`** | Excluded | **Suppressed** (`tier = None`, `decide = false`) |
| `state: review`, `review_thin`, `failed`, or `declined` with **non-empty `change_request`** | **`Active`** *(redo pending)* | Excluded | **Suppressed** (`tier = None`, `decide = false`) |
| `state: held` | `Settled` | Excluded | **Stays `pending`** (stuck launch needs Bryan!) |
| `state: declined` with empty `change_request` | `Settled` | Excluded | **Stays `pending`** (`]a` ignores it; `]s` is safety net) |
| `state: unknown`, `accepted`, or `dropped` | `Settled` | Excluded | **Stays `pending`** (back in Bryan's court) |
| Any note with non-empty `next` (superseded generation) | `Settled` *(ignored)* | Ignored | Ignored |
| Missing, symlinked, case-mismatched, damaged, or unknown-state note | `Unreadable` | Not waiting (`Unknown`) | **Fail-safe: never suppresses** (stays `pending`) |
| Invalid `agents:` config | Config unavailable | Unavailable | **Fail-safe: never suppresses** (stays `pending`) |
| Bare `#agent` tag with no agent note linked yet | No agent link | Not waiting | **Not suppressed** (catches refused/stalled intake) |

### 5.2 Multi-Link Precedence & Tier Scope Rules

1. **Precedence across multiple links on one task line:**
   $$\text{Waiting} \;>\; \text{Unreadable (no suppression)} \;>\; \text{Active (suppress)} \;>\; \text{Settled (no suppression)}$$
   - A `Waiting` agent always wins over everything (`IR4` preserved: an active or broken sibling link never hides a waiting agent).
   - If no link is `Waiting` and any link is `Unreadable`, do **not** suppress (fail safe: Bob cannot prove the unreadable link isn't waiting).
   - If no link is `Waiting` or `Unreadable` and at least one link is `Active`, the task is `Active` (suppressed).
   - Otherwise, `None` (walks normally in `PENDING`).
2. **Scoped strictly to `Tier::Pending` (after `PRE`/`POST`, `RECURRING`, `PROJECTS`, and `GMAIL`):**
   - `PRE` / `POST` checklist chores: **never suppressed** (resolve only by completion).
   - `GMAIL` with a newer email reply: **never suppressed** (`overlay_gmail` runs before the agent overlay, so an incoming reply on an agent-worked email task still surfaces in `GMAIL`; a `[/]` email task with *no* newer reply stays in `PENDING` and *is* suppressed while its agent is active).
   - `PROJECTS` (`^prj`) and `RECURRING`: **never suppressed** (`sase-bob` refuses both anyway).
   - Ready `NEW`/`TICKLER`/`ROTTEN`/`FRESH` states and `dash.md` buckets (`B = NEW ∪ TICKLER ∪ ROTTEN ∪ READY`): **completely untouched** (`decisions:ready-is-freshness-gated`).
   - `bob plan` (`WIP`/`REVIEW` badges) and `w` walk (`lanes`): **completely untouched** (`decisions:review-is-read-from-the-agent`).
   - `]a` (`agent_walk`): **completely untouched** (`decisions:agent-walk-counts-waiting-tasks`).
   - `refreshed_today` and `upkeep_today`: **completely untouched**.
   - **Decay & manual `Alt+F`:** Because a suppressed row gets `tier = None` and `decide = false`, `counts.decide` excludes it; if Bryan manually navigates to a running-agent task in its note and presses `Alt+F`, `classifyRottenKeepTarget` in `bob-navigation-hotkeys/src/195-rotten-keep.js` treats it as an uncounted early stamp (no Rotten Log prompt, no `[keeps::]` increment, no Decay Card) — identical to Today-linked WIP rows.
   - **`bob walks` (`s` attention) & Mac Capture:** Because `bob walks` reads `review_rows_with`, `counts.walk`, `counts.commitments`, `by_tier.pending`, `pending_due`, `s` attention, and Mac Capture's `s` mark all drop suppressed active-agent tasks automatically.

### 5.3 Repo-by-Repo Implementation Blueprint

#### 1. `bob-cli`
- **`src/native/walks/agents.rs`:**
  - Add `Reading::Active` to `Reading` in `read_run` for non-superseded notes in `Claimed | Queued | Running` or `Review | ReviewThin | Failed | Declined` with non-empty `change_request`.
  - Add `pub(crate) enum AgentReviewState { Waiting(WaitingAgent), Active, None }` and `pub(crate) fn review_state(bob_dir: &Path, task: &RichTask, notes: &mut AgentNotes) -> AgentReviewState` reusing `AgentNotes`'s per-scan cache and enforcing `Waiting > Unreadable(None) > Active > Settled(None)`.
  - Keep `waiting_on`, `waiting_on_line`, `waiting_in`, and `count` unchanged so `]a`, `REVIEW` lane, and `lane_facts` stay untouched.
- **`src/native/freshness/state.rs` & `src/native/freshness/scan.rs`:**
  - Replace `FreshnessRow.agent: Option<WaitingAgent>` with `FreshnessRow.agent: AgentOverlay` (`None | Waiting(WaitingAgent) | Active`) — or add `agent_active: bool` alongside `agent` (enum preferred to make `(Some(Waiting), true)` unrepresentable).
  - In `scan.rs::review_rows_with` (L217–223), call `review_state(&snapshot.bob_dir, &context.task, notes)` when `walks_in == Some(Tier::Pending)`.
  - In `state.rs::overlay_in_review` (L551–560):
    - `AgentOverlay::Waiting(agent)` → `evaluated.tier = Some(Tier::InReview); evaluated.agent = Some(agent);`
    - `AgentOverlay::Active` → `evaluated.tier = None; evaluated.base_tier = None; evaluated.decide = false;`
- **`src/native/freshness/cli.rs`:**
  - Bump freshness JSON `SCHEMA_VERSION` from `18` to `19` and mark the commit `feat(freshness)!:` (`decisions:bob-cli-releases-ride-a-daily-train`), since `by_tier.pending`, `pending_due`, `walk`, and `decide` semantics change for active-agent `PENDING` rows.
- **Conformance Vectors & Tests:**
  - Update `tests/fixtures/freshness_in_review/vectors.json`:
    - Update `IR2` (`claimed`, `queued`, `running` now drop out of `order`/`expect`; `held`, `declined`, `unknown`, `accepted`, `dropped` stay in `pending`).
    - Update `IR3` (`redo` and `retry` with `change_request` now drop out; `old` with `next:` stays in `pending`; `asks` stays in `in_review`).
    - Add vectors `IR17–IR23` pinning: `declined` + `change_request` suppressed; `running` + `review` → `in_review`; `running` + missing/damaged note → `pending` (fail-safe); `running` + `dropped` → suppressed; `running` with `[keeps:: 2]` → suppressed with `decide: false` and `counts.decide == 0`; `running` + GMAIL newer reply → `gmail`; `running` + invalid `agents:` config → `pending`; `running` + `PRE`/`POST` or `^prj` → untouched.
  - Update `src/native/freshness/in_review_tests.rs::turning_the_overlay_off_only_returns_rows_to_pending` so the invariant asserts `without.pending_due == with.pending_due + with.in_review_due + suppressed_count` and verifies suppressed rows drop `decide`.
- **Docs & Decision Memory:**
  - Update `docs/freshness.md` (§4 REVIEW/agent overlay, schema 19, `api.freshness.version` 17) and `docs/walks.md` (`s` review section).
  - Add a new decision record (via `/sase_memory_write`) superseding in part `decisions:review-walks-in-its-own-group` (Claim 2's unchanged-total clause) and `decisions:review-walk-is-tiered`.

#### 2. `bob-plugins`
- **`plugins/bob-ledger-tools/src/073-agent-walk-model.js`:**
  - Add `agentWalkIsActiveFacts(facts)` and `agentWalkReviewState(line, path, factsFor, options)` mirroring Rust's `Waiting > Unreadable > Active > Settled` logic. Keep `agentWalkWaitingAgent` and `agentWalkQueueFromTasks` untouched.
- **`plugins/bob-ledger-tools/src/180c-plugin-review-lane.js`:**
  - Add `active: false` to `REVIEW_LANE_NOT_WAITING`, and compute `active: Boolean(!winner && !unindexed && !unreadable && reviewState.active)` in `reviewLaneRow(task)`. Keep `reviewLaneSettled()` fail-safe so loading notes never suppress during startup.
- **`plugins/bob-ledger-tools/src/112-freshness-in-review.js`:**
  - In `freshnessApplyReviewOverlay(row, evaluated, waitingOf)`: when `evaluated.tier === "pending"` and `!agent && active`, return `{ ...evaluated, tier: null, baseTier: null, decide: false, agentSuppressed: true }`.
  - **Update `freshnessReviewAgentsMoved(memo, waitingOf)` (L78–85)** to inspect rows where `tier === "pending" || tier === "in_review" || Boolean(evaluated[index]?.agentSuppressed)`, returning `true` whenever *either* `agent` changed *or* `Boolean(agentSuppressed) !== Boolean(!next.agent && next.active)`. This guarantees instant live queue updates in Obsidian when an agent claims a task, finishes, fails, asks, or becomes `held`/`dropped`.
- **`plugins/bob-ledger-tools/src/170-plugin-lifecycle.js`:**
  - Bump `api.freshness.version` from `16` to `17` and expose `activeAgentSuppression: true`.
- **Tests, Fixtures & Build:**
  - Sync `tests/fixtures/freshness_in_review/vectors.json` into `plugins/bob-ledger-tools/scripts/fixtures/freshness_in_review/vectors.json`.
  - Update `scripts/test-ledger-tools-freshness-in-review.cjs` and add a live-transition regression test for `freshnessReviewAgentsMoved` (`pending` → suppressed → `in_review` and suppressed → `pending` on `held`/`dropped`).
  - Run `npm run build`, `npm test`, `npm run validate`, `npm run docs:check`, and `bob plugins sync`.

#### 3. `sase-bob`, `sase`, and `bob-mac-capture`
- **No changes required in any of these three repositories.**

---

## 6. Edge Cases & Risks to Watch

1. **Obsidian startup / freshly synced agent note (`unindexed`):** While Obsidian's `metadataCache` is still indexing a newly created `agents/2026/<stem>.md` file, `agentWalkFacts` returns `AGENT_WALK_UNINDEXED`. Treating `unindexed` as `Unreadable` keeps the task briefly in `PENDING` until `metadataCache.on("resolved")` fires milliseconds later and `freshnessReviewAgentsMoved` suppresses it — matching the existing fail-safe startup pattern in `180c-plugin-review-lane.js`.
2. **Stuck / zombie `queued` or `running` agent notes (like `dev-1e`):** If a bug in `sase-bob` or a crashed host ever leaves an open task's agent note permanently stuck in `queued` or `running`, Option C will keep that task out of `]s` until the note moves to `held`/`failed`/`dropped` (or Bryan checks `Agents Dash` / `WIP` badge / `Checking` chip). This is an intentional trade-off against wall-clock flapping; if it ever recurs in practice, a non-gating `bob freshness` lint (e.g., `agent_active_stale` when `observed_at` or `state_since` is > 24h old) can surface zombies without making queue membership flap.
3. **Mixed-version rollout window (`bob-cli` vs `bob-plugins`):** Until both `bob-cli` (schema 19) and `bob-plugins` (`api.freshness.version` 17) are deployed, `bob walks` (Mac Capture `s` mark) and Obsidian's `]s` walk can briefly differ by the count of active-agent `PENDING` tasks. Deploying `bob plugins sync` alongside the `bob-cli` update closes the window immediately.
4. **One open product confirmation for Bryan (Case 4):** Confirm whether a task explicitly stamped `[fresh:: today]` *before* delegation that returns later the *same* day should stay covered by `]a` + `REVIEW` badge today and enter `]s` tomorrow (preserving `decisions:review-walks-in-its-own-group` Claim 4 — recommended), or whether he wants to reopen Claim 4 with a follow-up `[fresh_at::]` companion (Option D).
