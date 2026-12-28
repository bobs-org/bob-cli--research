# Research: Configurable `close_after_labels` Relation (`closed after`) and Default Linking for Agent-Created Ref Tasks

- **Bead:** `bob-cli-195` (superseding `bob-cli-194`)
- **Bob Task:** `bob.md#^closed-after-2` (implementing `bob.md#^closed-after`, plus default `"closed after"` labeling for agent-created ref tasks)
- **Date:** 2026-12-27
- **Researcher:** `gem`

---

## 1. Executive Summary & Recommendation

**Verdict: Build this feature — with seven deliberate design adjustments (A1–A7).**

Adding a configurable target-close relation effect (`relations.close_after_labels`, configured with `closed after` in `chezmoi`) and defaulting agent-created reference tasks (`bob ref create -R`) to that label is a **high-leverage, natural completion of `bob-cli-188`**. Yesterday's `bob-cli-188` landed unlabeled `-R` links from agent research reports to their commissioning Bob tasks specifically to cut manual cleanup down to three keystrokes (`Ctrl+Shift+L` → `Ctrl+Enter` → `Tab` for `implemented by`). Live vault evidence confirms how frequent that cleanup is:

- Bryan's vault holds **130 agent-credited references** (excluding `bob-cli-194`/`195`), of which **115 are `read` (`[x]`)**, only **3 are `abandoned` (`[-]`)**, **13 are open (`11 ready`, `2 next`)**, and only **8 of 115 finished reports (7%)** carry Highlights annotations.
- `implemented by` is the dominant relation label in the vault at **344 of 557 labeled links (61.8%)**.
- **58 agent-credited references** resolve directly to an agent note carrying a Bob task address.

Closing a commissioning Bob task `T` while its agent-generated report task `S` stays open in `## Tasks` and enters the `NEW` → `ROTTEN` review walk is genuine recurring friction, and the abstraction generalizes cleanly to non-ref companion tasks (cleanup tasks, verification notes, supporting reading).

However, a naive implementation ("whenever `T` is closed, close `S`") hides **six real failure modes**:
1. **Semantic corruption of `#ref` reading state:** On a `#ref` task, `[x]` syncs to `status: read` (`finished`) while `[-]` syncs to `status: abandoned` (`dropped`). Marking `S` Done when `T` was Cancelled (e.g. `bob-cli-194` superseded by `bob-cli-195`) falsely marks an unused report as `read`; conversely, always cancelling `S` when `T` is Done marks 97% of completed research reports as `abandoned`.
2. **Continuous reconcile fighting user reopens:** Enforcing `closed after` inside `bob task reconcile` either silently re-closes a task Bryan intentionally reopened (violating `docs/task-relations.md` LR25/LR26 and the fire-once house rule) or forces a multi-thousand-line cross-host observation journal like Gmail's `archive_state.rs` (3,090 lines).
3. **Destructive blast radius:** Blindly auto-closing a `^prj` project task, a recurring task, an unfiled `QUESTION` task, a Gmail task, a task with open `#task` subtasks, or a task with a running/reviewing `#agent` would violate existing Bob invariants (`decisions:questions-file-before-done`, `decisions:bob-owns-recurring-occurrence-spawn`, `decisions:project-cancel-takes-its-work`).
4. **Merge destroying live work:** Merging `T` into umbrella task `T2` (`T merged into T2`) cancels `T` even though `T`'s work continues inside `T2`. Auto-cancelling `S` on merge would prematurely kill an unread report that now belongs to `T2`.
5. **Dual-engine drift and Obsidian walk latency:** Duplicating cross-note close-cascade logic in `task-status-cycler` (JS) violates `decisions:project-cancel-takes-its-work`'s single-authority rule, while unconditionally spawning `bob` on every Obsidian close would threaten `decisions:walk-landings-take-half-a-second`.
6. **Note-queue birth race and silent hiding:** Because `athena` and `apollo` queue new reading tasks in `.bob/note-queue/<host>.jsonl` (`decisions:servers-queue-note-writes`), a report can arrive after `T` already closed; birthing it pre-closed would hide a newly arrived report Bryan has never seen.

**Recommended solution in one paragraph:**
Add `relations.close_after_labels` as a **sixth, mutually exclusive relation label effect** (`LabelEffect::CloseAfter`) whose default policy **mirrors target close status** (`T` Done `[x]` → `S` Done `[x]`; `T` Cancelled `[-]` → `S` Cancelled `[-]`), evaluated **fire-once on managed close transitions** by **one pure Rust planner** (`src/native/relation_close_after/`). Rust close surfaces compose it directly inside their existing staged write batch (so Bob Mac Capture previews cascaded closes before Return). Desktop Obsidian checks its already-in-memory `api.relationIndex.incoming(T)` inside `finalizeClosedTasks` — paying **0 ms** on the ~99% of closes with no open `close_after` source, and invoking a scoped `bob task close-after -o -f json <T...>` settle only when an open source exists. Add `("closed after", "closes")` to `NAMED_PAIRS` so `T`'s `LINKED FROM` chips read `closes (○ Report)` before Bryan even presses `Ctrl+Enter`, use the monochrome glyph `↳` (SF Symbol `arrow.turn.down.right`), add `-E, --relate-label <LABEL>` plus config key `highlights.relate_to_label` (set to `closed after` in `chezmoi`) so `bob ref create -R` labels new agent reading tasks automatically with zero note-queue schema changes, and record a one-sentence meaning via `bob relations describe`.

---

## 2. Governing Architecture Decisions & Codebase Grounding

The design obeys these governing records from the `decisions` memory web and current contracts:

| Governing Record / Contract | Constraint Applied to This Design |
| --- | --- |
| `decisions:project-cancel-takes-its-work` | **One Rust planner, no JS twin; fire-once, never fight rescues.** Desktop plugins delegate cross-note cascades to `bob` through a versioned `bob-ledger-tools` API rather than growing `task-status-cycler`. |
| `decisions:relation-labels-carry-descriptions` | New reusable labels carry one pure-meaning sentence in `.bob/relations/<host>.jsonl` (never behavior prose). Configured effect labels are `Standing::Known` (warn if undescribed, never block). |
| `decisions:relation-label-rename-rewrites-history` | `bob relations rename` (and `--reverse`) rewrites label spans only and **never closes tasks**; preview warns that `relations.close_after_labels` needs updating. |
| `decisions:relation-label-hide-is-suggestions-only` | Hiding a `close_after` label hides it from suggestions only; its close effect still fires until removed from `config.yml`. |
| `decisions:relation-equals-alias-and-flips` | Direction flips (`~`/`=`) keep the label text and re-fetch verdicts; typing the inverse (`closes`) gives a flip hint without auto-inverting. |
| `decisions:questions-file-before-done` | An unfiled `QUESTION` task may **never** become Done (`[x]`) automatically (no skip flag). Cancelling (`[-]`) needs no answer. |
| `decisions:bob-owns-recurring-occurrence-spawn` | Recurring rows never auto-spawn or auto-stop silently inside a side-effect cascade; skip with warning. |
| `decisions:task-reqs-are-met-with-their-task` | Non-`#task` requirements `[ ]` under `S` are met/moot with `S` and never block `S`'s auto-close. |
| `decisions:task-block-anatomy` | No new child anatomy role ("Done Log"). Done writes no log; Cancel prepends to an existing `❌ CANCEL LOG` only (`CL4`), because `🪢 **LINKS:** closed after [[T]]` is already directly beneath `S`. |
| `decisions:task-lines-carry-birth-and-close-minutes` & `decisions:task-log-entries-are-stamped-at-write` | `T` and every `S` closed in the same gesture share one witnessed `[closed_at::]` minute and log stamp. |
| `decisions:closing-a-planned-task-asks-how-long-it-took` | Cascaded closes never open a Took card; only a single direct user close does. |
| `decisions:consumption-keeps-notes-and-recorded-time` | Retiring or pruning `S`'s links in today's open Pomodoros preserves authored child notes and closed timed Pomodoro rows. |
| `decisions:servers-queue-note-writes` | `bob ref create -R` on `athena`/`apollo` serializes `extra_children` verbatim into `.bob/note-queue/<host>.jsonl` (`src/native/highlights_ref/reading_queue.rs`), so labeled `LINKS` travel with zero schema changes. |
| `decisions:mac-capture-is-a-thin-client` | Bob Mac Capture renders bob's flags and preview strings (`closes_after_target`, `relation_close_after`, cascaded close rows) and computes zero verdicts in Swift. |
| `decisions:walk-landings-take-half-a-second` | Ordinary Obsidian closes with no open `close_after` source must incur **0 ms** extra latency. |
| `decisions:bob-cli-releases-ride-a-daily-train` | Additive YAML/JSON only; never edit `Cargo.toml` versions or `CHANGELOG.md`; older `bob` binaries ignore unknown keys under `relations:` and `highlights:`. |

---

## 3. Critique of the Plan & Alternative Approaches

### 3.1 What Is Strong About Bryan's Idea

1. **Directly eliminates the #1 post-agent housekeeping chore.** In Bryan's vault, `bob_research_capture` files a PDF and reading task for every research swarm report. Yesterday's `bob-cli-188` showed he was closing those tasks via `implemented by` so often that he built `-R` just to save finding the target. Auto-closing on `T`'s close removes the manual cleanup step completely while keeping the report task open and visible for the entire time `T` is in flight.
2. **Explicit and legible in plain Markdown.** Because the rule is carried by a named, visible relation on `S`'s own `🪢 **LINKS:**` line — and mirrored on `T`'s `🪢 **LINKED FROM:**` line as `closes (○ S)` — anyone reading either task knows the coupling exists before closing `T`. There is no invisible magic tied to `#ref` or agent notes.
3. **Composable with existing relation taxonomy.** Bob already splits relation effects cleanly into **commit-time effects** (`cancel_labels`, `complete_labels`, `merge_labels`) and **target-lifecycle effects** (`successor_labels`, `agent_wait_labels`). `close_after_labels` is the exact symmetric counterpart to `successor_labels`:
   - `starts after`: *when `T` finishes, offer `S` to start.*
   - `closed after`: *when `T` finishes, close `S` too.*

### 3.2 Honest Weaknesses & Risks

1. **The "unread report quietly marked `read`" hazard.**
   If Bryan closes a Bob task `T` (`[x]`) *before* reading a deep research PDF `S` he still wanted to study later, `S` closes `[x]` and `bob ref scan -w` marks the reference `status: read`.
   - *How severe is this in practice?* Live vault data suggests it is low-to-moderate: 115 of 118 closed agent refs are `read` (97.5%), and 93% have zero Highlights annotations, meaning Bryan typically either reads the report before closing `T` (during plan/code review) or considers the report's purpose fulfilled once `T` lands.
   - *How the design mitigates it:* (a) `T`'s `LINKED FROM` chip displays `closes (○ Report)` right under `T` before Bryan closes it; (b) Mac Capture's live preview explicitly lists `↳ would close “Report”` before Return; (c) Obsidian shows a calm notice naming what closed plus an immediate Undo/reopen option; and (d) reopening `S` stays open forever (fire-once).
2. **Mixed-surface coverage gap (mobile & raw edits).**
   Without continuous reconcile enforcement, closing `T` on Obsidian mobile or by raw Vim edit will leave `S` open until Bryan closes `S` or runs `bob task close-after <T>`. We judge this trade-off clearly superior to continuous reconcile (see §3.3), and it matches the accepted limits of `decisions:questions-file-before-done` and `decisions:bob-owns-recurring-occurrence-spawn`.
3. **Configuration drift across hosts.**
   Because `relations.close_after_labels` and `highlights.relate_to_label` live in `chezmoi`'s `config.yml`, an un-updated host won't apply the new default label or fire the close effect until `bob` and `chezmoi` are updated there. Both keys are ignored cleanly by older `bob` builds, so rollout is non-breaking.

### 3.3 Alternatives Considered and Rejected

| Alternative | Why It Is Attractive | Why It Loses to the Recommended Design |
| --- | --- | --- |
| **1. Do nothing (keep `bob-cli-188`'s unlabeled `-R` + 3-keystroke `implemented by`)** | Zero new code, zero risk of premature auto-closes. | Leaves every agent ref task dangling in `## Tasks` and the `]s` review walk after `T` closes, and forces manual cancellation when `T` is superseded (`bob-cli-194`). |
| **2. Special-case agent `#ref` tasks only (no general relation label)** | Narrower surface; could infer ownership from agent notes. | Hidden behavior invisible in raw Markdown; breaks if an agent note is missing; excludes non-ref companion tasks (`Clean up staging` `closed after` `Ship v2`). |
| **3. Always cancel `S` (`[-]`) or always complete `S` (`[x]`)** | Slightly simpler implementation (one close path). | Always-`[-]` turns 97% of finished agent reports into `abandoned` in `bob ref list`; always-`[x]` falsely marks cancelled tasks' reports (`bob-cli-194`) as `read`. Mirroring `T`'s status (`match`) is both more truthful and simpler to explain. |
| **4. Continuous enforcement in `bob task reconcile` (stateless)** | Single Rust pass; catches mobile and vim edits automatically. | Violates `LR25`/`LR26`; silently re-closes any `S` that Bryan intentionally reopened; creates jarring 15-minute delayed closes with no immediate feedback. |
| **5. Stateful reconcile with a cross-host observation journal (like Gmail's `archive_state.rs`)** | Fire-once even across mobile/vim edits. | Gmail needed 3,090 lines of epoch/generation/observation journaling because Gmail is an external remote API synced hourly. Rebuilding that machinery for local Markdown tasks adds huge state-machine complexity and invisible `.bob/` divergence for a tiny mobile-edit edge case. |
| **6. Offer/prompt modal on every close (like `successor_labels`)** | Prevents any surprise auto-close. | Re-introduces a mandatory keypress on every Bob task close, defeating Bryan's goal of zero-friction cleanup (and `decisions:project-cancel-takes-its-work` explicitly rejected per-task triage on cancel). |
| **7. Dual Rust + JS planner inside `task-status-cycler`** | Avoids spawning `bob` on desktop Obsidian. | `task-status-cycler` has no bundle headroom (`decisions:project-cancel-takes-its-work`); cross-note waves, guards, recovery, and Pomodoro cleanup would drift between engines. Gating `bob` behind `api.relationIndex` keeps 99% of closes at 0 ms with one planner. |

---

## 4. Explicit Adjustments to Requirements (A1–A7)

Every adjustment below modifies or sharpens the raw request in `bob-cli-194` / `bob-cli-195` and is called out explicitly for Bryan and `.plan`:

1. **A1 — Mirror `T`'s close status (`match` default: `[x] → [x]`, `[-] → [-]`), with optional `mode: cancel`.**
   "Closed" in Bob covers both Done (`[x]`) and Cancelled (`[-]`). A bare label entry (`- closed after`) mirrors `T`: Done closes `S` as Done (`read` for `#ref`); Cancelled closes `S` as Cancelled (`abandoned` for `#ref`). An optional mapping form `{ label: ..., mode: match | cancel }` supports future "cancel-always" labels (e.g., `moot after`) without complicating the bare-string default. (Note: `mode: complete` on a cancelled target is deliberately omitted, because cancelling `T` should never fabricate Done work on `S`.)
2. **A2 — Fire-once on managed closes only; `bob task reconcile` never closes tasks from `close_after_labels`.**
   Single Rust authority composed in-batch for all Rust writers and invoked by desktop Obsidian (`bob task close-after -o`) only when `api.relationIndex` reports ≥1 open incoming `close_after` source. Reopening `S` stays open permanently; reopening `T` never auto-reopens `S` (matching §14 "Nothing ever reopens because of a label"), though Obsidian provides same-session Undo via `write_images` and a calm reopen suffix (`· 1 closed-after task stays closed`).
3. **A3 — Multi-target conjunction (`ALL`) and depth-16 transitive chains.**
   If `S` carries `closed after [[A]] • closed after [[B]]`, `S` stays open until **every** `close_after` target of `S` is closed (fail-safe open on unresolved, ambiguous, or unreadable targets). If mixed targets finish as a mix of Done and Cancelled, `S` becomes Done if **at least one** target is Done, else Cancelled. Chains (`A → B → C`) resolve to a fixed point bounded at depth 16 (matching `project_cancel`); cycles (`A → B → A`) terminate cleanly on the first close via a visited set.
4. **A4 — `bob task merge` (`T merged into T2`, capture `>` / `<`, `merge_labels`) does NOT auto-close `S`.**
   Merging `T` into `T2` moves `T`'s work into `T2` rather than completing or abandoning it. Matching `starts after`'s `successors_orphaned[]` rule (`docs/task-merge.md` §130), `bob task merge` leaves `S` open and reports it in `closed_after_orphaned[]` with a warning so Bryan can repoint `S` to `T2` if desired. By contrast, `superseded by`, `obsoleted by`, `duplicate of`, `implemented by`, `verified by`, and `extended by` ARE real closes of `T` and DO trigger `closed after`.
5. **A5 — Safety guards protect high-blast-radius tasks on `S` (skip & warn, never abort `T`'s close).**
   Closing `T` must never fail because of a downstream `S`, and `close_after` must never violate domain invariants. `S` is skipped with a structured warning and calm notice if `S` is:
   - already Done or Cancelled (silent no-op; never flips Done ↔ Cancelled);
   - recurring (`is_recurring_task_line`);
   - an unfiled `QUESTION` task when the resolved close status is Done (`[x]`); Cancel (`[-]`) is still allowed per `decisions:questions-file-before-done`;
   - an open Gmail task (needs Mail Close Card / reply watch safety, matching `src/native/agents/accept.rs`);
   - a `^prj` project task (prevents accidentally completing or cascade-cancelling an entire project tree);
   - a task with open nested `#task` subtasks (non-`#task` requirements `[ ]` are met/moot with `S` and do NOT block);
   - a task carrying `#agent` or a linked agent whose run is still active or awaiting review (`claimed`, `queued`, `held`, `running`, `review`, `review_thin`, `needs_you`);
   - located in a read-only note (`done/`, previous daily note, `_conflicts/`, `_templates/`).
6. **A6 — Default `"closed after"` label for `bob ref create -R` via `highlights.relate_to_label` + CLI `-E, --relate-label` override, never born closed.**
   Rather than hardcoding `"closed after"` in `chezmoi/home/bin/executable_bob_research_capture`, add `-E, --relate-label <LABEL>` (`""` forces unlabeled) on `bob ref create` and `highlights.relate_to_label` in `config.yml` (set to `closed after` in `chezmoi`, sitting right beside `highlights.annotation_task_relation: inspired by`). Commit-time closing labels (`cancel_labels`, `complete_labels`, `merge_labels`) are refused on `bob ref create`. If `T` already closed while `S` was queued in `.bob/note-queue/`, `S` is still born open so an unseen report is never silently buried.
7. **A7 — Built-in inverse `("closed after", "closes")`, quiet Cancel Log (`CL4`), and RV11 description.**
   - Add `("closed after", "closes")` to `NAMED_PAIRS` in both `src/native/task_relations/inverse.rs` and `bob-ledger-tools/src/145a-relation-inverse-phrase.js` (+ shared vectors), so `T`'s `LINKED FROM` chips read `closes (○ Report)` instead of `(○ Report) · closed after → this`, and typing `closes` triggers the direction-flip hint.
   - When `S` closes as Cancelled, follow `CL4`: prepend `- *YYYY-MM-DD HH:MM* — 🪢 closed after [[T]]` **only if `S` already has a `❌ CANCEL LOG`** (do not create a new Cancel Log, because `🪢 **LINKS:** closed after [[T]]` already sits directly beneath `S`).
   - Run `bob relations describe "closed after" "Only needed while the other task is open; finishes alongside it."` (pure meaning, no behavior prose) during rollout so `bob relations list` stays at `0 undescribed`.

---

## 5. Recommended Design

### 5.1 Configuration Contract (`~/.config/bob/config.yml`)

Extend `relations:` in `src/native/config/relations.rs` (and JS twin `bob-navigation-hotkeys/src/022-relations-close-labels.js` + `task-status-cycler/src/089e-successor-relation-policy.js`) and `highlights:` in `src/native/config/mod.rs`:

```yaml
highlights:
  annotation_task_relation: inspired by
  # Default relation label written by `bob ref create -R/--relate-to` when no
  # explicit `-E/--relate-label` is passed. Unset writes an unlabeled link.
  relate_to_label: closed after

relations:
  cancel_labels:
    - label: duplicate of
      dependents: move
    - label: superseded by
      dependents: move
    - label: obsoleted by
      dependents: free
  complete_labels:
    - label: implemented by
      dependents: move
    - label: verified by
      dependents: move
    - label: extended by
      dependents: move
  # Linking S with one of these labels to T automatically closes S when T is
  # closed through a managed gesture (mirroring Done -> Done, Cancelled -> Cancelled).
  # Never blocks S, never fires at link commit, and never runs in reconcile.
  close_after_labels:
    - closed after
  successor_labels:
    - starts after
  agent_wait_labels:
    - starts after
  merge_labels: [merged into]
```

**Parsing & overlap rules:**
- **Default:** `close_after_labels: []` (built-in default closes nothing).
- **Entry shape:** Bare string (means `mode: match`) or mapping `{ label: <string>, mode?: match | cancel }`. Invalid entries warn and are skipped (fail toward fewer closes; never a `ConfigError`, matching `CL2`/`CP2`/`SU2`/`ML2`). Reserved labels (`recurred from`, `recurred to`, `💬…`) warn and are skipped.
- **Mutual exclusion (`overlapping_effect_keys`):** `LabelEffect` gains `LabelEffect::CloseAfter`. A key in `close_after_labels` **may not** share a key with any of `cancel_labels`, `complete_labels`, `merge_labels`, `successor_labels`, or `agent_wait_labels`. Any overlap drops the key from all overlapping lists with one warning (and preserves `agent_wait_labels`'s fail-closed check in `bob agents requests`).
- **Meeting birth safety (`src/native/highlights_ref/meeting_birth.rs`):** Reject `LabelEffect::CloseAfter` in `meetings.relation_label`, because meetings auto-close via `bob gcal sync` as soon as the meeting ends, whereas meeting notes are read afterward.
- **Mixed-version compatibility:** Both `RawHighlights` (`src/native/config/mod.rs`) and `parse_relations_config` (`src/native/config/relations.rs`) ignore unknown YAML keys, so `chezmoi` can carry both keys safely even before every host updates `bob`.

### 5.2 Core Evaluation Semantics (One Rust Planner)

Create a pure module `src/native/relation_close_after/` with zero I/O, pinned by shared fixture vectors (`tests/fixtures/relation_close_after/vectors.json`):

```mermaid
---
title: "How does closing T decide whether to close S?"
accTitle: "Close-after evaluation flow"
accDescr: "Decision tree for evaluating a source task linked by a close-after label when its target task closes."
config:
  flowchart:
    rankSpacing: 10
    nodeSpacing: 12
    wrappingWidth: 240
---
flowchart TD
  EV["`**Target T closes**<br/>Managed Done or Cancel`"]
  QMERGE{{"`**Merged?**`"}}
  ORPH["`**Leave S open**<br/>Warn orphaned`"]
  QALL{{"`**All targets closed?**`"}}
  WAIT["`**Keep S open**<br/>Wait for rest`"]
  QGUARD{{"`**Guard hit?**`"}}
  SKIP["`**Skip & warn**<br/>Recurring, Gmail, project,<br/>agent, subtasks, question`"]
  QMODE{{"`**Outcome?**`"}}
  DONE["`**Mark S Done**<br/>Retire links & recover`"]
  CANC["`**Mark S Cancelled**<br/>Prune links & recover`"]
  WAVE["`**Continue wave**<br/>Depth-16 chain bound`"]

  EV ==> QMERGE
  QMERGE -->|Yes| ORPH
  QMERGE -->|No| QALL
  QALL -->|No| WAIT
  QALL -->|Yes| QGUARD
  QGUARD -->|Yes| SKIP
  QGUARD -->|No| QMODE
  QMODE -->|"Any Done"| DONE
  QMODE -->|"All Cancelled"| CANC
  DONE --> WAVE
  CANC --> WAVE

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class EV,DONE,CANC,WAVE outcome
  class QMERGE,QALL,QGUARD,QMODE decision
  class ORPH,WAIT,SKIP muted
```

*Caption: A managed close of target T runs one Rust planner that skips merges, requires all of S's close-after targets to be closed, applies domain safety guards, mirrors Done or Cancelled onto S, and continues transitive chains up to depth 16.* *(Rendered with `mmdc 12.0.0`, 800.9×1160 px, 77.0% PDF fit.)*

**Exact planner steps:**
1. **Inputs:** Staged vault snapshot (including `done/**/*.md` read-only targets for multi-target checks when an earlier target is already archived), `NoteIndex`, `RelationsConfig.close_after_labels`, seed closed targets `[(identity, CloseStatus::{Done, Cancelled})]`, shared write clock (`today`, `stamp`, `close_minute`), and today's daily note text.
2. **Source discovery:** Scan active writable notes (byte-prefiltered for `LINKS`, identical to `relation_sources.rs`) for open `#task` lines whose accepted `LINKS` line contains at least one `close_after_labels` entry resolving to any target in the current wave. Never read `LINKED FROM` as input. Malformed `LINKS` lines are skipped with a warning.
3. **Conjunctive gate (`ALL`):** For each candidate `S`, inspect *every* `close_after_labels` entry on `S`'s `LINKS` line:
   - If any target is still open → `S` stays open (no warning).
   - If any target is unresolved, ambiguous, non-task, or in an unreadable note → `S` stays open with a `close_after_target_uncertain` warning (fail-safe).
   - If every target is closed (in the staged snapshot or `done/`) → compute desired status:
     - If label mode is `cancel` → `Cancelled`.
     - Else (`match`): if any target is Done (`[x]`) → `Done`; else (all targets Cancelled `[-]`) → `Cancelled`.
4. **Safety guards (A5):** Check recurring, unfiled `QUESTION` (for `Done` only), open Gmail task, `^prj`, open child `#task` subtasks, `#agent`/active-or-reviewing agent, and read-only note. On any hit, record a `CloseAfterSkipped { source, target, label, reason, message }` entry and leave `S` untouched.
5. **Line rewrite & cleanup:**
   - **Done (`[x]`):** Reuse `task_close_fields::set_close(..., CloseStatus::Done, today, close_minute)`, retire `S`'s links in today's open Pomodoros (per `decisions:consumption-keeps-notes-and-recorded-time`, no Took card), and include `S` in Blocked-dependent recovery (`[unblocked:: today]`). Non-`#task` requirements `[ ]` stay untouched as met (`decisions:task-reqs-are-met-with-their-task`).
   - **Cancelled (`[-]`):** Reuse `task_cancel::line::edit_source` (NOT `edit_source_create_log`: only prepend `- *YYYY-MM-DD HH:MM* — 🪢 closed after [[T]]` if `S` already keeps a `❌ CANCEL LOG`), prune `S`'s links from today's open Pomodoros (`task_cancel::prune`), and recover Blocked dependents of `S`.
   - Strip `#prj_is_blocked` if present (matching single closes).
6. **Fixed-point wave:** Add newly closed `S` identities to the closed set and repeat until no new sources close or depth reaches 16 (emitting a `close_after_depth_cap` warning if truncated).

### 5.3 Complete Surface Coverage Matrix

| # | Close Surface | How `close_after` Executes | Latency / Atomicity |
| --- | --- | --- | --- |
| 1 | `bob capture` `!note:id`, `-T` (CLI & Mac Capture) | In-batch via shared Rust planner after root close; previewed in `--dry-run` & Mac Capture! | One atomic staged batch & commit |
| 2 | `bob capture` `x` / `=x` Pomodoro close | In-batch for every completed linked task | One atomic staged batch & commit |
| 3 | `bob capture` commit-time `cancel_labels` / `complete_labels` | In-batch after closing-label sources close | One atomic staged batch & commit |
| 4 | `bob task relate` (cancel / complete labels) | Reuses capture composition automatically | One atomic staged batch & commit |
| 5 | `bob agents accept` (`src/native/agents/accept.rs`) | Runs planner under existing vault lock after `settle_bound_task` completes `T` | One vault-lock transaction |
| 6 | `bob projects cancel` / `bob projects sync` | Runs planner after `project_cancel` cascade settles `^prj` + cancelled residents | Same sync commit |
| 7 | `bob task merge` / capture `>` `<` / `merge_labels` | **Does NOT close `S`**; reports `closed_after_orphaned[]` warning (A4) | Same merge commit |
| 8 | `bob gcal sync` (ended/deleted Event Task closes) | Runs planner for newly closed Event Tasks in same sync pass | Same gcal sync pass |
| 9 | `bob ref sync` / `bob ref scan` (PDF `read`/`abandoned` closes `^ref`) | Runs planner for newly closed `^ref` tasks | Same ref sync pass |
| 10 | `bob task reconcile` (`settle.rs` ended off-clock Event Tasks) | Runs planner **only** for Event Tasks transitioned open → Done by `settle.rs` itself (never scans historical edges) | Same reconcile batch |
| 11 | Desktop Obsidian (`Ctrl+Enter`, `Alt+]`, `Alt+[`, Task Card `x`/Done, Links stage, Skip/Stop) | Inside `task-status-cycler`'s `finalizeClosedTasks`: check `api.relationIndex.incoming(T)` (in-memory). **0 matches → 0 ms no-op.** ≥1 open `close_after` match → save open Markdown views & call `bob task close-after -o -f json` via `bob-ledger-tools` `api.closeAfter` v1 | 0 ms on ~99% of closes; ~150–300 ms single `bob` call on matches; guarded Undo receipt |
| 12 | Unowned edits (Obsidian mobile, raw Vim, raw Tasks checkbox click) | Not auto-closed (preserves fire-once & avoids fighting reopened tasks). Live chip shows `closed after → (✓ T)` / `(⊘ T)`; catch up manually or with `bob task close-after <T>` | Documented known limit |

### 5.4 CLI & Subprocess Contracts (`cli_rules.md` Compliant)

#### 1. `bob task close-after` (new verb in `bob task`, alphabetical between `archive` and `move`)

```text
bob task close-after [-b DIR] [-d] [-f human|json] [-h] [-o] [-r SECONDS] [-s done|cancelled] [-t STAMP] TARGET...
```

- **Membership rule:** Rewrites task lines across the vault → belongs in `bob task <verb>`. Every public long option has a short alias, sorted alphabetically.
- **Arguments & options:**
  - `TARGET...`: One or more closed target task locators (`note:block-id` or `[[note#^block-id]]`). If a named target is still open (unless `-s` is absent and verified on disk), refuse with `target_not_closed` (exit 1).
  - `-s, --status <done|cancelled>`: Optional override/assertion matching the target's close status; when omitted, read directly from `TARGET`'s task line on disk (`[x]` → `done`, `[-]` → `cancelled`).
  - `-t, --stamp <YYYY-MM-DD HH:MM>`: Shared local write minute (defaults to `now`), so Obsidian passes the exact gesture minute `T` used for `[closed_at::]`.
  - `-d, --dry-run`: Plan and print without locking, syncing, or writing.
  - `-o, --offline`: Skip Git pre/post-sync; take `bob_sync.lock`, apply atomically, commit locally (`bob task close-after: closed N task(s) after “T”`).
  - `-r, --retry-timeout <SECONDS>`: Bounded lock wait & re-plan budget (default `60`; Obsidian passes `-r 5`).
- **JSON output (`schema_version: 1`):**
  `{ schema_version, ok, dry_run, targets[], closed[]: { source, target, label, status, previous_status, cancel_log, pomodoro_links_removed, recovered[], message }, skipped[]: { source, target, label, reason, message }, warnings[], write_images[]: { path, before_sha256, after_sha256 }, commit, error? }`.
  `write_images` mirrors `bob task relate` (`MD9`) so Obsidian can offer safe same-session Undo.
- **Capability probe:** `bob task close-after --help` exits 0 (cached per session in `bob-ledger-tools` `api.closeAfter` v1, mirroring `api.projectLifecycle`).

#### 2. `bob ref create` (`-E, --relate-label` + `highlights.relate_to_label`)

- Add `-E, --relate-label <LABEL>` (short `-E` is free on `bob ref create`; requires `-R/--relate-to`; sorted alphabetically in help).
- Resolution order when `-R <TASK>` is passed:
  1. Explicit `-E, --relate-label <LABEL>`: `""` (empty string) explicitly forces an **unlabeled** link; non-empty string is normalized via `normalize_relation_label`.
  2. Otherwise `highlights.relate_to_label` from `config.yml` (normalized via `normalize_relation_label`).
  3. Otherwise unlabeled (`None`).
- **Validation:** Invalid label syntax, reserved `recurred from`/`recurred to`/`💬…`, or a commit-time closing label (`cancel_labels`, `complete_labels`, `merge_labels`) exits 2 before writes with a clear message (`--relate-label "implemented by" is a complete label and cannot be written at birth`). `close_after_labels`, `successor_labels`, `agent_wait_labels`, and plain descriptive labels are accepted.
- **Dry-run & JSON preview:** `relate_to` JSON gains additive `"label": "closed after"` (omitted when unlabeled); human preview prints `relate_to: closed after [[bob#^my-task]]` and live create prints `linked: closed after [[bob#^my-task]]`.
- **`relate_to::child_line` (`src/native/highlights_ref/relate_to.rs`):** Simply passes `label` into `format_links_line("  ", &[(link.to_string(), label.map(str::to_string))])` → `  - 🪢 **LINKS:** closed after [[bob#^my-task]]`, which flows verbatim into `ReadingInsertInputs.extra_children` and `.bob/note-queue/<host>.jsonl` with **zero changes to `note_queue`**.
- **`chezmoi/home/bin/executable_bob_research_capture`:** Already passes `-R <task>` when an agent note links a Bob task! With `highlights.relate_to_label: closed after` in `chezmoi/home/dot_config/bob/config.yml`, **every agent-created report automatically gets `closed after` with zero hardcoded label strings in the hook** (only update comments/tests in `chezmoi` to cover the labeled preview/behavior).

---

## 6. Visual Design & Interaction Copy (Intuitive & Beautiful)

Bob's visual grammar uses monochrome typographic glyphs + plain words, never color alone (`docs/task-relations.md` §§10, 17, 18, 20, 21, 24). Use **`↳`** (`U+21B3`, SF Symbol **`arrow.turn.down.right`** in Mac Capture), which avoids colliding with `⇥` (Tab keycap) and pairs naturally with `⤵` (merges) and `⧗` (holds agents).

### 6.1 Reading View & Live Preview Chips (`bob-ledger-tools`)

On the source task `S` (e.g., an agent research report):
```text
- [ ] #task #ref [[ref/chat/foo|Foo Report]] ^ref-foo
  🪢 links to    closed after → (◐ Implement foo)
```

On the target task `T` (the commissioning Bob task — visible **right before** Bryan closes `T`!):
```text
- [/] #task Implement foo ^my-task
  🪢 linked from  closes (○ Foo Report)
```

Hovering the `closed after` or `closes` pill shows the relation direction, the RV11 meaning sentence, and one calm effect line:
- On `S`: `this task — closed after → “Implement foo”` / `Only needed while the other task is open; finishes alongside it.` / `↳ Closes automatically when “Implement foo” closes (matches Done or Cancelled).`
- On `T`: `“Foo Report” — closed after → this task` / `Only needed while the other task is open; finishes alongside it.` / `↳ Closing this task also closes “Foo Report” (matching Done or Cancelled).`

### 6.2 Canonical Copy Table (All Surfaces)

| Surface | Exact Copy |
| --- | --- |
| Row meta (nav) / Mac capsule / `relations list` / zsh | `↳ closes after` / `arrow.turn.down.right closes after` / `↳ closes after target` / `N links · closes after target` |
| `bob relations list` header suffix | `· N close-after` |
| Live sentence (nav, Mac) | `↳ {S} — {label} → {T}` (source NOT dimmed; nothing closes at commit) |
| Authoring verdict (`target_open`) | `↳ Closes “{S}” when “{T}” closes · matches Done or Cancelled` |
| Authoring caveat (`target_already_closed`, muted) | `“{T}” is already closed · “{S}” stays open — link only` |
| Authoring caveat (`source_already_closed`, muted) | `“{S}” is already closed · link only` |
| Authoring caveat (`source_guarded`, amber) | `“{S}” {guard reason} — will be skipped when “{T}” closes` |
| Authoring caveat (`mutual_cycle`, amber) | `“{T}” also closes after “{S}” — closing either closes both` |
| Inverse hint (typed `closes`, muted) | `“closes” never closes anything · to close “{S}” after “{T}”, use ~~ with “closed after”` (nav says `⇧L` / `l`) |
| Return hint (nav Links stage) | `↵ link` (unchanged: nothing closes at link commit) |
| Capture / Mac preview row (before Return on `!T` / cancel-label) | `↳ would close “{S}” · {Status} → Done (closed after “{T}”)` / `↳ would cancel “{S}” · {Status} → Cancelled (closed after “{T}”)` |
| Capture / Mac commit row | `↳ closed “{S}” · {Status} → Done (closed after “{T}”)` / `↳ cancelled “{S}” · {Status} → Cancelled (closed after “{T}”)` |
| Skipped guard row (amber) | `⚠ “{S}” stays open · {guard reason} (closed after “{T}”)` |
| Obsidian Notice after closing `T` (1 source) | `↳ Also closed “{S}” (closed after)` / `↳ Also cancelled “{S}” (closed after)` |
| Obsidian Notice after closing `T` (N sources) | `↳ Also closed {N} tasks (closed after): “{S1}”, “{S2}”` |
| Obsidian Notice on mobile / missing `bob` | `Closed “{T}” · {N} closed-after task(s) stay open (run bob task close-after)` |
| Obsidian Notice on reopening `T` | appends `· its {N} closed-after task(s) stay closed` |
| `bob relations rename` warning | `“{label}” is a close-after label in config.yml — update relations.close_after_labels` |

### 6.3 Additive Protocol JSON (`schema_version: 1` Everywhere)

All fields are omitted when `close_after_labels` is empty or inapplicable, keeping output byte-identical otherwise:
- **`bob relations list`:** Row gains `closes_after_target: true`; top-level gains `close_after_labels: N`.
- **`capture-parse`:** Relation-label spans gain `closes_after_target: true`.
- **`capture-complete` (`relation_label` context):** Rows gain `closes_after_target: true`; response gains `relation_close_after: { source, target, verdict: "closes_after"|"target_already_closed"|"source_already_closed"|"source_guarded", message, hint? }`.
- **`capture` / `bob task relate` (dry-run & commit):** Per-item `relation_updates[]` gains `close_after_effect` (same verdict strings); top-level/per-item gains `relation_close_afters[]` (closed rows) and `relation_close_after_skips[]` (guarded skips), plus `task_block_refs` role `closed_after_source` so Mac Capture renders them cleanly in its preview stack.
- **`bob task merge`:** Adds `closed_after_orphaned[]` (matching `successors_orphaned[]`).

---

## 7. Multi-Repo Implementation & Rollout Plan

1. **`bob-cli` (core authority — ships first):**
   - `src/native/config/relations.rs` & `src/native/task_merge/retirement.rs`: add `close_after_labels`, `CloseAfterMode::{Match, Cancel}`, `LabelEffect::CloseAfter`, overlap checks.
   - `src/native/task_relations/inverse.rs`: add `("closed after", "closes")` to `NAMED_PAIRS`.
   - `src/native/relation_close_after/`: pure planner (discovery, `ALL` gate, safety guards, Done/Cancel rewrites, Pomodoro cleanup, recovery, depth-16 wave) + `tests/fixtures/relation_close_after/vectors.json`.
   - `src/native/task_close_after.rs`: CLI verb `bob task close-after` reusing `TaskCommandShell`.
   - Wire planner into capture (`task_complete`, `pomodoro_close`, `relations_close`), `bob task relate`, `bob agents accept`, `bob projects cancel`/`sync`, `bob gcal sync`, `bob ref sync`, and `task_status_hooks/settle.rs`; add `closed_after_orphaned[]` warning in `bob task merge`; reject `LabelEffect::CloseAfter` in `meeting_birth.rs`.
   - Wire `relation_labels` (`list`, `rename`, `reverse`, `standing`), `capture_parse`, `capture_complete`, and shell completions.
   - `src/native/config/mod.rs` & `src/native/highlights_ref/relate_to.rs`: add `highlights.relate_to_label` and `bob ref create -E, --relate-label <LABEL>`.
   - Update `docs/task-relations.md` (new §25), `docs/highlights-create.md`, `docs/task-merge.md`, `docs/reference/configuration.md`, `docs/reference/json-outputs.md`, and add a decision record strand under `sase/memory/decisions/`.
2. **`bob-plugins` (Obsidian UI & thin settle gate — ships with or right after `bob-cli`):**
   - Mirror `("closed after", "closes")` in `bob-ledger-tools/src/145a-relation-inverse-phrase.js` and `close_after_labels` config parsing in `bob-navigation-hotkeys/src/022-relations-close-labels.js` + `task-status-cycler/src/089e-successor-relation-policy.js` (pinned by copied vectors).
   - Add `api.closeAfter` v1 in `bob-ledger-tools` (mirroring `177-plugin-project-lifecycle-api.js`: desktop check, capability cache, `saveOpenMarkdownViews`, `bob task close-after -o -r 5 -f json`, undo receipt).
   - Hook `task-status-cycler/src/130-plugin-references.js` (`finalizeClosedTasks`) with the 0 ms `api.relationIndex.incoming(T)` gate + calm notices + reopen suffix.
   - Update `bob-navigation-hotkeys` Links/Linked-from stage copy & `bob-ledger-tools` pill hover tooltip (`282c-plugin-relation-label-pills.js`).
   - Run `npm run build`, `npm test`, `npm run docs:check`, and `bob plugins sync`.
3. **`bob-mac-capture` (thin client rendering):**
   - Decode `closes_after_target`, `relation_close_after`, `relation_close_afters[]`, and `relation_close_after_skips[]` in `CaptureModels.swift`; render `arrow.turn.down.right closes after` capsule and preview rows from Bob's authored strings. Verify with `just portable-check`, Mac scratch typecheck, and `Scripts/macos-ci-check` / `--landed`.
4. **`chezmoi` (Bryan's live config — safe to apply once `bob-cli` is deployed on athena, apollo, and Mac):**
   - Add `highlights.relate_to_label: closed after` and `relations.close_after_labels: [closed after]` in `home/dot_config/bob/config.yml`.
   - Update `tests/bash/bob_research_capture_test.sh` documentation/tests if desired (no change required to `executable_bob_research_capture` itself if `highlights.relate_to_label` owns the default!).
   - Run `chezmoi update -a --force` on all three hosts.
   - One-time vault command: `bob relations describe "closed after" "Only needed while the other task is open; finishes alongside it."`.

---

## 8. Open Decisions to Confirm Before Planning

1. **Scope of `highlights.relate_to_label`:** Should `highlights.relate_to_label: closed after` apply to **every** `bob ref create -R` call (overridable via `-E ""` or `-E "other"`), OR **only** when `-g/--agent` is also passed (e.g., `highlights.agent_relate_to_label: closed after`), keeping manual human `bob ref create -R` unlabeled by default? *(Recommendation: `highlights.relate_to_label` for all `-R` with `-E` override — simpler, zero hidden coupling to `-g`, and directly parallel to `highlights.annotation_task_relation`.)*
2. **Note-queue race when `T` is already Cancelled before `S` lands:** Under A6, a queued ref task whose target `T` closed during transit is born open so Bryan never misses a new report. If Bryan instead wants a late report for an already-**Cancelled** `T` (like `bob-cli-194`) to be born `[-]` Cancelled while keeping Done-target late reports open, `note_queue` can check `T`'s live status on `InsertReading`. *(Recommendation: always birth open in v1 for predictability; revisit only if late cancelled-task reports become noisy.)*
3. **Config mode knob in v1 (`mode: match | cancel`):** Ship only bare strings (`match` always) in v1, or ship the mapping `{ label: ..., mode: match | cancel }` right away? *(Recommendation: bare strings + optional `mode: match | cancel` in v1 — tiny parser addition reusing `parse_effect_label_entry`, future-proofing `moot after`-style labels with zero extra surface for Bryan's `- closed after` config.)*
