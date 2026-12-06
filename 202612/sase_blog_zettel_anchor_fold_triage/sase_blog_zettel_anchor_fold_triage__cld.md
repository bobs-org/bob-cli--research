# SASE blog zettel album, second pass: a verdict sheet to check your triage against

> **Research query:** Review and critique the content planned so far for the SASE blog
> post, whose claims are written as record notes in `~/bob/sase_blog_zettel/` (with the
> bob-cli project's glossary memory web as context on albums and records), and end with
> next steps or a ranked list of changes to consider. Context: this is the second swarm
> over the album. Bryan is about to move every record from Seed to Anchor, Fold, Later,
> or Cut, and has made changes since the Dec 4 claims review
> (`sase_blog_zettel_claims_review`) and the Dec 6 anchor/fold playbook
> (`sase_blog_anchor_fold_playbook`).

## Bottom line

The album is ready to triage, and the triage will go faster than you fear: **13
existing anchors + 1 missing worked-example record, 37 folds, 14 Later, 8 Cut** is a
coherent 4,500–5,000-word post (the arithmetic is [below](#what-the-suggested-verdicts-add-up-to)).
Use [the verdict table](#suggested-verdict-for-all-72-records) as a sheet to compare
against, not as a substitute for your own pass. It differs from your nine pre-picked
anchors in two ways. Four anchors are missing that carry the post's actual argument:
`agents_are_single_turn`, `plan_mode_is_a_gate`, `glossary_and_decisions_memory_webs`,
`the_machine_is_the_bottleneck`. And `why_a_tui` is the weakest of the nine.

Five things changed since the Dec 4 review and matter for this pass. All are verified
against the vault, the sase checkout, the footprint census, and GitHub on 2026-12-06:

1. **Your July post already published about six of the album's claims.** That includes
   alternations in nearly the same words, `%wait`, `#fork`, and agents launching agents
   through `LaunchApproval`. `agents_launch_agents` ("should one day") now contradicts a
   post you have already published. These become folds or cuts, not beats.
2. **The usage census disagrees with what the album features.** Mentors have zero
   recorded uses since 2026-08-30. Goals have 5 agent uses ever, and the RECORD deck has
   zero. Meanwhile `#fork` (444 human uses) and prompt-stash restores (145 human) are
   your most-used features. Overall, only 824 of 3,732 cataloged surfaces have any
   recorded use. That last number is the strongest proof the "not ready" section has.
3. **The hijack contradiction got sharper and became your best story.** Since you wrote
   `delete_stuff` ("delete … agent hijacking"), 4 hijack commits have landed in sase, 3
   of them on Dec 6. Human hijacks in 40 recorded TUI days: 2.
4. **Capture changed genre, not just volume.** The 6 records you added Dec 5–6 are back
   in your voice (0 em-dashes, against 16 in the Dec 3–4 batch). But they are specs and
   to-dos, not disputable claims: gate algebra, gate inputs, "We need …", "need to be
   thought out before v2". Future Work grew to 10 records and now reads like a roadmap
   from someone whose close says they are out of tokens.
5. **The missing worked example now exists, and finishing it is also your cleanup
   step.** Your stalled `sase_blog_drafts` project needed a Bob feature. That feature ran
   swarm research → plan → epic `bob-cli-ux` (two providers) → commits tagged `SASE_BEAD`/`SASE_AGENT`/`SASE_MODEL`
   → `bob projects cancel`. The open requirement on `bob#^fix-project-cancel` reads
   "Cancel `sase_blog_drafts#^prj` to verify this change!" A dry run confirms that one
   command retires all 35 stale draft-or-cut tasks.

## What changed since the Dec 4 review

You adopted the **structural** recommendations and left almost all the **claim-text**
fixes. That is the right order: the playbook says there is no "edit" verdict, so you fix
a claim while triaging it. This pass is when those fixes land.

| Dec 4 recommendation | State on Dec 6 |
| --- | --- |
| Replace the `draft`/`ready` statuses with `anchor`/`fold`, written as a fork rather than a ladder | ✅ Done, and well. The keys were replaced, not just relabeled, and the field now says "taking Fold when torn", which is a good default. |
| Merge Services + Plugins; merge VCS + Tools | ✅ Done (`automation`, "Agent Workbench"); sections now nest under "What is SASE?" |
| Link the four missing records from the spine | ✅ Done for those four; **6 newer records are unlinked**: three gate records, `areas_of_responsibility`, `decks_cards_and_blocks`, `interfaces` |
| Attach evidence | 🟡 Partly. `glossary_and_decisions_memory_webs` gained the album's best proof (the Dec 6 screenshot). The other listed screenshots are still unattached. |
| Rewrite stale future claims (`agents_launch_agents`, `model_alias_pools`, `remote_machines`) | 🟡 Only `remote_machines`, which is now present tense but still filed under Future |
| Fix overclaims (`multi_provider_swarms`, `plans_that_scale`, the "every/ANY" quantifiers) | ❌ Unchanged, typos included |
| Fix the gate wording to "staged handoff" | ❌ Unchanged ("Creating a gate ends the agent's turn") |
| Resolve hijack vs `delete_stuff` | ❌ Unchanged, and [sharper now](#4-the-hijack-story-is-now-live) |
| Thesis sentence at the top of the spine; LOC split into test vs non-test | ❌ No thesis line; the intro still says "~4.2 million lines" |
| Retire `sase_blog_drafts` | ⏳ Was blocked on `bob#^fix-project-cancel`, which is now unblocked: `bob projects cancel` exists |
| File the poll Discussions; capture the Nadella quote; read the SASE paper | ❌ None yet ([details](#6-future-work-should-become-the-poll-list)) |

Capture also kept running ahead of triage: 65 records → 70 at the playbook → **72** now,
all `seed`, plus an open high-priority task (`^managed-agent-record`) to add another
Future record, which your own work log already doubts.

## Seven critiques of the content as it stands

### 1. The section tree is a feature taxonomy, so a faithful triage would still produce a feature tour

**49 of 72 records (68%) sit under "What is SASE?"**, split across nine subsections named
after subsystems: macros, agent CLIs, memory, turns, gates, artifacts, workbench, config,
and TUI. Anchor/fold triage fixes length but not shape. If every subsection keeps one
anchor, the post is still a nine-stop tour, the one genre the July post already
occupies.

The album already contains a stronger shape: **three bets plus an honest ledger.**

1. *Wrap the agent CLIs, not the models* (`sase_is_a_meta_harness`).
2. *Models judge; boring code decides* (`mayor_vs_cockpit`, `agents_are_single_turn`,
   `plan_mode_is_a_gate`, `the_machine_is_the_bottleneck`). This is the deterministic-host
   thesis that the Dec 4 review identified.
3. *Agents start cold; give them memory with receipts*
   (`glossary_and_decisions_memory_webs`).

Then come how you use it, what you got wrong, and the close. Don't change the schema for
this. The playbook rule "zero anchors → the section merges" gets you there by itself:
under the suggested verdicts, **Prompt language, Agent CLIs, Artifacts, Config, and
Future Work all end with zero anchors**. [The outline below](#the-outline-the-anchor-counts-will-produce)
is what the checkpoint's anchor count will show.

### 2. The July post already spent about six of these claims

`docs/blog/posts/structured-agentic-software-engineering.md` (published 2026-07-08, about
2,900 words) contains:

- "Alternations are the direct answer to 'one prompt equals one agent'", with the
  Cartesian product and `%{%m:opus | %m:sonnet}`. Your `alternations` claim opens "One
  prompt does not have to mean one agent."
- `%wait` with worked examples, `#fork` ("resumes a prior agent"), and `%model`.
- "Launch approval is the second gate. If a running agent asks SASE to launch more
  agents, the request becomes a priority `LaunchApproval` notification." So
  `agents_launch_agents` ("Sase agents should (one day) be able to launch other sase
  agents") **contradicts your own published post.**
- "SASE Wraps Agent CLIs, Not Models" as a section heading, which `sase_is_a_meta_harness`
  must go beyond rather than repeat.

So `agent_control_flow`, `the_wait_directive`, and `alternations` become **folds** inside
`mayor_vs_cockpit` / `research_swarms`, as one "you've seen the syntax (link); here's why
it matters" clause. Only the *vibe evals* angle of alternations is new. The July post's
"What's Next" promised separate posts on Beads/SDD, Patches, hooks, **mentors**, review
comments, **memory**, Telegram/mobile, and **plugin architecture**, and nine
`draft: true` posts already exist for several of them. That is the natural home for the
Later pile (mentors, plugins, YAML layers, prompt composer, beads). It also means this
post *does* deliver the promised memory post in miniature, which is worth saying.

### 3. The census should decide which features earn words

`sase footprint` has recorded since 2026-08-30: 40 observed CLI/TUI days, 94 macro days,
all actors. It answers "would I actually show this?" better than taste does:

| Feature (record) | Recorded use | Implication |
| --- | --- | --- |
| `#fork` (`the_fork_macro`) | **444 human + 1,464 agent**, 88 of 94 days | Your most-used human feature: the proof inside `agents_are_single_turn` |
| Prompt-stash restore (`layers_of_prompt_management`) | **145 human**, 36 of 40 days | Real; it belongs in the prompt-widget post |
| `sase memory read` (`glossary_and_decisions_memory_webs`) | **9,576 agent**, 40 of 40 days | Anchor evidence |
| `sase artifact read` (`audited_artifact_reads`) | **6,288 agent**, 40 of 40 days | Fold evidence; replace "seems valuable" |
| `sase tool run` (`every_command_is_a_record`) | **368 agent**, 33 of 40 days | Real, but "every expensive command" is not true |
| `sase gate create` | 28 agent, 10 of 40 days | Gates are real, but a modest volume |
| Hijack (`agent_hijack`) | **2 human** (TUI) + 3 agent (CLI) | The "what I got wrong" story |
| `sase launch request` (`agents_launch_agents`) | 3 agent | Shipped, rarely used: Cut |
| Goals (`goals`) | 5 agent, last 2026-11-11, 0 human | Later |
| Mentors (`mentors`) | **0**: macro, review key, and axe `mentor_checks` hook | Later. Don't feature a reviewer you haven't run in 98 days. |
| RECORD deck / page-blocks view (`decks_cards_and_blocks`) | 0 / 0 | Later |
| All cataloged surfaces | **824 of 3,732** have any recorded use | The single best number for `sase_is_too_complex` |

Caveats to keep the numbers honest: the catalog counts every CLI option, key, macro, and
config leaf, so the denominator is granular by design. The ledger also reports 11,135
unknown IDs, so treat a zero as "not seen," not "proven unused." Re-run on publish day,
as the spine's footnote (b) already says for commit counts.

### 4. The hijack story is now live

`delete_stuff` (Nov 29) says "I should probably delete a bunch of features like agent
hijacking." Since then, `git log --grep=hijack` in sase shows `fix(hijack): allow
soft-disabled recovery targets` (Dec 3) and three hijack commits on **Dec 6**: custody
restore, liveness-aware successor ack-wait, and failed pre-ack successors. Human
hijacks in the census: **2**. That gap between investment and use, which the factory
makes cheap to keep widening, *is* `sase_is_too_complex`. Fold `agent_hijack` and
`delete_stuff` into it, moving both sections to `not_ready`, and the "not ready" section
gains its one unforgettable paragraph. Keep `agent_hijack`'s clean claim ("Stopping an
agent and giving up its work should be two different buttons") as the setup. The idea
is good; the lesson is how much code a good idea attracted.

### 5. A dozen claims are still to-dos, wishes, or specs

The schema defines `claim` as "an assertion a reader could dispute." Seventeen claims
match should/need/must/TODO patterns. Some are legitimate normative claims (hijack's
"should be two different buttons"), but about a dozen are not assertions:

- To-dos: `microsoft_ceo_…`, `interfaces`, `bead_lifecycle`.
- Requirement lists: `decks_cards_and_blocks`, `repos_vs_directories`,
  `files_not_tracked_by_a_vcs`.
- Wishes that already shipped: `agents_launch_agents`, `model_alias_pools`.
- Hedges: `audited_artifact_reads` ("seems valuable"), `artifact_links` ("essential I
  think").
- Teasers and glue: `host_owned_completion`, `sase_is_many_abstractions`,
  `the_prompt_composer`.

None of these can be an anchor as written. The table either folds them with a rewrite or
parks them.

The voice measurement from Dec 4 still holds and has a new wrinkle:

| Created | Records | Em-dashes | Semicolons | Avg claim words |
| --- | --- | --- | --- | --- |
| ≤ Dec 2 | 34 | 0 | 0 | 27.7 |
| Dec 3–4 (swarm-assisted additions) | 32 | 16 | 7 | 34.3 |
| Dec 5–6 | 6 | 0 | 1 | 35.2 |

Four of the thirteen suggested anchors come from the Dec 3–4 register:
`mayor_vs_cockpit`, `sase_is_a_meta_harness`, `agents_are_single_turn`,
`the_machine_is_the_bottleneck`. The playbook's "dictate, never paste" rule handles
anchors automatically. Folds are where the swarm register would leak in, because a
one-sentence fold is tempting to paste. Say those aloud too.

### 6. Future Work should become the poll list

Future Work is now 10 records, the largest section outside "What is SASE?". Most of it
is internal v2 design (`interfaces`, `repos_vs_directories`, `bead_lifecycle`,
`files_not_tracked_by_a_vcs`) that readers cannot evaluate. A long roadmap also fights
the close ("I'm just about out of time, money, and tokens").

`out_of_tokens` promises "type:poll GitHub issues." On `sase-org/sase` today there are
**no issues matching "poll", no poll label, and Discussions are disabled**
(`has_discussions: false`). GitHub's native polls live only in Discussions.

Both problems share one fix. Turn the 3–5 future items worth a reader's vote into
`out_of_tokens`'s poll list: evals ("what would you measure?"), interfaces ("TUI, web,
or a managed-agent API for v2?"), and memory-vs-docs, plus optionally "which feature
should I delete first?". Then create exactly those polls, after enabling Discussions or
creating a `type:poll` label, before publishing. Everything else in Future goes Later or
Cut. This also resolves a **new contradiction** from Dec 6: `why_a_tui` defends the TUI
while `interfaces` asks "TUI? Web?". Defend the v1 choice in the TUI beat and put the v2
question to readers.

### 7. Three claims are factually narrower than written

Each was checked against the sase checkout at `0c5d0b3df1` (2026-12-06):

- **`plan_gates_have_five_outcomes`** holds for **tale** plans only. `notification-gates.md`
  gives tale plans `(approve AND commit) OR reject OR feedback` and epic plans
  `approve OR reject OR feedback`, which has three outcomes. The code says *approve*,
  not *accept*. The OR-of-ANDs semantics are right: the glossary confirms "answering
  selects a non-empty subset of exactly one branch".
- **`a_gate_never_blocks_an_agent`.** The glossary says creating a gate turn "stages a
  handoff that the host adopts after the turn completes through `/sase_final`" and "never
  keeps its creator alive while awaiting a human." Replace "ends the agent's turn" with
  "stages a handoff; the agent finishes its turn and the host owns the wait."
- **`commit_tags`** says "Every commit carries a set of SASE commit tags." The
  project-cancel commit `55c2f49f` carries `SASE_BEAD`, `SASE_TYPE`, `SASE_AGENT`, and
  `SASE_MODEL` trailers linked to the beads and agents sidecars, which makes a great
  figure. The release-train commits (`ce758da7`, `3d82320a`) carry none. Say "every
  SASE-authored commit."

Also verified and correct: `five_layers_of_yaml` matches the five-layer deep merge in
`files-and-merging.md`, though layer 4 is all selected `sase_*.yml` overlays, not only
the machine's. The Admin Center shows "the full provenance stack with the winning layer
marked." `decks_cards_and_blocks` matches the Agents-tab deck/card/block model. The
spine's "Claude, Codex, Muse, Grok, and three others" matches the seven provider docs.

## Your nine starting anchors, critiqued

The nine you listed in `^highlight-records`: eight hold up.

- **Keep as anchors:** `sase_is_a_meta_harness`, `mayor_vs_cockpit`, `research_swarms`
  (but rewrite its claim: today it is a ladder, not a claim about swarms),
  `sase_is_too_complex`, `ai_slop`, `tree_shaker_not_a_jelly_maker`, `out_of_tokens`
  (only once the polls exist), and `swes_only_build_factories_now` (only with one honest
  counterargument).
- **`why_a_tui` is the weakest.** Its claim lists three reasons rather than making a
  disputable bet, and the July post already toured the Agents tab. Keep it as a *short*
  anchor because you've wanted the section since August and readers do ask. Move its
  `section` to `tui` so the new TUI section has its anchor, add the honest cost (your Jun
  18 note: "the agents tab is the buggiest part of the TUI"), and make it the first
  demotion candidate at the checkpoint.

Four more should be anchors:

| Add | Why it earns a beat |
| --- | --- |
| `agents_are_single_turn` | The most original idea in the album, and the mechanism behind gates, forks, and host completion. It hosts five folds. Without it, the thesis has no engine. |
| `plan_mode_is_a_gate` | The hook every reader already knows (plan mode), generalized. It has your best quote ("Plan mode is the canonical or best example of some deeper primitive. I know it. Interrupts?") and the paper's CRP, which you highlighted with "This is a LOT like gates!" |
| `glossary_and_decisions_memory_webs` | The best-written claim, and now the best-evidenced. On Dec 6 a swarm cited `decisions:today-is-read-from-the-ledger` against your own proposal, and you cancelled `^waitng-status` ("The research doesn't support this idea."). |
| `the_machine_is_the_bottleneck` | A lived, disputable insight few readers have hit. It hosts ToolRuns, workspaces, shipped `%dispatch`, and usage limits, which resolves the scarce-resource contradiction in one place. |

Plus **one record that does not exist yet**: the worked example (next section).

## The worked example is already done; capture it

The `^one-bob-e2e-feature` task ("Select one bob-cli feature to showcase in 'How I Use
SASE?'", scheduled Dec 10) was answered today:

1. Retiring the stalled `sase_blog_drafts` project needed a clean project cancel, so
   `^plan-sase-blog-drafts` was moved to `bob#^fix-project-cancel`.
2. A research swarm produced `project_cancel_takes_its_work`. It then became a plan, an
   accepted decision record (`decisions:project-cancel-takes-its-work`), and phase bead
   `bob-cli-ux.5`.
3. Commits `e2e9705a`, `b0cf3efb`, and `55c2f49f` landed on Dec 6 from phase beads
   `bob-cli-ux.2`, `.4`, and `.5`. **Two different providers wrote them**
   (`muse/muse-spark-1.3-contributor` and `codex/gpt-6-luna`), and each commit is tagged
   with its bead, agent, and model.
4. The shipped CLI's own help example is `bob projects cancel sase_blog_drafts --dry-run`.
   A dry run today reports "takes its 35 open tasks with it". The task's open
   requirement says "Cancel `sase_blog_drafts#^prj` to verify this change!"

It walks every abstraction the anchors introduce (swarm → plan gate with `decisions:` →
epic → host-owned, tagged commit) on a problem readers will recognize: a stalled writing
project. It ends with the factory unblocking the post you're reading. The wip-vs-waiting
episode, where the swarm talked you out of a feature, is already attached as
`glossary_and_decisions_memory_webs`'s evidence, so the two stories don't compete.
**Create one record for it in `how_i_use_sase` with status `anchor`. That is the only
new record this pass should add.** It also gives `areas_of_responsibility` and
`alternations` a better host than the overloaded `research_swarms` (six folds).

## Suggested verdict for all 72 records

Grouped by current `section`. ★ marks your nine pre-picked anchors. "Torn" means the
schema's "take Fold when torn" rule applied; those are the first promotion candidates at
the checkpoint. **23 of the 37 folds have a host in a different section**, so per the
field description ("a fold shares its host's section") set both fields in one command:

```bash
bob records update zettel delete_stuff \
  --set status=fold --set section=not_ready \
  --note "Folds into [[sase_blog_zettel/sase_is_too_complex]]: the hijack census example"
```

### 🪝 Intro (3)

| Record | Suggested verdict | Host (folds) | Fix at triage / evidence |
| --- | --- | --- | --- |
| `inspired_by_the_sase_paper` | **Fold** | intro footnote (1) | Paper ref is still `ready` (unread, 2 highlights). Say "named after, and shaped by" instead of "aims to realize"; map CRP → gates (your own highlight); disambiguate Secure Access Service Edge in the same footnote. |
| `swes_build_the_software_factory` | **Fold** | intro pride paragraph | The weak form opens; `swes_only_build_factories_now` closes. Define "software factory" in one sentence here. |
| `what_came_before` | **Fold** | `research_swarms` | Two progression ladders in one album; merge into one personal ladder (`tmux_ai_window` = rungs 0–1). Drop "standard stages most SWEs go through." |

### 🧱 What is SASE? (6)

| Record | Suggested verdict | Host (folds) | Fix at triage / evidence |
| --- | --- | --- | --- |
| `breadth_and_depth` | **Fold** | `sase_is_too_complex` | Breadth-first is the cause of the complexity; one clause there. Cut if it doesn't fit when spoken. |
| `mayor_vs_cockpit` ★ | **Anchor** | — | Thesis beat. Keep the Gas Town contrast generous and dated. Hosts the control-flow folds. |
| `recursive_sase_improvement` | **Fold** | `swes_only_build_factories_now` | "The factory's product is the next factory." Needs one outward-facing outcome. |
| `sase_is_a_meta_harness` ★ | **Anchor** | — | Bet 1. Cite Omnigent plus your *Beyond the Agent Harness* highlight (its boundary test). Hosts the agent-CLI cluster. |
| `sase_is_many_abstractions` | **Cut** | — | Table-of-contents glue, not a claim. |
| `why_a_tui` ★ | **Anchor (short)** | — | First demotion candidate. Move `section` → `tui`. Add the cost from your Jun 18 note ("agents tab is the buggiest part"). Its v2 doubt goes to the polls. |

### 📜 Prompt language (6)

| Record | Suggested verdict | Host (folds) | Fix at triage / evidence |
| --- | --- | --- | --- |
| `agent_control_flow` | **Fold** | `mayor_vs_cockpit` | This is the thesis restated, and the syntax shipped in July. Fix "deterministicly". |
| `alternations` | **Fold** | `research_swarms` | The July post already covered alternations in almost the same words ("the direct answer to 'one prompt equals one agent'"). Only "vibe evals" is new. |
| `layers_of_prompt_management` | **Later** | — | Prompt-widget post (the `prompt-widget-and-nvim` draft exists). Keep the evidence: 145 human stash restores on 36 of 40 days. |
| `model_alias_pools` | **Fold** | `sase_is_a_meta_harness` | Rewrite in the present tense (shipped). Pooling across rival labs is your answer to the commoditization objection. |
| `the_prompt_composer` | **Later** | — | Same post as the prompt layers. The claim is a shrug, not an assertion. |
| `the_wait_directive` | **Fold** | `mayor_vs_cockpit` | Already shown in July. One clause plus a link; note `bead=` / `hood=` / `time=` waits. |

### 🤖 Agent CLIs (4)

| Record | Suggested verdict | Host (folds) | Fix at triage / evidence |
| --- | --- | --- | --- |
| `agent_cli_installs_and_updates` | **Fold** | `sase_is_a_meta_harness` | The adapter tax of wrapping 7 fast-moving CLIs, in one sentence. |
| `auto_retry_agent_failure` | **Fold** | `sase_is_a_meta_harness` | Use the Claude-outage screenshot as the caption. |
| `microsoft_ceo_thinks_model_agnostic_architecture_is_good` | **Cut** | — | Still a TODO with 0 highlights on the ref. If you capture the quote and timestamp today, fold it into `sase_is_a_meta_harness`. |
| `usage_limits_and_api_costs` | **Fold** | `the_machine_is_the_bottleneck` | Resolve the scarce-resource question in one place: tokens cap the month, the machine caps the hour. |

### 🧠 Memory (3)

| Record | Suggested verdict | Host (folds) | Fix at triage / evidence |
| --- | --- | --- | --- |
| `glossary_and_decisions_memory_webs` | **Anchor** | — | Has the album's best proof now: a swarm cited your decision record and you cancelled `^waitng-status`. 9,576 memory reads. |
| `memory` | **Fold** | `glossary_and_decisions_memory_webs` | The setup line. Use the "every wrong way possible" joke once, here. |
| `skills_should_be_procedural_memories` | **Fold** | `glossary_and_decisions_memory_webs` | The only record with `## Draft` prose; it shrinks to 1–2 sentences ("mistake?"). |

### 🔁 Turn…Tribe (8)

| Record | Suggested verdict | Host (folds) | Fix at triage / evidence |
| --- | --- | --- | --- |
| `agent_hijack` | **Fold** | `sase_is_too_complex` | Move `section` → `not_ready`. 2 human TUI hijacks in 40 recorded days, yet 4 hijack commits since `delete_stuff` was written (3 on Dec 6). |
| `agents_are_single_turn` | **Anchor** | — | The most original idea in the album. Hosts finalizers, host completion, fork, and the taxonomy diagram. |
| `finalizers` | **Fold** | `agents_are_single_turn` | Phrase it as "the host picks the door," not the model. |
| `implemented_before_the_codex_app` | **Cut** | — | Unprovable from the repo: first sase commit is 2026-02-14 and the Codex app launched 2026-02-02. |
| `multi_provider_swarms` | **Fold** | `research_swarms` | Drop the lab-access speculation. Supply the Neon-vs-Opus example your note asks for. |
| `subagents_are_not_enough` | **Fold** | `research_swarms` | Name the concrete limits: durable identity, visibility, cross-provider, waits beyond a turn. |
| `the_fork_macro` | **Fold** | `agents_are_single_turn` | The most-used feature in the album: 444 human + 1,464 agent forks on 88 of 94 days. Drop the "ANY … other users" future. |
| `turn_session_clan_tribe` | **Fold** | `agents_are_single_turn` | One diagram. Footnote hood and tribe; clan "waves" go Later. |

### 🚦 Gates (5)

| Record | Suggested verdict | Host (folds) | Fix at triage / evidence |
| --- | --- | --- | --- |
| `a_gate_is_an_or_of_ands` | **Later** | — | Gates deep dive or docs. The five-outcomes formula already carries the algebra. |
| `a_gate_never_blocks_an_agent` | **Fold** | `plan_mode_is_a_gate` | Torn; promote it at the checkpoint. Fix the wording: the agent *stages a handoff* and finishes its turn. |
| `gate_answers_carry_inputs` | **Later** | — | Spec-level detail. |
| `plan_gates_have_five_outcomes` | **Fold** | `plan_mode_is_a_gate` | True for **tale** plans only; epic plans are `approve OR reject OR feedback`. The code says "approve," not "accept." |
| `plan_mode_is_a_gate` | **Anchor** | — | The hook every reader knows. Use your "deeper primitive. Interrupts?" quote and the paper's CRP highlight. |

### 🎨 Artifacts (6)

| Record | Suggested verdict | Host (folds) | Fix at triage / evidence |
| --- | --- | --- | --- |
| `artifact_links` | **Cut** | — | "Immature, but essential I think" is not a claim. |
| `audited_artifact_reads` | **Fold** | `glossary_and_decisions_memory_webs` | 6,288 agent artifact reads, plus the screenshot of an agent reading 4 plans. |
| `bead_lifecycle` | **Later** | — | Beads & SDD post. |
| `beads_and_birds` | **Later** | — | A good opener for the Beads & SDD post. |
| `plans_that_scale` | **Fold** | `plan_mode_is_a_gate` | Drop "better than Claude Code"; show one `decisions:` block. Fix `effect`/`pla`. |
| `repos_vs_directories` | **Later** | — | Architecture post. |

### 🧰 Agent Workbench (6)

| Record | Suggested verdict | Host (folds) | Fix at triage / evidence |
| --- | --- | --- | --- |
| `commit_tags` | **Fold** | `agents_are_single_turn` | Say "every SASE-authored commit"; the release-train commits carry no tags. Show the `SASE_BEAD`/`SASE_AGENT`/`SASE_MODEL` trailer. |
| `every_command_is_a_record` | **Fold** | `the_machine_is_the_bottleneck` | Torn; promote it at the checkpoint. 368 tool runs in 40 days, so say "commands routed through `sase tool run`," not "every." |
| `host_owned_completion` | **Fold** | `agents_are_single_turn` | Torn. It's a 12-word teaser: name the hack and the asset, or it stays a fold. |
| `monorepo_tools_are_trending` | **Cut** | — | An unanchored prediction that sits oddly beside SASE's polyrepo design. |
| `one_workspace_per_agent` | **Fold** | `the_machine_is_the_bottleneck` | The isolation-versus-cost trade-off in one sentence. |
| `the_machine_is_the_bottleneck` | **Anchor** | — | A lived insight. Hosts ToolRuns, workspaces, `%dispatch`, and usage limits. |

### ⚙️ Config, Plugins, Services (4)

| Record | Suggested verdict | Host (folds) | Fix at triage / evidence |
| --- | --- | --- | --- |
| `everything_is_a_plugin` | **Later** | — | The plugin-architecture post that July's "What's Next" promised. |
| `five_layers_of_yaml` | **Later** | — | Same post. Accurate per `files-and-merging.md`, though layer 4 is all selected overlays, not only "this machine." |
| `jobs_are_deterministic` | **Fold** | `mayor_vs_cockpit` | Watch the pre-blog task "Routine jobs should never launch agents, only create beads?!" If it lands, this claim changes. |
| `mentors` | **Later** | — | ChangeSpec post. Footprint records zero uses of the mentor macro, the review-mentors key, and the axe `mentor_checks` hook since 2026-08-30. |

### 🎮 TUI and Telegram (1)

| Record | Suggested verdict | Host (folds) | Fix at triage / evidence |
| --- | --- | --- | --- |
| `decks_cards_and_blocks` | **Later** | — | TUI/mobile post. The claim is a requirements list ("We need…"), and the RECORD deck and page-blocks view have zero recorded uses. |

### 🔍 How I use SASE (3)

| Record | Suggested verdict | Host (folds) | Fix at triage / evidence |
| --- | --- | --- | --- |
| `areas_of_responsibility` | **Fold** | `research_swarms` | Torn. It's a surprising, human beat (SASE for +body/+love); promote it if the post needs warmth. |
| `research_swarms` ★ | **Anchor** | — | Rewrite the claim so it is about swarms (rung 4), not just a ladder. Hosts the merged ladder. |
| `types_of_tokens` | **Fold** | `research_swarms` | Only if it says what changes per type (model, effort, fan-out). Otherwise Cut. |

### 🛑 Not ready (3)

| Record | Suggested verdict | Host (folds) | Fix at triage / evidence |
| --- | --- | --- | --- |
| `ai_slop` ★ | **Anchor** | — | Promote the 4 categories (including "prompt debt") into the claim. Fix "each of this". |
| `fighting_slop` | **Fold** | `ai_slop` | One caught-slop example per tool. |
| `sase_is_too_complex` ★ | **Anchor** | — | Proof: only 824 of 3,732 cataloged surfaces have any recorded use since Aug 30. Hosts hijack, delete-stuff, and breadth. |

### 🔮 Future Work (10)

| Record | Suggested verdict | Host (folds) | Fix at triage / evidence |
| --- | --- | --- | --- |
| `agent_archive` | **Cut** | — | Cross-user restore conflicts with the publish-only agents-sync decision; local archive/restore already exists. |
| `agents_launch_agents` | **Cut** | — | Your July post already published `LaunchApproval` as shipped. |
| `bob_task_events` | **Later** | — | A bob post. |
| `delete_stuff` | **Fold** | `sase_is_too_complex` | Move `section` → `not_ready`. With the hijack census, it becomes the "what I got wrong" story. |
| `evals` | **Fold** | `out_of_tokens` | A poll: "What would you measure?" Pairs with vibe evals. Pre-blog "Create eval framework" could make it stale. |
| `files_not_tracked_by_a_vcs` | **Later** | — | An artifacts/architecture design question. |
| `goals` | **Later** | — | The ledger ships, but footprint shows 5 agent uses ever (last Nov 11) and 0 human. |
| `interfaces` | **Fold** | `out_of_tokens` | A poll: "TUI, web, or a managed-agent API for v2?" This resolves the tension with `why_a_tui`. |
| `memory_and_docs_are_the_same` | **Fold** | `out_of_tokens` | A poll. The cited research is unread (`from_agent_behaviour…` is `ready`). |
| `remote_machines` | **Fold** | `the_machine_is_the_bottleneck` | Shipped `%dispatch` is the answer to the bottleneck; pooling gets one clause. |

### 🏁 Conclusion (4)

| Record | Suggested verdict | Host (folds) | Fix at triage / evidence |
| --- | --- | --- | --- |
| `optimal_experience_not_optimal_performance` | **Cut** | — | Title and claim disagree, and five-provider swarms contradict "token efficiency." Also a typo (`scalabiliity`). |
| `out_of_tokens` ★ | **Anchor** | — | The CTA. Hosts the 3–5 surviving future items as polls. Create them before publish: no poll issues or label exist, and Discussions are disabled. |
| `swes_only_build_factories_now` ★ | **Anchor** | — | Needs one honest counterargument (verification, product judgment). |
| `tree_shaker_not_a_jelly_maker` ★ | **Anchor** | — | Reconcile "never ready" with the published install guide. |

## What the suggested verdicts add up to

| Verdict | Records | Words each (playbook) | Words |
| --- | --- | --- | --- |
| Anchor | 13 + 1 new (worked example) | ~200 | ~2,800 |
| Fold | 37 | ~35 | ~1,300 |
| Intro (already prose) + transitions | — | — | ~550 |
| Later | 14 | — | — |
| Cut | 8 | — | — |
| **Total** | **72 (+1)** | | **~4,650 (≈20-minute read)** |

Later + Cut = 22 of 72 (31%), inside the playbook's 10–50% sanity band. Fold load per
host: `research_swarms` 6 (move 2 to the new worked-example anchor), `agents_are_single_turn` 5,
`the_machine_is_the_bottleneck` 4, and 3 or fewer for every other host. If the
whole-read checkpoint shows the post running long, the cheapest demotions are
`why_a_tui` → fold and the "torn" folds staying folds. If it runs thin, promote
`every_command_is_a_record`, `a_gate_never_blocks_an_agent`, or `host_owned_completion`
(the last only once its claim names the hack).

## The outline the anchor counts will produce

Count anchors per section after applying these verdicts and the section moves. Prompt
language, Agent CLIs, Artifacts, Config, and Future Work each have **zero** anchors, so
by the playbook's own rule they dissolve. What remains is seven headings with an argument
running through them:

1. **Intro.** The pride paragraph (already prose), the weak factory claim, and the
   footnote for the name, the paper, and Secure Access Service Edge.
2. **Wrap the CLIs, not the models.** `sase_is_a_meta_harness`, with folds for alias
   pools, retries, installs, and usage. Then `why_a_tui`, short.
3. **Models judge; boring code decides.** `mayor_vs_cockpit` → `agents_are_single_turn` →
   `plan_mode_is_a_gate` → `the_machine_is_the_bottleneck`. This is the spine of the
   essay: four anchors and about 15 folds, including the one-line July recap of `%wait`,
   alternations, and `#fork`.
4. **Memory with receipts.** `glossary_and_decisions_memory_webs`, with AGENTS.md,
   skills, and audited reads folded in.
5. **How I use SASE.** `research_swarms` (with the merged ladder) → the project-cancel
   worked example.
6. **What I got wrong.** `sase_is_too_complex` (824/3,732, hijack, delete) → `ai_slop`
   (four categories, fighting slop).
7. **Close.** `swes_only_build_factories_now` → `tree_shaker_not_a_jelly_maker` →
   `out_of_tokens` (3–5 polls).

That is roughly the Dec 4 review's "factory frame, deterministic-host spine,
tree-shaker tone", now reached by counting anchors rather than by restructuring.

## Ranked changes

1. **Triage all 72 in one sitting, fixing claims as you go.** Mark your eight surviving
   pre-picks, then the four additions, then sweep by section with the table open beside
   you, naming hosts and moving sections in the same command. For every *surviving*
   record with a factual problem, rewrite the claim during triage:
   - `a_gate_never_blocks_an_agent`: change to "staged handoff".
   - `plan_gates_have_five_outcomes`: scope to tale plans; use "approve".
   - `commit_tags`: say "SASE-authored".
   - `every_command_is_a_record`: say "routed through `sase tool run`".
   - `model_alias_pools`: rewrite in the present tense.
   - `multi_provider_swarms`: drop the lab speculation.
   - `plans_that_scale`: drop "better than Claude Code"; fix the typos.
   - `the_fork_macro`: drop "ANY … other users".
   - `inspired_by_the_sase_paper`: change "aims to realize" to "shaped by".
   - `research_swarms`: make the claim about swarms.
   - `ai_slop`: put the four categories in the claim.
2. **Run `bob projects cancel sase_blog_drafts`** (`--dry-run` first; it takes 35
   tasks). This closes the requirement on `bob#^fix-project-cancel` and becomes the
   final beat of the worked example. Then point `^v1-draft`'s done-check at "no record
   is `seed`, `anchor`, or `fold`", and update the `sase_blog` Projects callout's
   "Cut or draft all records" line. The bob-cli decision record
   `project-cancel-takes-its-work` says external dependents like `^v1-draft` recover
   normally, so nothing else is lost.
3. **Create the worked-example record** in `how_i_use_sase` as an anchor (the
   project-cancel chain above). Rehome `areas_of_responsibility` and `alternations`
   there. Close `^one-bob-e2e-feature` and `^managed-agent-record`: the first is
   answered, and the second is covered by `interfaces`, which you already doubted.
4. **Freeze capture for real.** The six Dec 5–6 additions show the default still runs
   toward new records. From now on a new idea is a dated `## Notes` bullet on an
   existing anchor, never a new seed, until the v1 draft exists.
5. **Turn Future Work into polls and make them exist.** Pick 3–5 questions, enable
   Discussions on `sase-org/sase` (or create a `type:poll` label), and file them before
   publish. Otherwise `out_of_tokens` sends readers to an empty page.
6. **Put the census in the "not ready" beat.** Use 824 of 3,732 surfaces used, 2 human
   hijacks against 4 recent hijack commits, and 444 human forks, with the caveats from
   [critique 3](#3-the-census-should-decide-which-features-earn-words). Re-run on publish
   day alongside footnote (b)'s commit and LOC counts, and split the "~4.2 million
   lines" into test and non-test while you're there.
7. **Write the one-line thesis at the top of `sase_blog_contents.md`** and link the six
   unlinked records (or drop them as Later/Cut). Let the checkpoint's anchor counts
   collapse the subsections into [the seven-heading outline](#the-outline-the-anchor-counts-will-produce).
8. **Settle the July relationship in one sentence**, e.g. "the launch post showed the
   front door; this one is about the bets behind it". Fold the July-covered features
   into a recap clause with a link.
9. **Audit `sase_pre_blog` for claim-changing tasks.** Twenty open tasks gate the launch,
   and three would change claims: "Routine jobs should never launch agents, only create
   beads?!" changes `jobs_are_deterministic`; "Create eval framework" changes `evals`;
   the security audit affects the safety story. Decide those three before dictating the
   affected beats. Don't let items like "read all of adr.github.io" or "make docs as nice
   as zensical.org" gate the post.
10. **Before publishing:** read the SASE paper's appendix (still `ready`) or keep the
    hedged "shaped by"; capture the Nadella quote or leave it cut; read the docs-vs-memory
    paper behind `memory_and_docs_are_the_same` (still `ready`) or phrase its poll without
    citing it.

### Immediate next steps

1. **5 min:** `bob projects cancel sase_blog_drafts --dry-run`, then for real; rewire
   `^v1-draft`'s done-check.
2. **One 🍅:** triage all 72, comparing against
   [the table](#suggested-verdict-for-all-72-records) and fixing claims in place.
3. **5 min:** create the worked-example anchor record and read `tracks/status/anchor.md`
   top to bottom. If those 14 claims were the whole essay, would it hang together?
4. **Next 🍅:** dictate the "What I got wrong" section first, since the hijack census is
   the freshest material you have. Then do the close.

## Method and sources

- **Album (vault, 2026-12-06):** all 72 records read in full: frontmatter, notes, and the
  one `## Draft`. Inputs also included `sase_blog_zettel.md` (schema and tally: 72 zettels,
  all seed), `sase_blog_contents.md`, `sase_blog.md`, `sase_blog_drafts.md`,
  `sase_pre_blog.md`, and `git log` for the album since the Dec 4 review. Voice metrics
  were computed over the `claim:` fields grouped by `created` date.
- **Prior research (audited reads):** `research:202612/sase_blog_zettel_claims_review/sase_blog_zettel_claims_review.md`
  and `research:202612/sase_blog_anchor_fold_playbook/sase_blog_anchor_fold_playbook.md`
  (sase project), plus `research:202612/wip_vs_waiting/wip_vs_waiting.md` (bob-cli).
- **Memory:** bob-cli `glossary:album-note`, `record-note`, and `album-track`;
  `roster:decisions` and `decisions:project-cancel-takes-its-work`.
- **sase checkout `0c5d0b3df1` (opened via `sase repo open sase`):**
  - `docs/reference/glossary.md` (Gate Turn, Sase Gate) and
    `docs/reference/automation/notification-gates.md` (tale vs epic plan queries).
  - `src/sase/_plan_gate_metadata.py`, `docs/reference/work-units/plan-format.md`,
    `docs/reference/config/files-and-merging.md`, and `docs/reference/tui/admin-center.md`.
  - `docs/reference/tui/agent-statuses.md` (decks/cards/blocks),
    `docs/reference/macros/directives.md` (`%wait`), and `docs/reference/providers/`.
  - `docs/blog/posts/*.md` (the July post's text, `draft:` flags, word counts), and
    `git log --grep=hijack`.
- **bob-cli checkout:** commits `e2e9705a`, `b0cf3efb`, `55c2f49f` (trailers),
  `ce758da7`, and `3d82320a`. Also `bob projects cancel sase_blog_drafts --dry-run`
  (read-only).
- **Footprint census:** `sase footprint status`, `list -a everyone -r all -f json`, and
  `show -a everyone -r all <id>` for each feature cited (recording since 2026-08-30).
- **GitHub (read-only `gh`):** `sase-org/sase` issue search for "poll", label list, and
  `has_discussions`.
- **Vault refs:** highlights on `ref/papers/agentic_software_engineering` (2) and
  `beyond_the_agent_harness` (1); statuses of `from_agent_behaviour_to_agent_friendly_documentation`
  (`ready`) and the SASE paper (`ready`).
