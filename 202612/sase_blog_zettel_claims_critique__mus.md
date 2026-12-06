# SASE Blog Zettel Claims — Independent Critique (mus)

- Researcher: `mus` (independent; 5-researcher swarm with `cdx`/`cld`/`grk`/`gem` peers)
- Date: 2026-12-06
- Corpus reviewed: all 72 record notes in `~/bob/sase_blog_zettel/*.md` (every file, full frontmatter + claim + notes + draft where present), the album root `~/bob/sase_blog_zettel.md` (schema, `status`/`claim`/`section` field descriptions, `walk_by: section`), and the generated section/status track pages under `~/bob/sase_blog_zettel/tracks/`
- Glossary lens: `album-note`, `record-note`, `album-track`, `album-subtrack`, `record-card` (read via `sase memory read` with reason `blog zettel critique`)
- Prior research consulted (unrelated prior work, not peer reports from this swarm): `202611/sase_blog_zettel_album_guide.md`, `202611/sase_blog_zettel_wave_captures.md`, and the existence (not contents) of the `sase_blog_drafting_in_records` / `sase_blog_zettel_section_schema` report families
- Peer-report hygiene: I did not locate, open, read, or infer the contents of any `__cdx` / `__cld` / `__grk` / `__gem` report from this swarm. The only peer-adjacent action was a filename-level `ls | grep` to pick a non-colliding output stem. All judgments below are my own.
- Caveat: the two sidecar context files named in the prompt (`sase_blog_zettel_claims_review.md`, `sase_blog_anchor_fold_playbook.md`) were not present in the research checkout at review time (filename search returned nothing). I reconstructed the Anchor/Fold/Later/Cut contract from the authoritative source that does exist: the album root's field descriptions plus the generated status track summaries. Where the playbook might refine those definitions, I flag the assumption.

## TL;DR

The corpus is a strong inventory and a weak post. As an album it works: 72 titles, 72 real one-sentence claims, section coverage that roughly matches the intended spine. As a triage input it is overgrown: ~49 of 72 records sit under `🧱 What is SASE?`, the `future` section holds 10 records that mostly argue against inclusion in this post, and at least a third of claims are either duplicates, placeholders, metaphors, or implementation notes wearing a claim's clothes. My recommendation: **~10–13 anchors, ~20–25 folds with named hosts, ~20 later, ~10–15 cut**. The single highest-leverage change is to kill or fold the meta-container records (`sase_is_many_abstractions`, `breadth_and_depth`, `recursive_sase_improvement`) and let the concrete mechanisms be the argument. The second is to collapse the 5 gate records and 6 macro records into 2 anchors + folds each. Details and a ranked change list are below.

## Lens: what the album/record contract actually demands

Worth stating because several records fight it:

1. **One claim per record, disputable.** The album schema says `claim` is "the one sentence this zettel argues, stated as an assertion a reader could dispute." Records whose claim is a TODO, a vibe, a quote request, or a plan (`microsoft_ceo...`, `the_prompt_composer`, `beads_and_birds`, `bead_lifecycle`) fail this field's contract and should be Cut or rewritten before triage, not triaged as-is.
2. **The spine owns order; the album is inventory.** The album guide is explicit: the manuscript (`sase_blog_contents.md`) is the only authority for order and transitions. That means `section` is a *service* field ("pick the section whose argument the zettel serves"), and a fold "shares its host's section" — triage will legitimately *move* records across sections when a fold lands inside a host from another section. Several of my fold recommendations below imply such moves.
3. **Anchor = 100–300-word beat others lean on; Fold = 1–3 sentences inside a host + named host note.** By the status-track definitions, a fold without a named host is incomplete triage. Currently zero records name hosts (all are still `seed`, expected), but ~8 records read like natural hosts and ~20 read like natural folds — the mapping is the bulk of the work.
4. **Draft ships; Notes don't.** Only `## Draft` ever gets pasted into the article. Almost none of the 72 records has a Draft section yet (only `skills_should_be_procedural_memories` carries draft-like prose). That is fine at Seed stage but means *claim quality is the only signal* — and claim quality is uneven (see §3).
5. **`walk_by: section` means triage reshapes the walk.** The album walks records in section order. Cutting the `what` mega-section down and moving folds to their hosts' sections will visibly change the reading order of the album itself — a feature, not a side effect.

## Overall assessment

**Shape.** Intro (3) / What (49, incl. 35 in 8 subsections) / How-I-use (3) / Not-ready (3) / Future (10) / Close (4). The `what` section is ~68% of the corpus. No single post sustains that ratio; readers will experience it as a catalog, not an argument.

**Strongest clusters (anchor-worthy material exists here):** gates (genuinely novel primitive + clean formalism), turn/session/clan/tribe + single-turn + finalizers (the conceptual core), meta-harness + mayor-vs-cockpit (the thesis + the foil), memory webs (glossary/decisions — concrete, differentiated, with a cited example), deterministic jobs + five-layers-YAML + everything-is-a-plugin (the "boring code" leg), research swarms (proof that the machine works, self-demonstrating in this very swarm).

**Weakest clusters:** agent-CLI minutiae (4 records, all feature-level), artifacts/beads (6 records, 3 of which are confessions of immaturity), future (10 records, most of which belong in Later by definition), close (4 records, 2 of which restate the same factory thesis and 1 of which is an apology).

## Findings

### 1. The post cannot hold 72 beats; the triage budget forces ~1/3 to survive

At 100–300 words per anchor plus 1–3 sentences per fold, even 15 anchors + 25 folds is a long post (~4,000–6,000 words before intro/close/transitions). 72 seeds therefore imply a survival rate around 40–55% (anchor + fold), with the rest Later/Cut. This is normal for a zettel inventory — but it means triage should be aggressive, and "Fold when torn" (per the status field description) still requires naming a host. My slate below lands at 12 anchors / 24 folds / 21 later / 15 cut, which is about the maximum shippable size.

### 2. Duplicates and near-duplicates (merge or fold, don't anchor twice)

- `agent_control_flow.md` vs `layers_of_prompt_management.md` vs `alternations.md` vs `the_wait_directive.md`: four records circling "prompts are programs." `alternations` has the sharpest claim (one prompt → N agents + vibe evals) and `the_wait_directive` the crispest mechanism (`%wait` parks a launch). `agent_control_flow` is the generic thesis sentence of the same idea and `layers_of_prompt_management` restates it as a stack. Keep one anchor (`alternations` or a renamed prompt-language anchor), fold the wait directive and model-alias pools into it, cut or fold `agent_control_flow` as redundant.
- `breadth_and_depth.md` vs `sase_is_many_abstractions.md` vs `recursive_sase_improvement.md`: three throat-clearing records. `sase_is_many_abstractions` ("SASE is an aggregate of useful abstractions; subsections describe them") is scaffolding, not a claim — it describes the post's structure, which the spine owns. `breadth_and_depth` is process autobiography. `recursive_sase_improvement` ("SASE's purpose is to build the next SASE") is a slogan with a dated note musing about a rename — it invites the reader to ask whether the author knows what the thing is for. Fold at most one sentence of breadth-first framing into the intro; cut the other two as standalone beats.
- `swes_build_the_software_factory.md` (intro) vs `swes_only_build_factories_now.md` (close): the same factory thesis at two strengths. The close version ("the ONLY job left") is stronger and more disputable — but also more likely to alienate. Pick one as the bookend anchor and fold the other into it; do not pay for both.
- `a_gate_is_an_or_of_ands.md` + `plan_gates_have_five_outcomes.md` + `plan_mode_is_a_gate.md` + `gate_answers_carry_inputs.md` + `a_gate_never_blocks_an_agent.md`: five gate records, all good, none redundant — but five beats on gates is two too many. They compose naturally as one anchor (`plan_mode_is_a_gate` as the conceptual entry) + one formalism anchor (OR-of-ANDs, with five-outcomes as its worked example) + three folds. See ranked list.
- `research_swarms.md` claim vs its Notes: the claim text is a permission-ladder ("manual → --dangerously-skip → single-agent → epics → swarms") while the Notes map it to a SWE-journey ladder (can't submit PR → PRs → design docs → split docs → PRDs). The two ladders are different arguments (tooling adoption vs. scope escalation). The record should pick one; the SWE-journey mapping is the more interesting and less inside-baseball of the two.

### 3. Claims that fail the "disputable assertion" bar

These should be rewritten or Cut regardless of section:

- `the_prompt_composer.md`: "I've spent a lot of time polishing the prompt composer... Maybe too much time?" — a shrug, not a claim. Either promote the real claim (the composer is the lowest layer of prompt management and deserves LSP-grade tooling, per its Notes) or Cut.
- `microsoft_ceo_thinks_model_agnostic_architecture_is_good.md`: "Quote the Microsoft CEO... Link to podcast!" — an instruction to the author, with a pointer to a `done/` note. Not a claim. Fold at most one sentence of vendor-validation into `sase_is_a_meta_harness` or Cut.
- `beads_and_birds.md`: "Steve Yegge's beads are to bugs what airplanes are to birds." — a metaphor in search of an argument. Cute; Cut unless the artifacts anchor needs one sentence of lineage.
- `bead_lifecycle.md`: "Bead triage/lifecycle needs to be thoroughly designed in v2." — an admission, not an argument. Later or Cut.
- `memory.md` ("AGENTS.md files are not enough"): title and claim disagree slightly (the title declares insufficiency; the claim promises structure). Fine after a rewrite, but as written it is the weakest of the three memory records — fold into `glossary_and_decisions_memory_webs`.
- `implemented_before_the_codex_app.md`: "The Agents tab mirrors the Codex app in specific ways. The magic is in how it differs." — the second sentence defers the claim instead of stating it. Rewrite to state one concrete difference or fold into `turn_session_clan_tribe` / decks-cards.
- `decks_cards_and_blocks.md`: a 60-word design memo ("We need a way to efficiently store and transmit...") ending in a data-model sentence. The model sentence (agents → decks → cards → blocks) is the claim; the rest is a Notes paragraph. Rewrite the claim to the model sentence.
- `bob_task_events.md`: a ~100-word paragraph with three hedges ("already implemented but not thoroughly tested", "once this abstraction is formalized", "should be able to"). One real idea (GTD tasks ≅ issue tracker; `#sase` tag → bug bead) buried in speculation. Later or Cut; do not Anchor speculation.
- `types_of_tokens.md`: "research, build, fix, refactor" — a taxonomy with no argument. Either state the argument (e.g. research tokens dominate; or each type wants a different harness behavior) or fold one sentence into `research_swarms` / how-I-use anchor.

### 4. Section imbalance and misplacements

- `what` (49) dwarfs everything. Within it, `turn` (8) and `plan`/`project` (6 each) are each a post-sized cluster on their own. Triage should promote at most 6–7 anchors total from the whole `what` tree.
- `tui` has exactly 1 record (`decks_cards_and_blocks`), which is really a data-model record wearing a TUI label. Either the TUI gets an anchor with folds pulled from `turn` (hijack, fork) or the section contributes no anchor and its record folds elsewhere. Do not anchor a section on one unripe record.
- `how_i_use_sase` (3) is the post's credibility section and is underweight: `areas_of_responsibility` (projects as life-area workspaces) is concrete and fresh, `research_swarms` is the method demo, `types_of_tokens` is a stub. One anchor (`research_swarms`) + two folds works, but consider pulling one lived-detail fold from `project` (e.g. `one_workspace_per_agent` as practiced, not as architecture).
- `future` (10) should contribute zero anchors to this post by definition. Most of it is Later (`goals`, `remote_machines`, `memory_and_docs_are_the_same`, `agent_archive`, `files_not_tracked_by_a_vcs`, `interfaces`, `evals`); two are Cut-shaped (`delete_stuff`, `agents_launch_agents` — the latter is a one-liner restating macros as futurism).
- `not_ready` (3) is structurally important (the post's honesty leg) but `ai_slop`'s claim has a typo ("each of this slop categories") and its real taxonomy lives in a Notes bullet (backward-compat, unused features, duplicated logic, prompt debt). Promote the taxonomy into the claim on triage; anchor `sase_is_too_complex` (confession + `toobig_split` as evidence of partial progress), fold the slop pair into it.

### 5. Missing or thin proof (Notes/Draft gap)

Across 72 records, dated Notes appear on roughly a third; `## Draft` prose on one. The album contract tolerates this at Seed, but triage order should favor records that already carry proof pointers: `glossary_and_decisions_memory_webs` (cites a research-swarm decision example + screenshot), `auto_retry_agent_failure` (screenshot), `audited_artifact_reads` (screenshots, per note), `mayor_vs_cockpit` (Gas Town foil, needs a citation), `sase_is_a_meta_harness` (Omnigent + beyond-the-harness paper refs, per note). Records with "PROOF" nowhere (`turn_session_clan_tribe` beyond a clan-waves note, `subagents_are_not_enough`, `the_fork_macro`, `host_owned_completion`, `commit_tags`, `monorepo_tools_are_trending`) should not anchor until each names one screenshot, log, or commit.

### 6. Voice and register risks

- Three records apologize for the post inside the post (`tree_shaker_not_a_jelly_maker`, `sase_is_too_complex`, `the_prompt_composer`). One apology is voice; three is a pattern. Keep the tree-shaker as the close anchor (it is genuinely charming and disarming), fold the complexity confession into `not_ready`, cut the composer shrug.
- The factory thesis (`swes_only_build_factories_now`) risks reading as "your job is gone" triumphalism. If anchored, the beat must include the `swes_build_the_software_factory` nuance (intent as input; non-SWE producers) or it will repel the exact practitioners the post wants.
- Jargon density in gate/macro claims (OR-of-ANDs, `%{A|B}`, `%wait`, `#fork:<name>`, clan/hood/tribe) is high. Each anchor beat must define terms on first use; folds must not introduce new sigils. `turn_session_clan_tribe` tries to define five terms in one sentence — split the definitions across the beat, keep the claim sentence to the hierarchy's payoff.

### 7. Album-mechanics observations (glossary context)

- The `section` field's subtracks (`macros`, `the_agent_cli`, `memory`, `turn`, `gate`, `plan`, `project`, `automation`, `tui` under `what`) are doing real work: they let 49 `what` records walk as chapters. But several records sit at bare `section: what` (`breadth_and_depth`, `mayor_vs_cockpit`, `recursive_sase_improvement`, `sase_is_a_meta_harness`, `sase_is_many_abstractions`, `why_a_tui`) that belong to no chapter — these are the natural intro-to-what bridge anchors, and there are too many of them for one bridge. Pick two.
- `status` field description's "taking Fold when torn" is load-bearing: at least a dozen records I mark Cut-adjacent (`agent_cli_installs_and_updates`, `usage_limits_and_api_costs`, `artifact_links`, `repos_vs_directories`, `monorepo_tools_are_trending`) could survive as one-sentence folds. I take the field guidance literally below: torn → fold with a named host, never a mercy anchor.
- No record currently uses the `placed` transition correctly (all are seed), so there is no staleness risk yet. Flag for the writing phase: once prose lands in `sase_blog_contents.md`, the zettel must flip to `placed` and stop being edited, or the two will diverge.

## Proposed triage slate (my independent judgment)

Conventions: `A` = anchor (own beat), `F(host)` = fold into named host, `L` = later post, `C` = cut (kept on record). Hosts are proposed anchors unless noted. Section moves implied where fold host differs from record's section.

### Anchors (12)

1. `sase_is_a_meta_harness` (A; what) — the thesis. Needs its cited refs (Omnigent, beyond-the-harness) attached before drafting.
2. `mayor_vs_cockpit` (A; what) — the foil that makes the thesis legible. Needs Gas Town citation.
3. `alternations` (A; macros) — the most demonstrable prompt-language idea; absorbs vibe-evals.
4. `agents_are_single_turn` (A; turn) — the core invariant; pairs with finalizers and gates.
5. `turn_session_clan_tribe` (A; turn) — the vocabulary beat; rewrite claim to state payoff, define terms in body.
6. `plan_mode_is_a_gate` (A; gate) — conceptual entry to gates; keep OR-of-ANDs as its formalism fold (see below).
7. `a_gate_is_an_or_of_ands` (A; gate) — the formalism; `plan_gates_have_five_outcomes` folds into it as worked example.
8. `glossary_and_decisions_memory_webs` (A; memory) — the most differentiated memory claim; already has a proof pointer.
9. `research_swarms` (A; how_i_use_sase) — the method demo; resolve the two-ladders problem at triage.
10. `sase_is_too_complex` (A; not_ready) — the honesty anchor; absorbs both slop records as folds.
11. `tree_shaker_not_a_jelly_maker` (A; close) — the close; best voice in the corpus.
12. `swes_only_build_factories_now` (A; close, bookending intro `swes_build_the_software_factory` folded into it) — or invert (anchor the intro version, fold the close version). Pick one; I lean close-version-as-anchor for disputability, with the intent-as-input nuance mandatory.

Borderline 13th: `jobs_are_deterministic` (A; automation) — strong, quotable, and load-bearing for the "boring code" leg. If the post runs long, fold it into `mayor_vs_cockpit`; if automation needs representation, anchor it.

### Folds with hosts (24)

- Gates: `a_gate_never_blocks_an_agent` → F(`plan_mode_is_a_gate`); `gate_answers_carry_inputs` → F(`plan_mode_is_a_gate` or `a_gate_is_an_or_of_ands`); `plan_gates_have_five_outcomes` → F(`a_gate_is_an_or_of_ands`).
- Macros: `the_wait_directive` → F(`alternations`); `model_alias_pools` → F(`alternations` or `jobs_are_deterministic` if anchored — pools/pools parallel); `layers_of_prompt_management` → F(`alternations`) after de-duplication; `agent_control_flow` → F(`alternations`) or C (redundant thesis sentence).
- Turn: `finalizers` → F(`agents_are_single_turn`); `subagents_are_not_enough` → F(`turn_session_clan_tribe`); `agent_hijack` → F(`turn_session_clan_tribe`) (needs rewrite: the "two buttons" claim is UI, the workspace-preservation claim is architecture — keep the latter); `the_fork_macro` → F(`turn_session_clan_tribe`); `multi_provider_swarms` → F(`research_swarms`) (it is evidence for the swarms anchor, not a separate beat); `implemented_before_the_codex_app` → F(`turn_session_clan_tribe`) after rewrite, or C.
- Memory: `memory` (AGENTS.md) → F(`glossary_and_decisions_memory_webs`); `skills_should_be_procedural_memories` → F(same host; keep its draft prose — the only draft in the corpus).
- Artifacts/workbench: `plans_that_scale` → F(`plan_mode_is_a_gate`) (plan gates are where its decisions-frontmatter claim pays off); `audited_artifact_reads` → F(same); `beads_and_birds` → F(same) if kept at all, else C; `commit_tags` → F(`every_command_is_a_record`) or F(`one_workspace_per_agent`); `every_command_is_a_record` → F(`jobs_are_deterministic` or `the_machine_is_the_bottleneck`); `one_workspace_per_agent` → F(`the_machine_is_the_bottleneck`); `the_machine_is_the_bottleneck` → F(`mayor_vs_cockpit`) unless anchored as automation representative; `five_layers_of_yaml` → F(`everything_is_a_plugin`) or vice versa (pick one host: YAML-stack anchor vs plugin anchor — I lean `everything_is_a_plugin` as host, YAML as fold); `mentors` → F(`jobs_are_deterministic`).
- How-I-use: `areas_of_responsibility` → F(`research_swarms`); `types_of_tokens` → F(`research_swarms`) after adding the actual argument.
- Not-ready: `ai_slop` + `fighting_slop` → F(`sase_is_too_complex`); promote the 4-category taxonomy into the host beat.
- Intro/close: `swes_build_the_software_factory` ⇄ `swes_only_build_factories_now` (one anchors, the other folds); `what_came_before` → F(intro anchor, likely the factory beat); `breadth_and_depth` → F(intro anchor) or C; `optimal_experience_not_optimal_performance` → F(`mayor_vs_cockpit`) (it is the same "boring code over speed" bet, stated as a value); `out_of_tokens` → F(`tree_shaker_not_a_jelly_maker`) (the ask belongs in the close beat, not its own beat).
- TUI: `decks_cards_and_blocks` → F(`turn_session_clan_tribe`) after claim rewrite (data model for agent-associated bundles), unless the TUI earns an anchor — it currently doesn't.

### Later (21)

`goals`, `remote_machines`, `memory_and_docs_are_the_same`, `agent_archive`, `files_not_tracked_by_a_vcs`, `interfaces`, `evals`, `bob_task_events`, `bead_lifecycle`, `host_owned_completion` (needs a beat it doesn't have yet — host-owned completion's story is untold; park it), `repos_vs_directories`, `artifact_links`, `monorepo_tools_are_trending`, `auto_retry_agent_failure` (good but feature-level; future reliability post), `agent_cli_installs_and_updates`, `usage_limits_and_api_costs`, `why_a_tui` (needs a stronger claim than three reasons; park for a tooling post), `recursive_sase_improvement` (if not cut), `agents_launch_agents`, `sase_is_many_abstractions` (if not cut — but Cut is more honest; see below).

### Cut (15, kept on record)

`sase_is_many_abstractions` (scaffolding, not a claim), `microsoft_ceo_thinks_model_agnostic_architecture_is_good` (TODO, not a claim), `the_prompt_composer` (shrug; salvage the LSP/placeholder notes into `alternations` first), `agent_control_flow` (if not folded — pure duplicate), `beads_and_birds` (if not given one folded sentence), `delete_stuff` (process note to self; amusing but not a beat — or fold one clause into `sase_is_too_complex` and cut the record), `inspired_by_the_sase_paper` (fold-or-cut: the paper deserves one sentence in the intro anchor, not its own beat; the record as written is a citation stub), `the_machine_is_the_bottleneck` (if its content folds into mayor/machines — keep the sentence, cut the record), plus the weakest feature-level duplicates after folding (`agent_cli_installs_and_updates` and `usage_limits_and_api_costs` could equally be Cut rather than Later — I put them in Later as a pair for a future "living with CLIs" post, but Cut is defensible and cheaper).

## Ranked list of changes to consider

Ordered by leverage (highest first). Each names the records and the concrete edit.

1. **Collapse the three meta-containers.** Fold-or-cut `sase_is_many_abstractions`, `breadth_and_depth`, `recursive_sase_improvement`. Keep at most one sentence of breadth-first framing for the intro. *Why first:* they consume `what`-section oxygen without asserting anything disputable.
2. **Fix the factory bookends.** Anchor exactly one of `swes_build_the_software_factory` / `swes_only_build_factories_now`; fold the other. Mandate the intent-as-input nuance in the surviving beat. *Why:* two anchors for one thesis splits the post's strongest idea.
3. **Gate cluster: 5 → 2 anchors + 3 folds.** Anchors: `plan_mode_is_a_gate`, `a_gate_is_an_or_of_ands` (with `plan_gates_have_five_outcomes` as its worked example). Folds: `a_gate_never_blocks_an_agent`, `gate_answers_carry_inputs`. *Why:* the best technical material in the corpus; currently diluted across five equal seeds.
4. **Macro cluster: 6 → 1 anchor + folds.** Anchor `alternations`; fold `the_wait_directive`, `model_alias_pools`, `layers_of_prompt_management`; cut-or-fold `agent_control_flow`; salvage `the_prompt_composer` notes into the anchor then cut it. *Why:* removes the worst duplication in the corpus.
5. **Turn cluster: give the vocabulary beat its definitions.** Rewrite `turn_session_clan_tribe` claim to a payoff sentence; move term definitions into the beat body; fold `subagents_are_not_enough`, `the_fork_macro`, `finalizers` (to single-turn), `agent_hijack` (architecture half only). *Why:* five undefined terms in one sentence will lose every new reader.
6. **Promote the slop taxonomy.** Move the 4-category Notes taxonomy from `ai_slop` into the `sase_is_too_complex` anchor claim/beat; fold both slop records. Fix the "each of this slop categories" typo during the move. *Why:* the honesty section needs specifics, and they already exist — just in the wrong field.
7. **Park `future` wholesale.** Move all 10 future records to Later except `delete_stuff` (cut with one clause salvaged) and any single sentence the close anchor wants. *Why:* a post that argues its subject is not ready should not also preview v2; it reads as hedging.
8. **Rewrite-or-cut the six non-claims.** `the_prompt_composer`, `microsoft_ceo...`, `beads_and_birds`, `bead_lifecycle`, `implemented_before_the_codex_app`, `decks_cards_and_blocks` claims must become disputable assertions or be cut. *Why:* triage cannot rank records that don't argue anything.
9. **Resolve the research-swarms ladders.** Pick the SWE-journey ladder (Notes) or the permissions ladder (claim); put the other in Notes. Fold `multi_provider_swarms` and `types_of_tokens` into the surviving anchor. *Why:* the method section is the post's live demo — it must be crisp.
10. **Attach proof before drafting anchors.** Require one screenshot/log/commit pointer per anchor beat (`mayor_vs_cockpit` Gas Town cite; `sase_is_a_meta_harness` Omnigent/paper refs; gate records' gate transcripts; memory-web decision example already present). *Why:* the corpus's most common failure mode after duplication is assertion without exhibit.
11. **Decide the TUI's fate.** Either commission the missing TUI anchor (pulling hijack/fork/cards as folds) or accept no TUI anchor and fold `decks_cards_and_blocks` into turn-vocabulary. *Why:* one record cannot carry a section; the current shape promises coverage the post doesn't deliver.
12. **Move folds across sections to their hosts.** Expect ~8 section changes (e.g. `multi_provider_swarms` turn→how_i_use; `plans_that_scale`/`audited_artifact_reads` plan→gate; `optimal_experience_not_optimal_performance` close→what). *Why:* the schema says folds share the host's section — triage is also a re-shelving pass.

## Next steps for Bryan's triage pass

1. Confirm or correct the Anchor/Fold/Later/Cut contract where I reconstructed it (especially "Fold when torn" and "fold shares host's section") against the actual playbook, since the playbook file was absent at review time.
2. Triage in cluster order (gates → macros → turn → memory → thesis/foil → how-I-use → not-ready → close), not alphabetical or section order — hosts must exist before folds can name them.
3. For every Fold, append the dated host-naming note the status contract requires (e.g. `- 2026-12-06: fold into [[sase_blog_zettel/plan_mode_is_a_gate]]`).
4. Rewrite the ~6 non-claim claims before or during triage; do not triage TODO-shaped records as Anchors.
5. After triage, run `bob albums sync` and read the album in walk order (`walk_by: section`) once — if the `what` mega-section still dominates the walk, move more folds or cut deeper.
6. Then dictate anchors in the spine (`sase_blog_contents.md`), never in the zettels; flip covered records to `placed` only after prose lands.

## Gaps and uncertainties in this review

- The absent playbook/review files: if they define Anchor/Fold budgets (e.g. target counts, word budgets, section quotas) or host-naming conventions, my slate should be re-checked against them.
- I did not verify claims against `sase` HEAD, screenshots, or linked `done/` notes — this is a claims-and-structure critique, not a fact-check. Proof pointers above are "record says proof exists," not verified exhibits.
- I did not read the prior swarm's reports (per instructions, and by design for this second run); convergences or divergences with that review are for the lead synthesizer.
- Section membership was taken from record frontmatter at review time; several records' link-nav footers disagree in ordering trivia, which I ignored as generated chrome.
