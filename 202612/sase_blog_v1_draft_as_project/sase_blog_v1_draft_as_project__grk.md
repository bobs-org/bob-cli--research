# Should `^v1-draft` become a child project?

> **Research query:** Is working `sase_blog#^mv-v1-draft-to-prj` a good idea, and is
> promoting `^v1-draft` into a new project the best way to structure the remaining
> v1 work?

## Bottom line

**A leaf child project is the right container. Promoting the empty task today is
not.** `^v1-draft` has no requirements, no notes, and no nested tasks. The
hotkey would mint `sase_blog_v1_draft.md` with an empty `## Tasks` section, then
unblocking it would only add a catalog row. That is rearranging furniture while
all **73** zettels are still `seed`.

The PLAN task is useful as a reminder to *seed, then promote*. Work
`^tasks-groups` first: five to eight sitting-sized requirements under
`^v1-draft`, then `Ctrl+Alt+Shift+N`. Grain is the real risk. The canceled
`sase_blog_drafts` project failed as one task per zettel (35 open tasks taken
with it). `sase_blog_launch` (11 open) and `sase_blog_annotations` (17, done)
worked because each task was a sitting or a bounded conversion.

If you would rather dictate against the spine without lanes, cancel the PLAN
task and keep `^v1-draft` as the one outcome checkbox. Album status remains the
claim tracker either way.

## What is going on

`sase_blog` is already a `root: true` project under `sase`. It has a working
child-project pattern, a prose spine, and an album. `bob projects list`
(2026-12-07):

| Note | Status | Open | Shown |
| --- | --- | ---: | ---: |
| `sase_blog` | wip, `root: true` | 13 | 6 |
| `sase_blog_launch` | wip | 11 | 0 |
| `sase_pre_blog` | wip | 21 | 0 |
| `sase_blog_annotations` | done | 0 | 0 |
| `sase_blog_drafts` | canceled | 0 | 0 |
| `sase_blog_blockers` | canceled | 0 | 0 |

`sase_blog_contents` (prose) and `sase_blog_zettel` (album, 73 records, all
seed) are not projects. Default Ready cap is 5 per note
(`plan.max_ready_per_note`); `sase_blog` does not override it.

`^v1-draft` ("Finish full v1 draft of blog post!") still lists four
prerequisites. Three are closed: `write-introduction`, `w1-review`, and the
canceled `sase_blog_drafts#^prj`. The only *open* blocker is this PLAN task,
created 2026-12-07. Completing or canceling it is what unblocks drafting.
Canceling `sase_blog_drafts` yesterday already killed the previous zombie
blocker.

![The PLAN task is the only open blocker of v1-draft, which itself blocks launch, pre-blog, and intro-v1.](sase_blog_v1_draft_as_project__grk_assets/blocking_graph.png)

*Figure 1. What v1-draft currently gates. Completing the PLAN task unblocks
drafting; launch (11 open) and pre-blog (21 open) stay blocked until the v1
outcome closes. Source:
`sase_blog_v1_draft_as_project__grk_assets/blocking_graph.mmd`, Mermaid CLI
12.0.0 under the Highlights PDF config (SVG 724.1 × 603 px, fit 90.2%).*

`^v1-draft` also blocks the Hassan paper ref (`^ref-agentic-software-engineering`).
Yesterday's zettel triage already called that circular. Unblock the paper from
the draft when you retarget links.

## What "move to a project" actually does

The PLAN text, "Move `[[sase_blog#^v1-draft]]` to a project!", names Bob's
**Create project note from task** gesture (`Ctrl+Alt+Shift+N`), not a new
capture item.

That gesture (`docs/projects.md`, `docs/task-requirements.md` §8):

- Creates `sase_blog_v1_draft.md` with `parent: "[[sase_blog]]"`,
  `type: "[[project]]"`, `status: wip`.
- Turns the source line into `#task #prj … #hide ^prj`.
- Moves the Depends-On line onto `^prj` (so launch and pre-blog keep waiting
  on the same outcome).
- Maps **outer requirements** to `## Tasks` rows. Drawers become H2 sections.
  Notes merge into `## Notes`. A task with no requirements promotes to an
  **empty** `## Tasks` plus the notice `No requirements to promote — Ctrl+]
  marks one`.
- Leaves time reporting on `sase_blog` (the parent is `root: true`; the child
  is a leaf unless you set `root: true`).
- Offers the new project's open tasks as successor picks if the source was
  linked in today's Pomodoros (`decisions:unblocked-tasks-are-offered`).
- Is reversible: the same hotkey on `^prj` restores the task on the parent and
  trashes the note.

A capture `@sase_blog^v1-draft@ …` **creates a new sub-project at birth**. It
does not consume the existing `^v1-draft` block. Using it would leave the old
task in place and strand launch/pre-blog on the leftover checkbox. For this
PLAN task, use the nav hotkey on the existing line.

While the new `^prj` is blocked, every open resident is blocked and tagged
`#prj_is_blocked` (`decisions:projects-block-from-prj-line`,
`decisions:subprojects-inherit-project-blocking`). Canceling the child later
would take its open work with it
(`decisions:project-cancel-takes-its-work`).

The annotations project's work log already records the lossless pattern:
create the tasks, *then* pull them into the promoted project.

## Four ways to structure the remaining work

| Option | What you get | Verdict |
| --- | --- | --- |
| **A. Promote empty today** | Hollow leaf, empty `## Tasks`, extra catalog row | **Skip.** Unblocks drafting without giving the work a home. |
| **B. Seed 5–8 reqs, then promote** | Leaf with sitting tasks, own Ready cap, keep-moving offers | **Do this** if sittings should be first-class tasks. |
| **C. Keep `^v1-draft` as one task** | Album statuses + spine sittings, no new note | **Do this** if you will dictate without lanes. Cancel the PLAN task. |
| **D. Reopen `sase_blog_drafts`** | 35 canceled per-record tasks come back | **Never.** Wrong grain. The cancel *is* the worked example. |

Putting sitting tasks as siblings on `sase_blog` (a fifth option) fights the
parent's Ready cap of 5 and mixes writing with triage/refs. Nested `#task`
subtasks under `^v1-draft` are also a weaker seed: promotion's lossless map is
**requirements → `## Tasks`**, not nested tasks.

Album tracks are not a task system. They are stored projections whose only
writer is `bob albums sync` (`decisions:album-tracks-are-stored-projections`).
`^tracks-subtracks` is "create the `how_i_use_sase` record", not "use tracks
instead of tasks."

![Decision tree: with no children, either cancel the PLAN task or seed requirements then promote. Promoting empty is the hollow-leaf path.](sase_blog_v1_draft_as_project__grk_assets/promote_decision.png)

*Figure 2. Whether to work the PLAN task today. v1-draft has no children, so
the live choice is "keep one outcome task" versus "seed, then promote."
Source: `sase_blog_v1_draft_as_project__grk_assets/promote_decision.mmd`,
Mermaid CLI 12.0.0 (SVG 689.3 × 586 px, fit 94.7%).*

## Grain: sittings, not zettels

`sase_blog_drafts` tried one "Draft or cut `[[zettel]]`" task per record, plus
wave-review gates. That is why it stalled and why cancel took 35 open tasks.
`sase_blog_annotations` succeeded as a bounded conversion (17 tasks).
`sase_blog_launch` is a 10-step sequence waiting on v1.

The v1 draft is closer to launch than to drafts. Yesterday's zettel triage
already collapsed Future Work, Agent CLIs, Artifacts, and Config out of v1,
and described dictation as four-part beats (pain → answer → episode →
trade-off) with a checkpoint after about four sittings. A previous sittings
map allowed as many as ten section sittings; treat **ten as a ceiling**, not
a target.

Start with five, split only if a sitting overflows:

1. Intro frame (factory + paper hedge + what-came-before fold)
2. What is SASE? (meta-harness, mayor vs cockpit, plus collapsed chores)
3. How I use SASE (research swarms + the project-cancel worked example)
4. Why it is still not ready (complexity, slop, tree-shaker)
5. Close (factories, out of tokens, one real ask)

Requirements have no lanes (`decisions:task-reqs-are-met-with-their-task`).
They exist under `^v1-draft` only long enough for promotion to turn them into
real `#task` rows. After promotion, keep at most a couple Ready at a time so
the child's cap of 5 stays honest.

The new `^prj` criterion can be the triage's done-check: **no zettel is still
seed, anchor, or fold** (anchors and folds have become `placed` on the
spine).

## Where each kind of work lives

![Stacked homes: album and spine as the content system, a seeded leaf for sitting tasks, triage and intro-v1 remaining on sase_blog.](sase_blog_v1_draft_as_project__grk_assets/work_homes.png)

*Figure 3. Recommended homes. Claims stay in the album; prose stays in
`sase_blog_contents`; sitting tasks and the outcome `^prj` belong in the
proposed leaf; triage, refs, and intro-v1 stay on the parent. Source:
`sase_blog_v1_draft_as_project__grk_assets/work_homes.mmd`, Mermaid CLI 12.0.0
(SVG 380.0 × 975 px, fit 91.6%).*

`sase_blog` is already a kitchen sink: six Next/WIP rows (triage, refs, this
PLAN task), six blocked rows, and a long `## Notes` dump of leftover ideas.
A leaf isolates drafting. Keep-moving offers fire when you close the last
live Task Link of a leaf project, which is the right feel for sequential
sittings.

## Recommended sequence

1. **Do not promote today.** Leave `^mv-v1-draft-to-prj` in Next as the
   reminder.
2. **Freeze capture** on the album. The catalog is 73 seeds; yesterday's
   freeze already slipped.
3. **Triage enough that groups are stable** (`^mark-future-records`, the
   anchor/fold ref). Future Work stays Later.
4. **Work `^tasks-groups` as seeding, not as siblings.** Add the five
   sitting-sized requirements *under* `^v1-draft` (`Ctrl+]`). Tasks created
   as ordinary `sase_blog` siblings will not ride the promotion; you would
   have to `Ctrl+Shift+M` them in afterward.
5. **Then work the PLAN task:** cursor on `^v1-draft`, `Ctrl+Alt+Shift+N`.
   Confirm the new note is a leaf (`parent: "[[sase_blog]]"`, no
   `root: true`). Close the PLAN task once the note exists.
6. **Drop the stale `sase_blog_drafts#^prj` prerequisite** if it survived on
   the new `^prj`. Unblock `^ref-agentic-software-engineering` from the
   draft.
7. **Dictate in the leaf.** Flip surviving zettels to `placed` as each
   sitting lands in `sase_blog_contents`. `^intro-v1` stays on the parent
   and stays blocked on the new `^prj`.

Same hotkey on `^prj` reverses the experiment if the leaf feels like overhead
after one sitting.

## Governing decisions

- `decisions:projects-block-from-prj-line`
- `decisions:subprojects-inherit-project-blocking`
- `decisions:project-cancel-takes-its-work`
- `decisions:task-block-anatomy`
- `decisions:task-reqs-are-met-with-their-task`
- `decisions:unblocked-tasks-are-offered`
- `decisions:album-tracks-are-stored-projections`

## Sources

- Vault notes: `~/bob/sase_blog.md` (task `^mv-v1-draft-to-prj`, `^v1-draft`,
  `^tasks-groups`), `sase_blog_launch.md`, `sase_pre_blog.md`,
  `sase_blog_drafts.md`, `sase_blog_annotations.md`, `sase_blog_contents.md`,
  `sase_blog_zettel.md`, `sase.md`
- `bob projects list` on 2026-12-07
- bob-cli contracts: `docs/projects.md` (promotion, leaf projects),
  `docs/task-requirements.md` §8, `docs/task-dependencies.md` (Ctrl+Alt+Shift+N),
  `docs/reference/cli/capture.md` (`@route^id@` at birth),
  `docs/guides/keep-ready-under-cap.md`
- Prior research, different question: `research:202612/sase_blog_zettel_anchor_fold_triage/sase_blog_zettel_anchor_fold_triage.md`
  (ranked next steps, drafts-cancel as worked example, sitting grain)
