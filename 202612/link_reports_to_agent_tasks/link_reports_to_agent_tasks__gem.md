# Auto-Linking Reference Tasks to Their Originating Bob Agent Tasks

**Bead:** `bob-cli-188` (`sase_bob.md#^link-ref-agent-tasks`)  
**Verdict:** **Build** — high empirical hit rate (91.4% of acted-on agent reports), clean birth-time architecture with an existing `bob-cli` precedent (`meeting_birth.rs`), zero sync-conflict regressions under `decisions:servers-queue-note-writes`, and zero required Obsidian plugin changes.

---

## 1. Executive Summary

Bryan asked whether we should automatically link newly created reference reading tasks (`#task #ref`) to their corresponding Bob `#agent` tasks as an unlabelled relation (`ref task → agent task`), possibly by changing how `bob ref create` is invoked from SASE's hook in `chezmoi`, so he can finish reading a report and quickly relabel the link to `"implemented by"`.

An empirical audit of Bryan's live vault combined with an end-to-end code review across `bob-cli`, `sase`, `sase-bob`, `sase-research-artifacts`, `chezmoi`, and `bob-plugins` strongly supports building this feature—**with five concrete adjustments** to the initial sketch:

1. **Hook mechanism:** Report capture runs from SASE's **file hooks** (`file_hooks:` → `sase-research-artifacts@research-highlights` → `bob_research_capture`), not `commit_hooks`.
2. **Broader scope than `#agent`-tagged swarms:** By the time a report lands, `bob agents bind` has already consumed `#agent`. Moreover, **16.7%** (6/36) of agent-linked reports came from non-swarm `direct`/`plan` dispatches, and **8.3%** (3/36) came from session-suffixed turns (`--1`, `--review`). Resolution should cover **any** SASE run linked to a Bob task (research swarms with or without a planner, direct/plan dispatches, handoff/review turns, child-epic agents, and `#bob(...)` binds).
3. **Keystroke nuance (`<ctrl+shift+l>` → `<ctrl+enter>` → `<tab>`):** Pressing `<ctrl+enter>` on a `CURRENT` plain link opens the Relation Label stage with `Plain link (no relation)` at row 0 and `implemented by` at row 1 (`⇥`). `<tab>` immediately commits `implemented by` and completes the `#ref` task (3 keystrokes total; `<enter>` alone is a no-op). Keep `bob-plugins` unchanged to preserve `decisions:relation-card-tab-accepts-ctrl-d-hides`.
4. **Birth-time link inside `bob ref create` (never post-hoc `bob task relate`):** Because `notes.servers: [athena, apollo]` is active (`decisions:servers-queue-note-writes`), server-side `bob ref create` queues an `InsertReading` operation rather than writing `bob.md`/`sase.md` directly. Embedding the plain `🪢 **LINKS:**` line at reading-task birth (mirroring `meeting_birth.rs`) rides inside existing `InsertReading` v1 records with **zero** extra sync round-trips and **zero** note-queue schema bump—and must resolve targets through `note_queue::Projection` so overnight runs on newly anchored tasks still link while the Mac is asleep.
5. **Clean cross-repo boundaries:** Keep `bob-cli` 100% SASE-agnostic via a general `-R, --relate <TASK>` flag on `bob ref create`; persist `bead_id` → `SASE_FILE_HOOK_BEAD` in `sase` (following the exact `SASE_FILE_HOOK_AGENT_URL` precedent from `108bd4a106`); expose a small read-only `sase bob resolve-task` helper in `sase-bob`; and wire `bob_research_capture` in `chezmoi` as a thin, fail-open adapter.

---

## 2. Empirical Evidence From Bryan's Live Vault

Read-only queries against Bryan's vault (`bob query`, `bob ref list -t chat -A`, `bob agents list`, `bob relations list`) establish both the workflow demand and the exact edge cases that occur in practice.

### 2.1 Overall `#ref` task relation patterns

| Metric | Count | Share |
| --- | ---: | ---: |
| Total `#ref` tasks in vault | 1,093 | 100% |
| `#ref` tasks with an authored `🪢 **LINKS:**` line | 369 | 33.8% |
| `implemented by` links on `#ref` tasks (of 334 vault-wide) | 329 | **89.2%** of ref links |
| Unlabelled (plain) links on `#ref` tasks | 21 | 5.7% |
| `superseded by` links on `#ref` tasks | 13 | 3.5% |
| All other labels combined (`extended by`, `notes from`, `inspired by`, `duplicate of`, one-off) | 8 | 2.2% |

`implemented by` is Bryan's #1 relation label vault-wide (334 of 541 total labelled relations, 61.7%), and **98.5%** of all `implemented by` links in the vault originate on `#ref` tasks.

### 2.2 Agent-produced `ref/chat/` reports vs. `agents/2026/*.md`

Out of 1,000 `ref/chat/` notes, 107 carry an `agent:` frontmatter field. Matching those against all 153 vault agent notes (137 `origin: dispatch` with `bead`, 16 `origin: bind`) yields **36** agent-linked chat reports (35 acted on, plus 1 newly arrived unread report from 2026-12-26, `ref/chat/agent_task_today_links.md`):

| Outcome on the `#ref` reading task | Count | Share of 35 acted-on |
| --- | ---: | ---: |
| Linked to the **exact** originating agent task with `implemented by` | **31** | **88.6%** (91.2% of 34 closed) |
| Linked to the **exact** originating agent task as an **unlabelled plain link** (open `[*]`, `bob_macro_agnostic_recipes.md`) | **1** | **2.9%** |
| **Total manually linked to the exact agent task** | **32** | **91.4%** |
| Linked to a different task (`ship_sase_0_20_0_ci_repairs.md`, whose agent `sase-23j` had failed) | 1 | 2.9% |
| Closed without any link (`athena_root_disk_failure_forecast.md`, `bob_cli_122_agent_machine_routing.md` acceptance test) | 2 | 5.7% |
| Open and unread (created today: `agent_task_today_links.md`) | 1 | — |

### 2.3 Structural patterns discovered in those 36 reports

1. **50% cross-note residence:** Exactly **18 of 36** ref tasks live in a **different note** from their originating agent task (typically `bob.md`, `sase.md`, or `dev.md` for the ref task vs. `sase_bob.md` for the agent task, because `bob_research_capture` passes `-P <project>`). Bryan never reparented any of those 18 ref tasks to `sase_bob.md`; he kept `-P <project>` as the ref parent and linked across notes.
2. **Closed and archived targets are common:** Several agent tasks were already closed or archived into `done/*_done.md` (e.g., `done/sase_bob_done.md#^sase-gkeep-tag`, `done/bob_done.md#^question-tasks`, `done/sase_bob_done.md#^how-to-sase-gateway`) by the time Bryan linked the ref task.
3. **Non-swarm dispatches matter (16.7%):** 6 of 36 reports came from `direct` or `plan` dispatches rather than `#research_swarm` (`dev-2a`, `sase-244`, `sase-23j`, `sase-223`, `dev-1v--1`, `tailnet-3o--review`), and 4 of those 5 finished reports were linked to the exact agent task.
4. **Session-suffixed agent names already occur in production (8.3%):** 3 of 36 reports carry `--` session suffixes (`research.dev-1t.linker--1`, `dev-1v--1`, `tailnet-3o--review`). Notably, `research.dev-1t.linker--1` already bypassed `bob_research_capture`'s strict regex `r"research\.([^.]+)\.linker"`, failing to credit `research.dev-1t.final`.
5. **Question tasks follow the same pattern:** All 3 `QUESTION`-type agent tasks with reports (`sase_bob#^q-macro-agnostic`, `bob#^q-area-to-root`, `sase_bob_done#^q-sase-gateway-on-mac`) were manually linked to their ref task (2 `implemented by`, 1 plain link while open).
6. **Standalone research swarms are the majority of recent reports:** 46 of 82 recent (`>= 2026-12-01`) chat reports with `agent:` were standalone swarms or ad-hoc agents with no Bob task. Auto-linking must be a completely silent no-op for those.

---

## 3. Critique of the Original Plan & Explicit Adjustments

### 3.1 What Bryan's sketch got right

- **Unlabelled relation (plain link), never `"implemented by"` at birth:** `"implemented by"` is configured in `relations.complete_labels` with `dependents: move`. Writing it at birth would misstate that an unread `[ ]` report is already implemented—and worse, later trying to relabel an existing `implemented by` link to `implemented by` is an `Unchanged` no-op that would **not** trigger §18 completion. A plain link is inert at birth, shows up immediately on both ends (`LINKS:` and live `LINKED FROM`), and makes relabelling to `implemented by` complete the `#ref` task.
- **Direction (`ref task → agent task`):** `complete_labels` always completes the **source** (`<ref task> — implemented by → <agent task>`). Making the ref task the source also means **only the newly born ref task's note needs a write**; the agent task's note is untouched at birth and converges automatically via Obsidian's live `api.relationIndex` and `bob task reconcile`'s `LINKED FROM:` pass (`docs/task-relations.md` §7–§8). Multiple reports from one task (redos, rereads, follow-up reports) also fan cleanly into the same target.
- **Triggering at `bob ref create` time from the SASE hook:** Event-driven, one-shot, zero polling overhead, and compatible with server-side `InsertReading` queueing.

### 3.2 Justified adjustments to the requirements

| # | Original assumption | Reality in the codebase / vault | Justified adjustment |
| --- | --- | --- | --- |
| **A1** | "sase's commit hook (configured in my chezmoi repo)" | `commit_hooks.before` is `sase_git_fix`. Research capture runs via SASE **file hooks** (`file_hooks:` → `sase-research-artifacts@research-highlights` → `chezmoi/home/bin/executable_bob_research_capture`). | Target the **`file_hooks` pipeline** (`sase` → `bob_research_capture` → `bob ref create`), not `commit_hooks`. |
| **A2** | "bob tasks tagged with `#agent`" | `bob agents bind` consumes `#agent` on claim before any research agent starts. Furthermore, 6/36 matched reports came from `direct`/`plan` agents, 3/36 had `--1`/`--review` suffixes, and `#bob(...)` / `/bob_claim` also bind tasks. | Resolve the target task from **SASE bead/agent identity → `agents/<YYYY>/<stem>.md` (`task:`)**, covering all dispatched modes, session-suffixed turns, child epics, and `#bob(...)` binds—not only `#agent`-tagged swarms. |
| **A3** | "`<ctrl+shift+l>` followed by `<ctrl+enter>` to quickly add 'implemented by'" | In `bob-plugins` (`428-picker-relation-label-vocabulary.js`), `<ctrl+shift+l>` puts `CURRENT` at index 0 (even if closed/archived!), and `<ctrl+enter>` opens the Relation Label stage (`mode: "relabel"`). However, **row 0 is `Plain link (no relation)`** and **row 1 is `implemented by` (`⇥`)**. `<enter>` at row 0 is a no-op; **`<tab>`** immediately commits `implemented by` and completes the ref task. | Document the real 3-keystroke flow (**`<ctrl+shift+l>` → `<ctrl+enter>` → `<tab>`**) and **leave `bob-plugins` unchanged** so `decisions:relation-card-tab-accepts-ctrl-d-hides` stays intact and `<enter>` never unexpectedly closes a task. |
| **A4** | Direct linking during `bob ref create` | `notes.servers: [athena, apollo]` is live (`decisions:servers-queue-note-writes`): server `bob ref create` queues `InsertReading` into `.bob/note-queue/<host>.jsonl` rather than writing `bob.md` directly. Also, a busy lock or `-k` queues the PDF in `xlib/` for `bob ref scan --intake-only`. | Stamp the target into the PDF marker (`related_task`) and attach `🪢 **LINKS:**` via `ReadingInsertInputs.extra_children` at **reading-task birth** (exact `meeting_birth.rs` pattern). Resolve `-R` through `note_queue::Projection` so overnight runs on newly anchored tasks still resolve while the Mac sleeps. |
| **A5** | Single-shot creation only | `bob_research_capture` has three modes: first-capture (`-f`), overwrite (`-f=overwrite`), and reread (`-f` → `__v2`). Also, `sase-bob`'s hourly `late_links` scans `LINKED FROM` for 3 days after a run ends. | Apply `-R` **only at reading-task birth** (first-capture and explicit `-R` rereads; never mutate an existing task's `LINKS:` during `-f=overwrite` or orphan adoption). Optionally filter self-referential `#ref` tasks in `sase-bob`'s `late_links` so finished beads don't get a redundant post-close note for their own report. |
| **A6** | Unspecified ref parent behavior | 18/36 ref tasks live in `bob.md`/`sase.md`/`dev.md` while their agent task lives in `sase_bob.md`; Bryan never moved any of them. | Keep `-P <project>` unchanged for ref parent routing; rely on cross-note canonical links (`[[sase_bob#^id]]`). |

---

## 4. Architectural Options Compared

Four viable architectures were evaluated across the five repositories:

| Criterion | Option 1: Regex in `chezmoi` + `bob ref create -R` | **Option 2 (Recommended): `sase` `SASE_FILE_HOOK_BEAD` + `sase-bob resolve-task` + `bob ref create -R` + thin `chezmoi`** | Option 3: `bob-cli`-only auto-resolve from `-g/--agent` | Option 4: Async linking in `sase-bob` `harvest` |
| --- | --- | --- | --- | --- |
| **Respects "bob knows nothing about SASE"** | Yes | **Yes** | **No** (couples `bob-cli` to SASE clan/session naming) | Yes |
| **Respects `decisions:servers-queue-note-writes`** | Yes (via `InsertReading` v1) | **Yes (via `InsertReading` v1)** | Yes (via `InsertReading` v1) | **No** (needs 2 sync round-trips + new queue op, or direct writes) |
| **Handles `plan=true` swarms (`.linker`/`.final` lack `bead=`)** | Fragile regex | **Authoritative** (clan owner metadata in `sase`) | Fragile regex | Yes (research mode only) |
| **Handles `--1`/`--review`, child epics (`bob-cli-16u.1.land`), dotted bead IDs, `#bob` binds** | Breaks on child epics & dotted IDs | **Handles all of them** | Breaks on child epics & dotted IDs | Misses `direct`/`plan` reports & `origin: bind` |
| **Zero-latency landing on first Mac sync (no race with Bryan)** | Yes | **Yes** | Yes | **No** (2–3 min+ race after Mac wakes) |
| **Manual CLI usefulness (`bob ref create foo.md -R note:id`)** | Yes | **Yes** | No (implicit magic tied to `-g`) | No |
| **Rolling-upgrade safety across athena / apollo / Mac** | High | **High** (each hop fails open via capability probes) | High | Medium (new note-queue op needs Mac first) |
| **Implementation footprint** | 2 repos (`bob-cli`, `chezmoi`) | **4 small, surgical slices** (`bob-cli`, `sase`, `sase-bob`, `chezmoi`) | 1 repo (`bob-cli`) | 2 repos (`sase-bob`, `bob-cli`) |

### Why Option 2 beats every alternative

- **Why not Option 4 (`sase-bob` `harvest`)?** Under `decisions:servers-queue-note-writes`, server `bob ref create` does not write the reading task into `bob.md` until the MacBook wakes and runs `bob vault-sync`. `harvest` runs on athena/apollo, where the reading task does not exist on disk yet (`reading_task_queued`). Either `harvest` would have to wait for a Mac sync, write/queue a *second* edit, and wait for a *second* Mac sync (racing with Bryan opening the ref task), or break the one-writer rule. It would also miss the 16.7% of agent-linked reports produced by `direct`/`plan` agents.
- **Why not Option 3 (`bob-cli` auto-resolves `-g`)?** It directly violates `sase-bob`'s ownership rule (*"bob knows nothing about SASE"*). Worse, SASE's agent naming is non-invertible from a bare string: `research_swarm.md` rewrites dots in bead IDs to underscores (`bead_id | replace(".", "_")`), `plan=true` swarms put `bead=` only on `.plan` (never `.final`/`.linker`), epic phase/land agents (`bob-cli-16u.1.land--code`) point to a child epic whose *parent* is the `bob` bead, and session suffixes (`--1`, `--review`, `--code`) keep evolving.
- **Why not Option 1 (regex in `chezmoi`)?** Same fragility as Option 3, plus burying SASE bead-ancestry logic inside a personal dotfiles script instead of `sase` and `sase-bob`. Option 2 follows the **exact precedent** shipped 9 days ago for hosted agent URLs (`sase` `108bd4a106` + `chezmoi` `3e4c193f` + `bob-cli` `-g`/`-u`), keeping every repository squarely inside its own responsibility boundary.

---

## 5. Recommended Solution (End-to-End Design)

### 5.1 Data flow

```text
[Agent commits canonical <YYYYMM>/<name>/<name>.md in research sidecar]
        │
        ▼  (sase: src/sase/file_hooks/dispatch.py + runner.py)
  Persist batch JSON with agent_name, agent_url, and resolved bead_id
  (from agent_meta.json, or owning clan member .plan/.final when agent_clan is set)
  Export SASE_FILE_HOOK_PROJECT, SASE_FILE_HOOK_AGENT,
         SASE_FILE_HOOK_AGENT_URL, SASE_FILE_HOOK_BEAD
        │
        ▼  (chezmoi: home/bin/executable_bob_research_capture)
  1. Probe `sase bob resolve-task --agent <A> [--bead <B>] --cwd <dir> -f json`
     (3s timeout, fail-open → omit -R if absent/error/no Bob task)
  2. Probe `bob ref create --help` for `-R` / `--relate` (2s timeout, fail-open)
  3. Invoke `bob ref create <report> --include-id -N <stem> -P <proj> [-g A] [-u U] [-R <task>] -f[=overwrite]`
        │
        ▼  (bob-cli: src/native/highlights_ref/create.rs + stamp.rs + sync.rs)
  1. Validate `-R <TASK>` syntax (note:id or [[note#^id]]) & resolve against vault + done/ + note_queue::Projection
  2. Stamp `related_task: [[<note>#^<id>]]` in PDF page-1 marker (birth-only; never in ref frontmatter)
  3. At reading-task birth (inline ingest, queued InsertReading, or delayed `bob ref scan --intake-only`):
     emit `  - 🪢 **LINKS:** [[<canonical_link>]]` in ReadingInsertInputs.extra_children
        │
        ▼  (Mac: `bob vault-sync` drains `.bob/note-queue/<host>.jsonl` — InsertReading v1)
  1. Earlier queued AnchorTask / ClaimTask on the agent task apply first in timestamp order
  2. InsertReading lands the ref task ALREADY carrying `🪢 **LINKS:** [[<target>]]`
     (with drain-time rebase if the target task or ref home moved in the server→Mac window)
  3. Obsidian live relationIndex immediately shows both ends; `bob task reconcile` writes LINKED FROM
        │
        ▼  (Bryan in Obsidian after reading the report)
  Cursor on `#ref` task → `<ctrl+shift+l>` → `<ctrl+enter>` → `<tab>`
  Relabels plain link to `implemented by` and marks `#ref` task `[x]` Done in one gesture!
```

### 5.2 Repository-by-repository specification

#### 1. `bob-cli` — General birth-time task relation (`-R, --relate <TASK>`)

- **CLI (`src/native/highlights_ref/create.rs`):**
  - Add `-R, --relate <TASK>` (short flag `-R` is free; options kept sorted alphabetically per `cli_rules.md`).
  - Help text: `"Link the new reading task to TASK as an unlabelled relation (note:block-id or [[note#^block-id]])"`.
  - Accepts the same locator grammar as `bob task relate` (`note:block-id`, `[[note#^block-id]]`, `note#^block-id`, `done/note_done:id`). Reject malformed syntax (missing block ID, invalid characters) at CLI parse time with exit 2.
  - Resolve target before rendering against:
    1. Living notes in the vault,
    2. `done/` archive notes (using `done/<name>_done#^id` canonical form per `docs/task-relations.md` §5), and
    3. Pending `note_queue::Projection::read(&config.bob_dir, ...)` so newly anchored tasks queued by `bob_dispatch` while the Mac is asleep still resolve!
  - At `create` time, if the target does not resolve to a `#task`, exit 2 with a clear teaching error (so manual human typos fail fast; `bob_research_capture` only passes `-R` after `sase bob resolve-task` verified it, and falls back without `-R` if the task vanished concurrently).
  - Plain-link only for v1 (no label flag yet; avoids birth-time close-effect hazards and keeps the CLI minimal).
- **PDF marker (`src/native/highlights_ref/stamp.rs`):**
  - Add optional marker key `related_task` (added to `MARKER_EXTRA_ORDER`), storing the resolved vault-relative wikilink `[[<path_without_md>#^<block_id>]]` (matching `meeting_birth.rs`'s `event` marker pattern).
  - **Marker-only:** Do **not** project `related_task` into ref-note YAML frontmatter—the reading task's `🪢 **LINKS:**` line is the single source of truth, and frontmatter would go stale if Bryan unlinks or retargets the task.
- **Birth planning & execution (`src/native/highlights_ref/sync.rs`, `reading_execute.rs`, `reading_queue.rs`):**
  - Mirror `meeting_birth.rs` cleanly: add a small birth helper (e.g., `plan_related_task_birth`) that runs **only when `!note.exists()`** (fresh birth, including `-f` reread creating `<stem>__vN`) and only when `related_task` is present on the marker and `meeting_birth` didn't already emit a `LINKS:` line (or merge entries onto one canonical `🪢 **LINKS:**` line if both ever co-occur).
  - Re-resolve `related_task` against the vault + `done/` + `Projection` and render via `task_dependencies::format::canonical_link(&target_rel, &block_id, &dest_rel, &index)`.
  - If the target vanished before a delayed `bob ref scan --intake-only` drain (or resolves to the reading task itself), warn and file without `LINKS:` (fail-open, matching `meeting_birth.rs`).
  - Push `  - 🪢 **LINKS:** [[<canonical_link>]]` into `ReadingInsertInputs.extra_children`. Both `execute_reading_insert` (Mac direct) and `reading_queue::queue_reading_insert` (server `InsertReading` v1) already handle `extra_children` verbatim!
  - **Books (`book_birth`):** If a `books` reference is created with `-R`, attach the `LINKS:` line to the birthed `^prj` reading task (or classic `-W` task).
  - **Adoption & Overwrite:**
    - `BirthTask::Adopt` (orphan reading task adopted): do **not** modify its `LINKS:`.
    - `-f=overwrite`: preserve the existing reading task untouched (do **not** add, replace, or re-insert `LINKS:`).
    - `-f` reread (`__v2`): use `-R` only when explicitly passed on the reread command; do **not** inherit `related_task` from v1 on manual rereads.
  - **Dry-run (`-d`, `-d -j`):** Print `related_task: [[<link>]]` in human output and include additive `"related_task"` in `-d -j` JSON (schema version stays 1).
- **Note-queue drain hardening (`src/native/note_queue/reading.rs`):**
  - Keep `InsertReading` at `v: 1` (zero compatibility break for older Mac `bob` builds!).
  - When `reading::make()` applies `InsertReading` on the Mac, inspect any `🪢 **LINKS:**` child line in `insert.block`:
    - If `home(&reference, change) != change.target.path` (ref home was renamed/reparented before drain) OR the linked `(note, ^id)` no longer exists at that path on disk, check whether `^id` moved to another living note or to `done/<note>_done.md` and re-canonicalize the `LINKS:` entry relative to the final `path`!
    - This closes the rare ~60s server→Mac move/archive window without bumping the queue protocol.

#### 2. `sase` — Authoritative `SASE_FILE_HOOK_BEAD` attribution

Follow the exact design of `108bd4a106` (`SASE_FILE_HOOK_AGENT_URL`):
- In `src/sase/file_hooks/dispatch.py` (`_batch_payload`):
  - Resolve `bead_id` for `captured.agent_name` using a small lookup helper (cached per batch, like `AgentUrlLookup`):
    1. Check live `SASE_ARTIFACTS_DIR/agent_meta.json` (when in-process) or `find_named_agent(agent_name, include_dead=True)`'s `agent_meta.json` for `bead_id` / `phase_bead_id` / `epic_bead_id`.
    2. If absent and `agent_clan` is present (e.g., `research.<bead>.final` / `research.<bead>.linker` / `research.<bead>.linker--1` in a `plan=true` swarm, or `.linker` in a `plan=false` swarm), check the clan's bead-owning member (`<clan>.plan`, else `<clan>.final`) within the same `agent_clan_generation` and read its `bead_id`.
    3. Fallback: `derive_agent_bead_id_from_name(agent_session_base(agent_name))` only when backed by an actual bead in the checkout's bead store.
  - Store `"bead_id": resolved_bead_id` (or `None`) on each persisted run in the batch JSON (additive; older batches without the key keep working).
- In `src/sase/file_hooks/runner.py` (`_execute_run`):
  - Always `child_env.pop("SASE_FILE_HOOK_BEAD", None)` first (preventing replay leakage, identical to `SASE_FILE_HOOK_AGENT` / `SASE_FILE_HOOK_AGENT_URL`).
  - Export `SASE_FILE_HOOK_BEAD` when `run.get("bead_id")` is a valid non-empty string.
  - Note: Only the opaque bead ID (e.g., `bob-cli-188`) is stored—never any Bob vault path or private note name.

#### 3. `sase-bob` — Read-only `sase bob resolve-task` helper

- Add a read-only subcommand in `src/bob_sase/cli.py`:
  ```bash
  sase bob resolve-task [--agent <NAME>] [--bead <BEAD_ID>] [--cwd <DIR>] [-f json|human]
  ```
- Resolution order (strictly read-only, calling only `bob agents show` / `bob agents list` and SASE bead store reads):
  1. **Direct bead match (fast path, O(1)):** If `--bead <ID>` is provided, run `bob agents show --agent <ID> -f json`. If found and `agent_note.task` is present, return that locator!
  2. **Ancestor `bob` bead walk (child epics & phases):** If `--bead` is a phase or child epic (e.g., `bob-cli-16u.1` or `bob-cli-16u.1.2`), walk `parent_id` in SASE's bead store up to the ancestor bead with `task_type == "bob"` (e.g., `bob-cli-16u`), then check `bob agents show --agent <ancestor> -f json`!
  3. **Remote-host / pre-sync fallback:** If the `bob` bead exists in SASE (`task_type == "bob"`) but `bob agents show` missed (e.g., `%dispatch` agent on a remote host before `agents/` synced), extract the `Task: <path>#^<id>` locator from `task_type_fields.bob_task` if present (omitted for `private_sources`, where the local `agents/` note on the owning host still supplies it).
  4. **Non-bead fallback (`origin: bind` / older `sase` without `SASE_FILE_HOOK_BEAD`):** If `--agent` is provided, normalize its session suffix via `agent_session_base`, derive candidate stems (`agent`, `base`, and if `research.<slug>.*` then `<slug>`, `research.<slug>.plan`, `research.<slug>.final`), and match against `bob agents list -f json` (`stem`, `agent`, or `bead`). Follow `next:` if superseded only when same request/task (actually all generations share the same `task`, so any matched note's `task` is the right locator!).
  5. **No Bob task:** Return exit 0 with `{"ok": true, "schema_version": 1, "task": null, "source": null}` (or empty stdout in human mode). Never treat a standalone non-Bob agent as an error.
- **Optional `late_links.py` polish:** In `src/bob_sase/late_links.py`, verify whether to skip posting a post-close `late_links` bead note for an incoming `#ref` task whose ref note's `agent:` matches this bead/clan. Even without this filter, running agents are **never** interrupted (`late_links.py` already skips bead-less linked tasks while `phase == "running"`), so this is low-risk polish rather than a blocker.

#### 4. `chezmoi` — Thin wiring in `home/bin/executable_bob_research_capture`

- Keep `bob_research_capture` thin and strictly fail-open (never block PDF capture because task resolution failed or timed out!):
  1. Read `SASE_FILE_HOOK_AGENT` and `SASE_FILE_HOOK_BEAD`.
  2. **Bonus fix for existing linker-substitution bug:** Update the linker regex on line 95 from `r"research\.([^.]+)\.linker"` to `r"research\.([^.]+)\.linker(?:--.+)?$"` so handoff turns like `research.dev-1t.linker--1` properly credit `research.dev-1t.final`.
  3. When either `agent` or `bead` is present, call `sase bob resolve-task` with a 3-second timeout (matching `sase agent url`). On timeout, nonzero exit, missing `sase-bob`, or `task: null`, proceed silently without `-R`.
  4. Probe `bob ref create --help` (reusing the single `--help` call already performed for `-g`/`-u`!) for `-R` / `--relate`. Only pass `-R <task>` when supported.
  5. Do **not** pass `-R` when `mode == "overwrite"` (keeps overwrite intent explicit and clean, though `bob-cli` also ignores `-R` on overwrite).
  6. If `bob ref create` fails specifically because a resolved `-R` target vanished concurrently (race), log a warning and retry once without `-R` so the research PDF is never lost.
  7. Extend `chezmoi/tests/bash/bob_research_capture_test.sh` with offline regression cases covering first-capture, reread, overwrite, missing `sase-bob`, timeout, old `bob` without `-R`, and `research.<id>.linker--1`.

#### 5. `bob-plugins` — Zero changes required

Verified directly in `bob-plugins`:
- `resolveRelationStageCurrent()` (`304-relation-stage-view.js`) resolves `LINKS:` entries across the entire vault including `done/` archives, and `planRelationStageView()` always renders `CURRENT` at index 0 regardless of the default `open` scope.
- `chooseRelationTask()` (`426-picker-relation-stage.js`) enters `showRelationLabelStage([item], { mode: "relabel" })` on `<ctrl+enter>`.
- `handleRelationLabelKeydown()` (`428-picker-relation-label-vocabulary.js`) + `relationLabelTabIndex()` (`426c-relation-label-rows.js`) commit the top suggestion (`implemented by`, 334 links) immediately on `<tab>`, firing §18 CP1 (`complete_labels`) to relabel in place and mark the `#ref` task `[x]` Done.

---

## 6. Governing Decisions & Rollout Order

### Governing decisions checked
- **`decisions:servers-queue-note-writes`:** Satisfied—server `bob ref create` continues queuing `InsertReading` v1; `-R` rides inside `InsertReading.block` with zero direct writes to area/project notes, and `-R` lookup consults `note_queue::Projection`.
- **`decisions:references-are-ingested-at-birth`:** Satisfied—inline ingest and queued `xlib/` drain share the exact marker-carried `related_task` birth path.
- **`decisions:reference-parent-is-projected-eagerly`:** Satisfied—reading-task residence stays `-P <project>`; later reparents/moves already rebase `LINKS:` lines.
- **`decisions:queued-claims-land-on-edited-tasks`:** Satisfied—no changes to `claim_task` v2; `InsertReading` stays v1.
- **`decisions:task-text-stays-live-on-its-bead`:** Satisfied—`LINKED FROM` updates never trigger `live_updates` or interrupt running agents.
- **`decisions:relation-card-tab-accepts-ctrl-d-hides`:** Preserved—no plugin keymap or row-0 override needed.
- **`decisions:relation-labels-carry-descriptions`:** Satisfied—birth relation is unlabelled (plain link), requiring no label description.
- **`decisions:machine-owns-agent-request`:** Satisfied—file hooks run on the owning host and never touch dispatch ownership.

### Safe rolling deployment order (no flag day needed)
Because every boundary probes capability and fails open, components can ship independently in order:
1. **`bob-cli`** lands `-R, --relate <TASK>`, marker `related_task`, `Projection`-aware resolution, and `note_queue/reading.rs` drain rebase (ships on the daily release train; Mac and servers upgrade independently).
2. **`sase`** lands `SASE_FILE_HOOK_BEAD` in file-hook batches and runner.
3. **`sase-bob`** lands read-only `sase bob resolve-task` (works even before step 2 via its `--agent` fallback, and becomes 100% authoritative once step 2 ships).
4. **`chezmoi`** updates `executable_bob_research_capture` and applies via `chezmoi update -a --force` (silently omits `-R` on any host whose `bob` or `sase-bob` hasn't updated yet).

---

## 7. Open Questions for Planning (With Recommended Defaults)

1. **Should `sase-bob`'s hourly `late_links` skip auto-linked `#ref` tasks whose `agent:` matches the bead?**  
   *Recommended default:* **Yes (minor follow-up or same epic).** Running agents are already unaffected, and skipping self-referential `#ref` tasks prevents noisy post-close bead notes on finished research beads while keeping manually linked external `#ref` tasks visible.
2. **Should `bob ref create` expose an optional `--relate-label` flag alongside `-R, --relate`?**  
   *Recommended default:* **No (YAGNI).** Plain links satisfy the primary workflow without risking accidental close-effect labels at birth; `--relate-label` can be added additively later if a concrete labelled birth case arises.
3. **Should `bob-plugins` skip `Plain link (no relation)` at row 0 when `mode === "relabel"` on an already-plain link so `<ctrl+shift+l>` → `<ctrl+enter>` → `<enter>` commits `implemented by`?**  
   *Recommended default:* **No.** `<ctrl+shift+l>` → `<ctrl+enter>` → `<tab>` already works today with zero plugin risk, stays consistent with `decisions:relation-card-tab-accepts-ctrl-d-hides`, and avoids an asymmetric `<enter>` gesture that unexpectedly completes a task.
