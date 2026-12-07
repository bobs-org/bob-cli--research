# Agent rec notes on every SASE blog zettel: do it, as a triage worksheet

> **Research query:** Add a new note to every `sase_blog_zettel` record with an agent
> recommendation on which status the record should change to, leaning on
> `sase_blog_zettel_anchor_fold_triage.md`. Besides the status, each note gives a
> justification, a link to evidence, and how and where the record fits into the post,
> concisely. A future `#hide` tag (out of scope) will let you hide these bullets. What is
> the best way to implement this? Critique the plan, adjust the requirements where
> justified (called out clearly), and end with a recommended solution.

## Bottom line

**Yes, write the notes, but treat them as a worksheet for the four section sweeps and
not as a second verdict sheet.** The plan works because of one fact you may not have
weighed: album **tracks render each record's whole body, including `## Notes`**. So
once `bob albums sync` runs, every section track becomes a ready-made sweep sheet: the
claim, your own notes, and the agent's recommendation, in walk order. That is exactly
what the v1 project's four section sweeps need. The notes also answer your Dec 7
question on the triage PDF, *"What is the 'host note' and 'cross-section section'?"*,
one record at a time: each fold note names its host anchor as a link and says whether
the record's `section:` must move.

I would change six things (all [called out below](#requirement-adjustments)):

1. **Your later decisions beat the triage, and the note shows any conflict.** This
   covers "Mark all future records as Fold!", the tracks/subtracks worked example, and
   dropping polls.
2. **Every fold names an existing *anchor* as its host and gives the section move.** 22
   of 73 records need a move. One consequence: `agent_control_flow` must become an
   anchor, because the triage makes it the host of four folds.
3. **Add a `Fix:` line wherever the triage's claim-rewrite list applies.** The triage
   says to fix a claim in the same sitting as its status.
4. **Never write article prose.** Each note is one bullet with a fixed marker and stays
   under ~90 words, so one `#hide` hides it all.
5. **Make the host a `Host` link field, not only words in a note.** Otherwise hiding the
   note hides the host from the teleprompter. I dry-ran the album envelope and it
   applies cleanly.
6. **Use one agent, not a swarm, with no review round.** It writes with `bob records
   update -n` (capture can't nest a note, verified), runs `bob albums sync` once, and
   never sets status, section, or host itself.

The resulting recommendation set is **15 anchors, 42 folds, 10 later, 6 cut**,
consistent with the triage's ~14–16 / ~40 / ~11 / ~6 band. The full per-record table is
[Appendix A](#appendix-a-the-73-recommendations-by-sweep-group).

## What I verified that shapes the design

- **Nothing has been triaged yet.** All 73 records are still `seed`. Since the triage
  was captured (Dec 6, 16:34), the only content change is **one new record,
  `the_auto_directive`** (Dec 7, 10:46). It is not in the triage, so it needs an agent
  call of its own. The other Dec 7 diffs only touch walk lines.
- **Tracks show Notes.** `tracks/section/what/memory.md` renders each record's
  `### Notes` beneath its claim. Tracks have one writer, `bob albums sync`
  (`decisions:album-tracks-are-stored-projections`), so the notes only reach the
  tracks after a sync.
- **Your `#hide` task hides bullets from tracks.** The Dec 7 task in `sase_blog.md`
  reads *"Add support for a new tag that hides a note bullet from tracks."* It doesn't
  hide anything in the record itself.
- **Track entries show schema fields.** Each entry's meta line lists non-featured
  schema values, and links keep their aliases (`docs/records.md`, Tracks). A `Host`
  link field would therefore appear on every track entry whether or not the note is
  hidden.
- **The two writers behave differently** (both dry-run tested on
  `agents_are_single_turn`, `delete_stuff`, and `finalizers`):
  - `bob records update zettel <stem> -n $'head\n\t- child'` writes **one** dated
    first-level bullet with tab-nested children, with no warnings.
  - `bob capture` refuses nested children under a record item (*"takes first-level `-`
    bullets below the title"*). It also turns sibling bullets into separately stamped
    notes, so one recommendation would become three `#hide` targets.
- **Writes commit in two clean steps.** `bob records update` makes no commit of its
  own. `bob albums sync` pre-syncs, which commits the record edits, then commits the
  tracks as `albums: sync (N notes)`. A bad batch is therefore two commits to revert.
- **Your Dec 6–7 annotations postdate the triage.** On the triage PDF you wrote:
  - "Mark all future records as Fold!" (`^h-d62686c09744`, now task
    `sase_blog#^mark-future-records`)
  - "What is the host note…?" (`^h-5e9163481dec`)
  - "Use tracks and subtracks epics to create new how_i_use_sase record!"
    (`^h-77736fa39e33`), which replaces the triage's project-cancel worked example

  Your playbook highlight `^h-b274664fc102` adds the rule *"if two or three siblings
  would naturally fold into it, it is a host, and hosts are anchors."*
- **The newer project report disagrees on Future records.** The Dec 7
  `sase_blog_v1_project_structure` report plans four section sweeps (13 / 20 / 14 / 26
  records) and says *"do not blanket-fold the ten `future` records,"* which conflicts
  with your task.
- **Evidence can link to an exact page.** The triage PDF lives in the vault at
  `lib/chat/sase_blog_zettel_anchor_fold_triage.pdf`, and the verdict rows sit on pages
  8–12. Obsidian's `[[file.pdf#page=N]]` opens the exact row. Your own highlights carry
  stable `^h-` block IDs in `ref/chat/*.md` ([Appendix B](#appendix-b-evidence-links-already-in-the-vault)).

## Is this a good idea?

**Yes.** It costs one agent run and no new code, and it moves the verdict to where the
decision happens. Today, a sweep means flipping between an 18-page PDF in Highlights
and 73 records in Obsidian. With the notes, a sweep is a top-to-bottom read of one
section track. The notes also leave a dated rationale on each record. Later, "why is
this a fold?" is answered on the record, not in a research sidecar.

**The risks are real, though, and the requirements should change to cover them:**

| Risk | Why it matters here | Mitigation |
| --- | --- | --- |
| **Voice leak** | The album's summary is "in my own voice," and the triage warns "dictate, never paste" because the swarm register leaks in through folds. These notes will sit on the teleprompter. | Notes hold labels, links, and facts, never a sentence that could be pasted into the article. The 🤖 marker makes authorship obvious. |
| **A fifth planning loop** | Claims review → playbook → triage → v1 project structure → rec notes. The v1 report's main warning is planning loops. | No new research, no swarm, no review round. One run, today, before the anchor pass. |
| **Drift from the verdict sheet** | 73 copies of one table. | Notes are append-only and dated, and each links its source page. A changed verdict becomes a new dated note; never edit an old one. |
| **Anchoring / rubber-stamping** | Seeing an agent verdict first may replace your judgment. | Show the vote split, and mark torn, conditional, and conflicting records with an `Alt:` line so they invite a real decision. |
| **Homeless folds after hiding** | Your playbook's failure mode #2 is "a fold with no named host silently drops." If the rec note is the only place the host is named, hiding it removes the host from the dictation track. | A `Host` field ([adjustment A5](#requirement-adjustments)). Without it, hide fold notes only after the record is `placed`. |

**Would I take a different approach?** No. I kept your plan after weighing these
alternatives:

| Alternative | Verdict |
| --- | --- |
| Let the agent set statuses directly; you review the diff | Rejected. The sweeps are where you apply judgment and run the whole-essay test. An agent-applied triage would just be the verdict sheet with extra steps. |
| A structured `rec:` choice field instead of a note | Rejected. A choice field generates a full second set of track pages (one per value), can't hold a justification, and leaves permanent schema noise for a one-time triage. |
| One worksheet note, or just the PDF | This is the status quo and its context switch. Rejected. |
| Put the recommendations inside the four sweep tasks | Rejected. Tasks would bloat, and the recommendation would not travel with the record. Link each sweep task to its section track instead. |
| Have a research swarm write the notes (your task says "Have Research Swarm…") | Rejected. The swarm work is done: the triage *is* its output. Turning it into 73 notes is a projection job, and one consistent writer does that better than five voices. |

## Requirement adjustments

Each one changes or adds to what you asked for.

- **A1: Later human decisions win, and conflicts stay visible.** Where your annotations
  postdate the triage, the note follows them. Where they collide with a verified fact,
  the note states both sides on one line instead of choosing silently. Concretely:
  - **Future records.** I follow your fold-every-Future task wherever an anchor
    naturally hosts the record *and* the triage already gave it a one-sentence role:
    `delete_stuff`, `evals`, `remote_machines`, `interfaces`, and
    `memory_and_docs_are_the_same` (the last two become `out_of_tokens`'s one or two
    open questions).
  - I recommend **Cut** for the two records with factual conflicts:
    `agents_launch_agents` (contradicts your published July post) and `agent_archive`
    (conflicts with `decisions:agents-sync-publish-only`).
  - I recommend **Later** for the three that have no natural host: `goals`,
    `files_not_tracked_by_a_vcs`, and `bob_task_events`.
  - Each of those five notes ends with `Alt: 📎 Fold → …`, so overriding takes one
    look.
  - **Worked example.** It is tracks/subtracks (your annotation), not project-cancel.
- **A2: A host is always an existing anchor, linked, with the section move spelled
  out.** A fold never hosts a fold, and no note links to a record that doesn't exist
  yet. Obsidian turns a click on an unresolved link into a new parentless note, which
  breaks the vault's `parent` rule. This settles your "cross-section section"
  question: the note says **Move** section X → Y whenever the host lives elsewhere, so
  the fold shows up on the host's track (playbook failure mode #3). Consequences:
  - **`agent_control_flow` becomes an anchor.** The triage lists it as a fold while
    also making it the macros section's "one beat" and the host of four folds.
  - **The two intro folds name "the intro"** (written last, no anchor) as their host.
  - **The tracks/subtracks worked example appears in plain text** until you create it.
  - **22 records get a move:** 21 folds plus `why_a_tui` → TUI.
- **A3: Add a `Fix:` line.** The triage has no "edit" verdict; it says to fix each
  claim in the same sitting as its status, and 20 or so records have a verified fix.
  The line states what is wrong and the right fact. It never supplies replacement
  wording, except for mechanical swaps like `accept` → `approve`.
- **A4: Fixed shape, no prose, one bullet.** The format:
  - one first-level bullet with ≤ 4 nested children (`Why`, `Where`, then optional
    `Fix`, `Alt`, `Evidence`)
  - ≤ ~90 words, and ≤ ~40 for Later or Cut
  - the exact marker `🤖 **Rec:`
  - status labels copied from the album schema (⚓ 📎 ⏭️ ✂️)

  One trailing `#hide` then hides the whole subtree, and a one-line grep finds every
  recommendation.
- **A5: Promote the host to a field (recommended, optional).** Add an optional `Host`
  link field and reword the Fold choice to "set Host to that anchor at triage." I
  dry-ran it as a two-op album envelope:

  ```json
  {"schema_version": 1, "expect": "<sha256 from bob albums list>", "ops": [
    {"op": "field.add", "label": "Host", "kind": "link", "position": 3,
     "description": "For a fold, the anchor zettel whose beat carries it; leave empty for anchors, later, and cut."},
    {"op": "choice.set", "field": "status", "value": "fold",
     "set": {"description": "Earns 1–3 sentences inside a host anchor's beat; set Host to that anchor at triage."}}
  ]}
  ```

  `bob albums update sase_blog_zettel -d` reported *"add field "host" (link) at 3; set
  choice "fold" … 73 records scanned"* and showed a clean diff. Accepting a fold then
  means setting status, section, and host together in the Record Card editor (`=`).
  The host stays on every track entry after the note is hidden, and Obsidian
  backlinks on each anchor list its folds, which is a free fold-load check. **If you'd
  rather not touch the schema mid-triage,** skip A5 and hide fold notes only after
  `placed`.
- **A6: One agent, one run, no review round.** The agent writes notes and never sets
  status, section, or host. It also saves a JSON manifest (stem, rec, alt, host, move,
  votes, page, fix) as a SASE artifact, so a later "apply the rest of this group as
  recommended" can be scripted if you ever want it.
- **A7: Label `the_auto_directive` as an agent call.** Its note says the triage never
  saw it.
- **A8 (for the future `#hide` work, not this task):** hide from tracks only; hide the
  whole subtree; match `#hide` as a whole token on the bullet's first line; leave the
  record view unchanged. Never pre-tag the recommendations, because the sweeps need to
  see them.

## The note format

```markdown
- *YYYY-MM-DD HH:MM* — 🤖 **Rec: <status label>[ → <host link>]** · <votes or "agent call"> · [[lib/chat/sase_blog_zettel_anchor_fold_triage.pdf#page=N|triage p.N]]
	- **Why:** <the verdict's reason, ≤ 25 words>
	- **Where:** <section and position in the post; for anchors, "Carries …" with short-alias links; for folds, the job of its 1–3 sentences plus any **Move** section X → Y>
	- **Fix:** <what is wrong in the claim and the right fact> (optional)
	- **Alt:** <the other status, when torn, conditional, or in conflict with your annotations> (optional)
	- **Evidence:** <one primary source when it is stronger than the triage page: your own highlight, a vault episode, a commit, a doc line, a census figure with its date> (optional)
```

The stamp comes from `bob records update`. Use full record paths with short aliases,
because a bare `[[memory]]` is ambiguous in a vault this size. Don't embed screenshots
(`![[…]]`), since an embed would paint an image on every track; link them instead.

**Examples.** The `finalizers` example passed a `bob records update -d` dry run with no
warnings at 71 words.

*Anchor (`agents_are_single_turn`):*

```markdown
- *2026-12-07 HH:MM* — 🤖 **Rec: ⚓ Anchor** · 5A · [[lib/chat/sase_blog_zettel_anchor_fold_triage.pdf#page=9|triage p.9]]
	- **Why:** the album's most original idea; gates, `#fork`, hijack, and finalizers all follow from it.
	- **Where:** 🔁 Turn, the section's lead beat, right after the turn → session → clan diagram. Carries [[sase_blog_zettel/turn_session_clan_tribe|taxonomy]], [[sase_blog_zettel/the_fork_macro|fork]], [[sase_blog_zettel/subagents_are_not_enough|subagents]], [[sase_blog_zettel/agent_hijack|hijack]].
	- **Evidence:** `#fork` census, 444 human + 1,464 agent uses on 88 of 94 days (`sase footprint`, Dec 6; re-run before publishing).
```

*Fold with a section move (`finalizers`):*

```markdown
- *2026-12-07 HH:MM* — 🤖 **Rec: 📎 Fold → [[sase_blog_zettel/host_owned_completion|Host-owned Completion]]** · 5F · [[lib/chat/sase_blog_zettel_anchor_fold_triage.pdf#page=11|triage p.11]]
	- **Why:** the bridge your playbook names, from single-turn into host-owned completion; a mechanism with no argument of its own.
	- **Where:** 1–2 sentences opening the host-owned-completion beat. **Move** section 🔁 Turn → 🧰 Agent Workbench so it shows on the host's track.
	- **Evidence:** your highlight, [[ref/chat/sase_blog_anchor_fold_playbook#^h-7e80eebabedc|playbook p.6]].
```

*Fold with a fix (`plan_gates_have_five_outcomes`):*

```markdown
- *2026-12-07 HH:MM* — 🤖 **Rec: 📎 Fold → [[sase_blog_zettel/plan_mode_is_a_gate|Plan Mode is a Gate]]** · 4F 1L · [[lib/chat/sase_blog_zettel_anchor_fold_triage.pdf#page=11|triage p.11]]
	- **Why:** the concrete case that makes "plan mode is one kind of gate" land; too mechanical to argue on its own.
	- **Where:** one inline example in the plan-mode beat, after the one-sentence gate anatomy.
	- **Fix:** the option is `approve`, not `accept`; five outcomes holds for tale plans only (epic plan gates: approve, reject, feedback). Source: sase `docs/notification-gates.md:89–92`.
```

*Adjusted anchor (`agent_control_flow`):*

```markdown
- *2026-12-07 HH:MM* — 🤖 **Rec: ⚓ Anchor** (triage: fold-as-host) · 1A 4F · [[lib/chat/sase_blog_zettel_anchor_fold_triage.pdf#page=10|triage p.10]]
	- **Why:** the triage makes it the macros section's one beat, and hosts are anchors; a fold can't host four folds.
	- **Where:** 📜 Macros, its only beat; links the July post rather than re-teaching syntax. Carries [[sase_blog_zettel/alternations|alternations]], [[sase_blog_zettel/the_wait_directive|%wait]], [[sase_blog_zettel/layers_of_prompt_management|prompt layers]], [[sase_blog_zettel/evals|evals]]. First demotion candidate.
	- **Fix:** present tense (it ships); `deterministicly`.
	- **Evidence:** [[ref/chat/sase_blog_anchor_fold_playbook#^h-b274664fc102|your "hosts are anchors" highlight]].
```

*Cut that conflicts with your task (`agents_launch_agents`):*

```markdown
- *2026-12-07 HH:MM* — 🤖 **Rec: ✂️ Cut** · triage Cut; [[sase_blog#^mark-future-records|your task]] says fold every Future record · [[lib/chat/sase_blog_zettel_anchor_fold_triage.pdf#page=12|triage p.12]]
	- **Why:** "should (one day)" contradicts your July launch post; `%dispatch` and `LaunchApproval` already let agents launch agents.
	- **Alt:** 📎 Fold → [[sase_blog_zettel/host_owned_completion|Host-owned Completion]] as one clause on the live wish (policy-governed spawning without a gate).
```

*Later (`mentors`):*

```markdown
- *2026-12-07 HH:MM* — 🤖 **Rec: ⏭️ Later** → plugin-architecture post · [[lib/chat/sase_blog_zettel_anchor_fold_triage.pdf#page=12|triage p.12]]
	- **Why:** zero recorded mentor runs in 98 days (`sase footprint`); don't feature a reviewer you don't run.
```

*Record the triage never saw (`the_auto_directive`):*

```markdown
- *2026-12-07 HH:MM* — 🤖 **Rec: 📎 Fold → [[sase_blog_zettel/host_owned_completion|Host-owned Completion]]** · agent call (record postdates the triage)
	- **Why:** `%auto` is the dial for who answers gates, so it belongs in the safety story; as written the claim describes rather than asserts.
	- **Where:** one clause in the host-owned-completion safety paragraph. **Move** section 📜 Macros → 🧰 Agent Workbench.
	- **Fix:** make it disputable; the honest version includes your own usage (76% of typed prompts the week of Sep 28 → 0–4% through November).
	- **Evidence:** [[ref/chat/auto_directive_status|%auto on Dec 7]]: the safety half shipped; the "more powerful" half never started.
```

## How to write them

| Writer | Verdict |
| --- | --- |
| `bob records update zettel <stem> -n "<note>"`, once per record | **Use this.** It is the sanctioned record writer: guarded, validated, and dated. It nests children and leaves unrelated bytes alone. |
| One bulk `bob capture` draft | Rejected. It refuses nested children under a record item and stamps siblings as separate notes. It would be atomic, but it can't express the shape. |
| Hand-editing the Markdown | Rejected. It bypasses preimage guards and the dated-note stamping, and agents write the vault through bob. |
| A new `note.append` op for the records envelope | Not worth building for a one-time projection. |

The figure below shows who does what, in order. Dashed boxes depend on the planned
`#hide` tag.

```mermaid
---
title: "What happens to one rec note, from write to hide?"
accTitle: "Lifecycle of an agent recommendation note on a zettel record"
accDescr: "One agent run appends one dated rec note per record and runs album sync once. Bryan reads recs on section tracks during each sweep and sets status, section, and host himself. He hides the note immediately for later or cut, or after the record is placed for anchors and folds."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 230
---
flowchart TD
  W["`**Agent appends one rec note**<br/>Per record, via bob records update`"]
  S["`**Agent syncs tracks once**<br/>bob albums sync, no review round`"]
  R["`**Bryan reads the section track**<br/>Then sets status, section, host`"]
  Q{{"`**Which status?**`"}}
  H1["`**Hide now**<br/>The rec has done its job`"]
  K["`**Keep visible**<br/>Host and fix guide dictation`"]
  H2["`**Hide once placed**<br/>Prose now covers the record`"]
  W --> S
  S ==>|"recs appear on tracks"| R
  R --> Q
  Q -->|"later or cut"| H1
  Q -->|"anchor or fold"| K
  K -->|"after dictation"| H2
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class W,S,R focus
  class Q decision
  class K outcome
  class H1,H2 outcome
  class H1,H2 proposed
```

_The agent writes once and syncs once; every decision after that is yours. Each
recommendation is hidden as soon as it stops guiding work: immediately for Later and
Cut, after placement for Anchor and Fold. Dashed boxes need the planned `#hide` tag.
Rendered 536 × 1036 px, fit 86.2%, Mermaid CLI 12.0.0 under the Highlights PDF config._

## Recommended solution

1. **(You, 2 minutes, optional) Decide A5.** If you want the `Host` field, apply the
   envelope above without `-d` (fill `expect` from `bob albums list -f json`).
2. **Freeze capture until step 6 finishes.** The run is keyed to the 73 stems in
   Appendix A. A new record gets an agent-call note, like `the_auto_directive`.
3. **Launch one agent with a strong writing model, in one run.** Its inputs:
   - the triage (vault PDF, or `research:202612/sase_blog_zettel_anchor_fold_triage/sase_blog_zettel_anchor_fold_triage.md` via `sase artifact read`)
   - Appendix A of this report as the default recommendation per record
   - Appendix B for evidence links
   - the format above

   Its brief should be explicit: project, don't re-research; never set fields; no
   article prose.
4. **Preflight.**
   - Run `bob vault-sync` and `bob records check zettel`.
   - Assert that all 73 records are `seed`, that none already holds a `🤖 **Rec:`
     bullet, and that the folder's stems equal the manifest's.
5. **Compose and lint, then dry-run.**
   - Lint: ≤ 90 words (≤ 40 for Later and Cut); every `[[…]]` target resolves to an
     existing file (PDF pages included); every fold host is an anchor in the manifest;
     each **Move** matches the host's current section.
   - Then dry-run all 73 with `bob records update … -d -f json` and require empty
     `warnings`.
6. **Apply.**
   - Write each record with `bob records update zettel <stem> -n "<note>"`. Skip any
     record that already carries the marker, so a re-run is safe. Stop at the first
     error.
   - Then run `bob albums sync` once. It pre-syncs, giving one vault commit of record
     edits and one `albums: sync` commit of tracks: two commits to revert if the batch
     is bad.
7. **Verify and record.**
   - Confirm 73 markers, a clean `bob records check zettel`, and a spot-read of
     `tracks/section/what/macros.md`.
   - Save the manifest JSON with `sase artifact create`.
8. **Then do the sweeps in the v1 project as planned.** Read each group's section
   track top to bottom and set status, section, and host per record. Hide each note as
   the figure shows once `#hide` ships.

Leave the four claim-changing items out of this run and handle them in the sweeps: the
`jobs_are_deterministic` beads question, the eval framework, the security audit, and
the `^v1-draft` paper block. The notes only flag them, as **Fix** lines or in Appendix
A.

## Appendix A: the 73 recommendations, by sweep group

Votes are the triage's anchor/fold/later/cut counts across five researchers. ★ marks
your nine pre-picks. "adj." marks my adjustments. "p." is the triage PDF page holding
the record's verdict row. **Move to** is the host's section; it is blank when the host
already shares the record's section. Each anchor's carried folds are the rows naming it
as host.

Host load: `plan_mode_is_a_gate` 6; `agents_are_single_turn`, `research_swarms`,
`agent_control_flow`, `the_machine_is_the_bottleneck` 4 each; `mayor_vs_cockpit`,
`sase_is_a_meta_harness`, `host_owned_completion`, `glossary_and_decisions_memory_webs`
3 each; `sase_is_too_complex`, `out_of_tokens`, the intro 2 each; `ai_slop`,
`swes_only_build_factories_now` 1 each. `why_a_tui` and `tree_shaker_not_a_jelly_maker`
carry none.

**Framing & close** (13 records)

| Record | Rec | Host | Move to | Votes · p. | Fix / alt / dial |
| --- | --- | --- | --- | --- | --- |
| `inspired_by_the_sase_paper` | 📎 Fold | the intro | — | 5F · p.10 | Fix: "aims to realize" → "named after and shaped by"; concept map; disambiguate the acronym |
| `swes_build_the_software_factory` | 📎 Fold | the intro | — | 2A 3F · p.10 | Defines "software factory" once; the close owns the full argument |
| `what_came_before` | 📎 Fold | `research_swarms` | 🔍 How I use | 5F · p.10 | Merge into one personal ladder; link July's tmux story |
| `areas_of_responsibility` | 📎 Fold | `research_swarms` | — | 5F · p.12 | Or the worked example; confirm `+love`/`+body` may be public |
| `research_swarms` | ⚓ Anchor | — | — | ★ 5A · p.9 | Fix: claim about swarms, not the ladder; carries 4 folds |
| `types_of_tokens` | 📎 Fold | `research_swarms` | — | split · p.12 | Only if it names what changes per type; else ✂️ Cut |
| `ai_slop` | ⚓ Anchor | — | — | ★ 3A 2F · p.9 | Fix: lift the four categories into the claim; typo |
| `fighting_slop` | 📎 Fold | `ai_slop` | — | 5F · p.12 | One caught example per tool, never a bare list |
| `sase_is_too_complex` | ⚓ Anchor | — | — | ★ 5A · p.9 | Census 824/3,732 surfaces; carries breadth + delete_stuff |
| `optimal_experience_not_optimal_performance` | 📎 Fold | `mayor_vs_cockpit` | 🧱 What | 2F 2C 1L · p.12 | Your note: rewrite as one named trade; typo `scalabiliity` |
| `out_of_tokens` | ⚓ Anchor | — | — | ★ 4A 1F · p.9 | Fix: no polls (your note); one answerable ask; hosts ≤2 open questions |
| `swes_only_build_factories_now` | ⚓ Anchor | — | — | ★ 4A 1C · p.9 | Needs one honest counterargument; demotion dial |
| `tree_shaker_not_a_jelly_maker` | ⚓ Anchor | — | — | ★ 4A 1F · p.9 | Fix: delete "never… individual use" (your note) |

**Core pitch** (20 records)

| Record | Rec | Host | Move to | Votes · p. | Fix / alt / dial |
| --- | --- | --- | --- | --- | --- |
| `breadth_and_depth` | 📎 Fold | `sase_is_too_complex` | 🛑 Not ready | 5F · p.10 | Breadth-first as the cause of the surface area |
| `mayor_vs_cockpit` | ⚓ Anchor | — | — | ★ 4A 1F · p.8 | Thesis beat; dated Gas Town contrast; one Rust-core sentence |
| `recursive_sase_improvement` | 📎 Fold | `swes_only_build_factories_now` | 🏁 Conclusion | 4F 1C · p.10 | Needs one outward-facing outcome; else ✂️ Cut |
| `sase_is_a_meta_harness` | ⚓ Anchor | — | — | ★ 5A · p.8 | Omnigent footnote + Bitter-Lesson answer (your bolded lines) |
| `sase_is_many_abstractions` | ✂️ Cut | — | — | 5C · p.12 | Table-of-contents glue, not a claim |
| `why_a_tui` | ⚓ Anchor | — | 🎮 TUI | ★ 3A 1F 1L · p.9 | Short; add the buggiest-tab cost; first demotion dial |
| `agent_control_flow` | ⚓ Anchor | — | — | 1A 4F → adj. · p.10 | **Adjusted**: triage makes it the macros host, and hosts are anchors; present tense; typo |
| `alternations` | 📎 Fold | `agent_control_flow` | — | 3A 2F · p.10 | Vibe-evals angle only (July showed the syntax); first promotion dial |
| `layers_of_prompt_management` | 📎 Fold | `agent_control_flow` | — | 1A 3F 1L · p.10 | One ladder sentence (145 stash restores) |
| `model_alias_pools` | 📎 Fold | `sase_is_a_meta_harness` | 🧱 What | 5F · p.10 | Fix: present tense; pools ship |
| `the_auto_directive` | 📎 Fold | `host_owned_completion` | 🧰 Workbench | agent call · — | Not in triage; claim → assertion; your usage fell 76% → 0–4% |
| `the_prompt_composer` | ⏭️ Later | — | — | — · p.12 | Prompt-widget post; salvage the LSP / `g<` notes |
| `the_wait_directive` | 📎 Fold | `agent_control_flow` | — | 5F · p.10 | Your playbook example; screenshot `20260616_115015.png` |
| `agent_cli_installs_and_updates` | 📎 Fold | `sase_is_a_meta_harness` | 🧱 What | 3F 2L · p.10 | One clause in the chore list (your playbook archetype) |
| `auto_retry_agent_failure` | 📎 Fold | `sase_is_a_meta_harness` | 🧱 What | 4F 1L · p.10 | Claude-outage screenshot already attached |
| `microsoft_ceo_thinks_model_agnostic_architecture_is_good` | ✂️ Cut | — | — | 5C · p.12 | A TODO, not a claim; alt 📎 Fold → `sase_is_a_meta_harness` once quote + timestamp exist |
| `usage_limits_and_api_costs` | 📎 Fold | `the_machine_is_the_bottleneck` | 🧰 Workbench | 4F 1L · p.10 | "Tokens cap the month" clause |
| `glossary_and_decisions_memory_webs` | ⚓ Anchor | — | — | 5A · p.9 | wip-vs-waiting episode; 9,576 audited reads |
| `memory` | 📎 Fold | `glossary_and_decisions_memory_webs` | — | 5F · p.10 | AGENTS.md as a render target; the joke once |
| `skills_should_be_procedural_memories` | 📎 Fold | `glossary_and_decisions_memory_webs` | — | 4F 1L · p.10 | 1–2 sentences; do not grow its Draft |

**Runtime** (14 records)

| Record | Rec | Host | Move to | Votes · p. | Fix / alt / dial |
| --- | --- | --- | --- | --- | --- |
| `agent_hijack` | 📎 Fold | `agents_are_single_turn` | — | 4F 1L · p.11 | The "two buttons" claim only |
| `agents_are_single_turn` | ⚓ Anchor | — | — | 5A · p.9 | Album's most original idea; carries 4 folds |
| `finalizers` | 📎 Fold | `host_owned_completion` | 🧰 Workbench | 5F · p.11 | The bridge your playbook names |
| `implemented_before_the_codex_app` | ✂️ Cut | — | — | ~5C · p.12 | Precedence unprovable (Codex app 02-02, first sase commit 02-14) |
| `multi_provider_swarms` | 📎 Fold | `research_swarms` | 🔍 How I use | 5F · p.11 | Fix: drop "labs don't have access"; add the Neon-vs-Opus example |
| `subagents_are_not_enough` | 📎 Fold | `agents_are_single_turn` | — | 5F · p.11 | Name the concrete limits |
| `the_fork_macro` | 📎 Fold | `agents_are_single_turn` | — | 5F · p.11 | Fix: drop the cross-user tail (`agents-sync-publish-only`) |
| `turn_session_clan_tribe` | 📎 Fold | `agents_are_single_turn` | — | 1A 4F · p.10 | Three terms, one diagram; fix the `<` title (your note) |
| `a_gate_is_an_or_of_ands` | 📎 Fold | `plan_mode_is_a_gate` | — | 1A 2F 2L · p.11 | One anatomy sentence; torn, so fold by default |
| `a_gate_never_blocks_an_agent` | 📎 Fold | `plan_mode_is_a_gate` | — | 5F · p.11 | Fix: "stages a handoff and ends its turn; the host owns the wait" |
| `gate_answers_carry_inputs` | 📎 Fold | `plan_mode_is_a_gate` | — | 3F 2L · p.11 | One clause (stdin JSON, never argv); alt ⏭️ Later |
| `plan_gates_have_five_outcomes` | 📎 Fold | `plan_mode_is_a_gate` | — | 4F 1L · p.11 | Fix: `approve`, not `accept`; tale plans only |
| `plan_mode_is_a_gate` | ⚓ Anchor | — | — | 5A · p.9 | Heaviest host (6 folds); dictation drops the weakest |
| `decks_cards_and_blocks` | ⏭️ Later | — | — | — · p.12 | TUI post; its `z`-folding note → `why_a_tui` |

**Workbench & future** (26 records)

| Record | Rec | Host | Move to | Votes · p. | Fix / alt / dial |
| --- | --- | --- | --- | --- | --- |
| `artifact_links` | ⏭️ Later | — | — | — · p.12 | Beads/architecture post; not a claim yet |
| `audited_artifact_reads` | 📎 Fold | `glossary_and_decisions_memory_webs` | 🧠 Memory | 5F · p.11 | 6,288 reads; four-plans screenshot |
| `bead_lifecycle` | ⏭️ Later | — | — | — · p.12 | Beads post |
| `beads_and_birds` | 📎 Fold | `plan_mode_is_a_gate` | 🚦 Gates | split · p.11 | Opener of the plans sentences; plain-words rewrite or ✂️ Cut |
| `plans_that_scale` | 📎 Fold | `plan_mode_is_a_gate` | 🚦 Gates | 4F 1A · p.11 | Fix: drop "better than Claude Code"; typos |
| `repos_vs_directories` | ⏭️ Later | — | — | — · p.12 | Architecture post |
| `commit_tags` | 📎 Fold | `host_owned_completion` | — | 5F · p.11 | Fix: "every SASE-authored commit"; `55c2f49f` trailers |
| `every_command_is_a_record` | 📎 Fold | `the_machine_is_the_bottleneck` | — | 2A 3F · p.11 | Fix: commands routed through `sase tool run`; promotion dial |
| `host_owned_completion` | ⚓ Anchor | — | — | 3A 1F 1L · p.9 | Only once the claim says hack → asset; else 📎 Fold → `agents_are_single_turn` |
| `monorepo_tools_are_trending` | ✂️ Cut | — | — | 4C 1L · p.12 | Unanchored forecast beside a polyrepo design |
| `one_workspace_per_agent` | 📎 Fold | `the_machine_is_the_bottleneck` | — | 5F · p.11 | Checkout isolation ≠ credential isolation |
| `the_machine_is_the_bottleneck` | ⚓ Anchor | — | — | 4A 1F · p.9 | Scarcity sentence (your bolded line); carries 4 folds |
| `everything_is_a_plugin` | ⏭️ Later | — | — | — · p.12 | Plugin-architecture post; Telegram clause → `why_a_tui` |
| `five_layers_of_yaml` | 📎 Fold | `mayor_vs_cockpit` | 🧱 What | 2F 3L · p.11 | Torn → fold; alt ⏭️ Later (config post); layer 4 = overlays |
| `jobs_are_deterministic` | 📎 Fold | `mayor_vs_cockpit` | 🧱 What | ~2A 3F · p.11 | Settle "jobs only create beads?" before dictating |
| `mentors` | ⏭️ Later | — | — | — · p.12 | Zero recorded runs in 98 days |
| `agent_archive` | ✂️ Cut | — | — | 2C 3L · p.12 | Conflicts with `agents-sync-publish-only`; your task says Fold — alt ⏭️ Later |
| `agents_launch_agents` | ✂️ Cut | — | — | — · p.12 | Contradicts your July post; alt 📎 Fold → `host_owned_completion` (ungated-spawn wish) |
| `bob_task_events` | ⏭️ Later | — | — | — · p.12 | A Bob post; alt 📎 Fold → the worked example once it exists |
| `delete_stuff` | 📎 Fold | `sase_is_too_complex` | 🛑 Not ready | 4F 1C · p.12 | Your note: new example (corpus-before-mechanism); verify counts |
| `evals` | 📎 Fold | `agent_control_flow` | 📜 Macros | 4F 1L · p.12 | "Vibe evals today; a real eval would measure…" |
| `files_not_tracked_by_a_vcs` | ⏭️ Later | — | — | — · p.12 | Snapshots already ship; alt 📎 Fold → glossary beat, present tense |
| `goals` | ⏭️ Later | — | — | — · p.12 | 5 uses ever; alt 📎 Fold → `out_of_tokens` as an open question |
| `interfaces` | 📎 Fold | `out_of_tokens` | 🏁 Conclusion | L → adj. · p.12 | **Adjusted** (your fold-every-Future task): one open v2 question |
| `memory_and_docs_are_the_same` | 📎 Fold | `out_of_tokens` | 🏁 Conclusion | L → adj. · p.12 | **Adjusted** (same task): one closing question; hedge the unread citation |
| `remote_machines` | 📎 Fold | `the_machine_is_the_bottleneck` | 🧰 Workbench | 4F 1L · p.12 | Shipped `%dispatch` half only; the "pool" half stays a wish |


## Appendix B: evidence links already in the vault

These are your own reading trail, so prefer them over the triage page when they exist.
All are vault links, clickable from records and tracks.

| Link | Supports |
| --- | --- |
| `[[ref/chat/sase_blog_zettel_claims_review#^h-a490490114f2]]` | `delete_stuff`: "use a different example" |
| `…claims_review#^h-18ddc234e371` | `delete_stuff` (corpus-before-mechanism), `every_command_is_a_record` (receipts recount) |
| `…claims_review#^h-bdaeb299f96d` | Scarcity triad: `the_machine_is_the_bottleneck`, `usage_limits_and_api_costs`, `out_of_tokens` |
| `…claims_review#^h-8b1dda3a7014` | `tree_shaker_not_a_jelly_maker`: "Get rid of this text." |
| `…claims_review#^h-4e4c74858d53` | `turn_session_clan_tribe`, `agents_are_single_turn`: teach three terms once |
| `…claims_review#^h-5343dca83ef5` | `inspired_by_the_sase_paper`: concept map, not realization |
| `…claims_review#^h-75b88f251f4e` | `out_of_tokens`: no polls |
| `…claims_review#^h-542398cf62f3`, `#^h-a0ec6b7f309b` | `sase_is_a_meta_harness` (Omnigent contrast; Bitter-Lesson answer), `model_alias_pools` |
| `…claims_review#^h-9b63af5df91f` | Safety story: `host_owned_completion`, `one_workspace_per_agent` |
| `…claims_review#^h-883b04e575bd` | `mayor_vs_cockpit`: the Rust-core sentence |
| `…claims_review#^h-885b5f248b23` | `optimal_experience_not_optimal_performance`, close order |
| `…claims_review#^h-e596af3296fd`, `#^h-f48cf21d66e6`, `#^h-4421871e2103` | `agent_control_flow`, `multi_provider_swarms`, quantifier fixes |
| `…claims_review#^h-c10831248920` | Screenshots: `the_wait_directive`, `alternations`, `audited_artifact_reads` |
| `[[ref/chat/sase_blog_anchor_fold_playbook#^h-b274664fc102]]` | "Hosts are anchors" (A2, `agent_control_flow`) |
| `…playbook#^h-82f74293147c` / `#^h-af4f597fac6e` / `#^h-f89c5744ac06` / `#^h-388a3ff2156d` / `#^h-7e80eebabedc` | Fold archetypes: `the_wait_directive`, Nadella quote, `beads_and_birds`, agent-CLI chore list, `finalizers` |
| `[[ref/chat/sase_blog_zettel_anchor_fold_triage#^h-d62686c09744]]` / `[[sase_blog#^mark-future-records]]` | Your fold-every-Future decision |
| `…anchor_fold_triage#^h-77736fa39e33` | Worked example = tracks/subtracks |
| `[[bob#^ref-wip-vs-waiting]]` | `glossary_and_decisions_memory_webs` episode |
| `[[sase_blog#^highlight-records]]` | The nine pre-picks |
| `[[ref/chat/auto_directive_status]]` | `the_auto_directive` |

## Sources

- **Triage:** `research:202612/sase_blog_zettel_anchor_fold_triage/sase_blog_zettel_anchor_fold_triage.md`
  (consolidated report; the verdict sheet and claim-rewrite list). Its vault copy is
  `lib/chat/sase_blog_zettel_anchor_fold_triage.pdf` (pages mapped with `pdftotext`)
  plus `ref/chat/sase_blog_zettel_anchor_fold_triage.md` with your Dec 7 highlights.
- **v1 structure:** `research:202612/sase_blog_v1_project_structure/sase_blog_v1_project_structure.md`
  (four section sweeps; "don't blanket-fold" Future).
- **Vault, read 2026-12-07:**
  - `sase_blog_zettel.md` (schema; all 73 `seed`)
  - all 73 records
  - `tracks/section/what/memory.md`
  - `sase_blog.md` tasks (`^agent-zettel-notes`, `^mark-future-records`,
    `^tasks-groups`, `^tracks-subtracks`, the `#hide` task)
  - `sase_blog_contents.md`
  - `ref/chat/sase_blog_zettel_claims_review.md` and
    `ref/chat/sase_blog_anchor_fold_playbook.md` highlights
  - the playbook PDF ("Homeless folds," failure modes #2–3)
  - `lib/chat/auto_directive_status.pdf`
  - vault git log since 2026-12-06 16:00
- **bob-cli at `532d6606`:** `docs/records.md` (record notes, dated notes, updating,
  tracks, album envelopes, albums sync); `bob records update --help`;
  `bob albums update --help`.
- **Dry runs (nothing written):**
  - `bob records update zettel {agents_are_single_turn,delete_stuff,finalizers} -d`
  - `bob capture --dry-run` with nested and flat record children
  - `bob albums update sase_blog_zettel -d` with the `Host` envelope
- **Memory:** `decisions:album-tracks-are-stored-projections`,
  `decisions:prose-notes-are-owned-prose`; glossary strands Record Note, Album Note,
  Note Bullet, Record Card; `obsidian.md`.
