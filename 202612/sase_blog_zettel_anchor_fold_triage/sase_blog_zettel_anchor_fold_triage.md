# SASE blog zettel: consolidated anchor/fold triage critique

> **Research query:** Review and critique the content planned so far for the SASE blog
> post, whose claims are written as record notes in `~/bob/sase_blog_zettel/` (with the
> bob-cli project's glossary memory web as context on albums and records), and end with
> next steps or a ranked list of changes to consider. This second swarm over the same
> records runs alongside a manual pass moving every record from Seed to Anchor, Fold,
> Later, or Cut, with `sase_blog_zettel_claims_review.md` and
> `sase_blog_anchor_fold_playbook.md` as context.

![Infographic: 72 seeds become one coherent essay by reducing scope to 14–16 anchors and 4,500–5,500 words, adding four core anchors, showing the project-cancel worked example, narrowing claims, and moving from triage to dictated prose](sase_blog_zettel_anchor_fold_triage_infographic.png)

## Bottom line

The album is ready to triage and the triage is the whole job tonight: all **72** records
are still `status: seed` while capture kept running (65 → 70 → 72), the anchor/fold
schema is live and validates cleanly, and the five researchers — despite proposing
[anywhere from 12 to 20 anchors](#resolved-disagreements-between-the-reports) — [converge on the same core](#where-all-five-researchers-agree): **your nine pre-picked
anchors survive, four records must join them** (`agents_are_single_turn`,
`plan_mode_is_a_gate`, `glossary_and_decisions_memory_webs`,
`the_machine_is_the_bottleneck`), **Future Work contributes zero beats**, and roughly
**a quarter to a third of the album leaves v1 as Later or Cut**. That yields a
~4,500–5,500-word post (≈14–16 anchors × ~200 words + ~30 folds × ~35 words), against
~11,000 words if all 72 seeds kept their old per-card obligation.

Two findings change the picture since the Dec 4 review:

1. **The worked example already happened and is one command from finishing** (cld,
   lead-verified). Retiring the stalled `sase_blog_drafts` project needed
   `bob projects cancel`; that feature went research swarm → plan with a `decisions:`
   block → epic `bob-cli-ux` → commits from **two different providers**
   (`muse/muse-spark-1.3-contributor`, `codex/gpt-6-luna`), each carrying
   `SASE_BEAD`/`SASE_AGENT`/`SASE_MODEL` trailers (I re-verified `55c2f49f` directly),
   and the dry run reports *"takes its 35 open tasks with it."* [Running it for real](#ranked-next-steps)
   closes the loop: the factory unblocked the post describing the factory. This also
   satisfies cdx's independent criterion that the centerpiece be a **real completed Bob
   change**, not this review swarm narrating itself.
2. **The July launch post already spent about six of these claims** (cld, corroborated
   by gem against the sase checkout): alternations in nearly the same words, `%wait`,
   `#fork`, `LaunchApproval`, and the "Wraps Agent CLIs, Not Models" heading.
   `agents_launch_agents` ("should one day…") now *contradicts your own published
   post*. The macros and agent-CLI material compresses to "you've seen the syntax
   (link); here's why it matters," and the post needs one sentence settling its
   relationship to July (e.g. "the launch post showed the front door; this one is about
   the bets behind it").

## Where all five researchers agree

- **Triage in one sitting, zero prose, host named on every fold.** Mark the nine
  pre-picks first, sweep by section, write the host note and any cross-section
  `section:` move in the same `bob records update` command, run `bob albums sync` once
  at the end, then read `tracks/status/anchor.md` top to bottom as the whole-essay test.
- **The four missing anchors** [listed above](#bottom-line); all five independently anchored
  `agents_are_single_turn`, `plan_mode_is_a_gate`, `glossary_and_decisions_memory_webs`,
  and `research_swarms`, and four of five anchored `the_machine_is_the_bottleneck`.
- **Consensus cuts:** `sase_is_many_abstractions` (TOC glue), `microsoft_ceo_…` (a TODO,
  not a claim — though your playbook names the Nadella quote a fold archetype, so
  capture the quote + timestamp onto `sase_is_a_meta_harness` first or drop it),
  `implemented_before_the_codex_app` (Codex app 2026-02-02 vs first sase commit
  2026-02-14 — precedence is unprovable from the repo), `monorepo_tools_are_trending`
  (unanchored forecast beside a polyrepo design).
- **Quantifier and tense discipline** on every/any/never claims and on shipped features
  still written as wishes (full punch list [below](#verified-claim-rewrites-to-make-during-triage)).
- **The spine, not the album, owns order.** `walk_by: section` sorts alphabetically
  (hijack before single-turn, the taxonomy record last in its own section, gates
  reversed); `sase_blog_contents.md` must re-sequence by pedagogy, carry a one-line
  thesis at the top (currently absent — lead-verified), and link or drop the six
  unlinked Dec 5–6 records (`a_gate_is_an_or_of_ands`, `plan_gates_have_five_outcomes`,
  `gate_answers_carry_inputs`, `areas_of_responsibility`, `decks_cards_and_blocks`,
  `interfaces`). You already filed a bob task for pedagogy-ordered track walks.
- **Freeze capture.** Six to seven records arrived after two freeze recommendations.
  From now on a new idea is a dated `## Notes` bullet on an existing record, never a
  73rd seed (one deliberate exception [below](#anchors)).
- **Future Work earns no beats.** Ten records, largest section outside "What is SASE?",
  reads as a roadmap from someone whose close says they are out of tokens; several
  entries describe things that already shipped.

## Your own Dec 6 annotations already settle six disputes

These come from your highlight notes on the Dec 4 review and the playbook — context the
swarm lacked. Treat them as decided; [the verdict sheet below](#consolidated-verdict-sheet) reflects them.

1. **Polls are dead.** Your note on "Poll issues that don't exist": *"I don't think I
   plan on using polls anymore."* This obsoletes the cld/gem/grk advice to enable
   GitHub Discussions and file polls — but their underlying finding stands:
   `out_of_tokens` as written promises `type:poll` GitHub issues that don't exist
   (Discussions are disabled on `sase-org/sase`, no poll label — cld verified via
   `gh`). **Rewrite the claim to an ask that exists**: one or two real unresolved
   design questions with a live venue (plain issues, email, or simply "steal the
   ideas"), per cdx's "end with one answerable request."
2. **`delete_stuff` gets a different example.** Your note on "Hijack vs delete-stuff":
   *"Use a different example for the delete stuff record."* That resolves the swarm's
   biggest split (cld/grk/gem's primary recommendation was to fold hijack into
   `sase_is_too_complex` as the self-indictment story). You also bolded
   **`decisions:corpus-before-mechanism`** (three speculative retrieval mechanisms
   built, then removed) — that's the replacement example, with the deleted
   `agents-sync` import leg as backup (gem's "Path B"). Verify the underlying numbers
   before quoting them (Dec 4 review's own warning). `agent_hijack` is then free to
   fold into `agents_are_single_turn` on its clean claim ("stopping an agent and giving
   up its work should be two different buttons") — and note the census tension honestly
   if you want it: 2 recorded human hijacks against 4 hijack commits since
   `delete_stuff` was written, 3 of them on Dec 6 (cld/gem, from sase HEAD
   `0c5d0b3df1`).
3. **"Never ready for individual use" goes.** Your note: *"Get rid of this text."*
   Reconcile `tree_shaker_not_a_jelly_maker` with the live install guide: "I run it
   daily; I wouldn't hand you the keys yet."
4. **Turn taxonomy: teach three terms once.** You bolded *"Teach turn → session → clan
   once, with one diagram; footnote hood and tribe; fix the `<` title."* Also: do not
   add clan "waves" as a sixth coined term (the Dec 6 note on the record) — show waves
   inside the worked example instead (gem).
5. **Scarcity triad resolution text.** You bolded *"tokens cap my month, the machine
   caps my hour, attention caps everything."* Put that sentence on
   `the_machine_is_the_bottleneck` and fold `usage_limits_and_api_costs` and
   `out_of_tokens`'s scarcity half against it.
6. **`optimal_experience_not_optimal_performance` is rewritten and moved up, not cut.**
   You bolded exactly that. So: Fold (rewritten as one named trade — e.g. five-provider
   swarms deliberately spend tokens to buy independence — owning the cost rather than
   claiming all virtues at once) into the design-principles beat under
   `mayor_vs_cockpit`; fix `scalabiliity`. This overrides cld/gem's Cut.

Also from your playbook highlights: the five fold archetypes with your own examples —
`the_wait_directive` inside `agent_control_flow` (so the macros host is
`agent_control_flow`, not `alternations`), the Nadella quote inside
`sase_is_a_meta_harness`, `beads_and_birds` opening `plans_that_scale`, the agent-CLI
chore cards as a compact list, and `finalizers` bridging `agents_are_single_turn` into
`host_owned_completion`. The verdict sheet uses these hosts.

## Verified claim rewrites to make during triage

Each fix was verified by at least one researcher against the live sase/bob checkouts;
the two highest-risk ones were verified independently twice. There is no "edit" verdict
— fix the claim in the same sitting as its status.

| Record | Fix | Verified against |
| --- | --- | --- |
| `plan_gates_have_five_outcomes` | Option is **`approve`**, not `accept`; scope to **tale** plans (epic plan gates are `approve OR reject OR feedback` — three outcomes) | `notification-gates.md:89–92` (cld + gem, independently) |
| `a_gate_never_blocks_an_agent` | "Creating a gate ends the turn" → **"the agent stages a handoff and finishes its turn; the host owns the wait"**; plain `sase gate create` doesn't end anything — only `--turn` stages a gate turn | gate docs + glossary (cld, gem) and `sase gate create --help` (cdx) |
| `commit_tags` | "Every commit" → "every **SASE-authored** commit" (release-train commits `ce758da7`, `3d82320a` carry no trailers; `55c2f49f`'s trailers lead-verified) | bob-cli git log (cld, lead) |
| `every_command_is_a_record` | "Every expensive command" → "commands routed through `sase tool run`" (368 recorded runs in 40 days) | footprint census (cld) |
| `the_fork_macro` | Drop the "ANY known session… other users on other machines" tail — it conflicts with `decisions:agents-sync-publish-only` (import leg deleted) | decisions web (gem, cld) |
| `agents_launch_agents`, `model_alias_pools`, `agent_control_flow`, `remote_machines` (first half), `goals`, `agent_archive` (local half) | Shipped features written as wishes — present tense, split shipped from wished, or park. `%dispatch`, alias pools (`@xsmall`–`@xlarge`, `\|`, `\|\|`), and `LaunchApproval` all ship | sase docs + July post (cld, gem, grk) |
| `multi_provider_swarms` | Cut "something even those working at those labs don't have access to" — unknowable, and collides with GitHub Agent HQ, Karpathy's llm-council, Databricks Omnigent (in your own library, finished, 8 highlights). Narrow to: everyday, scriptable, critique-and-synthesize swarms with repo access and durable artifacts | public prior art (grk, cdx) |
| `plans_that_scale` | Drop "scale better than Claude Code" (no metric); keep the mechanism (schema-validated plans, `decisions:` frontmatter); fix `effect`→`affect`, `pla`→`plan` | all five |
| `inspired_by_the_sase_paper` | "Aims to realize" → "named after and shaped by"; map concepts (ACE → Agents tab, CRP → gates — your own highlight says "This is a LOT like gates!", MRP → host-owned completion + commit tags + mentors); disambiguate Secure Access Service Edge; paper is still queued **and blocked on `^v1-draft`, which is circular** — unblock it or keep the hedge | ref library (grk, cdx, your bolded note) |
| `everything_is_a_plugin` | "Everything" → "integrations, via pluggy hooks, Python entry points, and companion packages" (sase-telegram and sase-nvim are not pluggy plugins) | Dec 4 review, unchanged |
| `decks_cards_and_blocks` (if kept) | Card **blocks** apply to session `Reply` / `⚒ Runs` / `⊛ FINAL` cards, not every card | `agent-statuses.md:284–451` (gem) |
| `research_swarms` | Make the claim about swarms, not the adoption ladder; pick **one** ladder (the claim's permissions ladder vs the notes' SWE-journey ladder — mus flags they're different arguments; the SWE-journey one is the more interesting) and merge `what_came_before`'s into it | record + notes (mus, cld) |
| `ai_slop` | Promote the four categories from the note (backward compat, unused features, duplicated logic, prompt debt) into the claim; fix "each of this slop categories" | record note (cld, gem) |
| `turn_session_clan_tribe` | Fix the `<` title (containment chain doesn't exist; hood is a prefix, tribe a label) | your bolded note |
| Copy-edit sweep | `deterministicly` ×2, `scalabiliity`, `compatability`, `unconcious`, "starting to attempting", "a long ways", "effected the design", mixed quote styles, SASE/sase casing | grk's list |

## Resolved disagreements between the reports

| Question | Split | Resolution |
| --- | --- | --- |
| How many anchors? | 12 (cdx, mus) → 13+1 (cld) → 17 (grk) → 20 (gem) | The number is a dial, not a decision: start at **~14–16** (nine pre-picks + four consensus additions + the new worked-example record + conditionally `host_owned_completion`), and let the playbook's whole-read checkpoint promote or demote. gem's 20 includes anchors others park (`plans_that_scale`, `memory_and_docs_are_the_same`); cdx's 12 folds two of your pre-picks (`mayor_vs_cockpit`, `why_a_tui`) — overridden by your picks. |
| `why_a_tui` | 3 anchor (cld/grk/gem + your pick), cdx fold, mus Later | Keep as a **short** anchor: move `section` → `tui` so the TUI sitting's teleprompter shows it (today the tui track holds only a data-model RFC — grk), add the honest cost ("the Agents tab is the buggiest part of the TUI"), rewrite the tui section blurb to state an argument, and make it the **first demotion candidate** at the checkpoint. Its v2 doubt moves to the close. |
| Macros cluster host | cdx: `agent_control_flow` anchors; mus/gem: `alternations` anchors; cld: all fold into `mayor_vs_cockpit` | **One macros beat, hosted by `agent_control_flow`** — your playbook's own fold example names it as the host of `the_wait_directive`. Fix "deterministicly," make the claim present-tense, and let alternations contribute the only genuinely new angle (vibe evals, absorbing `evals`); the July post already published the syntax, so the beat links rather than re-teaches (cld's decisive finding). If the checkpoint runs thin, `alternations` is the first promotion. |
| `host_owned_completion` | 3 anchor (cdx/grk/gem), cld fold-torn, mus Later | **Anchor only once the claim is rewritten** to name the hack it started as and the asset it became (which completion decisions the agent proposes, what the host validates, what side effects the host performs — cdx's framing). As a 12-word teaser it cannot host `finalizers` and `commit_tags`, which your playbook routes to it. If the rewrite doesn't come easily during triage, it's a fold into `agents_are_single_turn` and the checkpoint revisits. |
| `every_command_is_a_record` | 2 anchor (cdx/gem), 3 fold | Schema default: **fold when torn** (host: `the_machine_is_the_bottleneck` or `host_owned_completion`), with promotion dial. Narrow "every" first. The `receipts-prove-before-they-skip` recount (527 runs, zero skips) is a strong exhibit if the beat is promoted — verify the numbers before printing. |
| `jobs_are_deterministic` | 2–3 anchor (cdx/gem/mus-borderline), 2 fold (cld/grk) | **Fold into `mayor_vs_cockpit`** — it is the thesis's cleanest instance and strengthens the thesis beat more than it carries its own. Decisive caveat (cld): the open pre-blog task *"Routine jobs should never launch agents, only create beads?!"* would change this claim — settle that task before dictating the beat. |
| `ai_slop` as its own beat | 3 anchor (cld/grk/gem + your pick), 2 fold into `sase_is_too_complex` (cdx/mus) | Keep the anchor (your pick), but heed the fold camp's reason: don't run **two general taxonomies**. `sase_is_too_complex` carries the census number (824 of 3,732 cataloged surfaces with any recorded use) and the deletion arc; `ai_slop` carries the four named categories with one caught example each (via `fighting_slop` fold). Cap self-deprecation elsewhere to one line per section (mus counted three apology records; keep the tree-shaker, fold the complexity confession, cut the composer shrug). |
| `swes_only_build_factories_now` | 4 anchor-with-counterargument, cdx cut | Keep (your pick) **only with one honest counterargument** (verification, taste, accountability) and personal framing — and make it the close's demotion dial. Exactly **one** factory bookend carries the full argument: anchor the close version, fold `swes_build_the_software_factory` into the intro frame with the one-sentence "software factory" definition (mus's "don't pay for both"). |
| `memory_and_docs_are_the_same` | gem anchor (sole Future beat), others Later/fold-to-poll | **Later.** With polls dead it loses its poll slot; the cited research is still unread (`from_agent_behaviour…` is `ready`), and the title overstates what context-file evidence can establish (cdx). One closing question sentence is the most it contributes to v1. |
| `beads_and_birds` | cdx cut, others fold/cut | **Fold as the one-line opener of `plans_that_scale`'s fold** — your playbook literally uses it as the opener archetype example — but rewritten in plain words ("beads are bug tickets redesigned for an agent reader"); if the rewrite doesn't survive being spoken aloud, cut. |
| Census numbers | gem quotes Dec 4 figures (425/1,441 forks, ~8.9K memory reads, 1 hijack); cld re-ran Dec 6 (444/1,464, 9,576, 2 hijacks) | Both are right for their dates — which is itself the lesson: **re-run `sase footprint` on publish day**, keep the caveats (the 3,732 denominator counts every option/key/config leaf; 11,135 unknown IDs mean zero = "not seen", not "proven unused"). |

## Consolidated verdict sheet

All 72 records, plus one new record.

★ = your nine pre-picks. Votes = anchor/fold/later/cut across cdx·cld·grk·mus·gem.
Set host notes and `section:` moves in the same `bob records update` command; sync once
at the end. "Torn" records default to Fold per the schema and are the checkpoint's
promotion dials.

### Anchors

14 anchors, plus 1 new record.

| Record | Votes | Triage note |
| --- | --- | --- |
| `sase_is_a_meta_harness` ★ | 5A | Omnigent footnote + one contrast sentence (your bolded text); Bitter-Lesson answer (what labs will absorb vs cross-provider swarms, rival alias pools, usage-window steering, vendor-neutral audit trails — your bolded list); adapter-tax honesty; Nadella quote folds here once captured. |
| `mayor_vs_cockpit` ★ | 4A 1F | Thesis beat. Generous, dated Gas Town contrast (where each draws the code/model line). Hosts `jobs_are_deterministic`, rewritten `optimal_experience…`, and one Rust-core sentence (the intro's ~717K Rust lines appear in no record). |
| `why_a_tui` ★ | 3A 1F 1L | Short. Move `section` → `tui`; add the buggiest-tab cost + Telegram/z-folding clauses; first demotion dial. |
| `agents_are_single_turn` | 5A | The album's most original idea. Hosts taxonomy diagram, fork (census proof), subagents, hijack's clean claim, gate-never-blocks. Cite Hua's boundary test if read. |
| `plan_mode_is_a_gate` | 5A | The hook readers know. Hosts the three gate-mechanics folds; use the "deeper primitive… Interrupts?" line; prefer cdx's menu example over algebra in the main text. |
| `glossary_and_decisions_memory_webs` | 5A | Best-evidenced claim: the Dec 6 wip-vs-waiting episode (swarm cited your own decision record; you cancelled `^waitng-status`) + 9,576 audited memory reads. Note memory is revisable via new decision records, not frozen (cdx). |
| `the_machine_is_the_bottleneck` | 4A 1F | Scarcity-triad sentence lives here; hosts workspaces, usage limits, shipped `%dispatch`. Give hardware/concurrency context for any threshold claim. |
| `research_swarms` ★ | 5A | Rewrite claim to be about swarms; merge the two ladders into one personal one; host `multi_provider_swarms` (narrowed) + `areas_of_responsibility`. Center a disagreement that changed a decision, not "five models agreed" (cdx). |
| `host_owned_completion` | 3A 1F 1L | Anchor **conditional on claim rewrite** (hack → asset). Hosts `finalizers` (the bridge, per your playbook), `commit_tags`, and the safety story (isolation + non-blocking gates + `sase_sudo` + stdin-JSON gate inputs + `sase config trust allow` + human-only global installs). |
| `sase_is_too_complex` ★ | 5A | The counterweight. Census: 824/3,732 surfaces used. Hosts `breadth_and_depth`, `delete_stuff` (new example), optionally the hijack gap. |
| `ai_slop` ★ | 3A 2F | Four categories into the claim; `fighting_slop` folds in with one caught example per tool. |
| `swes_only_build_factories_now` ★ | 4A 1C | Only with one honest counterargument; close's demotion dial. |
| `tree_shaker_not_a_jelly_maker` ★ | 4A 1F | Drop "never… individual use" (your note); the tone card. |
| `out_of_tokens` ★ | 4A 1F | Rewrite CTA without polls (your note): one answerable request with a real venue. |
| **NEW: worked example** (`how_i_use_sase`) | — | The **only new record this pass adds**: the project-cancel chain (stalled `sase_blog_drafts` → swarm → plan + decision record → two-provider epic → tagged commits → `bob projects cancel` retiring 35 stale tasks). Create it at `status: anchor`; it closes `^one-bob-e2e-feature`. |

### Folds

Host → in note; move `section:` where the host's differs.

| Record | Votes | Host / job |
| --- | --- | --- |
| `inspired_by_the_sase_paper` | 5F | Intro factory frame — hedged concept map + name disambiguation footnote. |
| `swes_build_the_software_factory` | 2A 3F | Intro frame; defines "software factory" in one sentence (cite Dan Shapiro's Five Levels so the close reads as your claim). |
| `what_came_before` | 5F | → `research_swarms`; personal ladder, not "standard stages"; link July's tmux story. |
| `breadth_and_depth` | 5F | → `sase_is_too_complex`; breadth-first as the cause of the surface area. |
| `recursive_sase_improvement` | 4F 1C | One-line aphorism in the factory/close beat; needs one outward-facing outcome or cut. |
| `agent_control_flow` | 1A 4F | **Macros beat host** (see [disagreements](#resolved-disagreements-between-the-reports)) — as host it's the section's one beat; fix spelling; present tense. |
| `alternations` | 3A 2F | → macros beat; only the vibe-evals angle is new (July covered the syntax); absorbs `evals`; fan-out cost caveat; first promotion dial. |
| `the_wait_directive` | 5F | → macros beat (your playbook's example); screenshot `20260616_115015.png`. |
| `model_alias_pools` | 5F | → `sase_is_a_meta_harness`; present tense; pools across rivals = the commoditization answer. |
| `layers_of_prompt_management` | 1A 3F 1L | → macros beat, one ladder sentence (145 stash restores); the deep dive is the prompt-widget draft post. |
| `auto_retry_agent_failure` | 4F 1L | → `sase_is_a_meta_harness`; Claude-outage screenshot as caption. |
| `agent_cli_installs_and_updates` | 3F 2L | → `sase_is_a_meta_harness`; one clause in the compact chore list (your playbook archetype). |
| `usage_limits_and_api_costs` | 4F 1L | → `the_machine_is_the_bottleneck`; "tokens cap the month" clause. |
| `memory` | 5F | → glossary beat; "AGENTS.md is a render target, not the source of truth" (Gloaguen et al. supports memory while implicating plain context files); the "every wrong way possible" joke, once. |
| `skills_should_be_procedural_memories` | 4F 1L | → glossary beat, 1–2 sentences; do **not** grow its `## Draft` (drafting in zettels is retired). |
| `turn_session_clan_tribe` | 1A 4F | → `agents_are_single_turn`; three terms, one diagram, footnote hood/tribe, fix `<` title, no "waves" noun. |
| `finalizers` | 5F | → `host_owned_completion` (the bridge from single-turn, per your playbook); the **host** picks the door. |
| `the_fork_macro` | 5F | → `agents_are_single_turn`; the album's most-used feature (444 human + 1,464 agent uses, 88/94 days); drop cross-user tail. |
| `subagents_are_not_enough` | 5F | → `agents_are_single_turn`; name the concrete limits (durable identity, visibility, cross-provider, waits beyond a turn). |
| `multi_provider_swarms` | 5F | → `research_swarms`; narrowed claim + the Neon-vs-Opus example your note asks for. |
| `agent_hijack` | 4F 1L | → `agents_are_single_turn` on the clean two-buttons claim (your annotation freed it from `delete_stuff`); census tension optional. |
| `a_gate_never_blocks_an_agent` | 5F | → `plan_mode_is_a_gate` (or single-turn); **staged-handoff wording required**. |
| `a_gate_is_an_or_of_ands` | 1A 2F 2L | → `plan_mode_is_a_gate`, one sentence of anatomy; keep the full algebra out of the main text. |
| `plan_gates_have_five_outcomes` | 4F 1L | → `plan_mode_is_a_gate`, inline example **after the approve/tale fix**. |
| `gate_answers_carry_inputs` | 3F 2L | → `plan_mode_is_a_gate` one clause — lead with stdin-JSON-never-argv (gem's find) — or Later. |
| `plans_that_scale` | 4F 1A | → `plan_mode_is_a_gate`; show one `decisions:` block; superiority claim dropped. |
| `audited_artifact_reads` | 5F | → glossary beat; 6,288 reads + four-plans screenshot; a logged read ≠ understanding (cdx). |
| `beads_and_birds` | split | → one-line opener of the plans fold (your playbook example), plainly rewritten, else cut. |
| `commit_tags` | 5F | → `host_owned_completion`; "SASE-authored"; the `55c2f49f` trailer block is the figure. |
| `every_command_is_a_record` | 2A 3F | → machine/host beat; narrowed; promotion dial with the receipts recount if verified. |
| `one_workspace_per_agent` | 5F | → `the_machine_is_the_bottleneck`; isolation vs infra cost; checkout isolation ≠ credential/process isolation (cdx). |
| `jobs_are_deterministic` | ~2A 3F | → `mayor_vs_cockpit`; settle the "jobs only create beads?" pre-blog task first. |
| `five_layers_of_yaml` | 2F 3L | One clause under the mayor/config mention or Later (config post); layer 4 = selected overlays, not just "this machine". |
| `areas_of_responsibility` | 5F | → `research_swarms` / worked example; 2–3 warm sentences; **confirm you want `+love`/`+body` printed publicly** (gem). |
| `types_of_tokens` | split | Fold into `research_swarms` **only if** it names what changes per type (model, effort, fan-out); else cut. |
| `fighting_slop` | 5F | → `ai_slop`; one caught example per tool, never a bare name list; mention bead triage (your note). |
| `delete_stuff` | 4F 1C | → `sase_is_too_complex` with the **corpus-before-mechanism example** (your annotation + bolded highlight); verify its numbers. |
| `evals` | 4F 1L | → macros/alternations beat: "vibe evals today; here's what a real eval would measure." |
| `remote_machines` | 4F 1L | Split: shipped `%dispatch` → `the_machine_is_the_bottleneck`; machines-as-a-pool → Later. |
| `optimal_experience_not_optimal_performance` | 2F 2C 1L | → `mayor_vs_cockpit` design principles, **rewritten as one named trade** (your bolded note overrides the Cut votes); fix typo. |

### Later

Park for the already-promised post series.

`the_prompt_composer` (prompt-widget post; salvage the LSP/`g<` notes), `bead_lifecycle`
and `repos_vs_directories` and `artifact_links` (beads/architecture posts — "immature,
but essential I think" is not a claim), `everything_is_a_plugin` (plugin-architecture
post July promised; move the Telegram clause to `why_a_tui`), `mentors` (census: zero
recorded uses in 98 days — don't feature a reviewer you haven't run),
`decks_cards_and_blocks` (TUI post; blocks-scope fix if ever quoted; its `z`-folding
note folds into `why_a_tui`), `goals` (5 uses ever), `bob_task_events` (a Bob post;
three claims in one card), `files_not_tracked_by_a_vcs` (explicit snapshots already
ship), `interfaces` (v2 question; the Managed-Agents note collides with the
meta-harness bet and your own Dec 5 work-log doubt), `memory_and_docs_are_the_same`
(unread citation; one closing question sentence at most).

### Cut

Kept on record.

`sase_is_many_abstractions` (5C), `implemented_before_the_codex_app` (~5C),
`monorepo_tools_are_trending` (4C 1L), `microsoft_ceo_…` (5C — capture the quote onto
the meta-harness record first or let it go), `agents_launch_agents` (contradicts your
published July post; the only live wish is policy-governed ungated spawning — one
clause elsewhere if needed), `agent_archive` (2C 3L — cross-user restore conflicts with
`decisions:agents-sync-publish-only`; lean Cut).

Tally: **14 anchors (+1 new), ~40 folds, ~11 Later, ~6 Cut** — inside the playbook's
band, ~4,800–5,400 words. Fold-load check (cdx: folds aren't free): `research_swarms`
and `agents_are_single_turn` carry five-plus folds each — move two of
`research_swarms`'s to the new worked-example anchor, and let dictation discard the
least useful folds rather than inserting all of them.

## Evidence shelf

Attach to hosts as notes, not new records.

- **Census box** ("SASE by its own census"): forks 444 human + 1,464 agent (88/94
  days); 9,576 memory reads; 6,288 artifact reads; 368 tool runs; 28 gate creates; 145
  stash restores; 2 human hijacks; 824/3,732 surfaces with any use. Re-run on publish
  day; keep the denominator and unknown-ID caveats. Replaces a dozen hedges.
- **Screenshots already owned:** `20260616_115015.png` → wait directive;
  `20260619_214831.png` → alternations; `20260824_141701.png` (agent reading four
  plans) → audited reads; the 2026-08-02 stash shots → prompt layers;
  `20260616_140429.png` (Claude outage) → auto-retry (already attached);
  `20260624_074728.png` → single-turn/finalizers; `20261206_095016.png` (wip-vs-waiting)
  → glossary beat (already attached).
- **Episodes:** project-cancel chain (worked example; lead-verified trailers + dry
  run); wip-vs-waiting decision challenge (memory beat); corpus-before-mechanism
  deletion arc (`delete_stuff`'s new example — verify counts);
  receipts-prove-before-they-skip recount (optional, verify).
- **Citations:** Hassan et al. arXiv:2509.06216 (v4; hedge until read — currently
  blocked on `^v1-draft`, which is circular; unblock or keep the concept map), Hua
  arXiv:2611.06946 (closest genre match; boundary test supports single-turn), Gloaguen
  et al. arXiv:2602.11988, Omnigent, GitHub Agent HQ, llm-council, Temporal docs (so
  durable execution reads as applied, not invented — cdx).

## Cautions worth keeping

Mostly from cdx.

- **A drained seed queue is not a publishable article.** "No seed/anchor/fold left" is
  an inventory check; the article still needs continuity and a useful ending — and it
  can also be "achieved" by cutting everything.
- **Don't let corrections become a new queue in front of prose.** A beat can be
  dictated with `[VERIFY: …]` markers; only claims whose truth determines the argument
  block dictation.
- **Deterministic coordination ≠ deterministic correctness.** One paragraph, attached
  to the worked example: schema-valid ≠ well-designed; a logged read ≠ understanding; a
  receipt ≠ coverage; a retry policy ≠ safe side effects; checkout isolation ≠
  credential isolation. It makes the thesis harder to dismiss, not weaker.
- **Evidence stopping rule.** Use what you already own; narrow wording rather than
  launching a benchmark to rescue a sentence the article doesn't need. An audit trail
  that made a wrong decision *explainable* is a different success from one that
  prevented it — say which happened.
- **Dictate, never paste.** The Dec 3–4 batch still carries the swarm register (16
  em-dashes); folds are where it leaks in — say those aloud too (cld).

[The evidence-timing diagram](#figure-evidence-timing) shows the two paths: claim-changing pre-blog tasks and argument-determining claims block dictation of their affected beats, while other gaps travel as `[VERIFY]` markers to pre-publish verification.

<div id="figure-evidence-timing">

```mermaid
---
title: "What must be resolved before dictating a beat?"
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 20
    wrappingWidth: 220
---
flowchart TD
  Q{{"`**Does truth determine the argument?**`"}}
  TASKS["`**Claim-changing tasks**<br/>Jobs, evals, security audit`"]
  FIX["`**Resolve the claim**<br/>Before its affected beat`"]
  DRAFT["`**Dictate the beat**<br/>Mark remaining gaps [VERIFY]`"]
  CHECK["`**Pre-publication checks**<br/>Recheck counts and quoted evidence`"]
  Q -->|Yes| FIX
  TASKS -->|Only their affected beats| FIX
  Q -->|No| DRAFT
  FIX -->|Once settled| DRAFT
  DRAFT -->|Before publication| CHECK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class Q,TASKS decision
  class FIX,DRAFT focus
  class CHECK outcome
```

_Either argument-critical uncertainty or a claim-changing task blocks its affected beat; other gaps can reach pre-publication checks as [VERIFY] markers._

</div>

## Ranked next steps

1. **Run `bob projects cancel sase_blog_drafts`** (dry run re-verified today: takes its
   35 open tasks). It closes the requirement on `bob#^fix-project-cancel`, kills the
   draft-era zombie blocking `^v1-draft`, and completes the worked example. Then point
   `^v1-draft`'s done-check at "no record is seed, anchor, or fold."
2. **Triage all 72 in one sitting, fixing claims in place.** Nine pre-picks first, then
   the four consensus additions, then sweep with the verdict sheet open; host note +
   `section:` move in one command; apply the
   [claim-rewrite punch list](#verified-claim-rewrites-to-make-during-triage) to every
   *surviving* record; `bob albums sync` once; read `tracks/status/anchor.md` top to
   bottom — if those ~15 claims don't hang together as an essay, adjust before any
   prose.
3. **Apply your own six annotation decisions** (polls-free CTA, delete_stuff's new
   example, the never-ready deletion, the three-term taxonomy diagram, the scarcity
   sentence, the optimal-experience rewrite/move) as dated notes on the surviving hosts
   so dictation never re-decides them.
4. **Create the worked-example anchor record** in `how_i_use_sase` (the only new record
   this pass adds); rehome `areas_of_responsibility` + `alternations`'s example there if
   `research_swarms` runs heavy; close `^one-bob-e2e-feature` and `^managed-agent-record`
   (the first is answered, the second you already doubt and `interfaces` covers it).
   Then freeze capture for real.
5. **Rewire the spine after verdicts, not before:** one-line thesis at the top,
   pedagogical `→` order under each host (taxonomy → single-turn → gates → fork →
   swarm; gates with `plan_mode` first), link or drop the six unlinked records, add the
   TUI heading and move `why_a_tui` to `section: tui`, dissolve zero-anchor headings
   (Agent CLIs, Artifacts, Config, Future Work), settle the July-post relationship in
   one sentence, and split the intro's "~4.2M lines" into test vs non-test.
6. **Settle the three claim-changing pre-blog tasks before dictating their beats:**
   "routine jobs should never launch agents" (changes `jobs_are_deterministic`),
   "create eval framework" (changes the evals fold), and the security audit (affects
   the safety story). Don't let the other pre-blog tasks gate the post.
7. **Dictate in energy order** — Not-ready or the close first (the census and deletion
   material is freshest), one four-part beat per sitting (pain → SASE's answer → one
   episode → one trade-off), [`[VERIFY]` markers instead of stalls](#cautions-worth-keeping), cards flipped to
   `placed` on the way out, whole-read checkpoint after ~4 sittings with the
   [promotion/demotion dials above](#consolidated-verdict-sheet).
8. **Pre-publish verification lane:** re-run the [census](#evidence-shelf) and commit/LOC counts at the
   publish SHA; read or keep hedging the Hassan paper (unblock it from `^v1-draft`);
   capture the Nadella quote or drop that fold; verify the corpus-before-mechanism and
   receipts numbers if quoted; sweep the copy-edit list; end with one answerable
   request at a venue that actually exists.

## Inputs and provenance

Consolidated 2026-12-06 by the lead researcher from five independent reports bundled
beside this file (`__cdx`, `__cld`, `__grk`, `__mus`, `__gem`; grk's figure files travel
with its report under their original `sase_blog_zettel_seed_triage__grk.*` names), plus
the lead's own verification pass. One input the five researchers did not have: **Bryan's
own 2026-12-06 highlight annotations** on the Dec 4 claims review and the anchor/fold
playbook (`~/bob/lib/chat/sase_blog_zettel_claims_review.md`,
`~/bob/lib/chat/sase_blog_anchor_fold_playbook.md` — the two "sidecar" files three
researchers reported missing actually live in the vault library and as SASE-project
artifacts). Those annotations settle several swarm disagreements outright; see
[the annotations section](#your-own-dec-6-annotations-already-settle-six-disputes).

- **Five swarm reports**, read via audited artifact reads and moved beside this file:
  cdx (control boundaries, CLI-help verification, editorial cautions), cld (July-post
  overlap, fresh census, worked example, verdict sheet), grk (playbook application,
  spine/track wiring, prior-art and library checks, sittings figure), mus (claim-contract
  audit, duplicate clusters, voice patterns), gem (live codebase fact-checks of the
  Dec 4–6 records, album mechanics, 72-record blueprint).
- **Lead verification (2026-12-06):** all 72 records + album schema + 27 notes read from
  the vault; Bryan's Dec 6 highlight annotations on the claims review and playbook
  (`~/bob/lib/chat/`); the nine pre-picks confirmed at `sase_blog#^highlight-records`;
  `55c2f49f` trailers confirmed in the bob-cli checkout;
  `bob projects cancel sase_blog_drafts --dry-run` re-run (35 tasks); spine state
  confirmed (66/72 linked, no thesis line, TODO footnotes); `^managed-agent-record` and
  `^one-bob-e2e-feature` task states confirmed; bob-cli glossary strands on albums,
  records, tracks, and subtracks read via audited memory reads.
- Where researchers disagreed on facts, the fresher or independently-duplicated
  measurement won and is labeled; nothing below relies on a single unverified count
  except where marked "verify before quoting."
