# Should `^v1-draft` become a project, and what tasks should it hold?

> **Research query:** Is working `sase_blog#^mv-v1-draft-to-prj` (move "Finish full v1
> draft of blog post!" into its own project) a good idea, and what is the best way to
> split that new project into tasks?

## Bottom line

**Yes, promote it. Spend no more than one Pomodoro on the move, and start the first
triage task in the same sitting.** The project is not what matters. What matters is
the size of each task inside it. Past containers didn't fail. The units of work did.

- **The work is project-sized.** Going from 73 seeds to a v1 draft takes about 18–20
  Pomodoros in three phases (decide, speak, finish). One task line can't track that,
  and `sase_blog` already holds 12 open tasks, ~80 lines of Notes, and two other
  sub-projects.
- **Bob makes the move cheap and reversible.** Ctrl+Shift+Alt+N creates
  `sase_blog_v1_draft.md`, turns each requirement under the task into a `## Tasks` row,
  carries the Depends-On line to `^prj`, and rewrites inbound `#^v1-draft` links (I
  checked this in the plugin source). Pressing the same hotkey on `^prj` reverses it.
- **The real risk is another planning loop, not the project.** This is the fourth
  restructuring in six months. Right now the PLAN task blocks `^v1-draft`, so no prose
  can move until the planning is finished. All 73 records are still `seed`, and the
  album freeze broke again today (record 73, `the_auto_directive`).
- **Split the work by decision batch and beat batch, never by record.** Use one anchor
  pass, five section-group sweeps, one whole-essay test, five group dictations with a
  checkpoint, then rewrite, agent checks, and the intro last. That is 15 new tasks, plus
  `^intro-v1` moved in. At most five are ever Ready at once.

## The evidence: drafting tasks rot, conversion tasks finish

![Bar chart. Zero-draft spike plus section waves, Oct 16 to Nov 20: 0 done, all 7 cancelled. sase_blog_annotations, Nov 20 to 22: 12 done, 5 cut, all resolved in 2 days. sase_blog_drafts, Nov 22 to Dec 6: 0 done, all 35 cancelled.](sase_blog_v1_project_tasks__cld_history.png)

*Every task batch that asked you to produce prose before deciding its scope ended with
zero tasks done. The one batch shaped as "take one input, make one output"
(annotation → record) finished in two days. Counts come from `done/sase_blog_done.md`,
`sase_blog_drafts.md`, and `sase_blog_annotations.md`.*

Three structures have been tried before:

| Structure | Unit of work | What happened |
| --- | --- | --- |
| `sase_blog_0` sub-project (Jun 24 → Oct 15) | the whole post | Retired back into `sase_blog` |
| Spike + zero-draft waves (Oct 23 → Nov 20) | a section, "dictate ≥150 words", **before triage** | 7 of 7 cancelled |
| `sase_blog_drafts` project (Nov 22 → Dec 6) | one record ("Draft or cut X") + 7 wave reviews | 35 of 35 cancelled, with Rotten Log decay on the Ready ones |

Meanwhile about 20 "add a record / restructure the album" tasks and 9 research reads
were completed. The spine (`sase_blog_contents.md`) still holds two intro paragraphs and
17 `TODO` lines. **Structuring is where your energy goes easily, and prose is where it
stalls.** So the new project should do two things: make every decision cheap, and make
every prose task small and pre-decided.

## Is promoting it a good idea?

| For | Against (and the guard) |
| --- | --- |
| A `^prj` gives you a mechanical definition of done. The anchor/fold playbook's version is "no record is `seed`, `anchor`, or `fold`", and the album tally becomes the burn-down meter. | It's the 4th container, which echoes the history above. **Guard:** no per-record tasks and no wave chains. |
| `sase_blog` is `root: true`, so a child project is a **leaf project**. Closing a sitting's last Task Link then offers that project's next Ready tasks as keep-moving offers. `sase_blog` itself never gets those offers. | A PLAN task sits on the critical path. **Guard:** limit it to 25 minutes and begin the anchor pass in the same Pomodoro. |
| Its own per-note Ready cap (default 5, `decisions:note-ready-cap-counts-the-lane`) keeps v1 work apart from launch and pre-blog clutter. | The freeze keeps breaking. **Guard:** add a one-line rule to the new `^prj`: new ideas become dated notes on existing records. |
| One hotkey both ways, and inbound links are repointed. | Two dependency traps exist. See [Gotchas](#gotchas-before-you-press-ctrlshiftaltn). |

## The task structure

### Five section groups (answers `^tasks-groups`)

Each group serves the same purpose twice: one **sweep** task to decide, then one
**dictation** task to speak. The groups follow the album's `section` keys. The anchors
come from the consolidated verdict sheet in `sase_blog_zettel_anchor_fold_triage`.

| Group | Album sections | Records | Anchors (verdict sheet) | Sweep | Dictate |
| --- | --- | ---: | --- | ---: | ---: |
| **G1 The bets** | `intro`, `what`, `tui`, `the_agent_cli`, `automation` | 18 | `sase_is_a_meta_harness`, `mayor_vs_cockpit`, `why_a_tui` | 1 🍅 | 2 🍅 |
| **G2 Agents** | `macros`, `turn` | 15 | `agents_are_single_turn` (+ the macros beat hosted by `agent_control_flow`) | 1 🍅 | 1 🍅 |
| **G3 Memory and gates** | `memory`, `gate`, `plan` | 14 | `glossary_and_decisions_memory_webs`, `plan_mode_is_a_gate` | 1 🍅 | 1–2 🍅 |
| **G4 Workbench, how I use** | `project`, `how_i_use_sase` | 9 + 1 new | `the_machine_is_the_bottleneck`, `host_owned_completion`, `research_swarms`, the worked-example record (`^tracks-subtracks`) | ½ 🍅 | 2 🍅 |
| **G5 Honest end** | `not_ready`, `future`, `close` | 17 | `sase_is_too_complex`, `ai_slop`, `swes_only_build_factories_now`, `tree_shaker_not_a_jelly_maker`, `out_of_tokens` | 1 🍅 | 2 🍅 |

The totals are 73 records and 15 anchors. That is 4.5 Pomodoros of sweeps and 8–9 of
dictation.

**Why the anchor pass comes before the sweeps:** about eight folds have hosts in
*another* group (for example, `usage_limits_and_api_costs` → the machine beat,
`finalizers` → `host_owned_completion`, `optimal_experience…` → `mayor_vs_cockpit`).
When all 15 anchors exist first, every sweep can name any host, and the sweeps can then
run in any order.

### The task graph

```mermaid
---
title: "What should the v1-draft project hold, in what order?"
accTitle: "Proposed task graph for the SASE blog v1-draft project"
accDescr: "Three phases run in order. Decide: an anchor pass, five section-group sweeps, and a whole-essay test. Speak: three group dictations, a whole-read checkpoint, then two more dictations. Finish: a read-aloud rewrite, an agent check lane, and reading the SASE paper unblock the intro, written last."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 14
    wrappingWidth: 170
---
flowchart TD
  subgraph DECIDE["1 · Decide (triage), about 6 Pomodoros"]
    direction LR
    T0["`**Anchor pass**<br/>14 anchors, 1 new`"]
    SW["`**5 group sweeps**<br/>Fold, later, or cut`"]
    WT["`**Whole-essay test**<br/>Rewire the spine`"]
    T0 --> SW --> WT
  end
  subgraph SPEAK["2 · Speak (dictation), about 8 Pomodoros"]
    direction LR
    D3["`**Agents**<br/>Macros, turns`"]
    D2["`**The bets**<br/>Intro frame, what, TUI`"]
    D1["`**Honest end**<br/>Not ready, future, close`"]
    CP{{"`**Checkpoint**<br/>Promote or demote`"}}
    D4["`**Memory and gates**`"]
    D5["`**Workbench, how I use**`"]
    D3 & D2 & D1 --> CP
    CP --> D4 & D5
  end
  subgraph FINISH["3 · Finish, about 4 Pomodoros"]
    direction LR
    PP["`**SASE paper**<br/>Unblock and read`"]
    RW["`**Read-aloud rewrite**`"]
    AG["`**Agent checks**<br/>VERIFY tags, census`"]
    IN["`**Intro last**<br/>Existing intro-v1`"]
    RW --> AG --> IN
    PP --> IN
  end
  DECIDE -->|"all verdicts set"| SPEAK
  SPEAK -->|"all dictated"| FINISH
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class T0,SW,WT,D1,D2,D3,D4,D5,RW,AG,PP focus
  class CP decision
  class IN outcome
  style DECIDE fill:none,stroke:#C77C02
  style SPEAK fill:none,stroke:#3B78C2
  style FINISH fill:none,stroke:#2E7D4F
```

*Each arrow means "unblocks", and converging arrows mean all of them must finish. You
decide everything first, then speak three groups in energy order (honest end, the
bets, agents). Next you re-weigh anchors at the checkpoint, speak the last two groups,
and finish with the intro. Rendered 842 × 1133 px (fit 77.5%), Mermaid CLI 12.0.0.*

This ordering makes your energy order a dependency rule. It also keeps the Ready lane at
5 or fewer through every phase (1 → 5 → 1 → 3 → 1 → 2 → 1), so the project never goes
CROWDED.

### What each task must say

- **Sweep Gx:** For each record in the group, react to its verdict-sheet row, then run
  one `bob records update` that sets the status, the host note (for folds), any
  `section` move, and the claim fix. **Done = no `seed` left in the group.** Write no
  prose. A record that's torn between anchor and fold becomes a fold.
- **Dictate Gx:** Open the group's track page beside the spine and cap the sitting at 2
  🍅. Give each anchor four parts: the pain, SASE's answer, one episode, and one
  trade-off. Mark gaps with `[VERIFY: …]`, and flip covered cards to `placed` before you
  leave. **Done = no `anchor`/`fold` left in the group.**
- **Whole-essay test:** Read `tracks/status/anchor.md` from top to bottom. Write the
  one-line thesis, re-sequence the `→` links by teaching order, and dissolve headings
  that have no anchors.
- **Checkpoint:** Use `bob prose outline` word counts to promote or demote anchors. This
  is the only planned moment for re-deciding.

### Paste-ready requirements

Add these as checkbox children (requirements, `decisions:task-reqs-are-met-with-their-task`)
under `^v1-draft` before promoting. Each one becomes a `## Tasks` row in the new note:

```markdown
	- [ ] Anchor pass: mark the 14 verdict-sheet anchors and create the worked-example record!
	- [ ] Sweep G1 The bets (intro, what, tui, the_agent_cli, automation · 18 records)!
	- [ ] Sweep G2 Agents (macros, turn · 15 records)!
	- [ ] Sweep G3 Memory and gates (memory, gate, plan · 14 records)!
	- [ ] Sweep G4 Workbench and how I use (project, how_i_use_sase · 9 records)!
	- [ ] Sweep G5 Honest end (not_ready, future, close · 17 records)!
	- [ ] Whole-essay test: read the anchor track, write the thesis line, rewire sase_blog_contents!
	- [ ] Dictate G5 Honest end!
	- [ ] Dictate G1 The bets!
	- [ ] Dictate G2 Agents!
	- [ ] Whole-read checkpoint: promote or demote anchors with word counts!
	- [ ] Dictate G3 Memory and gates!
	- [ ] Dictate G4 Workbench and how I use!
	- [ ] Read the whole draft aloud and rewrite!
	- [ ] Agent lane: resolve VERIFY markers, re-run census and commit/LOC counts!
```

Consider rewording the `^prj` itself so that done is mechanical. For example: *"Every
`sase_blog_zettel` record is placed, later, or cut, and v1 reads aloud start to
finish!"*

## Where the existing `sase_blog` tasks go

| Task | Action |
| --- | --- |
| `^mv-v1-draft-to-prj` | **Close it once the requirements are written, right before you press the hotkey.** See gotcha 1. |
| `^tasks-groups` | Close it. The five groups above answer it. |
| `^tracks-subtracks` | Move it in or merge it into the anchor pass. It *is* the "1 new" record. |
| `^one-bob-e2e-feature` | Close it when `^tracks-subtracks` lands. The worked example answers it. |
| `^mark-future-records` | Merge it into the G5 sweep. **Caveat:** a fold must name a host. A Future record with no natural host is `later`, otherwise it gets silently dropped (the playbook's "homeless fold"). |
| `^managed-agent-record` | Cancel it or park it as a Later Posts bullet. It would be record 74, your own work log doubts it, and `interfaces` covers it. |
| `^ref-sase-blog-zettel-anchor-fold-triage` | Finish reading it in `sase_blog`. Its verdict sheet is what the sweeps react to. |
| `^ref-sase-blog-zettel-261206` (reading edition) | Supersede it. It predates record 73, and the sweeps work from the verdict sheet. Regenerate it only if you'd rather mark verdicts as PDF annotations. |
| `^intro-v1` | Move it in as the last task. **Swap its dependency.** See gotcha 2. |
| `^ref-agentic-software-engineering` | Remove its dependency on `^v1-draft`, which is circular because the intro cites the paper. Make the intro depend on the paper instead. **Keep the paper in `sase_blog`**: if it moved in unblocked, it would be a sixth Ready task during the sweeps. |
| `## Notes`, Screenshots, Later Posts | Leave them in `sase_blog`. They are evidence that sweeps attach to hosts, not tasks. |

## Gotchas before you press Ctrl+Shift+Alt+N

1. **The PLAN task blocks the project it creates.** `^v1-draft` depends on
   `^mv-v1-draft-to-prj`. Promotion carries that open prerequisite onto the new `^prj`,
   which blocks the project, so every resident gets tagged `#prj_is_blocked`
   (`decisions:projects-block-from-prj-line`). Close the PLAN task first. You can also
   prune the closed `sase_blog_drafts#^prj` and `done/…` links from the carried
   Depends-On line.
2. **Don't create a self-deadlock.** After promotion, `^intro-v1` depends on
   `sase_blog_v1_draft#^prj`. If you move it into the project unchanged, a resident
   depends on its own `^prj`. The decisions web names that "a guaranteed deadlock".
   Replace that dependency with dependencies on the rewrite and the paper.
3. **Check the dependents once.** The plugin rewrites inbound `#^v1-draft` links to
   `sase_blog_v1_draft#^prj`. Confirm afterward that `sase_blog_launch#^prj` and
   `sase_pre_blog#^prj` still show ⛓️ on the new `^prj`. If a link is unresolved, it
   never blocks, and roughly 30 launch and pre-blog tasks would turn Ready.
4. **Don't set `root: true` on the new note.** Doing so would split its Stats away from
   `sase_blog` and turn off the leaf-project keep-moving offers.
5. **Add only the dependency links that limit the Ready lane.** Sweeps depend on the
   anchor pass, the test depends on the sweeps, dictation depends on the test, the
   checkpoint sits between the dictation waves, and the intro depends on the finish
   tasks. Use Ctrl+Shift+B. Don't add links between groups.

## Do and don't

- **Do** spend 25 minutes on the requirements, close the PLAN task, promote, and run the
  anchor pass in the next 25 minutes.
- **Do** keep one rule: a new idea becomes a dated note on an existing record, never a
  new seed.
- **Don't** create one task per record (35 tasks, 0 done), one task per section heading
  (16, and several will dissolve), or "dictate ≥150 words" tasks that come before the
  verdicts (7 tasks, 0 done).
- **Don't** let agents write prose. They work only in the check lane.

## Sources

- Vault, read on 2026-12-07: `sase_blog.md`, `sase_blog_contents.md`,
  `sase_blog_zettel.md` and all 73 record statuses and sections, `sase_blog_drafts.md`,
  `sase_blog_annotations.md`, `sase_pre_blog.md`, `sase_blog_launch.md`, and
  `done/sase_blog_done.md`.
- Earlier research and your annotations on it, via `bob ref show`:
  `sase_blog_zettel_anchor_fold_triage` (verdict sheet, ranked steps),
  `sase_blog_anchor_fold_playbook`, `sase_blog_from_album_to_v1`,
  `sase_blog_writers_block_task_plan`, and `sase_blog_zettel_claims_review`.
- bob-cli docs: `docs/projects.md` (promotion, `^prj`, leaf projects),
  `docs/task-dependencies.md` §5 and reconcile R1–R4, `docs/task-requirements.md` §8,
  and `docs/task-move.md`.
- bob-plugins source: `plugins/bob-navigation-hotkeys/src/667-plugin-project-promotion.js`
  (inbound block-id backlink rewrites) and `110-project-seed.js`
  (`getProjectBasenameFromTaskBlockId` → `sase_blog_v1_draft`).
- Decisions: `decisions:note-ready-cap-counts-the-lane`,
  `decisions:projects-block-from-prj-line`, `decisions:task-reqs-are-met-with-their-task`,
  and `decisions:unblocked-tasks-resurface-as-ticklers`.
