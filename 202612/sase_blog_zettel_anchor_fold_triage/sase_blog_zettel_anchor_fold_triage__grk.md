# SASE blog zettel album: seed-to-verdict critique (wave 2)

> **Research query:** Review and critique the content planned so far for the SASE blog
> post, whose claims are written as record notes in `~/bob/sase_blog_zettel/` (with the
> bob-cli project's glossary memory web as context on albums and records), and end with
> next steps or a ranked list of changes to consider.

## Bottom line

The album is ready to triage and not ready to dictate from. All **72** zettels are
still `status: seed`. The Anchor / Fold schema the playbook asked for is already live
— empty `tracks/status/anchor.md` and `tracks/status/fold.md` pages are waiting — and
the editorial machine still has not run. Collection ran instead: 65 cards on 4 Dec, 70
when the playbook was written, **72 tonight**. Each new seed is a 100–300 word obligation
until it is marked otherwise.

Treat this sitting as a verdict pass, not a writing pass. Mark every card Anchor, Fold
(with a named host), Later, or Cut until `tracks/status/seed.md` reads zero. Then
dictate. A 72-card equal pile is a 10,000-word feature manual; **17 anchors plus named
folds** is a 4,500–6,000-word essay with a burn-down meter.

The nine cards you already highlighted as anchors still earn that mark. The seven cards
added after the 4 Dec review do not: three are folds into `plan_mode_is_a_gate`, one is
a fold into `research_swarms`, and three are Later.

## Scope and inputs

Independent wave-2 critique, 2026-12-06, researcher `grk`. I did not read this swarm's
peer reports.

**Counted in the live vault**

- Album `~/bob/sase_blog_zettel.md`: 72 zettels, `🌱 72 seed`, `walk_by: section`.
- Every record note under `~/bob/sase_blog_zettel/*.md` (frontmatter, claim, notes,
  the one `## Draft` body).
- Spine `~/bob/sase_blog_contents.md`: 622 words, 17 `TODO` lines, 66 of 72 cards linked.
- Project `~/bob/sase_blog.md` and the still-live `sase_blog_drafts` chain (35 blocked
  "Draft or cut" tasks).
- Generated tracks, including `tracks/status/seed.md` (72) and
  `tracks/section/what/tui.md` (1).

**Glossary (bob-cli memory web)** used as the contract for what these files *are*:
an [[album-note]] owns the schema and the folder; each [[record-note]] is one durable
item with a required `claim`; [[album-track]] pages are Bob-owned teleprompters;
the article in `sase_blog_contents.md` is a [[prose-note]] and is the only place
dictated wording lives.

**Prior research, from vault-ingested copies.** The two filenames named in the prompt
(`sase_blog_zettel_claims_review.md`, `sase_blog_anchor_fold_playbook.md`) are **not**
present in this research-sidecar checkout under the `20*/**/*.md` artifact glob. I
used the copies already in the library:

- `ref/chat/sase_blog_zettel_claims_review` — 4 Dec lead synthesis; **queued / unread**.
- `ref/chat/sase_blog_anchor_fold_playbook` — 6 Dec; **read**, 6 highlights (the 2-of-4
  anchor test and the five fold moves).
- `ref/chat/sase_blog_from_album_to_v1` — the freeze-and-dictate report behind the
  playbook.

I also re-checked public prior art (GitHub Agent HQ, Databricks Omnigent) and Bryan's
library state for Hassan et al., Hua, Omnigent, and the Nadella episode.

This report **does not** re-litigate the playbook's workflow. That workflow is correct.
It asks whether today's 72 claims, under that workflow, will make a post.

## What changed since the unread 4 Dec review

The 4 Dec synthesis is still directionally right (triage is the bottleneck; the
deterministic-host thesis is sitting in the album; Future Work is the stale section).
Several of its action items are now obsolete, and several new problems have grown on
top of it.

| Then (4 Dec, 65 seeds) | Now (6 Dec evening, 72 seeds) |
| --- | --- |
| Status ladder Seed → Draft → Ready → Placed | Fork already in YAML: Seed → Anchor **or** Fold → Placed, plus Later / Cut. `tracks/status/{anchor,fold,placed,later,cut}.md` exist. **Zero cards on any of them.** |
| Advice: "flip `skills_…` to `draft`" | `## Draft` on that card is now a **process violation**. Anchors are dictated into the spine, never drafted in the zettel. |
| Advice: 30–35 "keep" records | Playbook budget is **15–20 anchors**. A keep-list that large recreates the mini-essay trap under new labels. |
| `sase_blog_contents.md` missing four strong cards | Those four are now linked. **Six newer cards are unlinked**, and there is still no TUI heading. |
| 15 sections; gate had 2 cards | 16 section choices; gate has 5; a `tui` subtrack exists with 1 card; `why_a_tui` still lives on the parent `what` track. |
| "Freeze the album today" | 7 cards arrived after 4 Dec 14:29. Two of them (`interfaces`, `decks_cards_and_blocks`) arrived **after** the playbook's 70-card freeze. |
| `sase_blog_drafts` should be retired | Still a WIP project whose outcome is "Cut or **draft** all records" and whose 35 blocked tasks still block `^v1-draft`. |

The schema work is done. Collection did not stop. Verdicts never started.

## Playbook applied to today's album

An **anchor** earns a 100–300 word beat dictated into `sase_blog_contents.md`. Mark it
when at least two of these hold: only you could say it; a skeptical engineer would
push back; the post's promise rests on it; other cards lean on it.

A **fold** earns 1–3 sentences inside a **named** host. The host note is the
bookkeeping. A fold with no host is not triaged.

**Later / Cut** are how 72 cards fit 5,000 words. Roughly half the album should leave
v1 this way.

Done-check, copied from the playbook because it is the right one: the v1 draft exists
when **no card is still `seed`, `anchor`, or `fold`**. The generated tally on the
album note is the burn-down meter.

The nine cards you highlighted on the cancelled `^highlight-records` task still pass
the 2-of-4 test, and the playbook already named them as the starting set:

`sase_is_a_meta_harness`, `mayor_vs_cockpit`, `why_a_tui`, `research_swarms`,
`sase_is_too_complex`, `ai_slop`, `tree_shaker_not_a_jelly_maker`, `out_of_tokens`,
`swes_only_build_factories_now`.

Mark those nine first. Everything after is reacting.

## Thesis, length, and the missing centerpiece

The album already contains one differentiated thesis. `mayor_vs_cockpit` states it
cleanly: push waits, queues, gates, finalizers, and triggers into boring code; reserve
models for judgment and creation. `agents_are_single_turn`,
`a_gate_never_blocks_an_agent`, `host_owned_completion`, `jobs_are_deterministic`,
and `every_command_is_a_record` are the same idea in different rooms.

The pride paragraph in the spine can stay as the opening. It is not the thesis.

**Length.** 72 placed cards at the old 150-word bar is ~11,000 words before
transitions. The July launch post is ~2.9K. The playbook's arithmetic still holds:
~17 anchors × ~200 words + ~25 folds × ~35 words + openers ≈ 5,000–6,000 words.
That is the post. Future Work as a ten-card heading is not.

**Centerpiece.** "How I use SASE" has three cards. One of them (`research_swarms`)
is the only card that can earn every coined term. The existing `^one-bob-e2e-feature`
task is still scheduled for 10 Dec and still has no chosen feature. This five-provider
critique swarm is sitting right here as the example: research swarm → (soon) a
plan-shaped verdict pass → named folds → a durable artifact. Walk that, and introduce
each term when the story reaches it.

`areas_of_responsibility` is a GTD color swatch, not a second how-I-use beat. Fold it
into `research_swarms` in one sentence ("I launch into `+dev` / `+body` / `+job`
workspaces the way GTD splits areas of responsibility").

## Claim-quality audit

The album's own `claim` description asks for **one sentence**, stated as an assertion
a reader could dispute. 36 of 72 claims are already two or more sentences.
`tree_shaker_not_a_jelly_maker` is seven. The claim field is absorbing draft prose
that belongs in the spine after triage.

These cards are **not claims**. Fix the sentence during the verdict, or they will
train the outline to treat reminders as paragraphs.

| Record | What it is instead | During triage |
| --- | --- | --- |
| `microsoft_ceo_thinks_model_agnostic_architecture_is_good` | Instruction: "Quote the CEO… Link to podcast!" | **Cut** the record. The Nadella episode is **finished** in the library (`ref/blogs/software_engineering_after_code_becomes_cheap_with_satya_nadella`, 0 highlights). Capture the quote + timestamp into `sase_is_a_meta_harness`'s notes, or drop it. |
| `the_prompt_composer` | A shrug ending in a question | **Fold** into `layers_of_prompt_management`. Keep the joke; the notes already name the LSP, placeholders, and `g<`. |
| `sase_is_many_abstractions` | Table-of-contents glue | **Cut**. The section track already lists the children. |
| `beads_and_birds` | Metaphor with no referent | **Fold** as the opener of `plans_that_scale`, or cut. Rewrite in English if it stays: beads are bug tickets redesigned for an agent reader. |
| `bead_lifecycle` | A v2 TODO | **Later**. |
| `agents_launch_agents` | "should (one day)" | **Rewrite** in the present or **Later**. Macros already launch agents; the remaining wish is ungated spawn. |
| `evals` | "there are several areas" | **Fold** into `alternations` (vibe evals today; here is what a real eval would measure). |
| `delete_stuff` | "I should probably" | **Fold** into `sase_is_too_complex` / `ai_slop` as the unused-feature lesson, with hijack as the example. |
| `types_of_tokens` | A list, not an assertion | **Fold** into `research_swarms` only if it says what you *do* differently per type; otherwise Cut. |
| `artifact_links` | "immature, but essential I think" | **Fold** into `audited_artifact_reads` or Later. |
| `host_owned_completion` | 12-word teaser | **Anchor**, but rewrite the claim to name the hack → the asset (agents never touch branches or PRs). |
| `decks_cards_and_blocks` | Four-sentence architecture RFC | **Later**, or one clause under `why_a_tui`. |
| `interfaces` | A scheduled idea you already doubt (`^managed-agent-record` work log: "I'm not sure this is a good idea anymore") | **Later**. |

Copy-edits that will get quoted against you if they land in the spine:
`deterministicly` (×2), `scalabiliity`, `effect`/`pla` in `plans_that_scale`,
"each of this slop categories", `compatability`, `unconcious` in the skills draft,
"starting to attempting to adopt", "a long ways", "effected the design", mixed
straight/smart quotes, SASE/sase capitalization.

## Credibility hazards that are still live

These are the same hazards the unread 4 Dec review named. They have not been edited
on the cards. They will be the first things a reader who opens the repo catches.

**1. `multi_provider_swarms`.** "Something even those working at those labs don't
have access to" is unknowable and false as exclusivity. GitHub Agent HQ (announced
2025-10-28; Claude + Codex in public preview 2026-02) assigns multiple vendor agents
to one issue and compares draft PRs. Karpathy's `llm-council` does multi-model
answer + peer review. Databricks **Omnigent** is in your library as a finished,
dropped blog with **8 highlights**
(`ref/blogs/introducing_omnigent_meta_harness_combine_control_and_share_your_agents`).
You already know this neighbor. The defensible claim is: durable, scriptable,
critique-and-synthesize swarms across competing CLIs, with repo access and artifacts,
as an everyday habit. Fold the narrowed claim into `research_swarms`. Supply the
Neon-vs-Opus example the note already asks for.

**2. Quantifiers.** `every_command_is_a_record` ("every expensive command"),
`commit_tags` ("every commit"), `the_fork_macro` ("ANY known session… other users
on other machines"), `everything_is_a_plugin` ("everything"). Narrow each, or a
reader who greps the repo will do it for you.

**3. `plans_that_scale`.** "Scale better than Claude Code's plan mode" is a
comparative with no metric. Keep the mechanism (`decisions:` blocks, Decision
Sheets). Drop "better". Fix the typos.

**4. `inspired_by_the_sase_paper` vs an unread paper.** Hassan et al.
(arXiv:2509.06216) is `queued`, **blocked on `^v1-draft`**. That dependency is
backwards: the intro is written last, and the intro is the card that wants the
paper. Two highlights already exist. Unblock the paper now, or hedge the claim to
a concept map (ACE → the Agents tab, CRP → gates, MRP → host-owned completion)
and disambiguate Hassan-SASE / this-SASE / Secure Access Service Edge. Hua's
*Beyond the Agent Harness* (arXiv:2611.06946) is a closer genre match, already
on `sase_blog` as a Next ref with one keep — a better pre-intro read.

**5. Shipped-vs-future.** `agents_launch_agents`, `model_alias_pools`, the first
half of `remote_machines`, and much of `goals` / `agent_archive` describe things
that exist. Filing them under 🔮 Future Work is the fastest way to lose readers
who try SASE the same afternoon. Present tense, or split, or Later.

**6. `implemented_before_the_codex_app`.** Still unproven as dated precedence.
Retitle as a differences comparison or Cut.

## Contradictions the post cannot print unresolved

Write the resolution as a dated note on the surviving host *during triage*, so
dictation does not re-decide it.

1. **Hijack vs delete.** `agent_hijack` (4 Dec) showcases the feature.
   `delete_stuff` (29 Nov) names hijacking as the first deletion candidate. The
   playbook's own "only you could say it" test favors the census story: fold hijack
   into `sase_is_too_complex` as "I built two buttons; I used the fancy one once."
   If hijack stays as a feature beat, `delete_stuff` needs a different example.

2. **What is scarce?** `the_machine_is_the_bottleneck` ("isn't tokens or my
   attention") vs `out_of_tokens` vs `usage_limits_and_api_costs`. One sentence
   resolves it: tokens cap the month, the machine caps the hour, attention caps
   everything. Put that sentence on `the_machine_is_the_bottleneck`.

3. **Evals vs vibe evals.** Merge into the `alternations` fold: this is the eval
   story today; here is what is still missing.

4. **"Never ready for individual use" vs the published install guide.**
   `tree_shaker_not_a_jelly_maker` currently says the post was never about
   production *or even individual* use. The live Get Started page invites
   installation. Name the tension ("I use it daily; I would not hand you the
   repo yet") or drop "individual use". A 4 Dec highlight on the unread review
   already says "Get rid of this text."

5. **Single-turn naming.** A turn is one provider run. A session is a chain. A
   clan is a parallel container. `hood` is a name prefix and `tribe` is a label;
   they are not containment. Teach three terms once, with one diagram. Footnote
   the other two. Fix the `Turn < Session < Clan < Tribe` title — `<` implies a
   chain that does not exist.

6. **`plan_gates_have_five_outcomes` arithmetic** is actually correct:
   nonempty subsets of `{accept, commit}` (3) plus `reject` plus `feedback` = 5.
   Keep it as a fold, not a beat. Do not spend a paragraph proving the counting.

## The seven cards added after 4 Dec

These are the only *new* content since the unread review. None of them is an
anchor.

| Card (created) | Section | Verdict | Host / reason |
| --- | --- | --- | --- |
| `five_layers_of_yaml` (4 Dec 15:23) | automation | **Later** | Real, spec-y. Config-post material. One clause under `everything_is_a_plugin` if you keep that paragraph. |
| `a_gate_is_an_or_of_ands` (5 Dec) | gate | **Fold** | `plan_mode_is_a_gate`. One sentence of anatomy. The playbook's worked example is right. |
| `plan_gates_have_five_outcomes` (5 Dec) | gate | **Fold** | Same host. The formula is the example. Its own note already points at `a_gate_is_an_or_of_ands`. |
| `gate_answers_carry_inputs` (5 Dec) | gate | **Fold or Later** | Same host, one clause ("answers carry typed inputs"), or Later if it sounds like an API doc aloud. |
| `areas_of_responsibility` (6 Dec) | how_i_use | **Fold** | `research_swarms`. GTD areas are color, not a beat. |
| `interfaces` (6 Dec) | future | **Later** | You already logged doubt. Managed-agents is a v2 post. |
| `decks_cards_and_blocks` (6 Dec) | tui | **Later** (or one clause under `why_a_tui`) | Four sentences of TUI internals. The `z` keymap note is a caption, not a section. |

The playbook's Gates worked example is still the right sitting: one anchor
(`plan_mode_is_a_gate`), optional second (`a_gate_never_blocks_an_agent`, which I
would fold into `agents_are_single_turn` instead), three sentences. Without
verdicts those five cards become five re-explanations of "what is a gate."

## Spine and track wiring

The [[prose-note]] `sase_blog_contents.md` is supposed to own order. Right now it
is a TODO outline that inherited the album's alphabetical walk.

**Six cards have no `→` line in the spine**

`a_gate_is_an_or_of_ands`, `gate_answers_carry_inputs`,
`plan_gates_have_five_outcomes`, `areas_of_responsibility`,
`decks_cards_and_blocks`, `interfaces`.

Add those lines *after* verdicts, under the host, not as extra headings.

**The TUI sitting is wired to the wrong teleprompter.** `why_a_tui` is
`section: what`, so it appears on `tracks/section/what.md` among the six parent
records (Breadth, Mayor, Recursive, Meta-harness, Many abstractions, Why a TUI).
The `tui` subtrack contains only `decks_cards_and_blocks`. If you dictate "TUI"
from the track page the playbook tells you to keep in a split pane, you will
read a data-model RFC and never see the card you already flagged as an anchor.
**Move `why_a_tui` to `section: tui` when you mark it Anchor.**

The `tui` choice description is the only section blurb that does not state an
argument ("Describes the main functionalities offered…"). Rewrite it to match
its siblings: one sentence about why the cockpit is a TUI and a pocket Telegram
app, not a catalog of widgets.

**Alphabetical pedagogy.** Contents §1.4 still lists `agent_hijack` before
`agents_are_single_turn` and puts `turn_session_clan_tribe` last in the section
that exists to define those words. Gates in the spine lists
`a_gate_never_blocks_an_agent` before `plan_mode_is_a_gate`. Sequence by the
story: taxonomy → single-turn → (gates as the worked instance) → fork →
swarm. The album walk can stay alphabetical; the spine must not.

**`sase_blog_drafts` is a zombie of the retired pipeline.** 35 blocked "Draft or
cut" tasks, rotten logs, outcome text that names a status that no longer
exists, still blocking `^v1-draft`. Rewrite the project outcome to "Place,
later, or cut every card" and cancel the per-card draft tasks, or the Next
lane will keep asking you to do the thing the playbook retired.

## Proposed verdicts for all 72

Pressure, not a decree. Start here, then let the whole-read checkpoint (after
~four sittings) promote or demote. **17 anchors.** Future Work has none.

Host names in the Fold column are the dated-note you write at triage:

```bash
bob records update zettel <stem> --set status=fold \
  --note "Fold into [[sase_blog_zettel/<host>]], to do <job>."
```

### 🪝 Intro (3) — 1 anchor

| Record | Verdict | Note |
| --- | --- | --- |
| `swes_build_the_software_factory` | **Anchor** | Intro frame. Define "software factory" in one spoken sentence. |
| `inspired_by_the_sase_paper` | **Fold → `swes_build_the_software_factory`** | Hedge until the paper is unblocked; concept map, name collision. |
| `what_came_before` | **Fold → `research_swarms`** | Same 0→4 ladder. Do not retell the July tmux story. Personal, not "standard stages." |

### 🧱 What is SASE? (6) — 2 anchors

| Record | Verdict | Note |
| --- | --- | --- |
| `sase_is_a_meta_harness` | **Anchor** | Differentiate from Omnigent using your own 8 highlights. Absorb Nadella here. |
| `mayor_vs_cockpit` | **Anchor** | Thesis card. Generous, dated Gas Town; say where each system draws the model/code line. |
| `why_a_tui` | **Anchor** | Move `section` to `tui`. Honest cost: buggiest tab; Telegram as the pocket cockpit. |
| `recursive_sase_improvement` | **Fold → `swes_build_the_software_factory` or close** | One-liner; needs one outward-facing outcome. |
| `breadth_and_depth` | **Fold → `sase_is_too_complex`** | "Agents let one person go wide, which is why it got complex." Vague as a standalone. |
| `sase_is_many_abstractions` | **Cut** | TOC glue. |

### 📜 Macros (6) — 2 anchors

| Record | Verdict | Note |
| --- | --- | --- |
| `layers_of_prompt_management` | **Anchor** | Name the layers (composer, stash, macros, `#research_swarm`). |
| `alternations` | **Anchor** (short) | "One prompt ≠ one agent" is disputable and has a screenshot. Fan-out cost caveat. Absorb `evals`. |
| `the_wait_directive` | **Fold → `layers_of_prompt_management`** | Example move. Attach `20260616_115015.png`. |
| `agent_control_flow` | **Fold → `layers_of_prompt_management`** | Shipped. Fix `deterministicly`. |
| `model_alias_pools` | **Fold → `sase_is_a_meta_harness`** | Present tense; alias pools are the meta-harness tax. |
| `the_prompt_composer` | **Fold → `layers_of_prompt_management`** | Joke + LSP/`g<`. |

### 🤖 Agent CLIs (4) — 0 anchors (compact list under meta-harness)

| Record | Verdict | Note |
| --- | --- | --- |
| `auto_retry_agent_failure` | **Fold → `sase_is_a_meta_harness`** | Compact-list / proof. Outage screenshot already on the card. |
| `agent_cli_installs_and_updates` | **Fold → `sase_is_a_meta_harness`** | One sentence: wrapping seven fast-moving CLIs is the tax. |
| `usage_limits_and_api_costs` | **Fold → `the_machine_is_the_bottleneck`** | Scarcity cluster. |
| `microsoft_ceo_…` | **Cut** | Capture the quote onto the meta-harness notes. 0 highlights on a finished episode. |

### 🧠 Memory (3) — 1 anchor

| Record | Verdict | Note |
| --- | --- | --- |
| `glossary_and_decisions_memory_webs` | **Anchor** | Best-written claim in the album. The 6 Dec WIP-vs-waiting screenshot is the proof the playbook asked for. |
| `memory` | **Fold → `glossary_and_decisions_memory_webs`** | AGENTS.md is a render target, not the source of truth. |
| `skills_should_be_procedural_memories` | **Fold → `glossary_and_decisions_memory_webs`** | Do **not** grow the `## Draft`. The draft's point ("skills are just procedural memory") is one paragraph inside the glossary beat. |

### 🔁 Turn (8) — 1 anchor

| Record | Verdict | Note |
| --- | --- | --- |
| `agents_are_single_turn` | **Anchor** | Most original principle. Absorb gates-never-block as the consequence. |
| `turn_session_clan_tribe` | **Fold → `agents_are_single_turn`** | Opener: three terms, one diagram. Footnote hood/tribe. Clan "waves" note can live here. |
| `a_gate_never_blocks_an_agent` | **Fold → `agents_are_single_turn`** | Check wording against staged handoff (the agent stages a continuation; the host owns the wait). |
| `finalizers` | **Fold → `host_owned_completion`** | The host picks the door. |
| `the_fork_macro` | **Fold → `agents_are_single_turn`** | Split present (`#fork`) from the cross-user future that fights publish-only sync. |
| `subagents_are_not_enough` | **Fold → `agents_are_single_turn`** | Name the concrete limits (durable identity, visibility, cross-provider, waits beyond a turn). |
| `multi_provider_swarms` | **Fold → `research_swarms`** | Narrowed; Neon-vs-Opus. |
| `implemented_before_the_codex_app` | **Cut or retitle** | No dated "before" evidence. Differences, not precedence. |
| `agent_hijack` | **Fold → `sase_is_too_complex`** | Census story, not a feature tour. |

### 🚦 Gates (5) — 1 anchor

| Record | Verdict | Note |
| --- | --- | --- |
| `plan_mode_is_a_gate` | **Anchor** | Reader-familiar hook. Tie to CRP if the paper is read; else skip the citation. |
| `a_gate_is_an_or_of_ands` | **Fold → `plan_mode_is_a_gate`** | Anatomy, one sentence. |
| `plan_gates_have_five_outcomes` | **Fold → `plan_mode_is_a_gate`** | Inline formula. |
| `gate_answers_carry_inputs` | **Fold → `plan_mode_is_a_gate` or Later** | One clause. |
| `a_gate_never_blocks_an_agent` | **Fold → `agents_are_single_turn`** | Same card as in Turn; one host only. Staged-handoff wording. |

### 🎨 Artifacts (6) — 0 anchors (fold into host-owned / glossary)

| Record | Verdict | Note |
| --- | --- | --- |
| `audited_artifact_reads` | **Fold → `glossary_and_decisions_memory_webs`** | Proof move. Screenshot of the agent reading four plans. Drop "seems valuable." |
| `plans_that_scale` | **Fold → `plan_mode_is_a_gate`** | Mechanism, not "better than Claude." |
| `beads_and_birds` | **Fold → `plan_mode_is_a_gate`**, as opener | Or Cut. |
| `artifact_links` | **Fold or Later** | Into audited reads. |
| `bead_lifecycle` | **Later** | |
| `repos_vs_directories` | **Later** | Poll-candidate internals. |

### 🧰 Workbench (6) — 2 anchors

| Record | Verdict | Note |
| --- | --- | --- |
| `host_owned_completion` | **Anchor** | Rewrite the teaser. Merge finalizers + commit tags. |
| `the_machine_is_the_bottleneck` | **Anchor** | Scarcity sentence lives here. Fold `one_workspace` and usage-limits in. |
| `every_command_is_a_record` | **Fold → `host_owned_completion`** | Narrow "every"; KNOWN-needs-a-witness is the persuasive detail. |
| `one_workspace_per_agent` | **Fold → `the_machine_is_the_bottleneck`** | Isolation + cost. |
| `monorepo_tools_are_trending` | **Cut** | Unanchored industry prediction next to a polyrepo design. |
| `commit_tags` | **Fold → `host_owned_completion`** | SASE-authored commits. |

### ⚙️ Config (4) — 0 anchors

| Record | Verdict | Note |
| --- | --- | --- |
| `jobs_are_deterministic` | **Fold → `mayor_vs_cockpit`** | The "boring code" instance. |
| `everything_is_a_plugin` | **Later** (or one paragraph) | Precision: pluggy hooks, entry points, companion packages. |
| `five_layers_of_yaml` | **Later** | |
| `mentors` | **Later** | Shipped, word-budget. ChangeSpec / review post. |

### 🎮 TUI (1 + `why_a_tui` after the move) — 1 anchor

| Record | Verdict | Note |
| --- | --- | --- |
| `why_a_tui` | **Anchor** | After `section: tui`. |
| `decks_cards_and_blocks` | **Later** | Or one clause + the `z` keymap. |

### 🔍 How I use SASE (3) — 1 anchor

| Record | Verdict | Note |
| --- | --- | --- |
| `research_swarms` | **Anchor** | Centerpiece. Promote the 0→4 ladder and the SWE-career mapping from the notes into the spoken beat. |
| `areas_of_responsibility` | **Fold → `research_swarms`** | |
| `types_of_tokens` | **Fold or Cut** | Only if it changes what you launch. |

### 🛑 Not ready (3) — 2 anchors

| Record | Verdict | Note |
| --- | --- | --- |
| `ai_slop` | **Anchor** | Promote the four categories (incl. prompt debt) into the claim. Fix grammar. |
| `sase_is_too_complex` | **Anchor** | Thesis applied too late. Absorb hijack + `delete_stuff` + `breadth_and_depth`. |
| `fighting_slop` | **Fold → `ai_slop`** | One caught-slop example per tool, then stop. |

### 🔮 Future (10) — 0 anchors

Default Later. A "Future Work" heading with ten cards is how the post becomes a
roadmap. Keep at most two sentences in Not-ready or the close ("here is what I
would build next if tokens return").

| Record | Verdict |
| --- | --- |
| `delete_stuff` | **Fold → `sase_is_too_complex`** (move out of Future) |
| `evals` | **Fold → `alternations`** |
| `agents_launch_agents` | **Later** (or present-tense clause under research swarms) |
| `remote_machines` | **Split:** shipped `%dispatch` folds into `the_machine_is_the_bottleneck`; pooling stays Later |
| `agent_archive` | **Later** |
| `goals` | **Later** |
| `files_not_tracked_by_a_vcs` | **Later** |
| `memory_and_docs_are_the_same` | **Later** |
| `bob_task_events` | **Later** (bob post; three claims in one card) |
| `interfaces` | **Later** |

### 🏁 Close (4) — 3 anchors

| Record | Verdict | Note |
| --- | --- | --- |
| `swes_only_build_factories_now` | **Anchor** | Only if a dated note on the card already holds one counterargument (verification, product judgment). Otherwise Fold into `tree_shaker`. A profession-wide "ONLY job" is more than a personal experiment can carry. |
| `tree_shaker_not_a_jelly_maker` | **Anchor** | Drop or hedge "never… individual use." This is the tone card. |
| `out_of_tokens` | **Anchor** | CTA. File the polls as Discussions first, or write it as intention. GitHub Issues do not have native polls. |
| `optimal_experience_not_optimal_performance` | **Fold → `sase_is_a_meta_harness` or `sase_is_too_complex`** | Title, claim, and close-placement currently disagree. Fix `scalabiliity`. Own the token cost of five-provider swarms. |

**Tally:** 17 anchors, ~28 folds, ~22 later, ~5 cuts. That is inside the
playbook's dial. If the checkpoint reads long, demote `alternations` and
`out_of_tokens` to folds first.

<div id="figure-sittings-by-section">

![Which album sections earn a dictation sitting?](sase_blog_zettel_seed_triage__grk.png)

```mermaid
---
title: "Which album sections earn a dictation sitting?"
accTitle: "Section sittings after the proposed triage"
accDescr: "Ten sittings hold the 17 proposed anchors. Four zero-anchor sections collapse into a sibling sitting or leave v1."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 10
    wrappingWidth: 160
---
flowchart TB
  subgraph SIT["Earn a sitting"]
    direction LR
    subgraph L[" "]
      direction TB
      INTRO["`**Intro**<br/>1 anchor`"]
      WHAT["`**What is SASE?**<br/>2 anchors`"]
      MACROS["`**Macros**<br/>2 anchors`"]
      MEM["`**Memory**<br/>1 anchor`"]
      TURN["`**Turn + Gates**<br/>2 anchors`"]
      INTRO ~~~ WHAT ~~~ MACROS ~~~ MEM ~~~ TURN
    end
    subgraph R[" "]
      direction TB
      WB["`**Workbench**<br/>2 anchors`"]
      TUI["`**TUI**<br/>1 after move`"]
      HOW["`**How I use SASE**<br/>1 anchor`"]
      NOTR["`**Not ready**<br/>2 anchors`"]
      CLOSE["`**Close**<br/>3 anchors`"]
      WB ~~~ TUI ~~~ HOW ~~~ NOTR ~~~ CLOSE
    end
  end
  subgraph SKIP["No sitting of their own"]
    direction LR
    CLI["`**Agent CLIs**<br/>list in What`"]
    ART["`**Artifacts**<br/>into Turn`"]
    CFG["`**Config**<br/>into Mayor`"]
    FUT["`**Future Work**<br/>Later`"]
  end
  CLI -.->|"collapse"| WHAT
  ART -.->|"collapse"| TURN
  CFG -.->|"collapse"| WHAT
  FUT -.->|"collapse"| NOTR
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class INTRO,WHAT,MACROS,MEM,TURN,WB,TUI,HOW,NOTR,CLOSE outcome
  class CLI,ART,CFG,FUT muted
  class CLI,ART,CFG,FUT proposed
  style SIT fill:none,stroke:#2E7D4F
  style SKIP fill:none,stroke:#6B7280
  style L fill:none,stroke:none
  style R fill:none,stroke:none
```

</div>

*A section earns a dictation sitting when this triage gives it at least one
anchor. Agent CLIs, Artifacts, Config, and Future Work go to zero anchors, so
they collapse into a sibling sitting or leave v1. Rendered with Mermaid CLI
12.0.0: 824.1 × 1062.9 px, fit 79.2%.*

## Ranked changes

1. **Triage all 72 in one 🍅. Zero prose.** Mark the nine highlighted anchors
   first. Sweep section by section. Name a host on every fold. Stop when
   `tracks/status/seed.md` is empty. Default for any idea that arrives during
   the sitting: a dated note on an existing host, not a 73rd seed.

2. **Rewrite claims that are not claims, in the same sitting.** The table in
   [Claim-quality audit](#claim-quality-audit) is the punch list. The playbook
   already said there is no separate "edit" verdict.

3. **Fix the five contradictions as dated notes on the surviving hosts**
   ([Contradictions](#contradictions-the-post-cannot-print-unresolved)), plus
   the swarm overclaim, the quantifiers, and the shipped-vs-future tenses.
   These are the public fact-check losses.

4. **Rewire the spine after the verdicts, not before.** Pedagogical `→` order;
   fold lines under their hosts; add the six missing links; add a TUI heading;
   **move `why_a_tui` to `section: tui`**; rewrite the tui choice description;
   drop a Future Work heading if it has zero anchors. The album walk can stay
   alphabetical.

5. **Kill the draft zombie.** Change `sase_blog_drafts#^prj` from "Cut or draft
   all records" to "Place, later, or cut every card", and cancel the 35
   per-card draft tasks so they stop blocking `^v1-draft`.

6. **Unblock the Hassan paper and/or read Hua.** The paper-blocked-on-v1-draft
   edge is circular. Intro is last; the read can happen this week. Capture the
   Nadella quote (finished episode, 0 highlights) onto `sase_is_a_meta_harness`.

7. **Attach evidence you already own, as notes on hosts, not as new cards.**
   Outage screenshot → auto-retry / meta-harness; `%wait` and alternations
   screenshots → macros; four-plans screenshot → glossary; 6 Dec
   WIP-vs-waiting screenshot → already on the glossary card; stash images →
   layers. A "SASE by its own census" box (fork counts, memory reads, **1**
   human hijack) replaces a dozen hedges.

8. **Pick the how-I-use walk.** Unblock `^one-bob-e2e-feature` or narrate this
   swarm. One feature, end to end, is worth more than the ten Future cards.

9. **Voice pass after four sittings, not before.** The 4 Dec review measured a
   cadence split (pre-Dec-3 claims vs the research-swarm batch). Do not rewrite
   31 claims now. Dictate in your own voice; the spine is the rewrite. Cap
   self-deprecation at one beat per section; concentrate the rest in Not-ready.

10. **Then dictate, energy order: Not-ready or Close first.** The playbook's
    next-🍅 is still the right one: section track in a split pane, four-part
    beat (pain, SASE answer, one episode, one trade-off), `[VERIFY:]` tags,
    mark covered cards `placed` on the way out. Read the result without the
    cards. If the main point stands, the verdicts are working.

## Immediate next sitting

1. Open `sase_blog_zettel` and `tracks/status/seed.md`.
2. Mark the nine highlighted cards `anchor`.
3. Sweep Gates exactly as the playbook's worked example (one host, three folds).
4. Sweep the rest with the table above; write the host note in the same
   `bob records update` as the status.
5. Move `why_a_tui` to `section: tui`.
6. Stop. Do not open `sase_blog_contents.md` for prose until seed is 0.

That is one Pomodoro. The empty Anchor track page, read top to bottom, is the
whole-essay test at the end of it.

## Sources

- Live vault, 2026-12-06 evening: `~/bob/sase_blog_zettel.md` (72 · 🌱 72 seed),
  all 72 record notes, `sase_blog_contents.md` (622 words, 17 TODOs, 66/72
  linked), `sase_blog.md`, `sase_blog_drafts.md` (35 blocked draft-or-cut
  tasks), generated section and status tracks.
- bob-cli glossary web, audited: Album Note, Album Card, Album Track, Album
  Subtrack, Record Note, Record Card, Property Card, Track Card, Prose Note,
  Capture, Notebook.
- Vault-ingested prior research (the named sidecar files were absent from this
  research checkout): `ref/chat/sase_blog_zettel_claims_review` (queued),
  `ref/chat/sase_blog_anchor_fold_playbook` (read, 6 highlights),
  `ref/chat/sase_blog_from_album_to_v1`.
- Library checks: Hassan et al. queued and blocked on `^v1-draft` (2
  highlights); Hua *Beyond the Agent Harness* in Next (1 highlight); Omnigent
  blog finished/dropped (8 highlights); Nadella episode finished (0
  highlights); Gloaguen et al. and GitHub Agent HQ not in `ref/`.
- Public prior art, independently fetched: GitHub Agent HQ
  (https://github.blog/news-insights/company-news/welcome-home-agents/,
  2025-10-28; Claude/Codex preview 2026-02); Databricks Omnigent
  (https://www.databricks.com/blog/introducing-omnigent-meta-harness-combine-control-and-share-your-agents).

Library check: 3 of 6 prior-art candidates already in the library (1 finished,
2 queued; Omnigent matched as a dropped finished blog).
