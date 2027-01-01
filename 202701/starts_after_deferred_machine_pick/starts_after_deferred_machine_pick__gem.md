# `starts after` Auto-Launching and Deferred Capacity Pacing (`sase @auto`)

> **Research query (bead `bob-cli-1by`, task `bob.md#^starts-after-auto-launches`):**
> Should the `"starts after"` relation label auto-launch an agent, and should `%sase:auto`
> persist `sase @auto` in the task's SASE block until the predecessor finishes so Capacity
> Pacing (`dev-55`) picks a machine at launch time rather than capture time?
>
> *Independent research report (`__gem`), 2027-01-01. All claims were verified directly against
> `bob-cli`, `sase-bob`, `bob-plugins`, `bob-mac-capture`, `chezmoi`, governing `decisions:*`
> records, and read-only queries against Bryan's live Bob vault.*

---

## Executive Verdict

This request splits cleanly into **two distinct findings**:

1. **`"starts after"` already auto-launches `#agent`-tagged tasks — and it already does so when the predecessor's agent lands (`outcome: done`), without waiting for Bryan to close the predecessor.**
   - Shipped in `dev-2c` (`2026-12-27`, `decisions:agents-wait-on-their-tag`, `docs/task-relations.md` §24) and live in `chezmoi/home/dot_config/bob/config.yml` (`relations.agent_wait_labels: [starts after]`).
   - Verified empirically across **all 5 real post-`dev-2c` pairs** in Bryan's vault: **4 of 5** auto-launched **2–6 minutes after the predecessor's agent returned `done`** — **1.5 to 36 hours before Bryan checked the predecessor off**. The single exception — and the most recent pair (`dev-44 → dev-48`, Dec 30) — waited for close **only because `dev-44` returned `outcome: "partial"`**, which intentionally holds in amber (`needs_you`) until Bryan reviews and closes it.
   - **Bonus finding:** Bryan's open sibling task in `sase_bob.md` line 184 (created 5.5 hours earlier on `2027-01-01 12:02 EST`: *`Add a new "starts after return” task relation label!`* with `TODO: need to support '%sase:auto' in actual sase block`) asks for behavior `"starts after"` already provides today; meanwhile `bob relations list` still displays the stale pre-`dev-2c` description (*"a reminder, not a blocker"*).
   - **Do not** change `"starts after"` to launch **untagged** tasks (tasks without `#agent`). Keeping `#agent` as the explicit consent switch protects human tasks, inert draft SASE blocks, and the TODO confirmation gate.

2. **Deferred Capacity Pacing (`sase @auto`) is a genuine, unbuilt gap — and we SHOULD build it, with four important adjustments to the brief.**
   - Today, `%sase:auto` (`dev-55`) always resolves at capture time (`src/native/capture/machine.rs`) and writes a concrete machine (`sase @apollo`). For a task waiting hours on `"starts after"` (or `Depends On`, a future `[scheduled::]` date, or an unarmed draft), that machine pick is stale by the time the task actually launches, and in a multi-task draft it distorts `promised` capacity counts.
   - **Recommended architecture:**
     - **Persist `sase @auto` in Capture whenever a task will not launch immediately** (unfinished `agent_wait_labels` link, Blocked `[?]`, or unarmed draft); keep immediate resolution for ready-to-launch tasks so `dev-55` and `dev-5y` (machine-leading capture notifications) keep working untouched.
     - **Resolve `sase @auto` at dispatch readiness — never only in a close hook** — via `agents.writer` (`athena`) as the single coordinator, calling a new guarded `bob agents resolve-machine` command backed by a new `note_queue` operation (`assign_machine` v1).
     - Because `note_queue`'s `enqueue()` automatically wires cross-host `after` dependencies and `Projection::read` overlays all `.bob/note-queue/*.jsonl` streams in memory (while `rest.py` hashes `.bob/note-queue/`), **`athena` can assign `@auto → @apollo` and `apollo` can claim and launch overnight with zero split-brain races, zero sync conflicts, and zero dependency on MacBook `hypnos` being awake.**

---

## 1. Forensic Audit: What `"starts after"` Actually Does Today

### 1.1 Current behavior in code and live config

In Bryan's live config (`chezmoi/home/dot_config/bob/config.yml` lines 379–390):

```yaml
relations:
  successor_labels:
    - starts after
  agent_wait_labels:
    - starts after
```

Live `bob agents requests -f json` confirms this is active today on `apollo` (`bob 0.11.0+3.g5bdc7df`):

```json
{"agent_wait_labels":["starts after"],"schema_version":4,"machines":{"configured":["athena","apollo","hypnos"],"current_host":"apollo","default":"athena"},...}
```

Per `src/native/agents/waits.rs` (lines 580–722), `sase-bob/src/bob_sase/intake.py` (lines 625–636), and `docs/task-relations.md` §24, a task B linked `starts after [[A#^id]]` and tagged `#agent` launches automatically as soon as **every** `agent_wait_labels` target reaches `State::Finished`:

| Predecessor A's state | `waits.rs` verdict (`state` / `reason`) | Does B auto-launch? |
| --- | --- | --- |
| A is checked off `[x]` (live or in `done/`) | `finished` / `task_done` | **Yes** |
| Every counted agent on A is in `review`, `review_thin`, or `accepted` with `outcome: done` and no pending redo | `finished` / `agent_done` | **Yes (without closing A)** |
| A's agent is `claimed`, `queued`, `held`, or `running`, or A is tagged `#agent` or has `redo_pending` | `waiting` | No — B waits quietly (`⧗ after “A”`) |
| A is open with no agent, dropped, or logged (`agent_logged`) | `not_started` | No — waits (`⧗ after “A” · not started`) |
| A's agent returned `partial`, `declined`, `failed`, `unknown`, `needs_you`, or was refused | `needs_you` | No — waits in amber (`⧗ after “A” · needs you`) |
| A is cancelled (without moving replacement), missing, ambiguous, non-task, or forms a loop | `refused` | No — `⚠️ AGENT:` refusal row written on B |

Notice the crisp division of labor that already exists between Bob's two ordering links:

| Link on `#agent`-tagged B | B becomes eligible when… | Intended use |
| --- | --- | --- |
| **`Depends On` (`&`)** | **Bryan checks A off `[x]`** (B stays `[?]` Blocked until then) | You want to review/verify A before B builds on it |
| **`starts after` (`~\|"starts after"`)** | **A's agent lands `done` OR Bryan checks A off `[x]`** (B is never Blocked) | B can build on A's landed work immediately without waiting for your review |

### 1.2 Proof from Bryan's live vault (all 5 post-`dev-2c` pairs)

Read-only queries across all 10 `starts after` links in `~/bob` show 5 agent-to-agent pairs created after `dev-2c` landed on `2026-12-27`:

| # | Predecessor A | A landed (`ended_at`, EST) | A outcome | A closed by Bryan (`closed_at`, EST) | Successor B | B auto-launched (`picked up`, EST) | Delta vs A's close |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `gtd-2` | 2026-12-28 09:34 | `done` | 2026-12-28 11:10 | `gtd-3` | **2026-12-28 09:36** | **1h 34m before close** |
| 2 | `bob-cli-19s` | 2026-12-28 18:28 | `done` | 2026-12-29 11:09 | `bob-cli-19u` | **2026-12-28 18:32** | **16h 37m before close** |
| 3 | `dev-30` + `sase-25r` | 2026-12-27 21:45 & 22:44 | `done`, `done` | Dec 28 10:47 & Dec 29 10:39 | `sase-26h` | **2026-12-27 22:47** | **12h / 36h before close** |
| 4 | `bob-cli-1ap` | 2026-12-29 19:21 | `done` | 2026-12-30 13:18 | `bob-cli-1au` | **2026-12-29 19:23** | **17h 55m before close** |
| 5 | `dev-44` | 2026-12-30 02:31 | **`partial`** | **2026-12-30 07:51** | `dev-48` | **2026-12-30 07:53** | **2m after close (held on `partial`)** |

### 1.3 Why it looked like `"starts after"` only launched on close

Three concrete facts explain Bryan's note (*"I'm pretty sure the current behavior is to only auto-launch after I've closed the other task"*):

1. **The most recent pair (`dev-44 → dev-48`, Dec 30) actually did wait until Bryan closed `dev-44`.** `dev-44` returned `outcome: "partial"` at `02:31 EST` (*"Older bob-cli plans appear after sase updates and the hourly job runs"*). By `decisions:agents-wait-on-their-tag`, `agent_partial` holds B in `needs_you` so B doesn't build on incomplete work; checking `dev-44` off at `07:51 EST` released `dev-48` two minutes later (`07:53 EST`). That was working **as designed** — and protected `dev-48` from running before the prerequisite `sase` update was ready.
2. **The live label description in Bryan's vault is still pre-`dev-2c`.** `bob relations list` prints:
   ```text
   starts after    10 links     🪢 offers source     ⧗ holds agents     ⇄ starts before
     Best begun once the other task ends; a reminder, not a blocker.
   ```
   The closing command from `plan:202612/relation_agent_waits.md` (`bob relations describe "starts after" "It begins once the other task is out of your hands."`) was never run, so the hover/picker wording still sounds purely advisory.
3. **A sibling task from the same day reinforces the same mental model.** Five and a half hours before `bob-cli-1by` (`17:30 EST`), Bryan created `sase_bob.md` line 184 (`2027-01-01 12:02 EST`):
   ```markdown
   - [*] #task Add a new "starts after return” task relation label!
     - TODO: need to support '%sase:auto' in actual sase block
   ```
   Once Bryan sees the table above, `starts after return` is already covered by `starts after` (unless he wants a third distinct semantic — see Open Questions §6.2).

### 1.4 Should `"starts after"` ever auto-launch an *untagged* task (without `#agent`)?

In case the title (*`The "starts after" relation label should result in an agent auto-launching!`*) also meant auto-launching B without `#agent`: **strongly no.**

- **5 of the 10 `starts after` links in Bryan's vault are human tasks** (bank transaction tracking, schema card keymaps, property cards) that use `starts after` strictly for its `successor_labels` pull-in offer (`decisions:unblocked-tasks-are-offered`).
- **`decisions:task-owned-sase-blocks` establishes that a `sase` block without `#agent` is an inert draft.** Silently launching an untagged task with a draft recipe when its predecessor finishes would spend compute without consent and bypass the TODO confirmation gate (`decisions:task-todos-ask-but-never-block`) and the inbox/home guard (`decisions:agent-tasks-land-in-today`).
- **Zero UX penalty from keeping `#agent`:** typing `%o:a` in Capture already writes `#agent` + `%sase:auto ` in four keystrokes.

---

## 2. Critique of the Plan & Required Adjustments

### 2.1 Why deferred `%sase:auto` is a genuinely important problem

`dev-55` (Capacity Pacing, landed `2027-01-01 03:05 EST`, `decisions:capacity-pacing-picks-at-capture`) explicitly chose to resolve `%sase:auto` **once, at capture save time**, writing `sase @<machine>` and never writing `sase @auto` into a note. That was the right v1 scope, and `plan:202612/capacity_pacing.md` explicitly flagged delayed tasks as a future plan.

Now that `%o:a` and `%sa` expand to `%sase:auto ` by default, **every waiting agent capture hits a real flaw**:

1. **Stale placement hours too early:** At 17:00, `apollo` is 80% free and `athena` is 10% free. Bryan captures Task B with `~bob:a|"starts after" %o:a` → Capture freezes ```` ```sase @apollo ```` into `bob.md`. Eight hours later, A lands while `apollo` is 100% full with a queue and `athena` is idle — yet B launches onto jammed `apollo`.
2. **Distorted intra-draft capacity accounting:** In a same-capture chain (`A %o:agent %sase:auto`, then `B ~-|"starts after" %o:agent %sase:auto`), `src/native/capture/machine.rs` currently resolves B immediately and counts A as a promised unit against B's pick, even though B will not start until A finishes! Worse, if a third *immediate* task C follows B in the same draft, B's fake promised unit distorts C's pick too.
3. **Templates cannot use Capacity Pacing:** Bryan's `week-review` and `quarter-review` templates in `chezmoi/home/dot_config/bob/config.yml` (lines 465–510) chain `day → week → quarter` via `~^...| "starts after"`. They currently omit `@auto` (hardcoding bare `%sase:`, i.e. `athena`). With persisted `sase @auto`, each stage picks the freest server at the moment the prior stage finishes.
4. **Same flaw hits `Depends On` (`&`), future `[scheduled::]`, and unarmed drafts:** A task captured with `&bob:a %o:agent %sase:auto`, `%s+3d %o:agent %sase:auto`, or an unarmed `%sase:auto #plan` draft suffers the exact same stale-pick defect.

### 2.2 Critique & justified adjustments to Bryan's requirements

| # | Original requirement in brief | Recommended adjustment | Why this adjustment is justified |
| --- | --- | --- | --- |
| **1** | Persist `auto` when the task has a `"starts after"` relation to an **open** task. | Persist `sase @auto` whenever the task **will not launch immediately**: (a) any `agent_wait_labels` link whose verdict is **not `State::Finished`**, (b) **Blocked `[?]`** (`Depends On`, future `scheduled`, `#prj_is_blocked`), or (c) **unarmed** (no `#agent`). | Checking "open task" is buggy when A is open `[/]` whose agent already landed `done` (`agent_done` → B launches immediately!). Conversely, Blocked tasks and unarmed drafts wait just as long (or longer) and get deferred pacing for almost zero extra code once `@auto` is first-class. |
| **2** | Resolve `auto` **"when the target task is closed."** | Resolve `sase @auto` **at dispatch readiness** (when all waits, blocks, and stopping runs clear and `sase-bob` is about to reserve/launch). | 4 of 5 `starts after` launches fire on `agent_done` *before* Bryan closes A! Also covers multi-target waits (e.g. `sase-26h` waited on both `sase-25r` and `dev-30`), raw/mobile `[x]` ticks, `closed after` cascades, link removals, and midnight schedule unblocks — with one single authority. |
| **3** | Keep Capacity Pacing (`dev-55`) unhurt. | **Immediate** armed tasks (no unfinished waits, not Blocked) **continue resolving at capture time** to `sase @<machine>`. | Preserves `dev-55` AND `dev-5y` (shipped `2027-01-01 13:48 EST`: capture notifications lead with `🟠 apollo` and Bob's reason). Also avoids an extra sync hop on normal captures. |
| **4** | *(Unspecified)* Who picks when multiple servers run `sase-bob`? | **`agents.writer` (`athena`) is the sole coordinator** for `sase @auto`, writing `@auto → @<picked>` through a new `note_queue` operation (`assign_machine` v1). | Prevents split-brain double-launches between `athena` and `apollo`, respects `decisions:servers-queue-note-writes` (no direct server `.md` edits), and works overnight while MacBook `hypnos` sleeps. |
| **5** | *(Unspecified)* Multiple tasks freed at once. | Track intra-tick `promised` units across all `@auto` resolutions in one `Intake` pass (`--promise <machine>`). | If two `@auto` tasks both wait on task A and A lands, they spread across `athena` and `apollo` instead of piling onto the same server. |
| **6** | *(Unspecified)* Editing / arming later in Obsidian & Capture. | Teach Obsidian's pills, SASE card, and Task Card Agent stage (`a` → `m`) to render and select `@auto`; resolve `@auto` immediately in Capture if `@route+id %o:agent` arms a ready-now task. | Keeps Obsidian (`bob-sase`, `bob-ledger-tools`, `bob-navigation-hotkeys`) from painting a red `Unknown machine "auto"` warning, and closes the `dev-55` follow-up *"The Obsidian Task Card offers Auto"*. |

---

## 3. Architectural Analysis: How to Own & Resolve `sase @auto` Across the Fleet

### 3.1 Fleet constraints (verified in source)

Any design must respect four hard realities of Bryan's fleet:

1. **Two independent dispatch servers, no consensus protocol:** `athena` (`agents.writer`, 32 units) and `apollo` (20 units) both run `bob_dispatch` every ~1 min against a git-synced vault (`~60s` replication lag).
2. **MacBook `hypnos` sleeps overnight:** `hypnos` (4 units, `capacity_pacing: false`) is the enrolled `note_queue` applier (`decisions:servers-queue-note-writes`), and servers (`notes.servers: [athena, apollo]`) must NOT write `.md` task notes directly during dispatch. Yet `starts after` chains frequently fire overnight (`sase-25r → sase-26h` at 22:47 EST; `dev-44` landed at 02:31 EST).
3. **Existing `note_queue` already solves cross-host overnight projection:**
   - `src/native/note_queue/projection.rs` overlays **every** host's `.bob/note-queue/*.jsonl` stream in memory on every `bob agents requests` read.
   - `src/native/note_queue/enqueue.rs` (lines 138–153) **automatically appends every pending queued event from any host targeting the same `(path, block_id)` into the new operation's `after` list**.
   - `sase-bob/src/bob_sase/rest.py` (line 82) hashes `.bob/note-queue/*.jsonl` inside `_QUEUES`, so an incoming queue event from `athena` **immediately wakes a resting `apollo`**.
4. **No remote launch RPC:** Each machine's `sase-bob` only launches local SASE agents for requests where `bob agents requests` reports `machine.owned == true`.

### 3.2 Comparing the four architectural candidates

| Dimension | **Option 1 (Recommended): `agents.writer` (`athena`) Coordinator + `note_queue` `assign_machine` v1** | Option 2: Resolve only in `bob task complete` / Obsidian close hook | Option 3: Keep `sase @auto` in Markdown forever + side-channel assignment file | Option 4: Leaderless / deterministic-failover resolution on both servers |
| --- | --- | --- | --- | --- |
| **Works when A's agent lands `done` (before close)?** | **Yes** | **No** (breaks 4/5 real `starts after` pairs) | Yes | Yes |
| **Works overnight while `hypnos` sleeps?** | **Yes** (projected via `.bob/note-queue/athena.jsonl`) | **No** (Mac is asleep) | Yes | Yes |
| **Zero split-brain double-launch risk?** | **Yes** (strict single owner while `@auto`) | No (races with server if combined) | Yes (if coordinated) | **No** (~60s git lag + 3m capacity cache skew causes double-claims or starvation) |
| **Zero vault-sync `.md` conflicts?** | **Yes** (uses `note_queue`) | Yes (local Mac write) | Yes | No (or needs queue + consensus) |
| **Single source of truth in task Markdown?** | **Yes** (`sase @auto` → `sase @apollo` on fence) | Yes | **No** (fence says `@auto` while side-channel says `apollo`) | Yes |
| **Works for `Depends On`, `[scheduled::]`, raw/mobile closes, link removals?** | **Yes — all of them automatically** | **No** (misses mobile, raw ticks, schedule rollovers, link removals) | Yes | Yes |
| **Extra latency vs pre-assigned task** | **0s** if `athena` picks itself; **~1–2 min** if `athena` picks `apollo` | 0s (when it works) | ~1–2 min | 0s |
| **Failure mode if `athena` is down** | `@auto` waits until `athena` returns (matches `decisions:machine-owns-agent-request`) | N/A | Waits | Risk of double-launch |

**Option 1 wins decisively.** It reuses the exact ownership principle of `decisions:machine-owns-agent-request`, the exact queue and projection machinery of `decisions:servers-queue-note-writes`, and the exact `pick_machine()` engine of `decisions:capacity-pacing-picks-at-capture`.

### 3.3 End-to-end trace of Option 1 (including overnight execution while `hypnos` sleeps)

Trace Task B (`bob.md#^follow-up`, `starts after [[bob#^first]]`, `#agent`, ```` ```sase @auto ````):

1. **Capture on `hypnos` (`T = 0`):**
   - `bob capture` stages the draft, runs `agent_waits` and dependency staging, sees `^first` has verdict `agent_active` (not `Finished`), and writes ```` ```sase @auto ```` verbatim into `bob.md`.
   - `hypnos` syncs `bob.md`.
2. **Early validation & quiet hold on `athena` (`T = +1–2m`):**
   - `bob agents requests` reports `machine: { name: "auto", source: "auto", known: true, owner: "athena", owned: true }` on `athena`, and `owned: false` on `apollo`.
   - `apollo` ignores B completely.
   - `athena`'s `Intake._decide` runs `_qualify` **immediately** — catching bad `+project`, privacy, or SASE syntax mistakes at capture time rather than hours later — anchors B (if id-less), and holds B in `waits:waiting` (zero extra `bob` calls while waiting).
3. **Predecessor lands overnight (`T = +5h`, `hypnos` asleep):**
   - `^first` finishes on `apollo` (`review`, `outcome: done`); `apollo` pushes the updated agent note.
   - `athena` syncs; `bob agents requests` now reports `waits_for: [{ state: "finished", reason: "agent_done", ... }]`.
   - `athena`'s `Intake._decide` sees `unfinished(line.waits_for)` is empty and `owner_of(line).source == "auto"`.
   - `athena` runs `bob agents resolve-machine --task bob.md#^follow-up --expect <intent_digest> --revision <note_revision>` (passing `--promise <m>` for any earlier resolutions in the same tick).
   - `bob` calls `collect_capacity` + `pick_machine()`, and enqueues `Operation::AssignMachine { from: "auto", to: "<picked>" }` into `.bob/note-queue/athena.jsonl`.
4. **Branch A — `athena` picked `athena`:**
   - `athena`'s own `Projection::read` immediately sees ```` ```sase @athena ````.
   - `Intake` refreshes `bob.request_for_task(obs.locator)`, updates the observation's `intent_digest` in place (avoiding a redundant settle cycle), and falls straight into `_reserve` → `draft` → `claim` → `launch` in the **same tick**!
5. **Branch B — `athena` picked `apollo`:**
   - `athena` forgets its observation (B is now foreign) and pushes `.bob/note-queue/athena.jsonl`.
   - `apollo` pulls `.bob/note-queue/athena.jsonl`. `RestDesk` detects the queue file change and wakes `apollo` immediately.
   - `apollo`'s `Projection::read` overlays `athena`'s `assign_machine`, so `apollo` sees ```` ```sase @apollo ```` (`owned: true`).
   - `apollo` observes, settles, and runs `bob agents bind` (claim). `enqueue.rs` **automatically adds `athena`'s `assign_machine` event ID to `claim_task.after`**. `apollo` creates the bead and launches the agent overnight!
6. **Morning catch-up on `hypnos` (`T = +10h`, Bryan opens his laptop):**
   - `bob vault-sync` on `hypnos` drains the note queue in `after` order:
     1. Applies `athena`'s `assign_machine` (`sase @auto` → `sase @apollo`, tolerating any non-fence body edits Bryan made, like `claim_task` v2).
     2. Applies `apollo`'s `claim_task` (`check_owner` sees `@apollo` == `apollo`, attaches `🤖` link + Work Log pickup).
   - If Bryan manually edited `sase @auto` → `sase @hypnos` on his Mac before syncing, `assign_machine` sees the opener is no longer `@auto` and holds cleanly as a conflict (holding `claim_task` behind it) instead of silently clobbering Bryan's choice.

---

## 4. Intuitive, Reliable, and Beautiful UX Design

Every surface should answer two questions at a glance — **without** lying about a machine that hasn't been chosen yet:
1. *Has a machine been chosen yet?* (Solid colored `@apollo` = pinned; dashed neutral `@auto` = chosen at launch.)
2. *When will it choose?* (Words from Bob: *"picks when ‘Fix the parser’ lands"*, *"picks once unblocked"*, *"picks when armed"*.)

### 4.1 Obsidian (`bob-plugins`: `bob-sase`, `bob-ledger-tools`, `bob-navigation-hotkeys`)

- **The `@auto` pill visual language:**
  - Today, a real machine pill (`@apollo`, `@athena`) wears its configured palette hue; an implicit default wears dim borderless text; an unknown machine wears red warning ink.
  - `@auto` gets a dedicated `kind: "auto"` state in the shared `task-sase-machine-pill.js` fragment: **muted ink (`--text-muted`) with a `1px dashed` hairline border** (`@auto`), matching the outlined pending grammar of the existing `⧗` hourglass chip. Zero animation, ≥4.5:1 contrast in light, dark, and forced colors, display-only (never copied).
  - If `agents.capacity_pacing` is off (or all machines excluded) while a note still holds `sase @auto`, it switches to `kind: "auto-off"` (warning style) with tooltip: `Capacity pacing is off — enable agents.capacity_pacing or name a machine`.

- **How tasks read in Live Preview and Reading View:**

| Situation | Task row chips / SASE card badge | Hover tooltip |
| --- | --- | --- |
| Waiting on `starts after` | `[🤖 @auto]` `[⧗ after “Fix the parser”]` | `Armed for SASE dispatch` / `Will pick machine after “Fix the parser” lands` |
| Waiting on `starts after` (target needs Bryan) | `[🤖 @auto]` `[⧗ after “Fix the parser” · needs you]` *(amber)* | `Armed for SASE dispatch` / `Will pick machine after “Fix the parser” lands` |
| Blocked (`Depends On` / future date) | `[?]` … `[🤖 @auto]` | `Armed for SASE dispatch` / `Will pick machine once unblocked` |
| Blocked AND waiting on `starts after` | `[?]` … `[🤖 @auto]` `[⧗ after “Fix the parser”]` | `Will pick machine once unblocked and “Fix the parser” lands` |
| Unarmed draft recipe (`sase @auto`) | Recipe card badge: dashed `@auto` | `Picks the freest machine when launched` |
| After `athena` resolves to `apollo` & `apollo` claims | `[🤖 bob-cli-1zz]` *(ordinary orange `@apollo` in card & fence)* | Normal running-agent tooltip |

- **Obsidian Task Card Agent stage (`a` key):**
  - Currently `m` cycles `[default, athena, apollo, hypnos]`, and `taskCardAgentMachineKnown` flags `"auto"` as unknown.
  - With `agents.capacity_pacing: true`:
    - Recognize `"auto"` as valid (`kind: "auto"`).
    - Include **`Auto` (`picks at launch`)** in the `m` machine cycle (and when opening the composer on a fresh task that has an unfinished `starts after` wait or is Blocked, pre-selecting `Auto` makes Obsidian match Capture's muscle memory!).

### 4.2 Bob Mac Capture (`bob-mac-capture`)

- **Shortcuts & MACHINE menu:** Unchanged! `%o:a` and `%sa` still expand to `%sase:auto `, Backspace still removes `auto ` and opens the machine menu, and picking `@athena`/`@apollo` explicitly still pins that machine even on a waiting task. Per-keystroke `capture-complete` stays `O(|machines|)` with zero vault reads (`decisions:capture-keystrokes-have-latency-budgets`).
- **Live Preview Line (`SaseMachinePreviewLineView`):**
  - **Immediate armed task:** `runs on ● apollo · auto · 40% free` *(byte-identical to `dev-55`)*.
  - **Waiting on `starts after`:** `picks at launch ◌ auto · after “Fix the parser” lands` *(neutral hollow/dashed dot — no false colored server dot!)*.
  - **Blocked task (`&` / `%s+3d`):** `picks at launch ◌ auto · once unblocked`.
  - **Unarmed draft:** `picks at launch ◌ auto · when armed`.
- **Notifications (`dev-5y`, `CaptureMachinePickNotice`):**
  - **Immediate single task:** `🟠 apollo · Task captured` / `auto · 40% free` *(unchanged)*.
  - **Deferred single task:** `⧗ auto · Task captured` / `picks machine after “Fix the parser” lands`.
  - **Mixed 2-task batch (Item 1 immediate, Item 2 `~-|"starts after"`):**
    ```text
    Title: 🟠 apollo · 2 tasks captured
    Body:
      🟠 apollo · Fix the parser (auto · 40% free)
      ⧗ auto · Write follow-up (picks after “Fix the parser” lands)
    ```
  - **Arming an existing unarmed `@auto` task (`@bob+idea %o:agent`):**
    - If ready now → Capture resolves `@auto` on the spot and shows `🟠 apollo · Task updated` / `auto · 40% free`.
    - If waiting/blocked → keeps `sase @auto` and shows `⧗ auto · Task updated` / `picks after “…” lands`.

### 4.3 CLI & Dispatch Diagnostics

- `bob agents requests`: shows `auto` as machine (`⧗ after “Fix the parser” · auto`).
- `sase bob scan --dry-run` / `sase bob preview`: shows `machine: auto (picks at launch)` without refusal when pacing is on, or a clear `capacity_pacing_off` refusal naming `agents.capacity_pacing` when off.
- `sase bob dispatch status`: adds `assigned` to tick action counts when `athena` resolves an `@auto` task.
- `sase bob doctor`: verifies `bob` supports `resolve-machine`, `requests` schema, and enrolled `hypnos` supports `assign_machine` v1.

---

## 5. Implementation Blueprint Across Repositories

### 5.1 `bob-cli`

1. **SASE opener & ownership (`src/native/sase_opener.rs`, `src/native/agents/ownership.rs`, `src/native/agents/requests.rs`):**
   - Add `sase_opener::is_auto_machine(name: &str) -> bool` (case-insensitive `"auto"`).
   - Update `MachineRouting` to carry `capacity_pacing` eligibility (`pacing_machines(config)`).
   - In `MachineRouting::for_block`: when `written == Some("auto")`, emit:
     - `name: Some("auto")`, `source: "auto"`, `known: pacing_ok`, `owner: self.record.default.clone()`, `owned: owner == Some(current_host)`.
     - Carry optional refusal reason (`capacity_pacing_off` / `capacity_pacing_excluded` / `config_invalid`) when `!pacing_ok` so `sase-bob` prints the exact config fix.
   - Schema safety: `sase-bob` currently enforces `MACHINE_SOURCES = frozenset({"block", "default"})` (`models.py:77`), so emitting `source: "auto"` already fails closed on older `sase-bob` instead of mis-refusing as an unknown machine. Bump `schema_version` to `5` when any request uses `source: "auto"` (or expose top-level `auto_machine: true` readiness flag for `sase bob doctor`).
   - Update `src/native/agents/waits/words.rs` (`launch_sentence`) so `source == "auto"` renders `Will pick machine …` instead of `Will run on auto …`.

2. **Note Queue `assign_machine` v1 (`src/native/note_queue/`):**
   - Add `Operation::AssignMachine(AssignMachine)` (`type: "assign_machine"`, `v: 1`) to `operation.rs` and `supported()`.
   - Struct fields: `before`, `after`, `intent_digest`, `from: String` (`"auto"`), `to: String` (picked configured machine).
   - **Body-edit-tolerant apply (like `claim_task` v2, `decisions:queued-claims-land-on-edited-tasks`):** `dispatch::plan` verifies:
     1. Task exists by unique `block_id` and is open (or already has `@<to>`, returning `Plan::Done` for idempotency).
     2. `routing.name_of(&change.host) == routing.record.default` (`athena`).
     3. Current SASE block is `SaseBlock::Present` with `machine == Some("auto")` (if Bryan manually changed it to `@hypnos`, hold as a conflict!).
     4. Rewrite ONLY the opener line on the note *as it currently stands* (preserving any non-fence edits Bryan made on `hypnos`), verified by a new surgical guard `agent_tags::check_sase_machine_assignment_only(before, after, task_line, "auto", &to)`.
   - **Strict server safety in `enqueue::route`:** On a `notes.servers` host, if enrolled `hypnos` does NOT yet advertise `assign_machine: [1]`, refuse with `note_queue_upgrade_required` (exit 1, defer in `sase-bob`) rather than falling back to a direct write on `bob.md`.

3. **New CLI verb: `bob agents resolve-machine` (`src/native/agents/resolve_machine.rs` + CLI wiring):**
   - Flags: `--task <LOCATOR>`, `--expect <INTENT_DIGEST>`, `--revision <NOTE_REVISION>`, `--occurrence <N>` (optional, default 0), repeatable `--promise <MACHINE>`, `-f text|json`.
   - Enforces `agents.writer` ownership (`require_owner(default)`), validates `pacing_machines(config)`, resolves the guarded task through `Notes` (including queued overlay!), checks `SaseBlock::Present { machine: Some("auto"), .. }` (idempotent `changed: false` if already resolved to a concrete machine), runs `collect_capacity(rows, false)` + `pick_machine(config, &doc, now, &promised)`, rewrites opener `@auto → @<picked>`, and commits via `note_queue` (`AssignMachine`) or direct write (on non-server hosts).
   - Returns `{ ok, changed, locator, machine, reason, summary, digest, intent_digest, note_revision, queued }`.

4. **Capture ordering & deferral (`src/native/capture/plan.rs`, `src/native/capture/machine.rs`, `src/native/capture/agent_waits.rs`):**
   - **Important structural refactor found in source:** Currently `machine::resolve` runs at `plan.rs:504` — *before* `draft_local_pre_pass`, dependency/Blocked calculation, existing-task preloading, and `agent_waits::judge_links` (`plan.rs:2139`). At line 504, Bob does not yet know whether an item is Blocked, unarmed (for an existing `@route+id`), or waiting on an unfinished `starts after` target.
   - **Solution:** Keep `SaseMachine::Auto` intact through item staging, writing a placeholder `sase @auto` during Pass 1/Pass 2 staging. Then, in one post-staging pass (right alongside `agent_waits::judge_links`, using the exact same `DraftVault` + `staged_markdown_overlay`):
     - For each item whose staged task has `sase @auto` (either from `%sase:auto` / ` ```sase @auto ` in this draft, OR an existing unarmed task newly armed by `@route+id %o:agent`):
       - Classify readiness from the staged task:
         - Has any `waits_for` with `state != State::Finished` → **keep `sase @auto`**, set `machine_pick = Deferred("after “<urgent_title>” lands")` (or `+N` / `and N more land`).
         - Staged lane is `Lane::Blocked` → **keep `sase @auto`**, set `machine_pick = Deferred("once unblocked")`.
         - Staged task has no `#agent` tag → **keep `sase @auto`**, set `machine_pick = Deferred("when armed")`.
         - Otherwise (armed, unblocked, no unfinished waits) → **resolve now** via `pick_machine()` + `promise_unit()`, rewrite that staged task's opener `sase @auto → sase @<picked>` before commit, and set `machine_pick = Room / Queue / Unchecked` (identical to `dev-55`!).
     - Notice how clean this makes multi-task drafts: only tasks that actually launch immediately consume `promised` units!
   - Add `PickReason::Deferred` to `src/native/agents/capacity/pick.rs` (or `CaptureMachinePickReason`) and bump `GRAMMAR_REVISION` if capture JSON adds `reason: "deferred"` + nullable `hue`.
   - Ensure `%sase!` clear guard (`sase_machine_clear_would_unroute`) also guards clearing `sase @auto` on an armed task, and `bob task tidy` / `move` / `archive` / `split` / `merge` preserve `sase @auto` (with `merge` treating `@auto` vs `@apollo` as distinct/conflicting).

### 5.2 `sase-bob`

1. **`models.py` & `bob_client.py`:**
   - Add `"auto"` to `MACHINE_SOURCES`; accept `schema_version` 3, 4, and 5.
   - Add `BobClient.resolve_machine(task, intent_digest, note_revision, occurrence, promised)`.
2. **`scan.py`:**
   - In `task_refusals`: when `ownership.source == "auto"`:
     - If `ownership.known`: no refusal!
     - If `not ownership.known`: emit `Refusal("capacity_pacing_off", ...)` with actionable fix naming `agents.capacity_pacing` / `agents.machines[].capacity_pacing`.
3. **`intake.py`:**
   - Maintain `tick_promised: Counter[str]` across one `Intake.run()` pass.
   - In `Intake._decide`, **after** `_qualify`, `wait_refusal`, and `if holding: self._wait(...)` (so all holds are cleared and the task is ready to launch!):
     - If `owner_of(line).source == "auto"`:
       1. Ensure anchored (`ready = self._make_ready(obs, line)`).
       2. Call `resolved = self.bob.resolve_machine(...)` with `promised=tick_promised`.
       3. On `digest_mismatch`: reset observation to `OBSERVED` (`raced += 1`). On `note_queue_upgrade_required`: `deferred += 1`.
       4. Otherwise: `tick_promised[resolved.machine] += 1`, `self._counts["assigned"] += 1`.
       5. If `resolved.machine == current_host`: fetch `fresh = self.bob.request_for_task(obs.locator)`, update observation digest in place, and proceed immediately to `self._reserve(ready, fresh, decision)` in the same tick!
       6. Else (picked another host like `apollo`): forget the observation (`self._forget_foreign(line)`).
4. **`tick.py`, `commands.py`, `health.py`:**
   - Add `"assigned"` to `ACTION_KEYS` and `COUNT_KEYS`.
   - Update `sase bob preview` to show `machine: auto (picks at launch)` and allow arming from the Obsidian Task Card (`arming` works regardless of host).
   - Update `sase bob doctor` to check `resolve-machine` and `assign_machine` enrollment readiness.

### 5.3 `bob-plugins`

1. Update the byte-identical `task-sase-machine-pill.js` in `bob-sase`, `bob-ledger-tools`, and `bob-navigation-hotkeys`:
   - Read `agents.capacity_pacing` and each row's `capacity_pacing` (default `true`).
   - Return `{ kind: "auto", name: "auto", color: null }` for `"auto"` when pacing is enabled with ≥1 allowed machine, or `{ kind: "auto-off", ... }` when off/excluded.
2. Add dashed hairline CSS for `.bob-agent-machine-tag[data-bob-agent-machine-kind="auto"]` and `.bob-sase-machine.is-auto` (verify light, dark, and forced-colors contrast).
3. Update `138c-agent-requests.js` (`agentRequestSentence`) to match `bob-cli` `waits/words.rs` (`Will pick machine …`) and sync `scripts/fixtures/agent_waits/vectors.json` byte-for-byte.
4. Update `bob-navigation-hotkeys/src/319*` (Task Card Agent stage): accept `machine: "auto"` in `taskCardAgentMachineKnown`, include `Auto` in the `m` cycle when pacing is on, and default fresh waiting/blocked tasks to `Auto`.
5. Run `npm ci`, `npm run build`, `npm test`, `npm run validate`, `npm run docs:check`, and `bob plugins sync`.

### 5.4 `bob-mac-capture`

1. Update `SaseMachinePresentation.swift` & `SaseMachineView.swift`:
   - Handle `reason == "deferred"` (`hue: nil`): render `picks at launch ◌ auto · <summary>` in the preview line, and `⧗ auto · <title>` in `CaptureMachinePickNotice` (with per-item lines in mixed batches).
2. Add hosted tests covering immediate vs deferred single items, blocked items, unarmed drafts, and mixed batches; regenerate fixtures from the updated `bob-cli`; verify via `just portable-check`, `just docs-check`, and `Scripts/macos-ci-check` (+ `--landed`).

### 5.5 Rollout Sequence (Zero-Friction Across 3 Machines)

Because `bob-cli` ships via the daily release train (`decisions:bob-cli-releases-ride-a-daily-train`) and all three machines share one git-synced vault, rollout order matters:

1. **Step 1 — Upgrade readers & applier first (no vault writes of `@auto` yet, or update servers before Mac capture):**
   - Land and update `bob-cli` + `sase-bob` on `athena` and `apollo`.
   - Land and deploy `bob-plugins` (`bob plugins sync`) so Obsidian paints `@auto` cleanly instead of red.
   - Update `bob-cli` on `hypnos` and run `bob vault-sync` twice so `hypnos` publishes `assign_machine: [1]` in `.bob/note-queue/`. Confirm via `sase bob doctor` on `athena`.
2. **Step 2 — Enable deferred persistence:**
   - Update `bob-mac-capture` on `hypnos`.
   - *(Note on rollout safety: if `bob-cli` updates on `hypnos` before `athena`, an older `athena` would write `⚠️ AGENT: unknown machine auto` on any persisted `sase @auto` task. Either update `athena` + `apollo` before `hypnos` — the same discipline `agents.machines[].hosts` used — or temporarily gate Capture persistence on `hypnos` having published `assign_machine: [1]` in `.bob/note-queue/`? **Wait: `hypnos` publishing `assign_machine` only proves `hypnos` is new, not `athena`!** So updating `athena` + `apollo` before `hypnos`, checked by `sase bob doctor`, is the clean rollout rule.)*
3. **Step 3 — Vault housekeeping & optional templates:**
   - Run the overdue `dev-2c` description update in Bryan's vault:
     ```bash
     bob relations describe "starts after" "It begins once the other task is out of your hands."
     ```
   - Optionally upgrade `week-review` and `quarter-review` in `chezmoi/home/dot_config/bob/config.yml` from `%sase:` to `%sase:auto `.

### 5.6 Verification & Acceptance Drills

1. **Immediate capture unchanged:** `Fix bug %o:agent %sase:auto` resolves at capture to `sase @apollo`, shows `🟠 apollo · auto · 40% free` in preview & Mac notification; no `@auto` in note.
2. **`starts after` open/running task persists `@auto`:** `Follow-up %o:agent ~work:a|"starts after" %sase:auto` writes `sase @auto`; preview shows `◌ auto · after “A” lands`; Obsidian shows dashed `@auto` + `⧗ after “A”`.
3. **`starts after` already-`agent_done` open task resolves immediately:** When A is open `[/]` with agent in `review` (`outcome: done`), capture resolves `%sase:auto` immediately to a real machine.
4. **Same-capture chain:** `A %o:agent %sase:auto` + `B ~-|"starts after" %o:agent %sase:auto` + `C %o:agent %sase:auto` → A and C resolve immediately (only A promised against C!), B persists `sase @auto`.
5. **Blocked & unarmed tasks persist `@auto`:** `&work:a %o:agent %sase:auto`, `%s+3d %o:agent %sase:auto`, and unarmed `%sase:auto #plan` all write `sase @auto`; arming the unarmed draft later with `@work+id %o:agent` resolves it on the spot.
6. **Early recipe validation during wait:** Broken `+unknown` or syntax error on a waiting `sase @auto` task triggers `⚠️ AGENT:` from `athena` immediately while waiting, not hours later.
7. **Overnight self-pick (`athena → athena`) while `hypnos` sleeps:** A lands `done` → `athena` queues `assign_machine(→ athena)`, sees projected `@athena`, reserves & launches in the same tick; `hypnos` drains cleanly on wake.
8. **Overnight cross-host pick (`athena → apollo`) while `hypnos` sleeps:** A lands `done` while `apollo` is freer → `athena` queues `assign_machine(→ apollo)` and forgets B → `apollo` wakes from rest on `.bob/note-queue/athena.jsonl`, claims with automatic `after: [assign_id]`, and launches overnight; `hypnos` drains `assign_machine` then `claim_task` in order with zero conflicts.
9. **Fan-out intra-tick spreading:** B and C both `starts after` A with `sase @auto`; when A lands, B and C spread across `apollo` and `athena` via `--promise`.
10. **Body edit tolerance & machine override conflict:** Editing B's notes on `hypnos` while `assign_machine` is in flight applies cleanly without conflict; editing `@auto` → `@hypnos` on `hypnos` while `assign_machine` is in flight holds cleanly as a conflict.
11. **Pacing turned off with existing `sase @auto`:** `athena` writes a clear `⚠️ AGENT:` refusal naming `agents.capacity_pacing`; Obsidian shows `auto-off` warning pill.
12. **Gateway outage during resolution:** `bob agents resolve-machine` falls back to `agents.writer` (or first allowed machine) so waiting pipelines never stall.

---

## 6. Governing Decisions, Known Limits & Open Questions

### 6.1 Governing decisions & memory updates required

- **Partly supersedes:** `decisions:capacity-pacing-picks-at-capture` (clause 1 only: *"bob picks once, at save time, and writes a real name; the note never gets `@auto`"* — now immediate ready tasks still resolve at capture, while waiting, Blocked, and unarmed tasks persist `sase @auto` and resolve at dispatch readiness via `agents.writer`).
- **Builds on and preserves:** `decisions:agents-wait-on-their-tag`, `decisions:machine-owns-agent-request`, `decisions:machine-is-known-by-its-row`, `decisions:servers-queue-note-writes`, `decisions:queued-claims-land-on-edited-tasks`, `decisions:task-owned-sase-blocks`, `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:task-card-agent-stage`, `decisions:task-todos-ask-but-never-block`, `decisions:unblocked-tasks-are-offered`, `decisions:same-capture-dependencies`, `decisions:agent-log-keeps-earlier-runs`, `decisions:bob-reads-capacity-from-the-gateway`, `decisions:capacity-glance-shows-room`, `decisions:bob-cli-releases-ride-a-daily-train`.
- **Memory & docs to update in the implementation plan:** add a new decision record (e.g., `decisions:deferred-auto-resolves-at-dispatch`), mark `decisions:capacity-pacing-picks-at-capture` partly superseded, update `glossary:capacity-pacing` and `glossary:sase-block`, and update `docs/agents.md`, `docs/capture.md`, `docs/task-relations.md` §24, `docs/task-tag-marks.md`, and `docs/vault-git-sync.md`.

### 6.2 Known limits

- **Single coordinator downtime:** If `athena` (`agents.writer`) is down, `sase @auto` tasks wait until `athena` returns (consistent with `decisions:machine-owns-agent-request` and every unaddressed task today).
- **One extra sync cycle on cross-host assignment:** When `athena` assigns `@auto → @apollo`, launch takes ~1–2 minutes longer than a pre-assigned task because `.bob/note-queue/athena.jsonl` syncs to `apollo` and `apollo` runs its normal settle pass. After waiting hours for a predecessor, this is negligible.
- **Explicit machine stays explicit:** Adding `starts after` to an existing task that already says `sase @apollo` leaves `@apollo` alone; type `@route+id %sase:auto` (or pick `Auto` on the Task Card) to defer it.
- **Re-runs with `--keep-recipe`:** Once resolved to `sase @apollo`, a later `drop --log --keep-recipe` keeps `@apollo` unless Bryan selects `Auto` again (ordinary `drop --log` removes the block anyway).

### 6.3 Open questions (with recommended defaults)

| Question | Recommended default |
| --- | --- |
| 1. Given that `"starts after"` **already** auto-launches on `outcome: done` return (4/5 real runs) *and* on close, does that satisfy your goal for both `bob-cli-1by` and `sase_bob.md` line 184 (*`"starts after return"`*) — or do you actually want two separate labels (one waiting only on close, one on return)? | **Keep today's two-link split:** `Depends On` waits for close `[x]`, `starts after` waits for `done` return or close `[x]`. No new `"starts after return"` label needed (and keep `partial` held in `needs_you`, as it safely did on `dev-44 → dev-48`). |
| 2. Should `sase @auto` persist for **all** non-immediate tasks (`starts after`, Blocked `Depends On`/scheduled, and unarmed drafts), or strictly for `starts after`? | **All three (non-immediate tasks).** Same mechanism, zero extra dispatch complexity, cleaner mental model, and solves stale picks for Blocked and draft tasks too. |
| 3. Should Obsidian's Task Card Agent stage (`a` → `m`) also gain `Auto` in the same epic? | **Yes.** It's a small delta on top of the shared `task-sase-machine-pill.js` work and closes follow-up #2 from `plan:202612/capacity_pacing.md`. |
| 4. Should `week-review` and `quarter-review` in `chezmoi` switch from bare `%sase:` to `%sase:auto`? | **Yes** (as a clean optional toggle in the final `turn_on` phase). |

---

## 7. Recommended Solution

1. **Keep `"starts after"`'s existing `agent_wait_labels` auto-launch rule intact** (auto-launching `#agent`-tagged tasks on `agent_done` or `task_done`, holding `partial` in `needs_you`, and never auto-arming untagged tasks), and update its stale vault description via `bob relations describe`.
2. **Build Deferred Capacity Pacing (`sase @auto`) as one cohesive epic across `bob-cli`, `sase-bob`, `bob-plugins`, and `bob-mac-capture`:**
   - **Capture (`bob-cli`):** Resolve `%sase:auto` at capture time for ready-to-launch tasks (preserving `dev-55` and `dev-5y`); persist `sase @auto` whenever a task has an unfinished `agent_wait_labels` link, is Blocked, or is unarmed.
   - **Dispatch (`bob-cli` + `sase-bob`):** Route unresolved `sase @auto` requests to `agents.writer` (`athena`) for early validation and quiet waiting; when all holds clear, `athena` resolves `@auto → @<picked>` via `bob agents resolve-machine` (with intra-tick `--promise` spreading) and `note_queue` `assign_machine` v1 — executing immediately if self-picked, or handing off cleanly to `apollo` overnight even while `hypnos` sleeps.
   - **UX (`bob-plugins` + `bob-mac-capture`):** Render `@auto` as a crisp dashed neutral pill in Obsidian, support `Auto` in the Task Card Agent stage (`a` → `m`), show honest `picks at launch ◌ auto · after “…” lands` previews and `⧗ auto` notifications in Mac Capture, and pin Rust/JS behavior with shared vectors.
