# SASE blog critique: make the control boundaries visible

Independent review by **cdx**, 6 December 2026. This is a critique of the planned content, with proposed editorial dispositions; it does not change the vault or the author's statuses.

**Recommendation:** make this a personal engineering report about what happens when agent work outlives a chat. Its strongest argument is that durable host machinery can take responsibility for coordination, approvals, evidence, and completion while models perform the work requiring judgment. Show that division in one actual episode, including its costs. The current material can support this argument. It cannot yet support broad claims about replacing software engineers, outperforming other planning systems, or capabilities unavailable inside frontier labs.

The central editorial move is to replace a tour of abstractions with an account of **who owns each transition, what survives it, and what evidence permits the next step**. This gives the reader something useful even if they never install SASE.

## Scope and what has changed

I independently queried all **72** current records' frontmatter claims, sections, statuses, and Dataview-exposed note bullets through `bob query`; `bob records show sase_blog_zettel` independently reported the same count. The query completed at **2026-12-06 20:41 UTC**, with all 72 statuses still `seed`. Bryan is reviewing these concurrently, so this is a snapshot, not a claim about their status when this report is read. I did not inspect any current-swarm peer report or obtain peer findings through other channels.

I also read the two expressly requested background documents through audited artifact reads. They reside in the **SASE project's** artifact collection, rather than the opened bob-cli research checkout:

- Previous claims review: `file:explicit:82db5de3cff8416d75c8f284`, labeled `research:202612/sase_blog_zettel_claims_review/sase_blog_zettel_claims_review.md`.
- Anchor/Fold playbook: `file:explicit:0c9ad8c3ae53e89b1b487a84`, labeled `research:202612/sase_blog_anchor_fold_playbook/sase_blog_anchor_fold_playbook.md`.

The live schema already has **Seed, Anchor, Fold, Placed, Later, Cut**, with the intended parallel Anchor/Fold meanings. The playbook's schema-renaming work is therefore historical context, not an outstanding prerequisite. It described 70 records; the live set also includes `decks_cards_and_blocks` and `interfaces`. The December 4 review described 65. These counts show that this review must use the present claims rather than copy the previous disposition table.

The current notes add a particularly promising evidence lead: `glossary_and_decisions_memory_webs` points to a case where an agent used a prior decision to challenge a proposed change. That is more persuasive than another explanation of the memory storage format. I read the note describing this episode, not the linked screenshot or underlying conversation; it still needs examination before publication.

**Limits:** this is a complete review of the queried claim inventory, not a full manuscript review or source-code audit. I have not revalidated the previous report's usage census, commit counts, implementation findings, or screenshots. No numerical performance claim below relies on those old measurements. A small number of current CLI help contracts and two external primary sources were checked directly, as identified below. Non-list prose inside record bodies was outside the Dataview extraction.

Album and record semantics come from the bob-cli glossary. These are durable claim records, not 72 mandatory paragraphs. The consulted album decisions also establish that track pages are generated projections, so drafting belongs in the manuscript, not in generated track files. Governing references: `decisions:album-tracks-are-stored-projections`, `decisions:album-subtracks-nest-by-choice-parent`, and `decisions:album-fields-carry-descriptions`.

## What the post should promise

A useful working promise is:

> I built SASE to coordinate work across coding-agent CLIs. The most useful changes were often in the surrounding machinery: keeping decisions, waits, test results, and completion from depending on a live conversation. Here is what that bought me, and where the machinery became its own problem.

This is proposed framing, not text Bryan should feel obliged to paste. It earns three connected parts:

1. A concrete episode exposes a coordination problem.
2. A few mechanisms explain how SASE handles it.
3. Actual costs and failures explain which mechanisms were worth keeping.

The useful audience assumption is the playbook's: an engineer who uses a coding-agent CLI and does not know SASE. That reader needs to understand a transition from research to an approved change, not learn the entire object taxonomy first.

**Prefer one real Bob change over the current blog-review swarm as the main example.** A completed feature can show intent, a disagreement, a human decision, code, validation, and an outcome. This review swarm illustrates independent research and artifact persistence, but by itself cannot demonstrate improved software delivery. If it is the fastest available example, use it for the research subsection and say exactly what it proves. Do not stitch several unrelated successes into a supposedly continuous incident.

The opening should establish something observable within a few paragraphs: an agent stopped; work and evidence remained; a human answered later; a successor continued under an explicit contract. The sequence is a proposed evidence template, not an incident I have verified.

## The strongest content, and what it still owes the reader

| Content cluster | Why it earns space | Evidence or explanation still needed |
| --- | --- | --- |
| `agents_are_single_turn`, `plan_mode_is_a_gate`, `host_owned_completion` | Together they explain where work crosses the model/host boundary. | One trace of a handoff and its completion conditions, including what happens if finalization fails. Define a turn as one provider run, not one inference or one tool call. |
| `every_command_is_a_record` | Reusable test evidence is a concrete engineering concern. | One command result with its owner, relevant code state, failure classification, and the decision it changed. A recorded failure is not automatically an understood failure. |
| `glossary_and_decisions_memory_webs` | The new decision-challenge anecdote can show memory changing behavior. | Show the decision, how it was retrieved, why it applied, and Bryan's judgment. An old decision is defeasible through an explicit revision process; retrieval should not freeze the project forever. |
| `research_swarms`, `agent_control_flow` | They describe an everyday workflow rather than an isolated trick. | A disagreement that changed the result, plus what extra research cost. Distinguish independent first passes from later critique and synthesis. |
| `jobs_are_deterministic` | It supplies another instance of the central design principle. | One trigger and its deduplication/admission behavior. A script can be predictable while the model it launches remains uncertain. |
| `sase_is_too_complex` | It supplies the necessary test of the author's own thesis. | One excessive mechanism, its maintenance consequence, and a concrete simplification. Naming a routine is not evidence that complexity decreased. |

`host_owned_completion` is currently only “started as a hack, but has become a powerful asset.” That is an excellent place to spend an Anchor, but the sentence itself does not yet convey the asset. Expand it into the responsibility being transferred: which completion decisions can the agent propose, what does the host validate, and which side effects does the host perform?

Similarly, `research_swarms` currently describes a personal progression through increasingly elaborate workflows. That is background, not yet the reason swarms deserve their own beat. Make the result of a disagreement the center, and use the progression as a short setup.

## Corrections that matter before publication

### 1. The new gate explanation is technically legible but rhetorically misleading

`a_gate_is_an_or_of_ands` defines AND as independently selectable commands, with a nonempty subset selected from one branch. `plan_gates_have_five_outcomes` then lists accept, commit, accept+commit, reject, and feedback.

Under that **stated selection rule**, the count is consistent: the first branch has three nonempty subsets and each remaining branch has one, totaling five. But ordinary Boolean AND requires both operands; ordinary OR does not itself mean mutually exclusive selection. The formula invites readers to import the wrong semantics before the paragraph repairs them. This is an explanation problem, not evidence of an implementation bug.

The current `sase gate answer --help` corroborates a branch/option API: select options from one branch, repeat `--option` for an AND branch, and supply typed input. It also exposes resume/restart behavior after partial execution. Therefore, avoid implying that “answering a gate” makes an arbitrary command sequence atomic or automatically reversible.

For the main post, prefer a tiny menu example: **choose one branch; within it, select the permitted actions**. Define what “commit only” actually does before including that outcome. Keep the algebra and full outcome count in a later technical explanation unless the story needs them. The most useful insight is that an answer is structured executable data, not the number five.

### 2. Gate creation, handoff, and waiting are different events

The claim “Creating a gate ends the agent's turn” is too broad. Current CLI help distinguishes ordinary `sase gate create` from `sase gate create --turn`, which creates a gate turn and hands off the agent. This run's supplied instructions also specify staged handoff, finalization, then host adoption.

A more precise candidate is: **“For a turn-ending approval request, the agent stages the handoff and finishes its turn; after finalization, the host owns the wait.”** The workflow is still waiting on approval. The benefit is that a live model invocation does not have to own that wait. Avoid the potentially stronger assertion that no host resource or runner slot of any kind is retained unless that resource accounting has been measured.

### 3. Deterministic coordination is not deterministic correctness

`mayor_vs_cockpit`, `jobs_are_deterministic`, `agent_control_flow`, `plans_that_scale`, and `host_owned_completion` can collectively suggest more assurance than they establish.

Keep these boundaries explicit:

- A schema can validate a plan's structure without validating its design.
- An artifact-read log establishes retrieval, not understanding or obedience.
- A test receipt establishes what ran against which inputs, not that all relevant behavior was tested.
- A retry policy defines when to retry; it does not make repeated external side effects safe.
- A separate checkout isolates repository state; it does not by itself isolate credentials, processes, network access, or authority.

These are not reasons to abandon the mechanisms. They identify their actual contribution and make the argument harder to dismiss. One concise paragraph attached to the concrete workflow is sufficient; no separate security manifesto is needed.

### 4. Cut claims whose proof obligation overwhelms their contribution

- **`multi_provider_swarms`:** remove speculation about what people inside frontier labs can access or have explored. It is unnecessary to establish that Bryan finds cross-provider disagreement useful. Show the disagreement instead.
- **`swes_only_build_factories_now`:** cut the profession-wide “ONLY job left” claim from this article. The inventory itself contains design, verification, debugging, product judgment, and maintenance work. A personal worry can survive as a sentence, but this prediction would require a different essay and different evidence.
- **`plans_that_scale`:** replace “scale better than Claude Code” with the concrete planning properties and the problem they solved. “Scale” could mean task count, team size, elapsed time, maintainability, or approval burden; none is currently established.
- **`implemented_before_the_codex_app`:** cut the priority contest unless there is a specific reason it matters to the argument. Even successful historical proof would add little explanatory value.
- **`monorepo_tools_are_trending`:** park or cut the market prediction. It does not help the reader evaluate SASE's workflow.
- **The CEO quote record:** an instruction to find a quote is not a claim. An external endorsement adds less than the author's own reason for wrapping CLIs. Do not make sourcing it a drafting dependency.

Also narrow “every,” “any,” and “never” where they describe coverage: commands routed through the recorder; commits created through SASE's completion path; sessions actually available to the current restore mechanism; integrations using the relevant plugin interface. The titles may remain playful, but the prose should establish scope immediately.

### 5. Resolve tensions with scope, not smoothing language

**Machine versus tokens versus attention.** `the_machine_is_the_bottleneck`, `out_of_tokens`, and `usage_limits_and_api_costs` need different time horizons and workloads. A local test queue can dominate one batch while usage limits dominate a week and review time dominates the overall project. “The machine became a bottleneck in this workload” is defensible without proving that attention stopped mattering. Supply the hardware, concurrency, and observed symptom if giving a threshold such as ten agents.

**Hijack versus deletion.** `agent_hijack` and `delete_stuff` can coexist as a retrospective: a mechanism had an appealing rationale and failed a maintenance/value test. The older report's usage count is an evidence lead, not a current measurement. Do not promote either conclusion based solely on that old number. For this article, I would defer the feature tour and use the tension only if a real simplification story is available.

**Vibe comparisons versus evaluations.** `alternations` and `evals` are compatible if the former means informal comparisons and the latter means repeatable evaluation with defined outcomes. More models, more reports, or agreement among them is not independent verification. Shared inputs and similar training can yield correlated mistakes. Report a decision changed by a specific contribution, not “five models agreed” as the endpoint.

**“Never ready” versus an invitation to contribute.** Keep the tree-shaker voice; remove the argument that readers should expect no useful outcome. State the project's current intended audience and the limits of its tested use. A focused request for help works better than simultaneously selling breadth and disclaiming all responsibility for usefulness.

**Token efficiency versus the research habit.** `optimal_experience_not_optimal_performance` currently asserts code quality, scalability, and token efficiency as priorities. Priorities are not measured achievements, and five-provider research may deliberately spend more tokens to reduce a different cost. Name that trade instead of claiming all desirable properties together.

### 6. Future tense is not an implementation inventory

`agents_launch_agents`, `model_alias_pools`, `remote_machines`, `agent_archive`, `the_fork_macro`, `goals`, `files_not_tracked_by_a_vcs`, and `repos_vs_directories` mix capability descriptions, aspirations, and policy questions. The previous review reported several as already implemented or incompatible with then-current policy; I have not repeated that source audit.

Before publishing a retained capability, separate three sentences if necessary: **what works today, the boundary it currently has, and the change Bryan wants**. Use a dated example or current documented contract for the first. Do not infer completion from the presence of a command, or infer absence from a record's `future` section. The successful registration of this report will itself demonstrate one explicit file-snapshot route; it will not demonstrate automatic capture of every external file an agent reads.

The new `interfaces` record belongs in a focused v2 discussion. Its reference to a possible alternative agent service is an investigation prompt, not a worked-out recommendation. The new `decks_cards_and_blocks` record also starts with a data-model solution before explaining the user's problem. If retained, show what a reader can find or decide in the interface, then explain only the structure required to understand that interaction.

## Positioning without a novelty contest

The SASE name needs a short attribution. The cited paper is real: Hassan and colleagues' *Agentic Software Engineering: Foundational Pillars and a Research Roadmap* presents a SASE vision with human command and agent execution workbenches, structured artifacts, and callbacks. The arXiv record identifies v1 as September 2025 and the current v4 as November 2026. Say which ideas influenced this project; do not imply the paper proves this implementation's effectiveness. [Hassan et al., arXiv](https://arxiv.org/abs/2509.06216).

Durable coordination around uncertain work also has established precedents. Temporal's documentation describes preserved execution state, recorded histories, retries, and recovery. That is enough to avoid portraying persistence and mechanical coordination as newly invented concepts. The interesting claim here is their application around multiple coding-agent CLIs, artifacts, and an operator's workflow. This comparison does **not** establish that SASE offers Temporal's replay or delivery guarantees. [Temporal, “What is Durable Execution?”](https://docs.temporal.io/durable-execution).

`mayor_vs_cockpit` should explain SASE's own boundary first. If the Gas Town comparison survives, verify and date a precise comparison rather than assigning one project to “LLMs” and the other to “code.” The article works without a competitor taxonomy. Likewise, wrapping existing harnesses trades inherited capabilities for adapter maintenance and provider-specific differences; it does not make the wrapped systems interchangeable by definition.

## How to use Anchor and Fold without adding another writing prerequisite

I agree with the playbook's essential distinction: **Anchor buys a beat; Fold buys a contribution to a named beat.** Neither is a truth rating, a feature-priority score, or a promise of its own heading.

I would change four pieces of the previous advice:

1. **Do not pre-approve the nine “unanimous anchors.”** The playbook's recommended set includes `swes_only_build_factories_now`; the earlier claims review itself made that conclusion conditional. Consensus is not a substitute for an argument. My proposed set below gives more room to host completion and command evidence, less to forecasts and positioning.
2. **Do not require all corrections before any dictation.** A writer can place a rough beat with `[VERIFY: exact completion condition]` and resolve it afterward. Only a claim whose truth determines the whole argument should block that beat. The previous report's broad “before drafting a word” framing risks creating another queue in front of prose.
3. **Do not treat folds as free.** Five one-to-three-sentence folds can swallow an Anchor. Keep only details that answer the next question the paragraph naturally raises. If a fold needs an explanation of a new subsystem, Later is often the more honest verdict.
4. **Do not equate a drained status queue with a publishable article.** No Seed/Anchor/Fold remaining is a useful inventory check. It can also be achieved by cutting everything. Placed means the manuscript contains the contribution; the article still needs continuity, supported claims, and a useful ending. The live schema already correctly distinguishes inclusion from publication approval.

No additional fields, generated views, or drafting machinery are needed. A Fold note can say “Fold into X to explain Y,” and the manuscript can carry verification markers. Preserve the author's phrasing and humor through dictation; punctuation frequency alone is not a reliable test of whether a voice is authentic.

## Proposed disposition of all 72 records

**12 Anchor, 34 Fold, 20 Later, 6 Cut.** These are suggestions for this article, not changes to stored statuses. Every named Fold host is an Anchor in this table. Record names refer to `sase_blog_zettel/<name>.md`; each can be found directly during the album review. A Fold that only works after substantial rewriting is a candidate for Later if it slows dictation.

| Record | Proposed role | Reason or drafting job |
| --- | --- | --- |
| `a_gate_is_an_or_of_ands` | Later | Keep the selection algebra for a technical explanation; the main beat can show a menu. |
| `a_gate_never_blocks_an_agent` | Fold → plan_mode_is_a_gate | Explain released model invocation, staged handoff, and the host-owned wait. |
| `agent_archive` | Later | Resolve actual restore scope and cross-user policy before promising portability. |
| `agent_cli_installs_and_updates` | Later | Useful product documentation; little additional force for this argument. |
| `agent_control_flow` | Anchor | Explain a small explicit workflow and why its dependencies belong outside prose. |
| `agent_hijack` | Later | Include only if it becomes the concrete complexity/deletion episode. |
| `agents_are_single_turn` | Anchor | Define the execution boundary and what survives across it. |
| `agents_launch_agents` | Later | Separate current launch approval from desired autonomous spawning; not needed here. |
| `ai_slop` | Fold → sase_is_too_complex | Define one failure class through a real example; avoid a second general taxonomy. |
| `alternations` | Fold → agent_control_flow | One fan-out example, with launch multiplication and comparison limits. |
| `areas_of_responsibility` | Fold → research_swarms | One sentence showing context selection; the broader life-management tour can wait. |
| `artifact_links` | Fold → every_command_is_a_record | Show the connection from a decision to its supporting evidence; avoid vague essentiality. |
| `audited_artifact_reads` | Fold → glossary_and_decisions_memory_webs | Explain provenance; explicitly distinguish a logged read from understanding. |
| `auto_retry_agent_failure` | Fold → jobs_are_deterministic | Use a bounded transient-failure example and name the safe retry boundary. |
| `bead_lifecycle` | Later | A v2 design concern requiring an actual defect or desired behavior. |
| `beads_and_birds` | Cut | The analogy creates explanation work without yet conveying a useful distinction. |
| `bob_task_events` | Later | A separate Bob integration story with several claims bundled together. |
| `breadth_and_depth` | Fold → sase_is_too_complex | Explain how cheap exploration also grew the maintenance surface. |
| `commit_tags` | Fold → host_owned_completion | One concrete provenance example, scoped to the relevant commit path. |
| `decks_cards_and_blocks` | Later | Save the representation hierarchy; use one annotated interface view in the story if helpful. |
| `delete_stuff` | Fold → sase_is_too_complex | A concrete deletion and its rationale; reconcile the hijack example. |
| `evals` | Fold → research_swarms | State what the anecdote cannot establish and what a repeatable comparison would measure. |
| `every_command_is_a_record` | Anchor | Make a real test result and its interpretation the unit of evidence; narrow every. |
| `everything_is_a_plugin` | Later | Useful architecture documentation, but the current catalog adds breadth more than argument. |
| `fighting_slop` | Fold → sase_is_too_complex | Show one intervention's result; a list of tool names is insufficient. |
| `files_not_tracked_by_a_vcs` | Later | Distinguish explicit snapshots from universal or automatic external-input capture. |
| `finalizers` | Fold → host_owned_completion | Explain proposal versus validation versus execution; the metaphor must preserve ownership. |
| `five_layers_of_yaml` | Later | An effective separate configuration story if it shows provenance and override costs. |
| `gate_answers_carry_inputs` | Fold → plan_mode_is_a_gate | One human choice that changes the continuation, without schema exposition. |
| `glossary_and_decisions_memory_webs` | Anchor | Use the newly noted decision-challenge incident, with an explicit revision boundary. |
| `goals` | Later | State the concrete gap beyond existing work tracking before generalizing. |
| `host_owned_completion` | Anchor | Replace the teaser with responsibilities, a completed trace, and a failure boundary. |
| `implemented_before_the_codex_app` | Cut | Priority is peripheral; describe the useful interaction without the race. |
| `inspired_by_the_sase_paper` | Fold → sase_is_a_meta_harness | Brief attribution and one actual conceptual connection. |
| `interfaces` | Later | A scoped v2 question; potential replacement technology is not yet an argument. |
| `jobs_are_deterministic` | Anchor | One event-to-launch example, deduplication, admission, and the remaining judgment. |
| `layers_of_prompt_management` | Fold → agent_control_flow | Explain reuse and maintenance through the same example, not an inventory of layers. |
| `mayor_vs_cockpit` | Fold → agents_are_single_turn | Retain the design principle; remove or tightly source the comparative characterization. |
| `memory` | Fold → glossary_and_decisions_memory_webs | Replace the broad AGENTS.md dismissal with the concrete missing capability. |
| `memory_and_docs_are_the_same` | Later | The title overstates the claim; evidence about context files cannot establish interchangeability. |
| `mentors` | Fold → host_owned_completion | If present in the actual episode, distinguish a review recommendation from acceptance. |
| `microsoft_ceo_thinks_model_agnostic_architecture_is_good` | Cut | A quote-finding reminder; the author's own architectural reason is enough. |
| `model_alias_pools` | Fold → agent_control_flow | One reason for choosing or falling back across providers; verify shipped syntax. |
| `monorepo_tools_are_trending` | Cut | Unsupported forecast and little connection to the central episode. |
| `multi_provider_swarms` | Fold → research_swarms | Keep a specific disagreement; delete claims about frontier-lab access. |
| `one_workspace_per_agent` | Fold → every_command_is_a_record | Explain code-state ownership and the limits of checkout isolation. |
| `optimal_experience_not_optimal_performance` | Later | Until it names one concrete trade, it promises several unmeasured benefits at once. |
| `out_of_tokens` | Anchor | A short, specific closing ask tied to an unresolved decision and an actual response venue. |
| `plan_gates_have_five_outcomes` | Later | Correct under stated selection rules, but not the main reader benefit. |
| `plan_mode_is_a_gate` | Anchor | A human checkpoint as durable structured input; show its role in the episode. |
| `plans_that_scale` | Fold → plan_mode_is_a_gate | Explain one useful plan constraint; remove an undefined superiority claim. |
| `recursive_sase_improvement` | Fold → sase_is_a_meta_harness | One sentence about dogfooding, paired with an outward-facing outcome. |
| `remote_machines` | Fold → the_machine_is_the_bottleneck | Separate dispatch that works from desired pooling; omit machine-name exposition. |
| `repos_vs_directories` | Later | Storage-policy design question rather than a necessary article beat. |
| `research_swarms` | Anchor | A real disagreement and changed decision; move the personal progression into setup. |
| `sase_is_a_meta_harness` | Anchor | Define what is wrapped, what SASE owns, and the adapter-maintenance trade. |
| `sase_is_many_abstractions` | Cut | Outline glue, not a claim that deserves reader time. |
| `sase_is_too_complex` | Anchor | One concrete failure and simplification; this is the argument's necessary counterweight. |
| `skills_should_be_procedural_memories` | Later | Name the semantic and operational difference before proposing a unification. |
| `subagents_are_not_enough` | Fold → agents_are_single_turn | Name the particular workflow requirement rather than dismissing a broad category. |
| `swes_build_the_software_factory` | Fold → sase_is_a_meta_harness | Personal motivation and a plain definition; avoid assigning the whole profession a destiny. |
| `swes_only_build_factories_now` | Cut | The universal prediction exceeds the evidence and distracts from the demonstrated contribution. |
| `the_fork_macro` | Fold → agents_are_single_turn | Use one supported continuation example; remove unverified ANY/cross-user guarantees. |
| `the_machine_is_the_bottleneck` | Anchor | A workload-specific limit, with one measurement or clearly labeled observation. |
| `the_prompt_composer` | Later | Keep only a visual/caption if it helps the actual launch example; no independent tour. |
| `the_wait_directive` | Fold → agent_control_flow | A dependency in the same small workflow, not a new syntax lesson. |
| `tree_shaker_not_a_jelly_maker` | Fold → out_of_tokens | Keep the author's image; remove repeated reasons to dismiss the work. |
| `turn_session_clan_tribe` | Fold → agents_are_single_turn | Define only terms the episode uses; labels and prefixes are not containment levels. |
| `types_of_tokens` | Later | Categories need a consequential spending or model-selection rule to earn space. |
| `usage_limits_and_api_costs` | Fold → the_machine_is_the_bottleneck | Explain a distinct resource constraint rather than asserting a universal IDE requirement. |
| `what_came_before` | Fold → research_swarms | Make it Bryan's trajectory, not purported standard stages for all engineers. |
| `why_a_tui` | Fold → sase_is_a_meta_harness | Personal implementation trade; local-file access alone does not imply a TUI. |

## A possible reading order

This sequence groups the proposed Anchors into a story; it does not require changing the album's schema or adding twelve headings.

| Reader's question | Anchor material | Suggested treatment |
| --- | --- | --- |
| Why build another layer? | `sase_is_a_meta_harness` | A short definition, the personal motivation, and one acknowledged dependency cost. |
| What happened in practice? | `research_swarms` | Present the actual change and the consequential disagreement early. |
| What survives when the model stops? | `agents_are_single_turn`, `plan_mode_is_a_gate`, `host_owned_completion` | Follow one work item across these boundaries; introduce terms as needed. |
| How can anyone trust the result? | `glossary_and_decisions_memory_webs`, `every_command_is_a_record` | Evidence, applicable prior decisions, and limits on what the records prove. |
| How does repetition become manageable? | `agent_control_flow`, `jobs_are_deterministic` | One small dependency example and one deterministic trigger; reuse the episode. |
| What did this cost? | `the_machine_is_the_bottleneck`, `sase_is_too_complex` | A workload limit and a concrete failure or simplification. |
| What should the reader do with it? | `out_of_tokens` | One specific question or invitation, with the tree-shaker image if it still fits. |

The causal order inside the example matters more than an exhaustive account of each subsystem. Use the real sequence even if it differs from this sketch. Twelve beats of roughly 150–250 words plus selected folds and transitions could make an approximately 3,000–5,000-word draft; that is an editorial budget, not a requirement or a measurement of an existing manuscript. The full Fold list is a pool of candidates, not a demand to insert 34 details. If a beat accumulates more supporting sentences than argument, discard the least useful folds.

One annotated screenshot or compact flow figure would be valuable if it answers: **where does the model end, who waits, and what allows work to resume?** Avoid a comprehensive diagram of every SASE noun. In the memory example, the actual decision excerpt and the agent's application of it may communicate more than a diagram of storage directories.

## Evidence to collect, with a stopping rule

Use existing material first. The goal is enough evidence for the claims that survive, not a new research program.

| Retained claim | Smallest useful evidence | What it still would not establish |
| --- | --- | --- |
| Host-owned continuation is useful | One complete trace with the human decision and observable resulting action. | General reliability or crash-recovery guarantees. |
| A research swarm improved this decision | Independent contributions, the relevant disagreement, the final decision, and why it changed. | Average superiority over a single agent. |
| Memory influenced behavior | The retrieved decision, its applicable scope, and the resulting recommendation. | Universal compliance or that stale memory cannot harm decisions. |
| Command records improved validation | One retained run and the concrete action its result justified or prevented. | That the test suite establishes all desired behavior. |
| Hardware constrained this workload | Hardware/context, concurrency, and a queue/resource symptom or timing. | A universal ten-agent limit or absence of attention/token limits. |
| Simplification was warranted | One mechanism's cost, the change made, and a consequence worth reporting. | That all generalization or backward compatibility is slop. |

For factual details use `[VERIFY: ...]` in the manuscript. For causal or comparative claims, either provide the needed comparison or narrow the wording to a bounded observation. Do not launch a benchmark merely to rescue a sentence that the article does not need.

A weak example is worth reporting if it reveals a useful limit. For instance, an audit trail that made a wrong decision explainable is a different success from a system that prevented the wrong decision. State which happened.

## Source and confidence ledger

- **Directly inspected:** all 72 current records' structured claims and note bullets; the live album schema; relevant project-note bullets; bob-cli glossary definitions and the decisions roster; the three album decisions named above. Vault access was through Bob's read-only commands. Claim extraction SHA-256: `ecacb1ef7fc9fc688c793f5186f3581648826e8ae2914922decdc2df891e2df1`.
- **Directly checked current interfaces:** `sase gate --help`, `sase gate create --help`, `sase gate answer --help`, and `sase run --help`. These substantiate the exposed command contracts, not implementation correctness. This provider invocation's instructions separately state the staged-handoff/finalization ordering.
- **Background, not fresh verification:** the two requested prior reports, with exact durable artifact identities given at the beginning. Their code findings, census counts, and historical comparisons are explicitly treated as leads. I did not read the independent reports underlying those syntheses or any report from the current swarm.
- **External primary sources:** the linked Hassan et al. arXiv record and Temporal documentation, accessed 6 December 2026. They support the limited attribution and prior-art paragraphs, not claims about SASE's implementation or comparative results.
- **Editorial judgment:** the thesis, dispositions, word budget, and proposed order are my recommendations. Anchor means “worth developing if the example supports it,” not “fact-checked and approved for publication.” The table does not overwrite Bryan's review choices.

## Ranked changes and next steps

1. **Choose the episode that the retained claims must explain.** During the current triage, favor records that help a reader follow that episode. Identify the actual decision, relevant artifacts, observed result, and one cost. If no completed software change is readily available, use a narrower research example and narrow the article's claim accordingly.
2. **Remove the cheapest credibility hazards now.** Cut the frontier-lab speculation, the “ONLY job left” prediction, the priority contest, and the undefined “plans scale better” comparison. These edits improve the post without requiring further research. Preserve personal uncertainty and humor where they add meaning.
3. **Rewrite the three central boundaries in plain language.** Define provider turn versus workflow; gate creation versus turn-ending handoff; agent proposal versus host validation and action. Move the gate algebra to Later. The reader should be able to explain who waits and who acts without knowing clan/hood/tribe.
4. **After the current triage pass, dictate one complete beat into the manuscript.** Start with the best-supported episode, not a compulsory introduction. Include the claim, concrete event, consequence, and limitation. Mark covered cards Placed and leave explicit verification markers. This is the practical test of whether the chosen Anchors produce an article.
5. **Use Fold to reduce scope, then let the prose reject folds.** Name the host and job of each Fold. Do not restart triage to match my table. A detail that still needs its own subsystem explanation goes to Later; being interesting is not enough to require inclusion.
6. **Verify the surviving statements at their actual scope.** Resolve the current/future ambiguities and the handful of evidence markers the draft exposes. Recheck any old counts that will be printed; otherwise omit them. Finish with a read by someone unfamiliar with SASE who can explain both its useful boundary and its principal cost.
7. **End with one answerable request.** Choose a real unresolved design question and link its actual discussion venue, or invite a narrowly described experiment. The closing should leave the reader with a decision to engage with, rather than a list of all v2 ambitions or an obligation to rescue the project.
