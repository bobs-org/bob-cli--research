# Ctrl+Enter Review Evidence & Action Surface for Bob Tasks

**Bead:** `bob-cli-16m` (`sase_bob.md#^ctrl-enter-review-evidence`)  
**Date:** 2026-12-25  
**Scope:** `bob-plugins` (`bob-ledger-tools`, `task-status-cycler`), `bob-cli`, `sase-bob`, `sase` / `sase-core`  
**Researcher:** `gem`

---

## 1. Executive Summary & Verdict

**Is this a good idea? Yes — emphatically.** Real vault data shows Bryan's existing close workflow has a major structural rift:

- **58.4% of active `review`/`review_thin` Agent Notes (52 of 89)** sit on tasks that are **already closed** (`34 done` + `18 done_archived`), while only **4 Agent Notes in the entire vault** ever reached `state: accepted`.
- Why? Everywhere in Bob — morning review (`]s`), agent walk (`]a`), daily Pomodoro links, and area/project notes — closing a task is `<ctrl+enter>`. Today, `<ctrl+enter>` closes a `REVIEW` task **blindly** (showing zero agent summary, verification steps, evidence links, or runtime facts) and leaves the Agent Note stranded in `review`. Meanwhile, the existing Agent Card's `Accept & close` button (`bob agents accept`) bypasses `task-status-cycler`'s entire close pipeline (no Took card, no successor offers or `Ctrl+J` jump pin, no `]s` auto-advance, no recurring spawn, no ledger link striking) and is hidden behind `agent_card.actions: false` by default.

**Recommended solution (3-phase unified architecture):**

1. **Unify on the existing `AgentCardModal` (`bob-ledger-tools`), do not build a second modal.** Intercept `<ctrl+enter>` on open tasks (and daily-note Task Links) whose agent waits on Bryan (`agentWalkWaitingAgent`), opening the upgraded Agent Card in **review-close mode** in `<20 ms` purely from Obsidian's local metadata cache + one `vault.cachedRead`.
2. **Make `<enter>` state-aware and pipeline-faithful.** On `review` / `review_thin`, pressing `<enter>` (after a held-key guard clears `<ctrl+enter>`) delegates to `task-status-cycler`'s **full close pipeline** (Mail guard → Answer Card → Took Card → task close → `bob agents accept -k` note-only settle → Successor offers → `]s` walk advance). On `failed` and `needs_you` (which also belong to the `REVIEW` lane per `decisions:review-is-read-from-the-agent`), `<ctrl+enter>` still opens the card to prevent blind closes, but plain `<enter>` **never** closes unfinished work (`Shift+Enter` force-closes; `r` retries or inline gate answers lead).
3. **Unlock hidden on-disk data immediately (Phase 1), then fix upstream SASE runtime/commit telemetry (Phase 2).** Today's Agent Card hides `model` (89/89 notes), `evidence_items` (74/89 notes), host-verified GitHub `evidence_links` (58/89 notes), and `no_evidence` reasons (14/89 notes) that are **already stored in the note**. In Phase 2, fix a real bug in `sase-core`'s `host_completion_verdict` that leaves `host_commits` at **`0/89`**, overwrites `launched_at` with only the last turn's timestamp, and causes host-finalized commits to appear as amber `"review · no evidence"` (`review_thin`) runs. Optional Phase 3 adds progressive `sase_gateway` reading (`v`) for full diffs/responses without ever blocking `<ctrl+enter>`.

---

## 2. Critique & Justified Requirement Adjustments

The core goal — showing rich work/runtime evidence when pressing `<ctrl+enter>` on a `REVIEW` task and letting `<enter>` finish the close — is spot-on. However, inspecting all five codebases (`bob-cli`, `bob-plugins`, `sase-bob`, `sase`, `sase-core`) and the live vault reveals **six places where the initial sketch should be adjusted** for reliability, safety, and polish:

| # | Original Sketch / Implicit Assumption | Critique | Justified Adjustment |
|---|---|---|---|
| **A1** | Build a dedicated `<ctrl+enter>` review popup. | `bob-ledger-tools` already ships `AgentCardModal` (`142n`, `271l`, `271m`, `142oa`) with status pills, trust-bounded boxes, redo feedback modal, inline gateway gates, and an in-card Markdown plan reader. A second UI would fork maintenance and confuse muscle memory. | **Upgrade `AgentCardModal` into the single unified card** with an optional `closeMode` contract when opened from `<ctrl+enter>`. Chip clicks, `Open agent card`, Agents Dash, and `<ctrl+enter>` all benefit from the same richer display. |
| **A2** | "`<ctrl+enter>` on a task with review status" → "`<enter>` closes the task." | Per `decisions:review-is-read-from-the-agent`, the `REVIEW` lane includes **`failed`** (2 open tasks today) and **`needs_you`** (pending gates/questions) alongside `review` (31) and `review_thin` (5). Making `<enter>` blindly close `failed` or `needs_you` tasks risks marking unfinished or blocked work `[x]`. | **Intercept all waiting-agent open tasks** (using `agentWalkWaitingAgent`, matching `]a`), **but gate `<enter>` by state**: `Enter` = Accept & close only on `review`/`review_thin`; on `failed`, `r` (Retry) is primary; on `needs_you`, the inline gateway gate is primary; explicit **`Shift+Enter`** force-closes either. |
| **A3** | Let `Enter` call `bob agents accept` directly (as the existing card does). | Raw `bob agents accept` bypasses Took Card, Successor Offers / `Ctrl+J` jump pins, `]s` review-walk auto-advance, recurring spawn, and Task Link striking — AND calling it right after an Obsidian editor edit races against Obsidian's debounced file save! | **Route `Enter` through `task-status-cycler`'s full close pipeline**, then settle only the Agent Note via a new **`bob agents accept -k/--keep-open`** flag (zero editor-buffer race, safe on recurring tasks, and also powers the new `a` "Accept, keep open" action!). |
| **A4** | Treat Gmail Tasks and Question Tasks like ordinary closes. | Today's 38 open `REVIEW` tasks include **1 Gmail Task** and **2 answered Question Tasks**. `bob agents accept` intentionally keeps Gmail Tasks open (`task_left_open: "gmail"`) so thread watching continues until Bryan replies; Question Tasks require filing their answer (`decisions:questions-file-before-done`). | **Surface task-species semantics in the card:** on Gmail Tasks, `<enter>` reads **`Accept (keep email open)`** (note-only settle) and `Shift+Enter` enters the Mail Close Card. On Question Tasks, **preview the task's answer bullet inline** on the Review Card; `<enter>` flows into `AnswerCard` filing then close. |
| **A5** | Show whatever work/runtime data is already on the Agent Card. | Today's Agent Card hides most existing note data (0 links shown out of 99 verified links; `model` omitted), and upstream `sase-core` + `sase-bob` currently produce **`0/89` `host_commits`**, single-turn `launched_at` overwrites, cryptic `host_artifacts` file counts, and **false `review_thin` warnings** on host-committed turns! | **Split data improvements into two clean phases:** Phase 1 renders everything already on disk (evidence items, verified links `1`–`9`, `model`, `no_evidence`, timeline active/wait summary, clean unescaping); Phase 2 fixes `sase-core` + `sase-bob` + `bob-cli` so commits, active time, turns, checks, diffstat, and bead URL are host-attested and offline-cached on the note. |
| **A6** | Unspecified key-bounce, cancel keys, Task Links, and walk behavior. | Releasing `Ctrl` 20 ms before `Enter` on `<ctrl+enter>` would immediately fire `Enter` inside the modal and close the task before Bryan reads a word! Also, closing from a daily-note Task Link (`- 🍅 [[...]]`) is half of Bryan's close flow. | **Enforce strict ergonomics:** `openingKeys: ["Control", "Enter"]` + keyup/150 ms settle guard (proven in `AnswerCardModal`); `Esc` / `q` / `Ctrl+[` cancel with zero writes (`decisions:q-and-ctrl-bracket-mirror-esc`); intercept Task Link `<ctrl+enter>` (`161-plugin-completion-links.js`) identically; keep `]a` explicit-advance (`decisions:agent-walk-counts-waiting-tasks`); keep Mac Capture `!note:id` out of scope for v1. |

---

## 3. Empirical Findings Across Vault & Four Codebases

### 3.1 Live Vault Census (2026-12-25, read-only)

Inspecting all **127 Agent Notes** (`bob agents list -f json`, `bob agents show`, `bob agents requests -t`, `bob plan -f json`, `bob walks -f json`) revealed the exact workload this feature serves:

| Metric | Live Vault Value | Design Implication |
|---|---|---|
| Total Agent Notes | 127 (`111 dispatch`, `16 bind`) | Dispatch notes dominate (100% of current open REVIEW), but manual binds must still work cleanly on `Enter` close. |
| Notes by `state` | `74 review`, `15 review_thin`, `13 unknown`, `9 failed`, `6 running`, `4 accepted`, `3 dropped`, `2 queued`, `1 held` | Only **4** notes ever became `accepted`. |
| Active `review`/`review_thin` notes (not superseded, no pending redo) | **89 total**: `36` on open `[/]` tasks, **`34` on `done`**, **`18` on `done_archived`**, `1` lookup failed | **52 of 89 (58.4%)** were closed via `<ctrl+enter>` without ever settling the Agent Note or seeing agent evidence! |
| Open `[/]` `REVIEW` lane tasks (`bob plan` & `bob walks`) | **38 tasks** (cap 13): `31 review`, `5 review_thin`, `2 failed`, `0 needs_you` | Both `failed` runs (`sase-249`, `sase-23j`) are in `REVIEW` (`Epic · 6/6` land failed; `Epic · 2/4` phase failed) — proving Adjustment A2! |
| Open non-`[/]` tasks with waiting agent | `0` | Rare (only Blocked at bind or `Alt+N` released), yet using `agentWalkWaitingAgent` keeps `<ctrl+enter>` 100% consistent with `]a`. |
| Mode mix on open `REVIEW` tasks | `22 plan` (58%), `14 research` (37%), `2 direct` (5%) | **95% are multi-turn plan/epic or research-swarm runs**, NOT single-shot turns! Multi-turn runtime & phase rollups matter hugely. |
| Host & project mix on open `REVIEW` tasks | Hosts: `23 athena`, `15 apollo`; Projects: `18 sase`, `13 bob-cli`, `4 tailnet`, `3 dev` | Cross-machine architecture is mandatory: Obsidian on MacBook cannot read `~/.sase/` locally. |
| Special task species among the 38 open `REVIEW` tasks | `1` Gmail Task, `2` answered Question Tasks, `2` with `Blocks` (successors), `0` recurring, `0` multi-agent | Gmail, Question, and Successor interactions are live daily occurrences, not theoretical edge cases. |
| Evidence items on the 89 active `review`/`review_thin` notes | **74/89 (83%)** have items (median 2, max 7): `65` commit SHAs, `27` `plan:`, `22` `research:`, `24` URLs, `12` `file:`, `2` `bead:`, `5` other | Commits, plans, and research reports make up **73%** of all evidence items. |
| Host-verified `evidence_links` already in note body | **58/89 (65%)** have links (`91 linked`, `8 linked_other`, `2 missing`) | Zero-backend-cost win: 99 verified GitHub URLs are already waiting in the synced vault notes! |
| Frontmatter field population on the 89 notes | `model` **89/89**, `host` 89/89, `summary` 88/89, `verify` 88/89, `host_outcome` 86/89, `host_artifacts` 86/89, `progress` 22/89, `no_evidence` 14/89, **`host_commits` 0/89** | Every single review note has `model` (unused by the card!) and **zero** have `host_commits`! |

### 3.2 Root Causes Found in the Codebases

1. **`bob-plugins` (`bob-ledger-tools/src/142n-agent-card-model.js` & `271l-plugin-agent-card.js`):**
   - `agentCardFactsFromFrontmatter()` (lines 55–74) never reads `frontmatter.model`.
   - `agentCardHistory()` (lines 310–353) reads `**Timeline**` from the managed region (`<!-- bob:agent:begin v1 -->` … `<!-- bob:agent:end -->`) via `vault.cachedRead`, but completely ignores the sibling `**Evidence (N)**` and `**Evidence** — none: <reason>` sections that sit directly above it in the very same read!
   - `agentCardActionsEnabled()` (`271l:29–52`) defaults to `false` (`agent_card.actions`), hiding `Accept & close`, `Request changes`, and `Drop` unless manually opted in.
   - Bob's inert boundary (`bob-cli/src/native/gmail/body/inert.rs:197`) escapes Markdown tokens (`\[`, `&lt;`, etc.) so Obsidian Markdown views stay safe, e.g. `sase-243`'s `verify` reads `e.g. \[S1 R1 W2 D4\]` and `sase-23o` reads `sase agent show &lt;member>`. Because `AgentCardModal` writes directly to DOM `.textContent`, those raw Markdown escapes leak visually onto the card.

2. **`bob-plugins` (`task-status-cycler/src/160-plugin-completion.js`, `161-plugin-completion-links.js`, `164b-plugin-completion-took-lifecycle.js`):**
   - `<ctrl+enter>` enters at `handleToggleOpenDoneCommand` (`160:127`) → bank row check → gap note claim → req guard → either `startCtrlEnterTaskGestureFromCommand` (task line) or `handleCtrlEnterTaskLinkCommand` (Task Link).
   - The close pipeline on a task row (`160:435–568`) runs in a strict **ask-first, write-last** sequence:
     `Mail Close guard → askQuestionClose → prepareCtrlEnterTookClose → fileQuestionForRow → toggleActiveCheckboxOpenDone → closeOrReopenTranscludedTaskLine → settleCloseInActiveEditor → finalizeClosedTasks (successors & recovery) → finishCtrlEnterTaskGesture (Took settle, ]s reviewWalk.continue, Gap Note offer)`.
   - Plugging the Review Card cleanly at the **front** of this sequence (before `Mail guard`, `askQuestionClose`, and `Took`) means cancelling, redoing, or dropping leaves zero side effects, while accepting inherits **every single Bob close guarantee** automatically!

3. **`bob-cli` (`src/native/agents/accept.rs` & `accept_cli.rs`):**
   - `bob agents accept` already skips task writes when `TaskStatusType::Done` (`accept.rs:234`), and works for both `dispatch` and `bind` notes.
   - **Two sharp traps in `accept.rs`:**
     1. It checks `is_recurring_task_line(line)` at line 222 *before* `TaskStatusType::Done`, so even an already-closed recurring occurrence is refused.
     2. If Obsidian edits the task line `[x]` in CodeMirror and spawns `bob agents accept` before Obsidian flushes the buffer to disk, `bob agents accept` sees `[/]` on disk and rewrites the task file out from under the editor!
   - Adding a **`-k` / `--keep-open`** flag to `bob agents accept` (existing flags are only `-a`, `-b`, `-s`, `-f`, `-h`, so `-k` has zero collisions per `cli_rules.md`) settles *only* the Agent Note (`state: accepted`, `state_since`, timeline entry), eliminating both traps and powering the `a` ("Accept, keep open") action.

4. **`sase-core` + `sase` (`crates/sase_core/src/agent_scan/host_completion.rs` & `src/sase/agent/host_completion.py`):**
   - **Why `host_commits` is `0/89`:** `host_completion.rs:117–121` reads ONLY `latest.agent_meta.commit_result`. In modern SASE (`decisions:host-owned-completion`), commits are written by host finalizers into `commit_results.json`, `finalizer_result.json`, and `done.step_output.meta_commits` (confirmed in real artifact dir `20261225083011` for `bob-cli-16k.1.1`!), while `agent_meta.commit_result` stays `None`.
   - **Why `launched_at` underreports multi-turn runs:** `host_completion.rs:142` sets `launched_at: nonempty(&latest.timestamp)` — the timestamp of the *final* turn alone! On `bob-cli-15y` (4 turns starting `13:51`, finishing `22:24`), `launched_at` was overwritten with `22:04`, displaying `20m` for an 8.5-hour multi-turn session.
   - **Why 3 of 4 real open `review_thin` notes are false alarms:** `sase-243`, `sase-242`, and `sase-23f` all recorded `no_evidence: "Host commits after this turn ends"` because agents submit `sase bead return` *before* host finalizers create the commit SHA (`decisions:host-owned-completion`). Once `host_completion` reads real finalizer commits across the session/epic, `sase-bob` can surface those host-verified commits and stop falsely warning `"no evidence"`!
   - **Rich telemetry SASE already writes to disk on `athena`/`apollo`:**
     - `commit_results.json` & `commit_diffs/*.diff` (exact SHAs, repos, commit subjects, files changed, `+ins/-del`)
     - `finalizer_result.json` & `commit_expectation_status.json` (verification/check receipt provenance: passed vs known-only vs unverified!)
     - `usage.json` (`input_tokens`, `output_tokens`, `cache_read_input_tokens`, `cache_creation_input_tokens`)
     - `agent_meta.json` (`model`, `llm_provider`, `reasoning_effort`, `model_alias_trail`, escalations)
     - Bead `page_url` (`https://github.com/bobs-org/<project>--beads/blob/main/pages/<id>/README.md`) and child epic/phase structure
     - `sase_gateway` (`crates/sase_gateway/README.md`) already serves `GET /api/v1/beads/{id}`, `GET /api/v1/notifications/{id}`, and `GET /api/v1/attachments/{token}` over paired HTTPS!

5. **`sase-bob` (`src/bob_sase/harvest.py`, `reactions.py`, `evidence_links.py`, `sase_api.py`):**
   - `harvest.py` already invokes `sase artifact resolve` (`evidence_links.py`) to turn commit SHAs, `plan:`, `research:`, and `file:` refs into verified allowlisted GitHub URLs, and writes host-attested facts through `bob agents update -O dispatch`.
   - `reactions.py` already watches `note.state == "accepted"` and transitions the dispatch ledger `review`/`review_thin` → `accepted` cleanly — so settling the note via `bob agents accept -k` automatically heals the 58.4% ledger drift with zero changes to `reactions.py`!

---

## 4. What to Show: Information Architecture & Visual Design

The card must remain a **20-second scannable review surface** — never a wall of JSON logs — while answering Bryan's three core review questions in reading order:

1. **What did the agent deliver, and how do I verify it?** *(Work)*
2. **Did the host actually verify commits and checks, or am I only taking the agent's word?** *(Trust & Evidence)*
3. **How much work/runtime went into this, and how did it execute?** *(Runtime)*

### 4.1 Field Matrix: What to Show & Where It Comes From

| Section | Field / Element | Phase 1 (On-Disk Today) | Phase 2 (Harvested from SASE) | Trust Boundary |
|---|---|---|---|---|
| **1. Header** | Bead ID / agent stem + State pill (`✓ Review · apollo · 4`, `✕ Failed`, `? Needs you`) + machine color tint | Already in frontmatter | — | Host / Bob |
| | Clean task title (tags, agent links, block ID stripped) | From live editor line / task note | — | Vault |
| | **Context strip:** Project + visibility (`🔒`/`🌐`) · Mode (`Plan`/`Research`) · Size · **Model** (`opus` or `luna → opus ↑`) · Host | **Add `model` (89/89 present!)** | Multi-model / escalation trail (`↑`) | Host-attested |
| | **Runtime sub-strip:** Active work time · Wall time · Waiting since (`waiting 2h`) | Wall time + timeline-derived active/wait estimate + `state_since` age | **True `active_seconds`**, `first_launched_at`, `turns` (`4 turns` / `Swarm 4 → Epic 5/5`) | Host-attested |
| **2. Outcome & Verify** | **Summary** (unescaped cleanly for `.textContent`), plus amber `PARTIAL` badge when `outcome === "partial"` | Already in frontmatter | — | Agent says |
| | **Check it (`verify`)** with inline **`y`** copy button (extracts backtick command or copies full verify text) | Already in frontmatter | — | Agent says |
| | **Question Answer preview** *(Question Tasks only)* | Read from live task block (`role === "answer"`) | — | Vault / Agent |
| | **Failure / Gate callout** *(Failed / Needs you only)* | `reason` + `progress` (`Epic · 2/4`) / existing `bob-agent-gateway` block | Terminal error snippet (bounded, inert) | Host-attested |
| **3. Host-Attested Proof** *(Solid box)* | Host outcome (`✓ completed`) · **Verification receipt** (`✓ checks passed` / `~ known only` / `⚠ unverified`) | `host_outcome`, `ended_at`, `report_artifact` | **Add `checks`**, **fix `host_commits` (0/89 → real!)**, **add `diffstat`** (`7 files · +214 −48`), compact **`tokens`** (`416k in · 72k out`) | Host-attested |
| **4. Evidence List** *(Numbered `1`–`9`)* | Every item from `**Evidence (N)**` with kind chip (`commit`, `plan`, `research`, `file`, `url`), short display name (`0a33d12`, `needs_review_lane_1.md`), and right-aligned Bob-verified link (`open ↗` / `open in sase ↗` / `` `not found` ``) | **Parse from same `vault.cachedRead` that already reads History!** | Merge host-landed commit links on host-finalized turns (cures false `review_thin`!) | Mixed: text is Agent says; `open ↗` badge is Host-verified |
| | **Waived evidence** (`**Evidence** — none: <reason>`) | **Parse & display in amber dashed row** (fixes `"Nothing returned yet"`) | Only shown when no host commits exist either | Agent says |
| **5. Action Bar** | State-aware keyboard buttons with crisp `<kbd>` keycaps | Full Phase 1 keyboard contract | — | Interactive |
| **6. History (`h`)** | Collapsible timeline with event count + per-stretch duration deltas (`needs_you · 6h 25m`) | Already parsed; add stretch durations | Optional child phase / turn summary | Host / Bob |

**Explicitly excluded (noise discipline):** Raw workspace paths (`/home/bryan/.../bob-cli_15`), raw PIDs, `gh_*` directory keys (`decisions:project-labels-never-keys`), internal UUIDs (`request`), raw `host_artifacts` file-count noise (`3 artifacts` only stays as a fallback when no commits/evidence exist), and unverified raw URLs from agent prose (security invariant: **only Bob-rendered allowlisted URLs ever become clickable links**).

### 4.2 Visual Wireframes

Built directly on `bob-ledger-tools`'s monochrome-first design tokens (`--background-secondary`, `--background-modifier-border`, `--text-muted`, `--text-accent`, `--text-warning`, `--text-error`, `tabular-nums`, zero animation, forced-colors safe):

#### A. Returned `review` run (Epic / Research) — opened via `<ctrl+enter>`

```text
┌─────────────────────────────────────────────────────────────────────────┐
│ bob-cli-15t                                    ✓ Review · apollo · 4    │
│ Give returned agent work its own REVIEW lane                            │
│ bob-cli 🌐 · Research · large · opus · apollo                           │
│ 24m active (6h 42m wall) · Epic 5/5 · waiting 19h                       │
├─────────────────────────────────────────────────────────────────────────┤
│ Returned agent work has its own REVIEW lane: badge with limit 8 before  │
│ PENDING, blue eye rows, and no task-line writes.                        │
│                                                                         │
│ Check it  Paste the dash.md edits from docs/dashboard.md. Today's note  │
│           then shows REVIEW n/8 before PENDING...              [y copy] │
├─────────────────────────────────────────────────────────────────────────┤
│ ┌─ HOST-ATTESTED ─────────────────────────────────────────────────────┐ │
│ │ ✓ completed · ✓ checks passed · 2 commits (11 files, +340 −42)      │ │
│ │ ended 2026-12-24 18:01 · 416k in / 72k out                          │ │
│ └─────────────────────────────────────────────────────────────────────┘ │
│ ┌╌ EVIDENCE (4) ╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌┐ │
│ │ [1] plan      needs_review_lane_1.md                        open ↗  │ │
│ │ [2] research  needs_review_lane__final.md                   open ↗  │ │
│ │ [3] commit    0a33d12                                       open ↗  │ │
│ │ [4] commit    6eaea56                                       open ↗  │ │
│ └╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌╌┘ │
├─────────────────────────────────────────────────────────────────────────┤
│ [↵ Accept & close]  [a Accept, keep open]  [r Request changes] [d Drop] │
│ ▸ History (12 events · 10:14 → 18:03)                                   │
│ 1–4 open evidence · y verify · b bead · o note · h history · Esc close  │
└─────────────────────────────────────────────────────────────────────────┘
```

#### B. `failed` run — opened via `<ctrl+enter>` (protects against blind close)

```text
┌─────────────────────────────────────────────────────────────────────────┐
│ sase-23j                                   ✕ Failed · athena · phase…   │
│ Fix stale focus ring in agent list                                      │
│ sase 🌐 · Plan · large · opus · athena · 11m active · Epic 2/4          │
├─────────────────────────────────────────────────────────────────────────┤
│ ✕ Phase failed — agent stopped without returning work (Epic · 2/4)      │
│ ┌─ HOST-ATTESTED ─────────────────────────────────────────────────────┐ │
│ │ ✕ failed · 0 commits · ended 2026-12-25 04:12                       │ │
│ └─────────────────────────────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────────────────────────┤
│ [r Retry with feedback]  [d Drop run]  [o Open note]  [⇧↵ Close anyway] │
│ ▸ History (7 events)                                                    │
│ r retry · d drop · o note · b bead · h history · ⇧↵ force close · Esc   │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 5. Actions, Keymap Contract & Pipeline Integration

### 5.1 Complete Keyboard Contract

All keys obey `decisions:q-and-ctrl-bracket-mirror-esc` (`Esc`, `q`, `Ctrl+[` back out one layer, then close with zero writes; `q` is never bound to an action; text controls inside the feedback modal receive normal typing).

| Key | `review` / `review_thin` | `review` (Gmail Task) | `failed` | `needs_you` | Closes Card? |
|---|---|---|---|---|---|
| **`Enter`** | **Accept & close** (full cycler pipeline + `accept -k`) | **Accept (keep email open)** (`accept -k` only) | *(no-op; prevents blind close)* | *(activates focused gate option if any; never closes task)* | Yes (on action) |
| **`Shift+Enter`** | *(same as Enter, or future fast-accept)* | **Accept & close email…** (Mail Close Card → close + `accept -k`) | **Close task anyway** (cycler pipeline + `drop` run) | **Close task anyway** (cycler pipeline + `drop` run) | Yes |
| **`a`** | **Accept, keep open** (`bob agents accept -k`; task stays `[/]` in PENDING) | *(same as Enter)* | *(hidden)* | *(hidden)* | Yes |
| **`r`** | **Request changes** (opens feedback modal → `bob agents redo`) | **Request changes** | **Retry with feedback** (`bob agents redo`) | *(hidden)* | After submit |
| **`d`** | **Drop run** (`bob agents drop`; task stays open in PENDING) | **Drop run** | **Drop run** | **Drop run** | Yes |
| **`1`–`9`** | Open verified evidence link #N in external browser | Open verified evidence link #N | Open verified evidence link #N (if any) | Open verified evidence link #N (if any) | **No** (stays open!) |
| **`y`** | Copy `verify` text/command to clipboard (shows brief toast) | Copy `verify` | Copy failure reason | Copy gate summary | **No** |
| **`b`** | Open bead GitHub page URL (`bead_url`, when present) | Open bead page | Open bead page | Open bead page | **No** |
| **`p`** | *(hidden)* | *(hidden)* | *(hidden)* | Open inline **Plan Reader** (existing) | No (layered) |
| **`v`** *(Tier 3)* | Open inline **Response / Diff Reader** (paired gateway) | Inline reader | Inline error log reader | *(covered by `p`)* | No (layered) |
| **`o`** | **Open Agent Note** in Obsidian | **Open Agent Note** | **Open Agent Note** | **Open Agent Note** | Yes |
| **`h`** | Toggle **History** timeline `<details>` | Toggle **History** | Toggle **History** | Toggle **History** | **No** |
| **`Esc` / `q` / `Ctrl+[`** | Back out one layer, else **Cancel** (zero writes) | Cancel (zero writes) | Cancel (zero writes) | Cancel (zero writes) | Yes |

> **Why keeping the card open on `1`–`9`, `y`, and `b` matters:** The #1 review friction in Obsidian is opening a commit diff or copying a verify command and losing your review modal, forcing you to re-trigger `<ctrl+enter>` afterwards. Keeping the card open means `Ctrl+Enter` → `1` (inspect commit in browser) → `Cmd+Tab` back → `Enter` (Accept & close) is a seamless 3-step loop!

### 5.2 Exact `<ctrl+enter>` Control Flow

```mermaid
---
title: "What happens on Ctrl+Enter for a waiting-agent task?"
accTitle: "Ctrl+Enter review-close routing"
accDescr: "Ctrl+Enter intercepts open tasks with a waiting agent, opens the unified Agent Card, routes review closes through task-status-cycler, and blocks blind closes on failed or needs-you runs."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  QWAIT{{"`**Waiting agent?**`"}}
  NORMAL["`**Ordinary close**<br/>Current cycler path`"]
  CARD["`**Unified Agent Card**<br/>Held-key guard · 0 ms read`"]
  QSTATE{{"`**Agent state?**`"}}
  REV["`**Review / Thin**<br/>1–9 links · y verify`"]
  FAIL["`**Failed / Needs you**<br/>r redo · p plan · gate`"]
  PIPE["`**Cycler close pipeline**<br/>Mail · Answer · Took · Close`"]
  SETTLE["`**bob agents accept -k**<br/>Note accepted · ]s advance`"]
  KEEP["`**Task stays open**<br/>r redo · d drop · Esc cancel`"]

  QWAIT -->|No| NORMAL
  QWAIT ==>|Yes| CARD
  CARD --> QSTATE
  QSTATE -->|review / thin| REV
  QSTATE -->|failed / asks| FAIL
  REV -->|Enter| PIPE
  REV -.->|"a / Gmail Enter"| SETTLE
  REV -.->|"r / d / Esc"| KEEP
  FAIL -.->|"Shift+Enter"| PIPE
  FAIL -->|"r / d / gate / Esc"| KEEP
  PIPE --> SETTLE

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3

  class CARD,REV,FAIL focus
  class QWAIT,QSTATE decision
  class NORMAL,PIPE,SETTLE,KEEP outcome
  class SETTLE proposed
```

*Figure 1 (rendered & verified via `mmdc` 12.0.0, 656.6 × 958 px, 93.2% PDF fit): Pressing `<ctrl+enter>` on any waiting-agent task opens the unified Agent Card before any write; `Enter` closes review runs through `task-status-cycler`'s full pipeline, while `failed` and `needs_you` runs block accidental blind closes.*

### 5.3 Edge Cases & Safety Guarantees

1. **Held-key `<ctrl+enter>` → `<enter>` bounce guard:** Pass `openingKeys: ["Control", "Enter"]` (matching `AnswerCardModal`, `249zj:31`) plus a `150 ms` open-settle grace window. Any repeated `keydown` or key-release before a fresh `Enter` press is ignored so Bryan can never accidentally auto-accept a task on a sloppy chord release.
2. **Task Links in today's daily note (`161-plugin-completion-links.js`):** Intercept `<ctrl+enter>` on a Task Link (e.g. `- 🍅 [[sase_bob#^ctrl-enter-review-evidence]]`) using the resolved target task's live line and path (`agentWalkWaitingAgent`). Only open → Done closes intercept; reopening `[x]` → open or retiring stale struck links bypasses the Review Card completely.
3. **Chained cards (`Review Card → Answer Card → Took Card`):**
   - Pass `openingKeys: ["Enter"]` into `AnswerCard` and `TookCard` when launched from the Review Card's `Enter`, preventing held-`Enter` fallthrough.
   - Keep **ask-first, write-last** intact: if Bryan cancels `AnswerCard` or `TookCard` with `Esc`, **nothing** is written to the task OR the Agent Note (`bob agents accept -k` only runs *after* the task close succeeds!).
4. **Editor-buffer vs disk race:** Because `bob agents accept -k` edits *only* `agents/<YYYY>/<stem>.md` and never touches the task note, Obsidian's live CodeMirror edits (task `[x]`, `[closed_at::]`, requirements, recurring spawn, successor links) can never be overwritten or raced by `bob`.
5. **Partial failure resilience:** If the task closes in Obsidian but `bob agents accept -k` fails (e.g. lock busy or `bob` missing on mobile), the task close stands and Obsidian shows a quiet actionable notice (`Task closed · agent note stayed in review`). Because `state: review` on a `[x]` task is already excluded from `REVIEW` and `]a`, nothing gets stuck.
6. **Manual binds (`origin: bind`):** Show the Review Card on `<ctrl+enter>` too! `Enter` (Accept & close), `a` (Accept, keep open), `d` (Drop), `1`–`9`, `y`, `o`, and `h` all work because `bob agents accept`/`drop` support manual binds; only `r` (Request changes, which requires dispatch) is hidden.
7. **Walk semantics:**
   - **`]s` morning review walk (`decisions:answering-advances-the-walk`):** `Enter` (Accept & close) advances `]s` once (unless `Ctrl+J` pins a successor per `decisions:successor-jump-parks-the-walk`). `a`, `r`, `d`, and `Esc` leave the task open and keep the walk parked.
   - **`]a` agent walk (`decisions:agent-walk-counts-waiting-tasks`):** Stays explicit-advance; `Enter`, `a`, `r`, and `d` remove the task from `]a` and decrement the `a` counter without moving the cursor unexpectedly.
8. **Same-day reopen (`<ctrl+enter>` on `[x]`):** Never opens the Review Card; reopens the task normally (including Took & successor take-back). The Agent Note remains `accepted` (matching `sase-bob`'s immutable terminal ledger state).
9. **Multi-task / batch gestures (`3Alt+]`):** Only single-task `<ctrl+enter>` opens the Review Card (matching Took Card's v1 scope in `decisions:closing-a-planned-task-asks-how-long-it-took`).

---

## 6. Cross-Repo Architecture & Phased Implementation Plan

The work cleanly respects every ownership boundary (`bob-cli` owns vault bytes; `sase-bob` owns SASE ↔ Bob bridging; `sase`/`sase-core` owns host runtime truth; `bob-plugins` owns Obsidian UX):

| Layer / Repo | Offline / Fast Path? | Phase 1 (Immediate UX Win) | Phase 2 (Truthful Work & Runtime) | Phase 3 (Optional Live Enrichment) |
|---|---|---|---|---|
| **`bob-plugins`** (`bob-ledger-tools`, `task-status-cycler`) | **0 ms** (Obsidian metadata cache + 1 `vault.cachedRead`) | Intercept `<ctrl+enter>` (rows + Task Links) via `api.agentReview` v1; upgrade `AgentCardModal` (`model`, `evidence_items` + verified `1`–`9` links, `no_evidence`, timeline active/wait summary, inert display unescape, Question answer preview, `y` copy verify, `a` keep-open, state-aware `Enter`/`Shift+Enter`, held-key guard); wire `Enter` into cycler pipeline + `accept -k`. | Render additive host facts (`checks`, `host_commits`, `diffstat`, `active_seconds`, `turns`, `models`, `tokens`, `bead_url` via `b`). | Non-blocking progressive `sase_gateway` fetch when paired on desktop → `v` opens full response/diff/report in existing `planReader`. |
| **`bob-cli`** (`src/native/agents/`) | Local vault writer (called only on settle action) | Add `-k` / `--keep-open` to `bob agents accept` (`accept_cli.rs`, `accept.rs`), settling only the Agent Note (safe on open/closed/recurring/Gmail tasks, zero task-file lock race). | Add additive sparse v1 dispatch keys on `bob agents update -O dispatch`: `--active-seconds`, `--turns`, `--models`, `--checks` (`passed\|known_only\|failed\|unverified`), `--diffstat`, `--tokens`, `--bead-url` (allowlist-validated HTTPS). Zero schema version bump (`schema_version: 1`). | None. |
| **`sase-core` + `sase`** (`agent_scan/host_completion.rs`, `agent/host_completion.py`) | Runs on `athena` / `apollo` during harvest | None required! Phase 1 ships independently. | **Fix `host_completion_verdict`**: aggregate commits across all session turns from `commit_results.json` / `finalizer_result.json` / `done.step_output.meta_commits` (fixing `0/89` `host_commits`!); compute `first_launched_at`, `active_seconds`, `turn_count`, `models_used`, `escalated`, `verification_status`, `diffstat`, and `usage_tokens`; add epic/clan rollup helper in `host_completion.py`. | Optional read-only gateway endpoint for finished agent response/diff attachment tokens (reusing existing `/api/v1/attachments/{token}` security model). |
| **`sase-bob`** (`harvest.py`, `sase_api.py`, `bob_client.py`) | Runs on `athena` / `apollo` every 60s tick | None required! `reactions.py` already handles `state: accepted` cleanly. | Pass the new host-attested runtime/work flags (plus bead `page_url`) on terminal `dispatch_update` (with capability fallback for older `bob`); **cure false `review_thin`** by attaching host-attested commit links when finalizers landed commits after an agent's `no_evidence` return. | None. |

### Why This Phasing Is High-Leverage

- **Phase 1 can ship and delight Bryan immediately** (touching only `bob-plugins` + one tiny `-k` flag in `bob-cli`), because **83% of existing review notes already have evidence items, 65% already have verified GitHub URLs, and 100% already have `model`, `summary`, `verify`, `launched_at`, `ended_at`, and `Timeline` on disk**.
- **Phase 2 fixes real systemic bugs** (`0/89` `host_commits`, single-turn `launched_at` overwrite, false amber `review_thin` on host-committed turns) and elevates the runtime/verification signal for every surface (`Agent Card`, `Agents Dash`, Agent Note Markdown, and `<ctrl+enter>`) simultaneously.
- **Phase 3 stays strictly additive and optional**, never making `<ctrl+enter>` wait on Tailscale or gateway availability.

---

## 7. Alternatives Considered & Rejected

1. **Fetch live data from `sase_gateway` on every `<ctrl+enter>` instead of storing runtime metrics on the Agent Note.**
   - *Rejected:* Adds network latency on every task close, breaks completely offline / on mobile / when a server gateway isn't paired, and leaves the Agent Note itself impoverished when read directly in Obsidian or git. Vault-first harvest + optional progressive gateway read gets the best of both worlds.
2. **Make `<ctrl+enter>` call `bob agents accept` directly instead of integrating with `task-status-cycler`.**
   - *Rejected:* Breaks Took Card (`decisions:closing-a-planned-task-asks-how-long-it-took`), Successor Offers & `Ctrl+J` pins (`decisions:unblocked-tasks-are-offered`, `decisions:successor-jump-parks-the-walk`), `]s` auto-advance (`decisions:answering-advances-the-walk`), recurring spawn (`decisions:bob-owns-recurring-occurrence-spawn`), and Task Link striking.
3. **Only intercept `review` / `review_thin` and let `<ctrl+enter>` blindly close `failed` and `needs_you` tasks.**
   - *Rejected:* Under `decisions:review-is-read-from-the-agent`, `failed` and `needs_you` tasks appear right inside the `REVIEW` lane (e.g. `sase-249` and `sase-23j` today). Visually they look like review items, so letting `<ctrl+enter>` silently mark them `[x]` is a sharp footgun. Intercepting them with `Shift+Enter` for explicit force-close is safer and more useful (Bryan can hit `r` to retry or answer a gate right there).
4. **Show a lightweight floating toast/hover instead of a modal card.**
   - *Rejected:* Cannot safely trap `<enter>` / `1`–`9` / `r` / `d` / `a` / `Esc` / `q` / `Ctrl+[` with Vim normal-mode isolation, cannot host the feedback composer or inline gateway gate buttons, and cannot display 2–7 clickable evidence rows cleanly.
5. **Auto-advance `]a` (Agent Walk) after accepting from `<ctrl+enter>`.**
   - *Rejected for this scope:* Contradicts `decisions:agent-walk-counts-waiting-tasks` ("Movement stays explicit. The walk never writes, never answers an agent, and never advances by itself."). If Bryan wants `]a` auto-advance later, it should be decided and recorded as a clean superseding decision on its own.

---

## 8. Governing Decisions Cited

- `bob-cli` `decisions:review-is-read-from-the-agent` — `REVIEW` lane membership (`review`, `review_thin`, `failed`, `needs_you` on `[/]`; nothing stored on task line).
- `bob-cli` `decisions:agent-walk-counts-waiting-tasks` — shared `agentWalkWaitingAgent` rule; `]a` never auto-advances.
- `bob-cli` `decisions:answering-advances-the-walk` & `decisions:ctrl-enter-leaves-pre` — `]s` landing advances once on close, stays on non-close actions.
- `bob-cli` `decisions:unblocked-tasks-are-offered` & `decisions:successor-jump-parks-the-walk` — successor offers and `Ctrl+J` jump pins must survive `<ctrl+enter>` → `<enter>`.
- `bob-cli` `decisions:closing-a-planned-task-asks-how-long-it-took` — Took Card ask-first/write-last integration and single-task scope.
- `bob-cli` `decisions:questions-file-before-done` & `decisions:question-answers-file-under-their-root` — Question Task answer preview & filing before Done.
- `bob-cli` `decisions:bob-owns-recurring-occurrence-spawn` — managed recurring close compatibility.
- `bob-cli` `decisions:q-and-ctrl-bracket-mirror-esc` — `Esc`, `q`, and `Ctrl+[` close parity; `q` reserved.
- `bob-cli` `decisions:mac-capture-is-a-thin-client` — Mac Capture `!note:id` intentionally separate for v1.
- `sase` `decisions:host-owned-completion` — explains why agents record `no_evidence` before host finalizers commit, motivating the Phase 2 host-commit rollup.
- `sase` `decisions:project-labels-never-keys` — display names only, never `gh_*`.
- `sase` `decisions:rust-core-required` — `host_completion_verdict` commit & runtime rollup belongs in `sase_core`, not reimplemented in Python.

---

## 9. Open Design Decisions for the Plan

The planner (`.plan`) should confirm three small policy choices with Bryan at plan approval:

1. **Intercept `failed` / `needs_you` on `<ctrl+enter>` (recommended: yes, with `Shift+Enter` force-close)?**
   - Recommended default: **Yes** — matches `REVIEW` lane membership and prevents accidentally closing failed/asking tasks, while keeping `Shift+Enter` one chord away when Bryan finished the task manually.
   - Alternative: Intercept only `review` / `review_thin` and leave `failed` / `needs_you` to ordinary `<ctrl+enter>`.
2. **Ship Phase 1 (`bob-plugins` + `bob-cli -k`) and Phase 2 (`sase-core` + `sase` + `sase-bob` + `bob-cli` runtime/commit telemetry) in one epic or two?**
   - Recommended default: **One cohesive epic with Phase 1 landing first** (or two tightly linked phases), because fixing `0/89` `host_commits`, single-turn `launched_at`, and false `review_thin` directly answers Bryan's request for *"useful information about the agent's work/runtime"*, while Phase 3 (live gateway inline diff/response reader `v`) can cleanly be deferred or included as an optional follow-up.
3. **Keep Took Card active after Review Card `Enter` on Today-planned tasks (recommended: yes, with `openingKeys: ["Enter"]`)?**
   - Recommended default: **Yes** — Bryan only links a task into Today's untimed placeholder when he expects to spend time on it (e.g. reviewing/verifying), and pressing `0` in Took consumes the link with zero minutes in one keystroke.

---

## 10. Recommended Solution Summary

1. **Unify on `AgentCardModal`** in `bob-ledger-tools`, invoked by `task-status-cycler` on `<ctrl+enter>` (both task rows and daily-note Task Links) whenever `agentWalkWaitingAgent` matches an open task.
2. **Phase 1 (`bob-plugins` + `bob-cli`):**
   - Add `bob agents accept -k/--keep-open` to settle the Agent Note without touching the task file.
   - Upgrade `AgentCardModal` to display `model`, numbered clickable host-verified evidence links (`1`–`9`, keeping the card open), `no_evidence` reasons, timeline-derived active/wait summary, cleanly unescaped prose, Question answer preview, `y` copy verify, `a` Accept-keep-open, `r` Request changes, `d` Drop, `o` Open note, `h` History, and `Esc`/`q`/`Ctrl+[` cancel with held-key guard (`openingKeys: ["Control", "Enter"]`).
   - Route `Enter` on `review`/`review_thin` through `task-status-cycler`'s full close pipeline followed by `bob agents accept -k`; keep Gmail Tasks open on `Enter` (`Shift+Enter` for Mail Close Card); guard `failed`/`needs_you` against blind `Enter` closes (`Shift+Enter` force-closes).
3. **Phase 2 (`sase-core` + `sase` + `sase-bob` + `bob-cli`):**
   - Fix `host_completion_verdict` in `sase-core` to aggregate commits (`commit_results.json` / `finalizer_result.json` / `meta_commits`), `first_launched_at`, `active_seconds`, `turn_count`, `models_used`/escalations, verification receipt status, diffstat, and token usage across all session turns (plus epic/clan rollup in `sase`).
   - Harvest these additive sparse keys + bead `page_url` (`b`) onto the Agent Note in `sase-bob` and cure false `review_thin` runs when host finalizers landed commits after the agent's return.
4. **Phase 3 (Optional follow-up):** Add progressive paired-gateway inline diff/response reading (`v`) inside `AgentCardModal`'s existing Markdown reader without ever adding latency or network dependency to `<ctrl+enter>`.
