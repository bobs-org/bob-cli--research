# Should you move `^v1-draft` to a project — and how should you structure it?

> **Research question:** Evaluate `sase_blog#^mv-v1-draft-to-prj` (`Move [[sase_blog#^v1-draft]] to a project!`): is promoting `^v1-draft` into its own Bob subproject a good idea or another planning trap, and what is the best way to structure the new project into tasks?

## Bottom line

**Yes — promote `^v1-draft` to `sase_blog_v1_draft.md`, but cap setup at 10 minutes and run it as a 4-stage rolling wave (9 tasks created today, never more than 5 Ready at once).**

Promoting `^v1-draft` is the right move in Bob for three concrete mechanical reasons — and dangerous for one empirical reason from your own vault history:

1. **It unlocks leaf-project keep-moving offers (`⏭`).** `sase_blog.md` sets `root: true`, so it is a root project and *never* fires keep-moving successor offers (`docs/task-dependencies.md §12.15`). A child `sase_blog_v1_draft.md` without `root: true` is a **leaf project**: every time you finish a triage batch or dictation sitting, Bob offers the next Ready sittings automatically — zero intra-stage `DEPENDS ON` chains needed — while Pomodoro time still rolls up to `sase_blog` and tasks still inherit `theme: WRITE`.
2. **It protects `sase_blog.md`'s 5-task Ready cap and closes a structural gap.** `sase_blog.md` already holds 12 open tasks (6 Next/WIP, 6 Blocked) and organizes every other phase as a sibling subproject (`sase_blog_annotations` ✅, `sase_blog_drafts` ❌, `sase_pre_blog` ⛓️, `sase_blog_launch` ⛓️). Giving v1 drafting its own note keeps `sase_blog` a clean hub and turns closing the last drafting task into an automatic `project_finished` pull-in that unblocks pre-blog and launch in one gesture.
3. **It exposes two real dependency bugs you should fix during the move:** `^intro-v1` currently sits *downstream* of `^v1-draft` (so `sase_blog_launch` would unblock before the intro exists), and `^ref-agentic-software-engineering` is circularly blocked on `^v1-draft` even though `inspired_by_the_sase_paper` cites it.
4. **The real risk is repeating `sase_blog_drafts`.** Across all 105 projects in `~/bob`, your 52 completed projects have a **median of 4 total tasks** (and `sase_blog_annotations` finished 17 flat, dependency-free tasks in 2 days), while `sase_blog_drafts` is your vault's largest canceled project (**36 tasks, 32 `DEPENDS ON` lines, 7 serialized waves, 1 task completed — the task that created the other 35**). Meanwhile, today's daily intention (`2026/20261207.md`) is *"Finish labeling all zettel as either anchor, fold, later, or cut!"* and all **73** records in `sase_blog_zettel` are still `status: seed`. **Do not pre-build dictation tasks today** — create only the 5 Stage 1 triage/example tasks, 1 Spine Gate, and 3 blocked finish placeholders, then spend the rest of today finishing triage.

---

## 1. Why promoting `^v1-draft` wins — and what changes in the graph

```mermaid
---
title: "How does promoting ^v1-draft change the sase_blog graph?"
accTitle: "Before and after promoting ^v1-draft to a leaf subproject"
accDescr: "Today ^v1-draft sits inside root project sase_blog, blocking pre-blog and launch, placing ^intro-v1 after the launch gate, and creating a circular block on the SASE paper. In the proposed layout, sase_blog_v1_draft is a leaf subproject under sase_blog with a 5-task Ready cap and keep-moving offers, moving ^intro-v1 inside before ^prj closes and detaching the SASE paper."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 185
---
flowchart TD
  subgraph TODAY["Today: ^v1-draft inside sase_blog (root, 12 open)"]
    T_V1["`**^v1-draft task**<br/>Blocked by ^mv-v1-draft`"]
    T_DOWN["`**pre_blog & launch**<br/>Wait on ^v1-draft`"]
    T_INTRO["`**^intro-v1 (outside)**<br/>Unblocks after launch`"]
    T_PAPER["`**SASE paper ref**<br/>Circular block`"]
    T_V1 -->|"blocks"| T_DOWN
    T_V1 -->|"blocks"| T_INTRO
    T_V1 -->|"circular"| T_PAPER
  end

  subgraph PROP["Proposed: sase_blog_v1_draft (leaf, cap 5, keep-moving)"]
    P_SUB["`**^prj + rolling tasks**<br/>Inherits WRITE & stats root`"]
    P_INTRO["`**^intro-v1 (inside)**<br/>Last task before ^prj`"]
    P_DOWN["`**pre_blog & launch**<br/>Wait on full v1 + intro`"]
    P_PAPER["`**SASE paper ref**<br/>Detached in sase_blog`"]
    P_SUB -->|"contains"| P_INTRO
    P_SUB ==>|"^prj blocks"| P_DOWN
    P_SUB -.->|"unblocks"| P_PAPER
  end

  TODAY -.->|"Promote + fix 2 deps"| PROP

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3

  class T_V1,T_DOWN focus
  class T_INTRO,T_PAPER risk
  class P_SUB,P_INTRO,P_PAPER,P_DOWN outcome
  class P_SUB proposed
  style TODAY fill:none,stroke:#6B7280
  style PROP fill:none,stroke:#2E7D4F
```

*Figure 1. Promoting `^v1-draft` into a leaf subproject unlocks keep-moving offers and isolates the 5-task Ready cap, while moving `^intro-v1` inside fixes premature launch unblocking and detaching the SASE paper breaks a circular dependency. Verified with Mermaid CLI 12.0.0 under the Highlights PDF config (SVG 784.4 × 929.2 px, fit 83.2%).*

### Comparing the three structural options

| Dimension | Option A: All-up-front subproject (15+ tasks today) | Option B: Stay in `sase_blog.md` (cancel `^mv-v1-draft-to-prj`) | **Option C (Recommended): Rolling-wave leaf `sase_blog_v1_draft`** |
| --- | --- | --- | --- |
| **Tasks created today / total** | 15–18 / 15–18 | 5–6 / ~10 | **9 today / ~13 total** |
| **Peak Ready tasks** | 10–15 → **CROWDED** (>5 cap) | Shares 5-cap with 12 existing tasks → **CROWDED** risk | **5 exact** (never trips `CROWDED`) |
| **Keep-moving offers (`⏭`)** | Yes (leaf) | **No** (`sase_blog` has `root: true`) | **Yes** (leaf under `sase_blog`) |
| **Pre-triage churn risk** | High (4 sections projected to lose all anchors) | Low | **Zero** (dictation tasks created at Spine Gate) |
| **Morning review tax** | High (`freshness.interval = 3d` across unstarted tasks) | Medium (mixed with refs & meta tasks) | **Minimal** (future stages stay Blocked) |
| **Vault precedent match** | Matches failed `sase_blog_drafts` (36 tasks, 32 deps, 0 drafts) | Works for tiny 3-task bursts | Matches `sase_blog_annotations` (flat, 0 intra-stage deps, finished in 2d) + `bob` leaf-project design |

**Key Bob mechanics that favor Option C** (verified against live config, `bob-cli` docs, and governing decision records):

- **Per-note Ready cap (`decisions:note-ready-cap-counts-the-lane`):** `bob ready` enforces a soft cap of **5 Ready tasks per note** (`CROWDED 0 ✓` across your vault today). Keeping at most 5 unblocked tasks in `sase_blog_v1_draft` avoids crowding while `Blocked` future-stage tasks cost zero Ready budget and zero 3-day freshness review (`freshness.interval: 3`, `decay: 2 keeps` in `~/.config/bob/config.yml`).
- **Keep-moving vs. dependency chains (`docs/task-dependencies.md §12.15`, `decisions:unblocked-tasks-are-offered`):** Inside `sase_blog_drafts`, Wave 1's four tasks sat in unstarted `() — WRITE` placeholders across 8 straight days (Nov 25–Dec 2) while 31 downstream tasks sat behind 32 dependency lines. In a leaf project with flat intra-stage tasks, Bob's `Keep sase_blog_v1_draft moving` picker gives you continuous pull-in momentum *without* locking section order, preserving the Dec 4/6 "energy order" drafting rule.
- **Requirements instead of micro-tasks (`decisions:task-reqs-are-met-with-their-task`):** Put per-section checklists and beat lists as `- [ ]` **Requirements** under each grouped task (and completion criteria on `^prj`). Requirements carry no lane, freshness, decay, or Ready-cap weight and close automatically with their owner.
- **Clean pivot & finish semantics (`decisions:project-cancel-takes-its-work`, `docs/task-dependencies.md §12.10`):** While tasks remain open, `sase_blog_v1_draft#^prj` stays `#hide`n (no daily `PROJECTS` walk nagging — `decisions:recurring-occurrences-walk-when-due`). When the last task closes, Bob un-hides and offers `^prj` automatically; closing `^prj` unblocks `sase_pre_blog` and `sase_blog_launch`.

---

## 2. How to structure `sase_blog_v1_draft` into tasks

Use a **four-stage rolling wave** that directly matches your Dec 7 annotation (`^tasks-groups`: *"Create tasks for groups of sections!"*), your Dec 7 daily intention (*"Finish labeling all zettel"*), and the consolidated Dec 6 anchor/fold plan.

```mermaid
---
title: "How does a four-stage wave stay under the 5-task Ready cap?"
accTitle: "Four-stage rolling-wave task structure for sase_blog_v1_draft"
accDescr: "Stage 1 starts with five parallel Ready tasks: four triage batches covering all 73 seeds plus the tracks and subtracks worked-example anchor. When all five close, Stage 2 locks the spine and spawns four parallel dictation tasks in Stage 3. When all four close, Stage 4 runs whole-read rewrite, intro v1, and machine verification sequentially before closing ^prj to unblock pre-blog and launch."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 230
---
flowchart TD
  S1A["`**Stage 1: 4 Triage Batches**<br/>73 seeds (13+20+14+26), 0 deps`"]
  S1B["`**Stage 1: Worked Example**<br/>Tracks/subtracks anchor (5th Ready)`"]
  GATE["`**Stage 2: Lock Spine (1 Blocked)**<br/>Sync album, audit anchors, spawn Stage 3`"]
  D1["`**Stage 3: Voice & Core (2 Ready)**<br/>Close/Not-ready; Core/Memory/TUI`"]
  D2["`**Stage 3: Runtime & Story (2 Ready)**<br/>Turns/Gates/Bench; How I Use`"]
  S4["`**Stage 4: Finish Chain (3 sequential)**<br/>Rewrite aloud → Intro v1 → Machine Verify`"]
  PRJ["`**Close ^prj Pull-In**<br/>Unblocks sase_pre_blog & launch`"]

  S1A -->|"all 5 close"| GATE
  S1B -->|"all 5 close"| GATE
  GATE -.->|"creates 4 flat tasks"| D1
  GATE -.->|"creates 4 flat tasks"| D2
  D1 -->|"all 4 close"| S4
  D2 -->|"all 4 close"| S4
  S4 ==>|"empties project"| PRJ

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3

  class S1A,S1B,D1,D2 focus
  class GATE decision
  class S4,PRJ outcome
  class D1,D2 proposed
```

*Figure 2. Four stages keep at most five tasks Ready at once, using parallel keep-moving offers within triage and dictation stages and creating dictation tasks only after triage reveals which sections survive. Converging arrows require all upstream tasks to close before the next gate opens. Verified with Mermaid CLI 12.0.0 under the Highlights PDF config (SVG 580 × 1062 px, fit 84.1%).*

### Stage-by-stage task blueprint

#### Stage 1 — Triage & Worked Example (**5 Ready tasks today**, 0 internal deps)

Covers **all 73 live `seed` records** in `sase_blog_zettel` (including today's newly added `the_auto_directive`) in 4 balanced section groups (~15–20 min each), plus your chosen `how_i_use_sase` worked-example anchor (`^tracks-subtracks`):

| Task ID | Scope | Exact live cards | Notes |
| --- | --- | --- | --- |
| `^triage-framing` | Narrative frame & close: `intro` (3) + `how_i_use_sase` (3) + `not_ready` (3) + `close` (4) | **13 seeds** | Highest leverage first: includes 6 of your 9 pre-picked anchors + your Dec 6 decisions (no polls CTA, `delete_stuff` example, drop "never ready for individual use"). |
| `^triage-core` | Core pitch, prompts & memory: `what` (6) + `macros` (7) + `the_agent_cli` (4) + `memory` (3) | **20 seeds** | Remaining 3 pre-picked anchors + `glossary_and_decisions_memory_webs`; move `why_a_tui` → `section: tui`; rewrite `optimal_experience` into `mayor_vs_cockpit`. |
| `^triage-runtime` | Execution model, gates & TUI: `turn` (8) + `gate` (5) + `tui` (1) | **14 seeds** | Anchors `agents_are_single_turn` + `plan_mode_is_a_gate`; apply verified gate wording fixes (`approve`, tale-only, staged handoff). |
| `^triage-workbench-future` | Artifacts, workbench, config & future: `plan` (6) + `project` (6) + `automation` (4) + `future` (10) | **26 seeds** | Fast bulk sweep: absorbs `^mark-future-records` (caveat below) and parks `Later`/`Cut` cards; anchors `the_machine_is_the_bottleneck` (and conditionally `host_owned_completion`). |
| `^tracks-subtracks` | Create new `how_i_use_sase` anchor from the album tracks & subtracks epics | **+1 anchor** | Moved from `sase_blog.md`; supersedes `^one-bob-e2e-feature`. After this, freeze capture. |

> **Two quick answers from your Dec 7 triage highlights:**
> - **What are "host note" and "cross-section `section:` move"?** When marking a card `fold`, add `--note "Folds into [[sase_blog_zettel/<host>]]"` so the fold is never orphaned during dictation; if that host lives in a different section, also update `--set section=<host-section>` so the fold shows up on the host's track page (`tracks/section/...`) when you dictate from it.
> - **Editorial check on `^mark-future-records` ("Mark all future records as Fold"):** Marking all 10 `future` cards as `fold` obligates you to name a host anchor for all 10 (~350 words of roadmap right before *"I'm out of tokens"*). Yesterday's triage suggested `Later`/`Cut` for 8 of them and `Fold` for only `evals` and `remote_machines`'s shipped `%dispatch` half — keep `Later`/`Cut` on the table during `^triage-workbench-future` so folds stay genuinely folded.

#### Stage 2 — Spine Gate (**1 Blocked task**, created today)

- **`^lock-spine`** (`DEPENDS ON:` all 5 Stage 1 tasks)
  - `- [ ] Run bob albums sync and confirm 0 seed records remain`
  - `- [ ] Read sase_blog_zettel/tracks/status/anchor.md top-to-bottom (adjust to ~14–16 anchors if essay doesn't hang together)`
  - `- [ ] Rewire sase_blog_contents.md: add 1-line thesis, link or drop the 7 currently unlinked records, dissolve 0-anchor headings, put → lines in pedagogical order`
  - `- [ ] Create ONLY the surviving Stage 3 grouped dictation tasks (target: 4 flat tasks, 0 internal deps) and point ^checkpoint-and-rewrite at them`

#### Stage 3 — Grouped Section Dictation (**~4 Ready tasks**, created *just-in-time* at `^lock-spine`)

Do **not** create these today — let `^lock-spine` mint only the surviving thematic groups (each 1–2 🍅, ~2–5 anchors + folds, dictated in energy order straight into `sase_blog_contents.md` with `[VERIFY]` tags and cards flipped to `placed` on exit):

1. `^dictate-voice` *(start here)* — Conclusion + Why SASE is still NOT ready (~5 anchors)
2. `^dictate-core` — What is SASE? + Prompt language + Memory + TUI (~4–5 anchors)
3. `^dictate-runtime` — Turn/Session/Clan + Gates + Agent Workbench (~4 anchors)
4. `^dictate-how-i-use` — How I use SASE (`research_swarms` + tracks/subtracks worked example)

> **Cycle warning on `sase_pre_blog`:** Yesterday's report flagged three claim-changing tasks in `sase_pre_blog` (jobs only create beads, eval framework, security audit). **Never** add a `DEPENDS ON` link from a `sase_blog_v1_draft` task to a `sase_pre_blog` task — because `sase_pre_blog#^prj` already depends on `sase_blog_v1_draft#^prj`, that would create a circular deadlock (`decisions:subprojects-inherit-project-blocking`). Keep them as plain reminders inside the affected dictation task, or move any true pre-dictation blocker out of `sase_pre_blog` into `sase_blog`.

#### Stage 4 — Finish & Unblock (**3 sequential Blocked tasks**, created today)

1. **`^checkpoint-and-rewrite`** (`DEPENDS ON: [[#^lock-spine]]`, re-wired at Stage 2 to the 4 Stage 3 tasks) — Read full draft aloud, reverse-outline, apply anchor promotion/demotion dials, confirm 0 `seed`/`anchor`/`fold` records remain.
2. **`^intro-v1`** *(moved from `sase_blog.md`!)* (`DEPENDS ON: [[#^checkpoint-and-rewrite]]`) — Write intro last (pride paragraph, stats caveat, July-post relationship sentence, promise sentence, Getting Started link, provider list, "why" vs "that" I left Google).
3. **`^machine-verify`** (`DEPENDS ON: [[#^intro-v1]]`) — Agent lane (zero prose rewriting): resolve `[VERIFY]` tags against HEAD, check terminology (Macros, Patches, staged handoffs), verify footnote counts & copy-edit list, run one bounded reader-panel critique.

When `^machine-verify` closes, `sase_blog_v1_draft` is empty → Bob pulls in `sase_blog_v1_draft#^prj` → closing `^prj` unblocks `sase_pre_blog#^prj` and `sase_blog_launch#^prj` together.

---

## 3. Disposition of all 12 current `sase_blog.md` tasks

| Current task in `sase_blog.md` | Action | Why |
| --- | --- | --- |
| `^v1-draft` (`[?]`) | **Promote** via `<ctrl+shift+option+n>` → `sase_blog_v1_draft#^prj` | Becomes the new leaf subproject's lifecycle gate. |
| `^mv-v1-draft-to-prj` (`[*]`) | **Complete** right after seeding `sase_blog_v1_draft` | Unblocks `sase_blog_v1_draft#^prj` and pops the Successor Offer picker for Stage 1. |
| `^tasks-groups` (`[*]`) | **Complete** once the 4 triage batches exist | Directly implemented by Stage 1's 4 section-group tasks. |
| `^mark-future-records` (`[*]`) | **Merge into `^triage-workbench-future`** (or complete in 2 min) | Avoids a redundant micro-task outside the subproject. |
| `^tracks-subtracks` (`[*]`) | **Move** (`Ctrl+Shift+M`) into `sase_blog_v1_draft` Stage 1 | Part of Stage 1's 5-task Ready set. |
| `^intro-v1` (`[?]`) | **Move** into `sase_blog_v1_draft` Stage 4 (`DEPENDS ON: ^checkpoint-and-rewrite`) | Fixes launch unblocking before intro is written. |
| `^one-bob-e2e-feature` (`[?]`, Dec 10) | **Cancel** (`superseded by [[sase_blog_v1_draft#^tracks-subtracks]]`) | Decision already made (tracks & subtracks epics). |
| `^managed-agent-record` (`[?]`, Dec 12) | **Cancel** (or fold as a note on `interfaces`) | Your own Work Log doubts it, and capture is frozen. |
| `^ref-agentic-software-engineering` (`[?]`) | **Keep in `sase_blog.md`**, remove `DEPENDS ON: ^v1-draft` | Breaks the circular dependency; read optionally or hedge. |
| `^ref-sase-blog-zettel-anchor-fold-triage` (`[/]`) | **Keep in `sase_blog.md`** | Almost done reading; unblocks `^ref-sase-blog-zettel-261206`. |
| `^ref-sase-blog-zettel-261206` (`[?]`) | **Keep in `sase_blog.md`** (or cancel after triage) | Currently blocks `sase#^ref-sase-sh-publish-runway`; keep/re-wire intentionally. |
| `^ref-beyond-the-agent-harness` (`[*]`, keeps 2) | **Keep in `sase_blog.md`** | Optional citation read; don't let it clutter the drafting subproject. |

---

## 4. Exact 10-minute execution checklist (plus one live plugin gotcha)

1. **Promote `^v1-draft` first** (while `^mv-v1-draft-to-prj` is still open): place cursor on `sase_blog#^v1-draft` and run **Create project note from task** (`<ctrl+shift+option+n>`).
   - Verified in `bob-plugins` (`110-project-seed.js:937`, `667-plugin-project-promotion.js:573–586`): Bob automatically creates **`sase_blog_v1_draft.md`** with `parent: "[[sase_blog]]"` (leaf project) and rewrites every inbound `[[sase_blog#^v1-draft]]` / `[[#^v1-draft]]` link to `[[sase_blog_v1_draft#^prj]]`.
   - **Live plugin gotcha (`667-plugin-project-promotion.js:60`, `111-project-seed-reqs.js:690`):** Forward promotion strips `DEPENDS ON` lines but *not* generated `🧱 **BLOCKS:**` lines (unlike reverse conversion in `212-project-conversion.js:184`). Delete the stray copied `- 🧱 **BLOCKS:** ...` line from `sase_blog_v1_draft.md`'s `## Notes` section right after promoting.
2. **Add the 3 completion Requirements under `sase_blog_v1_draft#^prj`** (0 seed/anchor/fold left; full draft read aloud including intro; claims checked / `[VERIFY]` listed) and **seed the 9 Stage 1/2/4 tasks** (moving `^tracks-subtracks` and `^intro-v1` in via `Ctrl+Shift+M`, dropping `^intro-v1`'s old `^prj` dep and `^ref-agentic-software-engineering`'s `^prj` dep).
3. **Run `bob projects sync && bob task reconcile`** to add `sase_blog_v1_draft` to `sase_blog`'s `## Projects` callout, regenerate the real `🧱 **BLOCKS:**` mirror on `^prj`, and update derived `[dependsOn::]` fields.
4. **Close `^mv-v1-draft-to-prj` and `^tasks-groups`**, pick `^triage-framing` from the Successor Offer picker, and **finish all 73 seeds today** to hit your daily intention.

### Drop-in `## Tasks` skeleton for `sase_blog_v1_draft.md`

```markdown
- [ ] #task #prj Finish full v1 draft of blog post in [[sase_blog_contents]]! #hide ^prj
	- [ ] 0 seed, anchor, or fold records left in [[sase_blog_zettel]] (all placed, later, or cut)
	- [ ] Whole draft read aloud end-to-end (including intro)
	- [ ] Surviving claims verified against HEAD / `[VERIFY]` markers resolved

## Tasks

- [ ] #task Triage framing & close sections in [[sase_blog_zettel]] (13 seeds)! ^triage-framing
	- [ ] Mark pre-picked anchors first (research_swarms, sase_is_too_complex, ai_slop, tree_shaker, out_of_tokens, swes_only_build_factories_now)
	- [ ] Sweep intro (3), how_i_use_sase (3), not_ready (3), close (4) — host note on every fold
	- [ ] Record Dec 6 decisions as dated notes (no polls CTA, delete_stuff example, drop "never ready for individual use")
- [ ] #task Triage core pitch, macros, CLIs & memory in [[sase_blog_zettel]] (20 seeds)! ^triage-core
	- [ ] Sweep what (6), macros (7), the_agent_cli (4), memory (3)
	- [ ] Move why_a_tui → section: tui; rewrite optimal_experience into mayor_vs_cockpit
- [ ] #task Triage turns, gates & TUI in [[sase_blog_zettel]] (14 seeds)! ^triage-runtime
	- [ ] Sweep turn (8), gate (5), tui (1) — anchor agents_are_single_turn & plan_mode_is_a_gate
	- [ ] Apply verified gate claim fixes (approve, tale-only, staged handoff)
- [ ] #task Triage artifacts, workbench, config & future in [[sase_blog_zettel]] (26 seeds)! ^triage-workbench-future
	- [ ] Sweep plan (6), project (6), automation (4), future (10) — host note on every fold, park roadmap items as Later/Cut
	- [ ] Anchor the_machine_is_the_bottleneck (and host_owned_completion once claim is rewritten)
- [ ] #task Use tracks and subtracks epics to create new how_i_use_sase anchor record! ^tracks-subtracks
- [?] #task Lock [[sase_blog_contents]] spine and spawn Stage 3 dictation tasks! [type:: PLAN] ^lock-spine
	- ⛓️ **DEPENDS ON:** [[#^triage-framing]] • [[#^triage-core]] • [[#^triage-runtime]] • [[#^triage-workbench-future]] • [[#^tracks-subtracks]]
	- [ ] Run `bob albums sync` and confirm 0 seeds remain
	- [ ] Read `sase_blog_zettel/tracks/status/anchor.md` top-to-bottom (~14–16 anchors)
	- [ ] Rewire `sase_blog_contents.md` (1-line thesis, 7 unlinked cards, dissolve 0-anchor headings, pedagogical order)
	- [ ] Create ~4 flat grouped dictation tasks (0 internal deps) and point `^checkpoint-and-rewrite` at them
- [?] #task Whole-read checkpoint & rewrite aloud of [[sase_blog_contents]]! ^checkpoint-and-rewrite
	- ⛓️ **DEPENDS ON:** [[#^lock-spine]]
	- [ ] Read entire draft aloud and reverse-outline
	- [ ] Confirm 0 seed/anchor/fold cards left in [[sase_blog_zettel]]
- [?] #task Intro v1 (write last): pride paragraph + stats caveat + July-post link + promise sentence + Getting Started link; decide "why" vs "that" I left Google; full provider list ^intro-v1
	- ⛓️ **DEPENDS ON:** [[#^checkpoint-and-rewrite]]
- [?] #task Machine verification pass on [[sase_blog_contents]] (agent lane, no prose edits)! ^machine-verify
	- ⛓️ **DEPENDS ON:** [[#^intro-v1]]
	- [ ] Resolve `[VERIFY]` markers against HEAD & check Macros/Patches/staged-handoff terminology
	- [ ] Re-derive footnote stats, sweep copy-edits, run one bounded reader-panel critique
```

---

## Sources and verified evidence

- **Live vault audit (2026-12-07):** `~/bob/sase_blog.md`, `~/bob/sase_blog_drafts.md`, `~/bob/done/sase_blog_drafts_done.md`, `~/bob/sase_blog_annotations.md`, `~/bob/sase_blog_launch.md`, `~/bob/sase_pre_blog.md`, `~/bob/sase_blog_zettel.md` (73/73 `seed`, exact per-section counts), `~/bob/sase_blog_contents.md` (66/73 linked, 7 unlinked), `~/bob/2026/20261207.md` (daily intention & open Pomodoros), `~/bob/2026/20261125.md–20261202.md` (Wave 1 unstarted placeholders), vault-wide census across all 105 project notes (`bob projects list`, `bob plan`, `bob ready`, `bob freshness list`), `~/.config/bob/config.yml`.
- **Bryan's prior refs & annotations (`bob ref show`):** `ref/chat/sase_blog_zettel_anchor_fold_triage.md` (4 highlights/comments from Dec 7), `ref/chat/sase_blog_anchor_fold_playbook.md`, `ref/chat/sase_blog_from_album_to_v1.md`.
- **Bob CLI & plugin contracts (`bob-cli` workspace + linked `bob-plugins` checkout):** `docs/projects.md`, `docs/task-dependencies.md` (§12.10, §12.15, §13), `docs/plan.md`, `bob-plugins/plugins/bob-navigation-hotkeys/src/{110-project-seed.js, 111-project-seed-reqs.js, 120-project-notes.js, 212-project-conversion.js, 667-plugin-project-promotion.js}`.
- **Audited SASE memory (`sase memory read`):** `roster:decisions`, `decisions:note-ready-cap-counts-the-lane`, `decisions:projects-block-from-prj-line`, `decisions:subprojects-inherit-project-blocking`, `decisions:project-cancel-takes-its-work`, `decisions:unblocked-tasks-are-offered`, `decisions:recurring-occurrences-walk-when-due`, `decisions:task-reqs-are-met-with-their-task`, `decisions:album-subtracks-nest-by-choice-parent`, `decisions:prose-notes-are-owned-prose`, plus glossary strands (`leaf_project`, `project_note`, `project_task`, `top_level_project`, `task_requirement`, `album_note`, `album_track`, `album_subtrack`, `prose_note`).
