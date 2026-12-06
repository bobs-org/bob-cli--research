---
title: "Cascading Project Task Cancellations: Design, Critique, and Implementation Blueprint"
date: 2026-12-06
researcher: gem
motivating_task: "[[bob#^fix-project-cancel]]"
verification_target: "[[sase_blog_drafts#^prj]]"
governing_decisions:
  - decisions:projects-block-from-prj-line
  - decisions:subprojects-inherit-project-blocking
  - decisions:task-block-anatomy
  - decisions:task-log-entries-are-stamped-at-write
  - decisions:task-lanes-are-sticky
  - decisions:task-deps-are-depends-on-links
  - decisions:unblocked-tasks-are-offered
  - decisions:unblocked-tasks-resurface-as-ticklers
  - decisions:consumption-keeps-notes-and-recorded-time
  - decisions:task-reqs-are-met-with-their-task
  - decisions:gmail-reply-wait-is-a-tagged-hold
---

# Cascading Project Task Cancellations: Design, Critique, and Implementation Blueprint

## Executive Summary

**Verdict:** Yes — cascading project cancellation to open child tasks is not merely a nice-to-have; it fixes an **actively inverted bug** in Bob today. Right now, canceling a blocked project such as `[[sase_blog_drafts#^prj]]` causes both `bob-cli` cancel recovery and `bob task reconcile` to drop project blocking, strip `#prj_is_blocked`, and **unblock** its child tasks into Ready `[ ]` with `[unblocked:: today]` — flooding `dash.md` and the morning `]s` TICKLER walk with work from a dead project.

**Recommended design:** Mirror Bob's battle-tested `#prj_is_blocked` architecture (`decisions:projects-block-from-prj-line`, `decisions:subprojects-inherit-project-blocking`, `docs/blocked-marks.md`) with a **machine-owned `#prj_is_canceled` twin tag** stored on standard `[-] [cancelled:: YYYY-MM-DD]` child lines:

- **One durable, reversible provenance signal:** Open children (and open descendant subprojects along `parent:` links) transition to `[-]` + `#prj_is_canceled` + `[cancelled:: YYYY-MM-DD]`, stripping `#prj_is_blocked` and adding **zero** `❌ **CANCEL LOG**` bullets to children. Already-done `[x]` and independently hand-canceled `[-]` children are never touched.
- **Lossless, selective auto-reversal:** When `^prj` returns to an open lane (`[ ]`, `[*]`, `[/]`, `[?]`), `bob task reconcile` (and immediate Obsidian reopen) strips `[-]`, `[cancelled:: YYYY-MM-DD]`, and `#prj_is_canceled` *only* on tagged children and re-derives `[?]` vs `[ ]` in the same pass — leaving zero cancel-log residue, preserving `[fresh::]`, `[keeps::]`, notes, drawers, and reqs, and never reopening canceled children if `^prj` transitions `[-]` → `[x]` (Done).
- **Unmistakably clear, quiet, and beautiful UI:** In Obsidian (`bob-ledger-tools`), `#prj_is_canceled` rows swap the standard solid-gray `[-]` box for a **quiet outlined muted box with Bob's upward project chevron (`^`)** — the exact visual twin of `[?] #prj_is_blocked`'s held-red chevron — and render the `#prj_is_canceled` token as a subtle, non-struck-through, clickable **`via ^prj`** provenance pill whose hover tooltip reads `^prj`'s actual `❌ **CANCEL LOG**` reason one hop away.
- **Proportional safety:** Because active projects in `~/bob/` hold up to 85 open tasks, 23 open subprojects, 32 open `#ref` reading tasks, and active Gmail threads, managed cancel surfaces gain a live blast-radius preview, mega-project confirmation, Gmail close-archive confirmation, and a guard against accidental single-keypress `Alt+[` cycling on open `^prj` lines.

---

## 1. Context: Why Today's Behavior Actively Backfires

### 1.1 The Motivating Task and Concrete Target

The motivating task in `~/bob/bob.md` (`^fix-project-cancel`, lines 62–67) states four requirements:

1. Canceling a project task (`^prj`) marks all open child tasks as canceled at the same time.
2. Verify the change by canceling `[[sase_blog_drafts#^prj]]`.
3. Auto-reverse those child cancellations (e.g., via `bob task reconcile`) if `^prj` is reopened — **without leaving a cancel log bullet behind**.
4. Make it **very clear to the user why each child task was canceled** (because its project was canceled).

Inspecting `~/bob/sase_blog_drafts.md` reveals why the current behavior is so jarring:

- `^prj` is currently `[?]` (blocked on `sase_blog_annotations__prj`, two `sase_blog` ref tasks, and `bob__fix-project-cancel`) and has a downstream dependent: `🧱 **BLOCKS:** [[sase_blog#^v1-draft]]`.
- Inside `## Tasks` → `### Blocked`, there are **35 open resident tasks**, every one of them `[?] #prj_is_blocked`: 4 Wave-1 drafting tasks with no local prerequisites of their own, plus 31 Wave-1-review through Wave-7 tasks linked in intra-project `DEPENDS ON:` chains.

### 1.2 Exact Root Cause Across `bob-cli` and `bob-plugins`

Today, four code paths explicitly encode the assumption that canceling `^prj` leaves child tasks open and *removes* project blocking:

1. **CLI cancel recovery (`src/native/task_cancel/recovery.rs:66-70`, `src/native/task_complete/successors.rs:1659-1848` & `2048-2073`):** Inserts the canceled project's path into `cancelled_projects` and emits `VerdictKind::Recover("cancelled_project")` for its `#prj_is_blocked` residents. `src/native/task_cancel/tests.rs:925-933` explicitly asserts that canceling `^prj` flips an eligible resident from `[?] #prj_is_blocked` to `[ ]` with `[unblocked:: today]`.
2. **Reconcile (`src/native/project_dependencies/blocking.rs:61-77`, `src/native/task_status_hooks/sync.rs`):** `ProjectContext::for_note` sets `recognised = false` whenever frontmatter `status` is terminal (`done`/`canceled`) or `^prj` is not open. On the next `bob task reconcile`, every `#prj_is_blocked` resident has its tag stripped and its status promoted to `[ ]` + `[unblocked:: today]`.
3. **Obsidian Status Cycler (`bob-plugins/plugins/task-status-cycler/src/088-project-blocking.js:144-149`):** A comment explicitly documents the current rule: *"No open `^prj` means the note is not project(T) and has no project reason: recover tagged open residents the same way as an unblocked `^prj` (Alt+[ to Cancelled, or any cycle out of Blocked)."*
4. **UI & Docs Copy (`docs/projects.md:1317`, `docs/task-relations.md` §17, `src/native/capture/relations_cancel.rs:509-513`, `src/native/capture_complete/cancel.rs:88`, `bob-navigation-hotkeys/src/305-relation-stage-copy.js:428-434`, `428c-relation-move-preview.js:220-223`):** All cancel previews actively advertise `"· its N open tasks stay open"`.

If Bryan canceled `[[sase_blog_drafts#^prj]]` today, the 4 Wave-1 tasks would immediately flip to `[ ]` Ready + `[unblocked:: 2026-12-06]` (surfacing in `dash.md` and tomorrow's `]s` TICKLER walk), while the other 31 tasks would linger forever as open `[?]` rows in `blocked.md`.

**Figure 1 — Today's broken behavior versus the proposed `#prj_is_canceled` cascade.** Canceling a blocked project currently strips `#prj_is_blocked` and promotes residents to Ready; the proposed cascade cancels open residents and open subprojects with `#prj_is_canceled` while still unblocking external dependents.

```mermaid
---
title: "What happens when a project ^prj task is canceled?"
accTitle: "Today versus proposed project cancellation cascade"
accDescr: "Compares today's broken behavior, which strips #prj_is_blocked and promotes residents to Ready, against the proposed #prj_is_canceled cascade for residents and subprojects."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TB
  subgraph TODAY["Today (broken on blocked projects)"]
    direction TB
    T_PRJ["`**Cancel ^prj**<br/>Status becomes [-]`"]
    T_RES["`**Blocked residents**<br/>Strip #prj_is_blocked,<br/>flip to Ready + tickler`"]
    T_EXT["`**External dependents**<br/>Recover to Ready`"]
    T_PRJ -->|"drops project block"| T_RES
    T_PRJ -->|"cancel recovery"| T_EXT
  end

  subgraph PROP["Proposed (#prj_is_canceled cascade)"]
    direction TB
    P_PRJ["`**Cancel ^prj**<br/>Write [-] + Cancel Log`"]
    P_CHILD["`**Open residents & subprojects**<br/>[-] + #prj_is_canceled,<br/>keep [x] & manual [-] intact`"]
    P_EXT["`**External dependents**<br/>Recover to Ready`"]
    P_PRJ -.->|"proposed cascade"| P_CHILD
    P_PRJ -->|"cancel recovery"| P_EXT
  end

  TODAY ~~~ PROP

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3

  class T_PRJ,P_PRJ focus
  class T_RES risk
  class T_EXT,P_CHILD,P_EXT outcome
  class P_CHILD proposed
  style TODAY fill:none,stroke:#C0392B
  style PROP fill:none,stroke:#2E7D4F
```

### 1.3 Live Vault Census (`~/bob/`, 2026-12-06)

To ground the design in real scale and edge cases rather than toy examples, a read-only census of `~/bob/` was performed:

| Vault Metric | Observed Count / Examples | Design Implication |
| --- | --- | --- |
| Total projects / Active / Canceled (root) | 104 total · 44 active · 8 canceled | Frequent lifecycle operation, not a corner case |
| Largest active resident counts | `bob` (85), `sase` (84), `sase_blog_drafts` (35), `sase_art` (23), `sase_pre_blog` (20) | Per-child Cancel Log bullets would bloat notes by 70–170 lines; single-keystroke cancels need blast-radius friction |
| Active projects with open subprojects | 10 projects, up to **3 levels deep** (`sase`: 23, `bob`: 4, `sase_blog` → `sase_pre_blog` → `sase_better_plans` / `sase_projects`) | Subproject cascade cannot be ignored without stranding child projects |
| Open `#ref` tasks inside active projects | **32 tasks across 10 active projects** | `bob ref scan -w` maps `[-]` reading tasks to `status: abandoned` — needs preview visibility |
| Open Gmail-linked tasks in active projects | **2 active projects** | `bob gmail sync` archives Gmail threads when all linking tasks hit `[-]` (`gmail/sync/archive_scan.rs:71`) — needs confirmation & reopen guard |
| Open recurring tasks in active projects | 0 currently (possible in general) | Needs a clean rule because single-task cancel refuses recurring tasks |
| Prior canceled projects in `~/bob/` | `sase_bug_bash.md`, `sase_art_agents.md`, `sase_blog_blockers.md`, `sase_message_boards.md` | Shows painful manual workarounds: hand-canceling every child one-by-one or stripping checkboxes (`- #task Launch epic!`) |

---

## 2. Critique of the Plan & Alternative Approaches

### 2.1 General Critique: Is This a Good Idea?

**Yes — with three architectural caveats that must be engineered deliberately.**

First, **canceling a project is fundamentally asymmetric with completing a project (`[x]`)**:
- Marking `^prj` Done (`[x]`) with remaining open tasks should *still* leave them open (and keep `"its N open tasks stay open"` in `docs/task-relations.md` §18), because `[x]` asserts *work was actually completed*. Auto-checking unfinished tasks would falsify history.
- Marking `^prj` Canceled (`[-]`) asserts *the entire initiative is abandoned*. Leaving its 35 children open contradicts that decision, pollutes `dash.md`, `blocked.md`, and `bob plan`, and — when `^prj` was blocked — actively **creates new Ready work out of thin air**.

Second, **naive cascading introduces a real blast-radius hazard.** In `~/bob/`, `bob.md` has 85 open tasks and 4 subprojects; `sase.md` has 84 open tasks and 23 subprojects. Today, pressing `Alt+[` once on a `[ ] ^prj` line silently flips it to `[-]`. Once cancellation cascades, a single careless keystroke could cancel 100+ tasks across two dozen files, trigger Gmail thread archiving on the next tick, and flip 32 `#ref` reading notes to `status: abandoned`. Proportional UI friction is essential.

Third, **`bob tick` ordering creates a subtle trap.** In `src/native/tick/catalog.rs`, ticks run in fixed order: `snooze` → `gcal` → `gmail` → `gkeep` → `refs` → `projects` (`bob projects sync`) → `tasks` (`bob task reconcile`) → `tidy`. Notice that **`bob projects sync` runs *before* `bob task reconcile`**. When a user cancels `^prj` raw (e.g., on mobile), `bob projects sync` writes `status: canceled` to frontmatter *before* `bob task reconcile` sees the note. If `bob task reconcile` continues gating project recognition on frontmatter `status: wip`, raw/mobile cancels will never cascade! Therefore, reconcile must read project lifecycle directly from the **`^prj` task line** (matching `decisions:projects-block-from-prj-line`), never letting frontmatter `status:` suppress cascade or auto-reversal.

### 2.2 Evaluation of Four Candidate Architectures

| Dimension | A. Virtual / Query-Time Only (never mutate child bytes) | B. Plain `[-]` + Per-Child `❌ **CANCEL LOG**` Bullet | C. Custom Checkbox Symbol (e.g. `[~]`) | D. `#prj_is_canceled` Tag + Standard `[-] [cancelled::]` (Recommended) |
| --- | --- | --- | --- | --- |
| Works in Obsidian Tasks, Dataview, `dash.md`, `blocked.md`, `### Done & Canceled` | **Fails** — Tasks plugin & Dataview still see open `[ ]`/`[?]` rows | Works | **Fails** — breaks Tasks `CANCELLED` filters, `task_status_groups`, `snooze`, `gmail`, `refs` | **Works natively everywhere** (standard `[-]` + `[cancelled::]`) |
| Works on mobile & plugins-off | **Fails** — looks completely open | Works, but 70–170 lines of duplicate log clutter | **Fails** — cryptic unknown symbol | **Works cleanly** — `#prj_is_canceled` is self-explanatory plain text |
| Distinguishes auto-canceled vs. pre-existing manual `[-]` children | N/A | **Fragile** — must regex-match exact generated log prose; breaks if edited | Clean | **Exact & atomic** — presence of `#prj_is_canceled` token |
| Zero cancel log bullet left behind on reopen | N/A | **Risky** — must delete generated log blocks and prune empty headings (`decisions:task-log-entries-are-stamped-at-write` tension) | Clean | **Guaranteed by construction** — children never receive a Cancel Log bullet at all |
| Clarity of "why this child was canceled" | Hidden until rendered | Verbose wall of identical text repeated 35–85× | Needs legend | **Multi-layered:** quiet chevron box + clickable `via ^prj` pill + 1-hop tooltip showing `^prj`'s actual Cancel Log reason |
| Symmetry with existing Bob architecture | Violates `decisions:projects-block-from-prj-line` | Conflicts with `decisions:task-block-anatomy` | Invents a new status ontology | **Exact twin of `#prj_is_blocked`** (`decisions:projects-block-from-prj-line`, `docs/blocked-marks.md`) |

**Why Approach D wins decisively:** Bob already solved the exact dual problem once when designing project blocking (`decisions:projects-block-from-prj-line`). There, Bryan explicitly rejected both render-only virtual state (because Obsidian Tasks, Dataview, mobile, and plain-text tools read the checkbox bytes) and ad-hoc note text, choosing instead a **standard checkbox (`[?]`) plus a single machine-owned tag (`#prj_is_blocked`)**, rendered cleanly by `bob-ledger-tools`. Applying the exact same pattern (`[-]` + `#prj_is_canceled` + `[cancelled:: YYYY-MM-DD]`) reuses every existing mental model, parser primitive, CSS pattern, and reconcile invariant in Bob.

---

## 3. Proposed Adjustments to the Requirements

Bryan asked to make any justified adjustments to the requirements and **clearly call them out**. Below are seven concrete refinements to the initial sketch in `^fix-project-cancel`:

| ID | Original Requirement / Implication | Proposed Adjustment | Why It Is Justified |
| --- | --- | --- | --- |
| **ADJ-1** | Implicitly anticipates per-child Cancel Log bullets (hence *"should not leave a cancel log bullet behind"* on reopen) while making it *"very clear why each child task was canceled"*. | **Write `❌ **CANCEL LOG**` ONLY on `^prj`; stamp children with machine-owned `#prj_is_canceled` (American spelling) and display a quiet chevron checkbox + `via ^prj` pill + 1-hop tooltip reading `^prj`'s Cancel Log.** | Satisfies both requirements simultaneously: zero log-deletion hazards, zero 70–170 line bloat in `sase_blog_drafts.md`/`bob.md`, unambiguous separation from hand-canceled `[-]` tasks, and *richer* explanation because children inherit `^prj`'s exact reason without duplicating it. American `#prj_is_canceled` aligns with Bob's own vocabulary (`status: canceled`, `Done & Canceled`, `PrjTaskState::Canceled`) while Obsidian Tasks retains `[cancelled:: YYYY-MM-DD]`. |
| **ADJ-2** | Mentions *"all child tasks"* of a project note. | **Extend cascade down open subprojects connected via `parent:` links** (exact twin of `decisions:subprojects-inherit-project-blocking`). Descendant `^prj` lines and their open residents receive `[-] #prj_is_canceled`; the root canceled `^prj` never carries `#prj_is_canceled`. | 10 active projects in `~/bob/` have open subprojects up to 3 levels deep (e.g., `sase_blog` → `sase_pre_blog` → `sase_better_plans`). Canceling `sase_pre_blog` while leaving `sase_better_plans` active and open would create the exact same orphan-work bug one level down. Reopening the root cleanly reverses the whole subtree. |
| **ADJ-3** | Asks *"auto-reversed (by `bob task reconcile`?)"* on reopen. | **Use a two-tier write contract:** managed cancel/reopen gestures in Obsidian (`bob-navigation-hotkeys`, `task-status-cycler`) and `bob capture` apply the cascade **immediately**; `bob task reconcile` serves as the **authoritative convergence and auto-reversal engine** keyed directly to the `^prj` task line (not frontmatter `status:`). | Immediate writes give instant `### Done & Canceled` settling, immediate Pomodoro-link cleanup, and instant visual feedback without waiting up to 15 minutes for `bob tick`. Meanwhile, `bob task reconcile` catches raw/mobile edits, heals partial writes, and survives `bob projects sync` running earlier in `bob tick`. |
| **ADJ-4** | Treats canceling `^prj` as a normal cancel action. | **Add blast-radius previews, mega-project confirmation, and an `Alt+[` guard on open `^prj` lines with open children.** | Prevents an accidental single keystroke on `bob.md` (85 tasks, 4 subprojects) or `sase.md` (84 tasks, 23 subprojects) from silently cascading across the vault. Pressing `Alt+[` on an open `^prj` with open children refuses (or routes straight to the Cancel Project modal) with a clear notice. |
| **ADJ-5** | Unspecified behavior for special child task types (`gmail`, `#ref`, recurring, live Pomodoro links). | **Handle side-effect tasks explicitly:** (a) run `confirmMailCloseForPlugin` when canceling a project containing open Gmail tasks, and prevent `gmail/sync/reopen_plan.rs` from silently reopening `#prj_is_canceled` children while `^prj` stays canceled; (b) warn in preview when `#ref` tasks will become `status: abandoned` on next `bob ref scan -w`; (c) cancel recurring child tasks in place without spawning a next occurrence; (d) prune live Pomodoro links for `^prj` + cascaded children while fixing `task_status_hooks/structure.rs:211-241` to preserve authored child notes (`decisions:consumption-keeps-notes-and-recorded-time`). | Without these rules, canceling a project could silently archive live Gmail threads without confirmation, resurface a reply inside a dead project, fail hard on any project containing a recurring task, or destroy hand-written Pomodoro notes. |
| **ADJ-6** | Unspecified exact status/metadata restoration when `^prj` reopens. | **Enforce strict reversal boundaries:** (a) NEVER auto-reopen `#prj_is_canceled` children when `^prj` moves `[-]` → `[x]` (Done); (b) NEVER reopen pre-existing `[x]` or manual `[-]` tasks; (c) preserve `[fresh::]`, `[keeps::]`, `[scheduled::]`, `[priority::]`, `[id::]`, `[dependsOn::]`, drawers, reqs, notes, and preexisting logs while stripping `[-]`, `[cancelled::]`, and `#prj_is_canceled`; (d) **do NOT write `[unblocked::]`** on project-reopen recovery; (e) refuse manual cycling of a `#prj_is_canceled` resident while `^prj` is canceled (mirroring `#prj_is_blocked`); (f) strip `#prj_is_canceled` if a task is moved out of a canceled project (`task_move`), and refuse moving open tasks into a canceled project. | Prevents two nasty failure modes: (1) accidentally reopening 35 canceled tasks if a user cycles `[-]` → `[x]` on `^prj`, and (2) flooding tomorrow's `]s` TICKLER walk (`decisions:unblocked-tasks-resurface-as-ticklers`) with 35 `[unblocked::]` tasks when reopening a project. Reopened tasks already retain their true `[fresh::]` age and return to their derived `[ ]` or `[?]` lane in one atomic pass. |
| **ADJ-7** | Existing docs, CLI copy, and decision records codify `"its N open tasks stay open"`. | **Update all cancel-side copy** (`docs/task-relations.md` §17, `docs/projects.md`, `capture/relations_cancel.rs`, `capture_complete/cancel.rs`, `bob-navigation-hotkeys` stage/move previews) to report `"cancels N open tasks"` while keeping `"its N open tasks stay open"` on `[x]` completion (§18); author a new accepted decision record extending `decisions:projects-block-from-prj-line` and `decisions:subprojects-inherit-project-blocking`. | Keeps copy truthful across Obsidian, CLI, and Bob Mac Capture, and honors SASE decision immutability (`AGENTS.md` §3.1). |

> **Subtle bug discovered during inspection:** `bob-plugins/plugins/task-status-cycler/src/050-picker-and-links.js:588-595` (`rewriteTaskLineForLocalFallback`) strips `[completion:: ...]` when cycling to `[ ]` or `[/]`, **but does not strip `[cancelled:: ...]`**. Fixing this alongside project reopen guarantees that reopening `[-]` `^prj` (even on transcluded links or when Obsidian Tasks' command is bypassed) never leaves a stale `[cancelled::]` field behind, matching `reopen_task_root_line` in `src/native/task_move/plan.rs:1384-1388`.

---

## 4. Designing a Beautiful, Intuitive, Unmistakably Clear UX

Bryan emphasized three qualities: **intuitive, reliable, and beautiful**, plus making it **very clear why each child task was canceled**. Rather than dumping 35 identical `❌ **CANCEL LOG**` blocks into `sase_blog_drafts.md`, clarity should come from **four harmonious layers** built directly on Bob's existing visual grammar (`docs/blocked-marks.md`, `~/bob/.obsidian/snippets/task-statuses.css`, `bob-ledger-tools/styles.css`).

### 4.1 Visual Grammar for `#prj_is_canceled` Rows

Bob's `bob-ledger-tools` already teaches the eye one unmistakable geometric primitive for project-inherited state: the **16×16 stroked upward project chevron** (`M4 10.25 8 6.25l4 4`, pointing up toward `^prj`). Today, red-filled box + white `^` means *"blocked by `^prj`"*. Extending that exact vocabulary to canceled rows makes the meaning instant without inventing a new icon language:

| Row Kind in `### Done & Canceled` | Stored Markdown | Checkbox Mark | Row Styling | Provenance Indicator |
| --- | --- | --- | --- | --- |
| **Done before cancel** | `- [x] #task ... [completion:: ...]` | Standard checked box | Normal completed styling | None |
| **Hand-canceled directly** | `- [-] #task ... [cancelled:: ...]` | Solid muted gray (`--task-status-cancelled`) box with white **`-`** | Solid 2px muted left rail, muted strikethrough | Task's own `❌ **CANCEL LOG**` (if any) |
| **Cascaded by `^prj`** | `- [-] #task ... #prj_is_canceled [cancelled:: ...]` | **Quiet outlined box** (`1.5px` `--task-status-cancelled` border, `10%` wash) with muted **upward project chevron (`^`)** | **Quiet soft/dashed 2px muted rail** (`45%` opacity), muted strikethrough | **Crisp, non-struck-through micro-pill `via ^prj`** (replaces `#prj_is_canceled` token) |

Why this combination feels *beautiful* instead of noisy:
1. **Instant visual hierarchy in `### Done & Canceled`:** Scanning `sase_blog_drafts.md` after cancellation, your eye immediately separates work you actually finished (`[x]`), items you deliberately killed earlier (solid gray `[-]`), and items swept up automatically with the project (lighter outlined `^` chevron + quiet `via ^prj` pill).
2. **Clarity *without* needing hover:** Unlike `#prj_is_blocked` (which folds its tag to zero width because every open row under `### Blocked` is familiar), `#prj_is_canceled` shares `### Done & Canceled` with `[x]` and manual `[-]` rows — and can appear in cross-note Tasks queries or search results. Rendering `#prj_is_canceled` as a compact, hairlined `0.78em` pill **`via ^prj`** (with `text-decoration: none` so it stays crisp against the struck-through task text!) makes the *"why"* readable at a glance even without hovering.
3. **Clickable jump + one-hop Cancel Log tooltip:**
   - **Click** on `via ^prj` jumps the cursor straight to `^prj` in that project note (or opens the ancestor project note if cascaded down from a parent project).
   - **Hover** on either the chevron checkbox *or* the `via ^prj` pill renders a Dataview-safe (zero `::`) one-hop tooltip — mirroring `blockMarkProjectReason` in `bob-ledger-tools/src/272c-plugin-block-marks.js:53-106`:
     ```text
     Canceled with project sase_blog_drafts
     Reason — Replacing with unified drafting workflow
     Reopen ^prj to restore
     ```
     When canceled via an ancestor project (`parent:` cascade), the tooltip shows the chain clearly:
     ```text
     Canceled via parent project sase_pre_blog
     Reason — Deferred until v2 launch
     Reopen sase_pre_blog#^prj to restore
     ```
4. **Zero-JS degradation in Tasks queries & mobile:**
   - Inside `ul.plugin-tasks-query-result`, pure CSS `:has(a.tag[href="#prj_is_canceled"])` paints the outlined chevron checkbox and styles the `#prj_is_canceled` tag pill (exact CSS pattern of `docs/blocked-marks.md:330-352`, never `display: none` or `!important`).
   - In raw Markdown, mobile, or plugins-off mode, `#prj_is_canceled` itself reads clearly in plain text.

### 4.2 Cancel Modal, Blast-Radius Preview, and Reopen Feedback

When Bryan presses `Ctrl+Shift+P` → `x` on `[[sase_blog_drafts#^prj]]` (or cancels via relation cancel-label `~ superseded by`), the modal adapts cleanly from *Cancel task* to **Cancel project**:

```text
┌─────────────────────────────────────────────────────────────────────────┐
│ Cancel project · sase_blog_drafts                                       │
│                                                                         │
│ ⊘ Cancels ^prj + 35 open tasks · unblocks 1 dependent (sase_blog#^v1…)  │
│   Reversible by reopening ^prj (children keep no cancel log)            │
│                                                                         │
│ [optional amber strip only when applicable:]                            │
│ ⚠ Includes 2 open subprojects (14 tasks) · 3 #ref tasks (→ abandoned)   │
│                                                                         │
│ Reason (optional — logged on ^prj and shown in child tooltips):         │
│ ┌─────────────────────────────────────────────────────────────────────┐ │
│ │ Replaced by direct drafting in sase_blog_zettel                     │ │
│ └─────────────────────────────────────────────────────────────────────┘ │
│                                                                         │
│ [↵] Cancel project & 35 tasks                       [esc] Keep open     │
└─────────────────────────────────────────────────────────────────────────┘
```

Key interaction details:
- **Blast-radius threshold guard:** For small leaf projects (`<= 15` open children, `0` open subprojects, `0` Gmail tasks), `Enter` confirms directly (zero extra friction). For large projects (`> 15` open children, such as `sase_blog_drafts` with 35 or `bob` with 85) or any project with open subprojects (`>= 1`), pressing `Enter` first arms an inline confirm step (`Press ↵ again to cancel sase_blog_drafts + 35 tasks`) — fast from the keyboard, impossible to trigger by reflex.
- **Gmail close guard:** If any task in the cascade subtree links a Gmail mail note whose thread would become fully closed, reuse the existing `confirmMailCloseForPlugin` prompt (`bob-navigation-hotkeys/src/540-plugin-decay-picker-and-cancel.js:854`) before writing.
- **Calm post-action Notices:**
  - After cancel: `Canceled sase_blog_drafts + 35 tasks · unblocked 1 dependent · reopen ^prj to restore`
  - After reopen (`Alt+]` on `[-]` `^prj`): `Reopened sase_blog_drafts · restored 35 project-canceled tasks`
  - Trying to cycle a `#prj_is_canceled` child directly while `^prj` is still canceled (`task-status-cycler`): `Project canceled · reopen ^prj in sase_blog_drafts.md to restore` (exact mirror of `projectBlockedResidentNotice` at `150-plugin-commands.js:49-55`).
- **Relation Cancel-Label & Mac Capture Copy:** Replace `"· its N open tasks stay open"` with `"· cancels N open tasks"` (or `"· cancels N open tasks across M subprojects"`) in `src/native/capture/relations_cancel.rs`, `src/native/capture_complete/cancel.rs`, `bob-navigation-hotkeys/src/305-relation-stage-copy.js`, and `428c-relation-move-preview.js`. Keep `"· its N open tasks stay open"` unchanged on `[x]` complete-labels (`docs/task-relations.md` §18).

---

## 5. Concrete Walkthrough on `[[sase_blog_drafts#^prj]]`

Using real lines from `~/bob/sase_blog_drafts.md` (plus one hypothetical pre-existing hand-canceled task to demonstrate selectivity):

### Before Cancel (`sase_blog_drafts.md`)

```markdown
- [?] #task #prj Cut or draft all records in the [[sase_blog_zettel]] album! [fresh:: 2026-12-06] #hide [created:: 2026-11-20] [id:: sase_blog_drafts__prj] [dependsOn:: sase_blog_annotations__prj, sase_blog__ref-sase-blog-zettel-album-additions, sase_blog__ref-sase-blog-zettel-album-round2, bob__fix-project-cancel] ^prj
	- ⛓️ **DEPENDS ON:** [[sase_blog_annotations#^prj]] • [[sase_blog#^ref-sase-blog-zettel-album-additions]] • [[sase_blog#^ref-sase-blog-zettel-album-round2]] • [[bob#^fix-project-cancel]]
	- 🧱 **BLOCKS:** [[sase_blog#^v1-draft]]

## Tasks
[`⚪ 0 open`](#Tasks) · `🔵 0 next/wip` · [`🔴 35 blocked`](#Tasks#Blocked) · [`🟢 1 done/canceled`](#Tasks#Done%20&%20Canceled)

### Blocked
- [?] #task Draft or cut [[sase_blog_zettel/recursive_sase_improvement|Recursive SASE Improvement]]! [fresh:: 2026-12-02] [keeps:: 1] [unblocked:: 2026-12-06] [created::2026-11-23] [id:: sase_blog_drafts__recursive-sase-improvement] #prj_is_blocked ^recursive-sase-improvement
	- 🧱 **BLOCKS:** [[#^wave-1]]
	- 🥀 **ROTTEN LOG**
		- *2026-12-02 06:57* — 🤷 no reason given · kept 1× in Ready

### Done & Canceled
- [-] #task Earlier hand-dropped idea [created:: 2026-11-24] [cancelled:: 2026-11-25] ^old-drop
	- ❌ **CANCEL LOG**
		- *2026-11-25 14:10* — Cut from scope
```

### After Canceling `sase_blog_drafts#^prj`

```markdown
- [-] #task #prj Cut or draft all records in the [[sase_blog_zettel]] album! [fresh:: 2026-12-06] #hide [created:: 2026-11-20] [id:: sase_blog_drafts__prj] [dependsOn:: sase_blog_annotations__prj, sase_blog__ref-sase-blog-zettel-album-additions, sase_blog__ref-sase-blog-zettel-album-round2, bob__fix-project-cancel] [cancelled:: 2026-12-06] ^prj
	- ⛓️ **DEPENDS ON:** [[sase_blog_annotations#^prj]] • [[sase_blog#^ref-sase-blog-zettel-album-additions]] • [[sase_blog#^ref-sase-blog-zettel-album-round2]] • [[bob#^fix-project-cancel]]
	- 🧱 **BLOCKS:** [[sase_blog#^v1-draft]]
	- ❌ **CANCEL LOG**
		- *2026-12-06 10:15* — Replaced by direct drafting in sase_blog_zettel

## Tasks
`⚪ 0 open` · `🔵 0 next/wip` · `🔴 0 blocked` · [`🟢 36 done/canceled`](#Tasks#Done%20&%20Canceled)

### Done & Canceled
- [-] #task Draft or cut [[sase_blog_zettel/recursive_sase_improvement|Recursive SASE Improvement]]! [fresh:: 2026-12-02] [keeps:: 1] [created::2026-11-23] [id:: sase_blog_drafts__recursive-sase-improvement] #prj_is_canceled [cancelled:: 2026-12-06] ^recursive-sase-improvement
	- 🧱 **BLOCKS:** [[#^wave-1]]
	- 🥀 **ROTTEN LOG**
		- *2026-12-02 06:57* — 🤷 no reason given · kept 1× in Ready
- [-] #task Earlier hand-dropped idea [created:: 2026-11-24] [cancelled:: 2026-11-25] ^old-drop
	- ❌ **CANCEL LOG**
		- *2026-11-25 14:10* — Cut from scope
```

Notice every detail:
- `^prj` carries the single `❌ **CANCEL LOG**` entry (`decisions:task-block-anatomy` order preserved: `DEPENDS ON` → `BLOCKS` → `CANCEL LOG`).
- `^recursive-sase-improvement` flips `[?]` → `[-]`, strips `#prj_is_blocked` and stale `[unblocked:: 2026-12-06]`, gains `#prj_is_canceled` and `[cancelled:: 2026-12-06]`, keeps `[fresh::]`, `[keeps::]`, `BLOCKS:`, and `ROTTEN LOG` completely intact, and adds **no Cancel Log bullet**.
- `^old-drop` (previously hand-canceled) is **untouched** — no `#prj_is_canceled` tag, original `[cancelled:: 2026-11-25]` date preserved.
- `[[sase_blog#^v1-draft]]` (external dependent outside `sase_blog_drafts.md`) still receives normal cancel recovery!
- `bob task archive` (`collect_done`) already skips finished project notes via `project_is_finished` (`src/native/projects/scan.rs:30-46`), so all 35 tasks stay right inside `sase_blog_drafts.md` under `### Done & Canceled`, ready for clean local reversal if `^prj` is ever reopened.

### If `sase_blog_drafts#^prj` Is Reopened Later

When `^prj` returns to an open lane (e.g. `Alt+]` → `[ ]`, which reconcile immediately resolves back to `[?]` because `sase_blog_annotations__prj` is still open):
- All 35 `#prj_is_canceled` tasks strip `[-]`, `[cancelled:: 2026-12-06]`, and `#prj_is_canceled`, and in the **same reconcile pass** re-derive `[?]` + `#prj_is_blocked` (or `[ ]` if `^prj` is unblocked and the child has no own blocker), settling straight back into `### Blocked` (or `## Tasks`).
- Zero `[unblocked::]` tickler flood, zero cancel log bullets left behind, and `^old-drop` stays `[-]` under `### Done & Canceled`!

---

## 6. Recommended Architecture & Implementation Blueprint

### 6.1 Canonical State Model and Reconcile Routing

The cleanest architectural foundation is replacing the binary `recognised: bool` in `src/native/project_dependencies/blocking.rs` with an explicit three-state `ProjectLifecycleState` derived strictly from the `^prj` task line (never suppressed by frontmatter `status:`) and propagated down `parent:` links (`src/native/project_dependencies/tree.rs`):

```rust
pub(crate) enum ProjectLifecycleState {
    /// ^prj is open ([ ], [*], [/], [?]) and no ancestor project is canceled.
    Open { blocked_reasons: ProjectBlockReasons },
    /// ^prj is checked ([x] or [X]) and no ancestor project is canceled.
    Done,
    /// ^prj itself is canceled ([-]) or inherits cancellation from a canceled ancestor.
    Canceled {
        /// Vault-relative path of the root canceled project whose ^prj owns the Cancel Log.
        root_project_path: PathBuf,
        /// True when this project is a descendant canceled via `parent:` cascade (so its own ^prj gets `#prj_is_canceled`).
        inherited_from_ancestor: bool,
    },
}
```

**Precedence rule across ancestors:** Cancellation dominates blocking. If parent project `A` is `Canceled` and child project `B` is currently `Open` (even `[?]` with `#prj_is_blocked`), `B` resolves to `Canceled { root_project_path: A, inherited_from_ancestor: true }`. If `B` was *already* `Done` (`[x]`) or independently `Canceled` (`[-]` without `#prj_is_canceled`) before `A` was canceled, `B` keeps its own terminal state and is **not** tagged `#prj_is_canceled`, so reopening `A` will never reopen a subproject that was already finished or separately dropped!

**Figure 2 — Resident routing rules in `bob task reconcile`.** Reconcile drives cascade and reversal from the `^prj` line alone: only open tasks gain `#prj_is_canceled` on cancel, only `#prj_is_canceled` tasks reopen when `^prj` returns to an open lane, and moving `^prj` to Done never reopens canceled children.

```mermaid
---
title: "How does reconcile route each resident task?"
accTitle: "Resident routing rules during project cancel and reopen"
accDescr: "Three-step decision ladder showing how bob task reconcile preserves done and manual cancellations, cascades cancellation when ^prj is canceled, keeps tagged tasks closed if ^prj becomes Done, and auto-reverses #prj_is_canceled tasks when ^prj reopens."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 230
---
flowchart TD
  Q1{{"`**Done [x] or manual [-]?**`"}}
  Q2{{"`**Is ^prj canceled [-]?**`"}}
  Q3{{"`**Is ^prj Done [x]?**`"}}
  A_KEEP["`**Leave untouched**<br/>Never cascade or reopen`"]
  A_CASC["`**Cascade cancel**<br/>Set [-], strip #prj_is_blocked,<br/>add #prj_is_canceled`"]
  A_DONE["`**Guard Done project**<br/>Keep #prj_is_canceled closed`"]
  A_REV["`**Reopen if tagged**<br/>Strip [-], [cancelled::], tag;<br/>re-derive [?] or [ ] same pass`"]

  Q1 -->|Yes| A_KEEP
  Q1 -->|No| Q2
  Q2 -->|Yes| A_CASC
  Q2 -->|No| Q3
  Q3 -->|Yes| A_DONE
  Q3 -->|"No (^prj open)"| A_REV

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3

  class Q1,Q2,Q3 decision
  class A_CASC,A_REV outcome
  class A_KEEP,A_DONE muted
  class A_CASC proposed
  class A_DONE proposed
  class A_REV proposed
```

### 6.2 Single-Pass Atomic Ordering Inside `bob task reconcile`

To avoid intermediate flicker (e.g., Wave-2 tasks briefly looking Ready before re-blocking, or `status_groups` running twice), execute five ordered phases inside one `bob task reconcile` run:

1. **Resolve project tree lifecycle (`project_dependencies/tree.rs`):** Scan all project notes, inspect each `^prj` line (ignoring frontmatter `status:` so `bob projects sync` never hides a freshly canceled or freshly reopened `^prj`), and compute `ProjectLifecycleState` top-down along `parent:` links (with cycle guard, matching existing `PROJECT_SUBTREE_MAX_DEPTH = 16`).
2. **Cascade-cancel pass:** For every project in `ProjectLifecycleState::Canceled`:
   - If `inherited_from_ancestor` and `^prj` is open: rewrite `^prj` to `[-]`, strip `#prj_is_blocked` and `[unblocked::]`, add `#prj_is_canceled` + `[cancelled:: today]`.
   - For every open resident `#task` (`[ ]`, `[*]`, `[/]`, `[?]`) in the note (including recurring residents, without spawning a next occurrence): rewrite to `[-]`, strip `#prj_is_blocked` and `[unblocked::]`, add `#prj_is_canceled` + `[cancelled:: today]`.
   - Collect all newly closed task block IDs (including `^prj` and residents) for safe live-Pomodoro link pruning and snooze cleanup.
3. **Auto-reversal pass:** For every project in `ProjectLifecycleState::Open`:
   - If a descendant `^prj` carries `[-] #prj_is_canceled` and has no canceled ancestor: rewrite via `reopen_task_root_line` (`[-] → [ ]`, strip `[cancelled::]` and `#prj_is_canceled`).
   - For every resident carrying `[-] #prj_is_canceled`: rewrite via `reopen_task_root_line` (`[-] → [ ]`, strip `[cancelled::]` and `#prj_is_canceled`), **without** writing `[unblocked::]`.
   - For any non-project note (e.g., if a `#prj_is_canceled` task was copied/moved manually out of a project): strip orphan `#prj_is_canceled` without changing its `[-]` status, or leave manual edits clean.
4. **Standard blocking & dependency pass:** Re-compute open IDs and `ProjectBlockReasons` on the post-Phase-2/3 document state.
   - Reopened children with open `dependsOn`, future `[scheduled::]`, or a blocked `^prj` land directly on `[?]` (with `#prj_is_blocked` if project-blocked) in the same write — **zero intermediate Ready state and zero `[unblocked::]` writes**.
   - External dependents outside the canceled project subtree whose prerequisites were canceled in Phase 2 still recover to `[ ]` + `[unblocked:: today]` normally.
   - Internal dependents inside the canceled project subtree are already `[-]` from Phase 2, so they are skipped and never falsely unblocked.
5. **Cleanup & regrouping pass:** Prune live Pomodoro links (preserving authored child notes per `decisions:consumption-keeps-notes-and-recorded-time` — fixing `src/native/task_status_hooks/structure.rs:211-241`), clean snooze entries for canceled tasks (`src/native/snooze/plan.rs:562`), and run `task_status_groups::transform` so canceled children settle into `### Done & Canceled` and reopened children return to `## Tasks` / `### Blocked`.

### 6.3 Token Placement & Tag Invariants

- **Canonical token:** Exact whole tag `#prj_is_canceled` (matched with the same boundary regex as `#prj_is_blocked`: `(?:^|[\s([{])#prj_is_canceled(?=$|[\s)\]},.;:!?])`). Never matches `#prj_is_canceled_old`.
- **Canonical placement:** Exact same slot as `#prj_is_blocked` (immediately before `[cancelled:: YYYY-MM-DD]` and trailing `^block-id`, or right where `#prj_is_blocked` was stripped).
- **Mutual exclusion:** A line NEVER carries both `#prj_is_blocked` and `#prj_is_canceled`. Cancel strips `#prj_is_blocked` (and `#awaiting_reply`? Keep `#awaiting_reply` intact on disk so if `^prj` is reopened, Gmail reply-wait state isn't silently lost — `decisions:gmail-reply-wait-is-a-tagged-hold`! While the task is `[-]`, `#awaiting_reply` is inert).
- **Root invariant:** The root canceled `^prj` (the one the user explicitly canceled) **never** carries `#prj_is_canceled`. Only its cascaded residents and cascaded descendant subprojects (`^prj` + residents) carry `#prj_is_canceled`.

### 6.4 All Entry Points & Cross-Repository Touchpoints

| Layer / Repo | Module / File | Required Change |
| --- | --- | --- |
| **`bob-cli`** | `src/native/project_dependencies/{blocking.rs, tree.rs}` | Replace binary `recognised` with `ProjectLifecycleState { Open, Done, Canceled }` derived from `^prj` line + `parent:` tree propagation. |
| **`bob-cli`** | `src/native/task_status_hooks/{sync.rs, reconcile.rs, compose.rs, structure.rs}` | Implement Phase 2 (cascade-cancel) & Phase 3 (auto-reverse on open `^prj`, guard on `[x]` `^prj`); fix `structure.rs:211-241` to keep authored child notes when pruning canceled Pomodoro links. |
| **`bob-cli`** | `src/native/task_cancel/{mod.rs, line.rs, recovery.rs, prune.rs}` | Extend `task_cancel` planner to expand open residents + open descendant subprojects when canceling a `^prj` task; remove `cancelled_projects` resident-unblocking; prune Pomodoro links & snooze entries for the entire canceled set; keep external dependent recovery intact. |
| **`bob-cli`** | `src/native/task_complete/{successors.rs, offer_close.rs}` & `src/native/capture/{relations_cancel.rs, offer_verdicts.rs}` & `src/native/capture_complete/cancel.rs` | Retire `VerdictKind::Recover("cancelled_project")` for residents of canceled projects; wire project cascade into relation cancel-labels and offer-close cancel; update copy from `"its N open tasks stay open"` → `"cancels N open tasks"`. |
| **`bob-cli`** | `src/native/task_move/plan.rs` | Strip `#prj_is_canceled` if a task is moved out of a canceled project (and refuse moving open tasks into a project whose `^prj` is `[-]`, mirroring `dest_prj_is_blocked`). |
| **`bob-cli`** | `src/native/gmail/sync/reopen_plan.rs` | Skip auto-reopening a `[-]` resident carrying `#prj_is_canceled` when a Gmail reply arrives (surface a warning/log entry instead of resurrecting work inside a canceled project). |
| **`bob-plugins`** | `bob-navigation-hotkeys/src/{217-project-subprojects.js, 240-cancel-and-lanes.js, 305-relation-stage-copy.js, 428c-relation-move-preview.js, 540-*, 550-*, 551-*, 596-*}` | Add pure project-cancel cascade planner reusing `217-project-subprojects.js`; show blast-radius preview, `#ref`/subproject caveats, mega-project confirm step, and Gmail close guard; write cascade immediately + settle + prune Pomodoro links. |
| **`bob-plugins`** | `task-status-cycler/src/{050-picker-and-links.js, 088-project-blocking.js, 150-plugin-commands.js}` | Stop `088` from unblocking residents when `^prj` cancels; fix `050` local fallback to strip `[cancelled::]` on reopen; guard `Alt+[` on open `^prj` with open children; refuse cycling `#prj_is_canceled` residents while `^prj` is canceled; optionally trigger immediate reopen cascade when `Alt+]` reopens `[-]` `^prj`. |
| **`bob-plugins`** | `bob-ledger-tools/src/{142c..142h, 272c, 272d}` & `styles.css` | Render outlined muted upward chevron (`^`) on `[-] #prj_is_canceled` rows in Live Preview, Reading View, and `ul.plugin-tasks-query-result`; transform `#prj_is_canceled` token into clickable `via ^prj` micro-pill; compute 1-hop tooltip from `^prj`'s `❌ **CANCEL LOG**`. |
| **Docs & Memory** | `docs/{projects.md, blocked-marks.md, task-relations.md, task-dependencies.md}` + new `sase/memory/decisions/<slug>.md` | Document project-cancel cascade, `#prj_is_canceled` marks, and reversal invariants; record new accepted decision extending `decisions:projects-block-from-prj-line` and `decisions:subprojects-inherit-project-blocking`. |

---

## 7. Edge-Case Verification Matrix

| # | Scenario | Expected Behavior |
| --- | --- | --- |
| 1 | **Cancel blocked project (`sase_blog_drafts#^prj`)** | `^prj` → `[-]` + Cancel Log; all 35 `[?] #prj_is_blocked` children → `[-] #prj_is_canceled [cancelled:: today]` with zero child Cancel Logs; `sase_blog#^v1-draft` (external dependent) recovers; all 35 settle under `### Done & Canceled`. |
| 2 | **Pre-existing `[x]` and manual `[-]` children** | Completely untouched on cancel; remain `[x]` / `[-]` on reopen. Never receive `#prj_is_canceled`. |
| 3 | **3-level subproject tree (`sase_blog` → `sase_pre_blog` → `sase_better_plans`)** | Canceling `sase_pre_blog#^prj` cascades to `sase_pre_blog`'s residents AND to open subproject `sase_better_plans#^prj` + its residents (all tagged `#prj_is_canceled`, root `sase_pre_blog#^prj` untagged). Already-Done/Canceled sibling subprojects stay untouched. Reopening `sase_pre_blog#^prj` reverses the entire cascaded subtree. |
| 4 | **`^prj` cycled `[-]` → `[x]` (Done)** | `ProjectLifecycleState::Done` guard prevents auto-reopening `#prj_is_canceled` children — they remain closed under `### Done & Canceled`. |
| 5 | **Reopen `^prj` while `^prj` still has open `dependsOn`** | `#prj_is_canceled` children reopen and re-derive `[?] #prj_is_blocked` in the exact same reconcile pass — zero flash to Ready, zero `[unblocked::]` writes. |
| 6 | **Reopen `^prj` when `^prj` is unblocked** | Wave-1 children with no own deps land on `[ ]` (preserving their original `[fresh::]` and `[keeps::]`, no `[unblocked::]` tickler flood); Wave-2+ children with open local deps land on `[?]`. |
| 7 | **External task depended on a child inside canceled project** | Unblocks via cancel recovery when the project (and that child) cancels. If `^prj` is later reopened, `bob task reconcile` re-blocks that external task if it is still open (standard dependency reconcile). |
| 8 | **Raw/mobile edit (`- [-]` on `^prj`) + `bob tick`** | `bob projects sync` sets `status: canceled`, then `bob task reconcile` still recognizes `^prj`'s `[-]` state (ignoring frontmatter `status:`) and cascades all open children cleanly. |
| 9 | **Project has open Gmail-linked task** | Obsidian prompts `confirmMailCloseForPlugin` before canceling (since `bob gmail sync` archives threads when all linking tasks close). If a reply arrives later while `^prj` is still canceled, `gmail/sync/reopen_plan.rs` refuses to resurrect the `#prj_is_canceled` child. |
| 10 | **Project has open `#ref` tasks** | Cancel modal flags count (`N #ref tasks → abandoned on next ref sync`). Reopening `^prj` restores the `#ref` task to open, and `bob ref scan -w`'s `v2_task_status_signal` restores the reference note to `ready`. |
| 11 | **Project has open recurring task** | Unlike single-task cancel (which refuses), project cascade cancels the recurring child in place with `#prj_is_canceled` and spawns **no** next occurrence. Reopening `^prj` restores the recurring task intact. |
| 12 | **Live Pomodoro links in today's daily note** | Unclosed Pomodoro links pointing to `^prj` or any newly canceled child are pruned; authored child notes under those links are preserved (`decisions:consumption-keeps-notes-and-recorded-time`), and closed timed Pomodoros remain untouched. |
| 13 | **Manual reopen attempt on a `#prj_is_canceled` child** | `task-status-cycler` refuses `Alt+]` / `Alt+[` / `Ctrl+Enter` with Notice: `Project canceled · reopen ^prj in <file> to restore`. If manually edited raw while `^prj` stays `[-]`, next reconcile re-cascades it to `[-] #prj_is_canceled`. |
| 14 | **Move task out of / into a canceled project (`bob task move`)** | Moving a `#prj_is_canceled` task to an active note strips `#prj_is_canceled` (so it becomes an ordinary `[-]` task or reopened task if `-r`). Moving an open task *into* a project whose `^prj` is `[-]` is refused with a clear message. |

---

## 8. Phased Rollout Plan

1. **Phase 1 — `bob-cli` Core Cascade & Reconcile Authority:**
   - Implement `ProjectLifecycleState` + `parent:` cancellation inheritance in `project_dependencies/{blocking.rs, tree.rs}`.
   - Implement Phase 2 (cascade) & Phase 3 (selective auto-reversal + Done guard) in `task_status_hooks/`, fix `structure.rs` Pomodoro-note preservation, and update `task_cancel/`, `task_complete/successors.rs`, `capture/{relations_cancel.rs, offer_verdicts.rs}`, `capture_complete/cancel.rs`, `task_move/plan.rs`, and `gmail/sync/reopen_plan.rs`.
   - Ship unit & integration tests covering all 14 rows of the edge-case matrix (and flip `src/native/task_cancel/tests.rs:925-933` to assert cascade instead of resident unblocking).
2. **Phase 2 — `bob-plugins` Immediate Cascade, Reopen, and Safety Guards:**
   - Wire immediate cascade + blast-radius preview + mega-project confirm + Gmail guard into `bob-navigation-hotkeys` (Task Card Cancel and Relation Cancel-Labels).
   - Update `task-status-cycler` (`088` stop unblocking on `^prj` cancel, `050` strip `[cancelled::]` on local reopen fallback, `150` guard `Alt+[` on open `^prj` with children and refuse cycling `#prj_is_canceled` residents, plus immediate reopen cascade on `Alt+]` over `[-]` `^prj`).
3. **Phase 3 — `bob-ledger-tools` Visual Polish:**
   - Implement the outlined muted upward project chevron (`^`), clickable `via ^prj` provenance pill, one-hop `❌ **CANCEL LOG**` hover tooltip, and pure-CSS `ul.plugin-tasks-query-result` styling.
   - Deploy with `bob plugins sync`.
4. **Phase 4 — Verification, Docs, and Decision Record:**
   - Live verification on `[[sase_blog_drafts#^prj]]`: cancel via `Ctrl+Shift+P` → `x`, inspect all 35 rows under `### Done & Canceled` and `[[sase_blog#^v1-draft]]`, temporarily test reopen + `bob task reconcile` to verify lossless zero-log reversal, then re-cancel to complete `^fix-project-cancel`.
   - Update `docs/{projects.md, blocked-marks.md, task-relations.md, task-dependencies.md}` and record the new accepted decision note.

---

## 9. Summary of Recommendation

Adopt **Approach D (`#prj_is_canceled` machine-owned tag twin on standard `[-] [cancelled:: YYYY-MM-DD]` lines)** with:
- **Subproject tree cascade** along `parent:` links (`ADJ-2`),
- **Immediate cascade on managed cancel gestures + `bob task reconcile` keyed to `^prj` as convergence and auto-reversal authority** (`ADJ-3`),
- **Proportional blast-radius previews, mega-project confirmation, `Alt+[` guard, and Gmail/`#ref`/recurring/Pomodoro safeguards** (`ADJ-4`, `ADJ-5`),
- **Strict Done-guard & no-tickler-flood reversal semantics** (`ADJ-6`), and
- **Bob's native visual language** — muted upward project chevron checkbox + clickable `via ^prj` micro-pill + 1-hop `^prj` Cancel Log hover tooltip (`ADJ-1`).

This turns project cancellation from a leaky, bug-prone workaround into a first-class, reversible, visually unmistakable twin of Bob's existing project-blocking design.
