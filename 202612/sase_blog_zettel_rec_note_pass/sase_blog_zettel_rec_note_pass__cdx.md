# Status recommendations in SASE blog zettel Notes

Independent research by **cdx**, 2026-12-07. This report evaluates implementation; it does not change the vault. No other report or researcher from this swarm was consulted. The user-specified consolidated triage is shared input, including its summaries of an earlier swarm.

**Recommendation.** Add one short, dated **advisory** bullet to each current record through Bob’s existing record writer. Prepare the recommendations together in a reviewable inventory so their hosts, evidence, and coverage can be checked; then apply them with one writer and duplicate detection. Keep actual status changes as Bryan’s editorial decisions. This is a bounded content operation, not a reason to build a recommendation subsystem.

**What I verified.**

| Input | Finding and implication |
| --- | --- |
| Live album, `bob records show sase_blog_zettel -f json` | **73 records, all `seed`**, with `dated_notes: true`; required fields are `status`, `claim`, and `section`. The six statuses are Seed, Anchor, Fold, Placed, Later, Cut. |
| `bob records check sase_blog_zettel -f json` | 73 records; **zero errors and zero warnings**. Preserve that baseline. |
| [Supplied consolidated triage](sase_blog_zettel_anchor_fold_triage/sase_blog_zettel_anchor_fold_triage.md) | Covers 72 existing records: 14 Anchor table entries, 40 Fold entries, **12** named Later records, 6 Cut records. Its “~11 Later” is approximate. It also proposes a new worked-example record. Do not use its totals as a hard-coded target list. |
| Live inventory and Notes, via `bob query` | The extra record is `the_auto_directive`, created after the triage. Existing personal observations occur in 28 records; preserve them. |
| Bryan’s annotations on `ref/chat/sase_blog_zettel_anchor_fold_triage`, via `bob ref show … -c` | Newer comments request **all Future Work records become Fold**, prefer **tracks/subtracks epics** for the new worked example, ask for section-group tasks, and ask what “host note” and “cross-section section” mean. These are material updates to the older report. |
| `bob prose outline sase_blog_contents -f json` | The current spine is about 593 words, with headings including macros, gates, memory, and Future Work; it has no TUI heading yet. Describe proposed placement honestly instead of linking to a heading that does not exist. |
| CLI/source checks | Existing `--note` supports note-only updates and automatic minute stamps. It blindly appends duplicates. The JSON envelope supports field operations only; its fingerprint excludes body text. Details below. |

The implementation references below were inspected at bob-cli commit `532d660633bed46e089d1bec68f618d12814078d`; the installed command reported `bob 0.7.0`. Live observations are a Dec 7 snapshot, not permanent counts. Dataview emitted ambiguous-link warnings elsewhere in the vault; the selected record paths were unambiguous and the dedicated record checker was clean.

**Is this a good idea?**

Yes: advice belongs at the point where Bryan decides a record’s fate. It also fits the existing schema unusually well: Fold already means one to three sentences in an Anchor’s passage, with that host named in a dated note. A linked rationale is more useful than a bare “Fold” verdict and avoids repeatedly reopening the large research report.

The main cost is another layer of text in front of writing. Even 35–60 words across 73 records adds roughly **2,555–4,380 words**, before links and labels. Bob includes nonempty record Notes in generated tracks, and parent tracks assemble descendant material. Those recommendations can therefore occupy much of a reading or dictation view. Future `#hide` support may improve that experience, but it should not be required to make this pass useful. Nor should we assume that hiding in Obsidian will automatically hide content in stored tracks or exported PDFs. [Record projection contract](https://github.com/bobs-org/bob-cli/blob/532d660633bed46e089d1bec68f618d12814078d/docs/records.md#album-tracks).

There is also a risk of turning recommendations into obligations. An Anchor earns space because the essay needs its argument; a Fold competes for space inside that argument. Neither deserves publication merely because an agent filled in a form. Keep the original triage’s stopping rule: narrow a sentence instead of commissioning another investigation to rescue it. Prefer one useful example over a census of every mechanism.

I would avoid building permanent recommendation fields, automatic refresh jobs, or an accept/reject interface now. They add maintenance and another review queue before demonstrating that these 73 short notes help Bryan write.

**Changes I recommend to the requirements — explicitly.**

1. **Recommend a disposition, not necessarily a change.** Permit “keep Anchor,” “keep Later,” or a conditional recommendation when the live status or claim warrants it. Do not invent a transition for every record. In this snapshot all 73 are Seed, so the initial pass mostly recommends changes.
2. **Do not apply status, claim, section, title, or spine edits in the annotation pass.** Recommend those edits in the bullet. The older triage advised applying several together, but this request is for advice that helps Bryan decide. Acceptance is a later operation.
3. **Use newer author decisions before older agent advice.** The all-Future-Work-as-Fold annotation and tracks/subtracks worked example override the baseline where they conflict. Record the deviation and reason. An annotation is evidence of editorial intent, not authorization for this research turn to execute its task.
4. **Require one ultimate Anchor for each Fold.** A “host” is simply **the record whose article passage will contain this material**. Name that record with a link, then say where inside its passage the Fold belongs. If that means changing `section`, say “when accepted, move section from X to Y to match the host.” Never merely say “fold into the macros section.”
5. **Allow an explicit evidence gap.** Every bullet needs a useful, resolving evidence link, but that link may support an editorial judgment rather than prove the record’s factual claim. Label unverified factual assertions; never turn a citation to the research report into proof of an implementation claim.
6. **Set a budget and a finish line.** Target 35–60 words, normally two sentences, with a soft ceiling of 90 when an important condition needs room. Once every current record has a useful recommendation and the graph is coherent, move to drafting. The length budget is a usability target, not a reason to omit a material caveat.
7. **Keep `#hide` optional and future-facing.** Do not add it by default, build its support, or encode status in it. Use an ordinary first-level bullet that can later receive the tag without restructuring. Its later display contract is outside this task.

These changes preserve the requested status, rationale, evidence, and placement while preventing automatic editorial decisions and unnecessary infrastructure.

**Resolve the baseline’s ambiguities before generating prose.**

The prior report is strong editorial guidance, but not a machine-ready mapping. Normalize it rather than copying cells verbatim:

| Issue | Recommended resolution |
| --- | --- |
| `agent_control_flow` is in the Fold table but is also the named host of the macros beat | Recommend **Anchor**, conditional on rewriting its claim in present tense. This is an explicit deviation that makes the report’s intended host usable. It brings the existing Anchor set to 15 before any new worked example. Do not also promote `alternations` by default. |
| Fold chains: `evals` → `alternations`; `beads_and_birds` → `plans_that_scale` | Store the ultimate Anchor: `agent_control_flow` and `plan_mode_is_a_gate`, respectively. Preserve local order in prose: evals after the alternations example; beads as the opener to the plans explanation. No Fold-to-Fold ownership chain is needed. |
| Ambiguous alternatives: gates “or single-turn”; commands “machine/host” | Pick one host for this pass. My defaults: `a_gate_never_blocks_an_agent` → `plan_mode_is_a_gate`; `every_command_is_a_record` → `host_owned_completion`, because completion evidence is its clearest job. A secondary thematic connection is not another host. |
| Intro folds have only “intro frame” as their destination | Use `sase_is_a_meta_harness` as the owning Anchor and place the definition/inspiration in its opening bridge. Distinguish this proposed prose position from today’s album section. Avoid creating an extra Anchor merely to fill a heading. |
| `host_owned_completion` is an Anchor only after a claim rewrite | Keep the condition visible: explain what the agent proposes, what the host validates, and what the host performs. If it ultimately becomes Fold, reroute its dependent folds to `agents_are_single_turn` before accepting the map. |
| `remote_machines` mixes shipped dispatch and a future machine pool | Recommend Fold into `the_machine_is_the_bottleneck`: use dispatch as the current example; identify pooling as a future limit. One record can contribute a narrower sentence without creating another record. |
| The older worked-example choice is project cancellation | Bryan now prefers the tracks/subtracks epics. Recommend that example in the inventory, subject to checking its outcome and evidence. Creating its new record is outside “annotate every existing record”; do not link to a guessed missing filename. |
| `the_auto_directive` is absent from the baseline | Recommend **Fold into `plan_mode_is_a_gate`**, after who answers a checkpoint. Use the current autonomy boundary, not the dropped October roadmap’s aspirations. |

For the new `%auto` card, the linked Dec 7 status report says host checkpoints are the scope, questions still wait, and the proposed named-profile work never started. I independently ran `sase autonomy explain -p "%auto"` and `sase autonomy explain -p "%auto:off"`: Standard auto-approves tales and launches epics while questions wait; Manual waits for all three. Both outputs explicitly say the agent’s shell is not restricted. That gives this Fold a concrete job: explain **who answers a gate**, without implying sandboxing. The October policy reference is marked dropped; the Dec 7 status reference is queued. I read its saved source and used the direct CLI check, not the title alone.

**Handle the ten Future Work records as a coherent group.**

Bryan’s newer “Mark all future records as Fold” annotation changes seven of the baseline’s Later/Cut recommendations. My adjustment is to honor Fold as the preferred disposition, while making each contribution small and explicit. It does **not** imply ten roadmap paragraphs or a mandatory Future Work beat. These are proposed placements, not claims that their evidence is already complete:

| Future Work record | Host Anchor | Contribution and qualification |
| --- | --- | --- |
| `agent_archive` | `agents_are_single_turn` | One sentence distinguishing durable local session history from cross-user restoration; do not present rejected federation as shipped. |
| `agents_launch_agents` | `agents_are_single_turn` | Distinguish existing approved launching from the desired policy-controlled delegation. Correct the future-tense premise first. |
| `bob_task_events` | `research_swarms` | One concrete way Bob might feed work into the workflow; label it as proposed and choose one of the card’s claims. |
| `delete_stuff` | `sase_is_too_complex` | One deletion episode, using the baseline’s corpus-before-mechanism example; verify any quoted counts. |
| `evals` | `agent_control_flow` | After alternations, explain one thing a real evaluation would measure. |
| `files_not_tracked_by_a_vcs` | `host_owned_completion` | Contrast existing explicit snapshots with the remaining file-lifecycle/access-control question. |
| `goals` | `research_swarms` | A brief bounded-work aspiration or example, with actual usage checked before making it representative. |
| `interfaces` | `sase_is_a_meta_harness` | Name the adapter-design debt as a cost of the architectural bet; keep alternatives tentative. |
| `memory_and_docs_are_the_same` | `glossary_and_decisions_memory_webs` | A closing question about overlap; do not claim research proves identity between memory and documentation. |
| `remote_machines` | `the_machine_is_the_bottleneck` | Shipped dispatch example followed by the unmet pooling ambition. |

This adds load especially to single-turn, swarms, and completion. Assess each host’s **whole** passage after aggregation; Fold means eligibility for one to three sentences, not a guarantee of space. If a card cannot supply even one useful sentence, explicitly flag the tension with the all-Fold preference rather than manufacturing an argument or silently changing it to Later.

**The note format.**

Use one ordinary bullet under `## Notes`, appended after existing observations:

```markdown
- *YYYY-MM-DD HH:MM* — **Agent recommendation: Fold** into [[sase_blog_zettel/host_stem|Host title]], after <specific part of the passage>. <Why it belongs there; necessary correction or qualification>. Evidence: [[verified/source|short descriptive label]]. ^sbz-rec-v1
```

Let Bob write the actual local minute stamp. The block ID identifies this advisory pass within that record; it does not encode the proposed status or date. A common ID is valid across distinct files because the file path scopes the link. Obsidian supports linking to a particular list item using a block ID, with letters, digits, and hyphens allowed. [Obsidian internal-link documentation](https://obsidian.md/help/links).

Use a visible “Agent recommendation” label rather than anonymous advice. Detailed provenance—source report, snapshot date, author/model if useful, and generation pass—belongs in the saved inventory, not repeated in every bullet. Avoid nested bullets, task checkboxes, inline `status::` fields, and special callouts. These are observations, not another task queue or schema.

Illustrative content, **not applied**; Bob would add the date and each note would end with the marker:

- **Anchor — `glossary_and_decisions_memory_webs`:** “Agent recommendation: Anchor in Memory. Use the decision-memory challenge as the concrete episode showing why memory changes an engineering decision; fold AGENTS.md and procedural skills around it. Evidence: [[img/20261206_095016.png|decision challenge]]. Explain that decisions can be superseded, and avoid treating read counts as proof of understanding.”
- **Fold — `a_gate_never_blocks_an_agent`:** “Agent recommendation: Fold into [[sase_blog_zettel/plan_mode_is_a_gate|Plan Mode is a Gate]], after the checkpoint example. Explain the host-owned wait in one sentence; revise ‘creating a gate ends the turn’ to staging a handoff and then finishing the turn. Evidence: [[ref/chat/sase_blog_zettel_anchor_fold_triage|triage’s verified wording correction]].”
- **Later — `the_prompt_composer`:** “Agent recommendation: Later for the prompt-widget post. This interface tour would interrupt the macros argument; keep its LSP and placeholder observations for that follow-up, with no dedicated passage in this post. Evidence: [[ref/chat/sase_blog_zettel_anchor_fold_triage|triage’s July-overlap assessment]].”
- **Cut — `sase_is_many_abstractions`:** “Agent recommendation: Cut from this post; retain the record. This introduces a list rather than an argument, and [[sase_blog_zettel/sase_is_a_meta_harness|Meta-Harness]] already supplies the organizing explanation. No standalone passage is needed. Evidence: [[ref/chat/sase_blog_zettel_anchor_fold_triage|triage’s consensus cut]].”
- **New Fold — `the_auto_directive`:** “Agent recommendation: Fold into [[sase_blog_zettel/plan_mode_is_a_gate|Plan Mode is a Gate]], after who answers checkpoints. Use it to distinguish automatic plan approval from shell permissions: questions still wait and the shell is not restricted. Evidence: [[ref/chat/auto_directive_status|Dec 7 status check]]. On acceptance, move section from macros to gate.”

The examples use a verified existing reference-note path. Do **not** append research-report heading fragments to that path without checking them: the vault reference note contains annotations, while the full report is its saved source/PDF. An ordinary link to the reference is valid; a guessed link to `#Consolidated verdict sheet` there may not be.

**Evidence should support the sentence next to it.**

Use two distinct concepts in the inventory:

- **Editorial basis:** Bryan’s annotation, the consolidated triage, overlap with a host’s claim, or a word-budget decision. A link to the supplied triage is sufficient for “this deserves no independent beat.”
- **Factual support:** a source record, actual screenshot, commit permalink, live command result, documentation, or a primary paper passage. “All five researchers recommended it” is not proof that the mechanism works as described.

Normally show one strong link in a note; use two if editorial basis and factual support both matter. Link to an observed vault path or a durable URL, not an ephemeral workspace, guessed screenshot, unresolved `research:` pseudo-URL, or generated track that may move when a choice is reparented. Preserve the canonical artifact reference in the inventory for audited agent reads. If factual support is not yet checked, say “verify before quoting” and link to the source of that requirement. Do not populate notes with stale census numbers simply because the baseline contains them.

**Implementation choices.**

| Approach | Assessment |
| --- | --- |
| Existing `bob records update --note` plus a small one-time inventory/driver | **Recommended.** Uses the existing writer and timestamp format; adds no schema or UI. Requires explicit duplicate checks and honest handling of partial progress. |
| One bulk `bob capture` draft | Existing batch planning is attractive, but a capture document interprets grammar. Research text discusses `%auto`, `%wait`, routes, and other special syntax. It adds escaping/parser concerns that the direct note argument avoids. Consider only after fixture-testing exact literal preservation. |
| New `recommended_status` / `recommended_host` fields | Useful only if sorting/filtering by recommendations becomes a recurring need. Today these duplicate advice, invite stale state, and require schema authoring and description maintenance. |
| A generated review overlay or custom recommendation UI | Could avoid text in tracks, but adds a projection, refresh, and navigation contract before testing whether the content is valuable. |
| Automatic repeated append or regeneration | Reject for this pass: it creates duplicate history or risks replacing Bryan’s edits. |

Governing decisions: `decisions:album-fields-carry-descriptions`, `decisions:album-subtracks-nest-by-choice-parent`, and `decisions:album-tracks-are-stored-projections`. In particular, `bob albums sync` remains the only writer of generated tracks. This research proposes no memory changes or new CLI options.

**A concrete bounded execution procedure.**

1. **Snapshot membership and current inputs.** Enumerate current `type: [[record]]` members with the album parent, excluding `tracks/`. Read each claim and existing Notes, plus album definitions and relevant author annotations. Record the exact path, current status/section, semantic fingerprint, and a full-input digest that covers the body. The expected set is discovered at execution time; 73 is only today’s count.
2. **Create one reviewable inventory.** Each row carries record path, recommended status, ultimate host or null, proposed section, local placement, reason, evidence target(s), conditions, basis/deviation, and final bullet text. A structured JSON/JSONL inventory can render a compact Markdown preview. Preserve it as a dated generation/audit artifact; it is not a second editable source of editorial truth.
3. **Validate the whole set.** Every target appears once; status values are valid; every Fold reaches exactly one proposed Anchor; no host is missing, Cut/Later, self-referential, or part of a cycle. If a host is conditional, its dependents share that condition. Check actual link targets, nonempty rationale and placement, length, and the newer Future Work preference. Do not count a proposed new worked-example record as an existing target.
4. **Preview with the existing command.** For each row, pass the note as an argv element, not shell-interpolated text:

   ```text
   bob records update sase_blog_zettel STEM --note TEXT --dry-run --format json
   ```

   Compare the planned Markdown against the snapshot. Permit only the added Notes section/bullet in the record. Bob may independently propose repairing a stale album index; expose that side effect instead of silently treating it as part of the annotation. For a product implementation, use existing record/update fixtures to check preservation and link/tag literals before applying.
5. **Apply once, with one writer.** Re-read the record immediately before its write. If the `^sbz-rec-v1` marker is absent and the input still matches, append through the same command without `--dry-run`. If the marker and matching text exist, skip. If the marker exists with different text, or the underlying claim/Notes changed, stop that row and report a conflict. Never append a second version automatically and never replace a human-edited bullet. Record success after re-reading the actual result, so a crash after writing but before logging is recoverable.
6. **Verify coverage and preservation.** Require exactly one expected marker per target, no changed status/claim/section/identity or existing prose, and resolving hosts/evidence. Re-run `bob records check sase_blog_zettel -f json`. Report applied/skipped/conflicted/missing counts and any membership change since the snapshot; unresolved rows mean the pass is incomplete. Do not start an unbounded loop chasing new captures.
7. **Refresh projections and inspect the experience.** Preview `bob albums sync -d` before a real refresh, because sync repairs more than this album. Let Bob regenerate owned tracks; never edit them directly. Inspect a sparse record, a note-rich record, and a heavily populated parent track. Make sure the added advice is usable before repeating this pattern elsewhere.

This procedure deliberately permits partial progress with a clear ledger; 73 separate update commands are not one transaction. An exact rerun is safe under the **single-writer, no-concurrent-input-change assumption**, not a claim of distributed exactly-once execution. To undo, remove only this pass’s unchanged marked bullets using the saved postimages; preserve later human edits and do not restore entire stale files.

**Verified API limits, rather than assumed safeguards.**

A live dry run on `a_gate_never_blocks_an_agent` produced the requested dated bullet, with `changed: []`, no walk edits, and no album-index edit; the original Seed status, claim, section, and navigation remained intact. A second dry run adding the `%auto` record’s existing note produced **two identical note bodies**. The writer offers no semantic note deduplication. [Append implementation](https://github.com/bobs-org/bob-cli/blob/532d660633bed46e089d1bec68f618d12814078d/src/native/records/render.rs#L1343).

`bob records update -i` accepts only `field.set` and `field.unset`; it conflicts with `--note`. The record fingerprint hashes parsed frontmatter plus schema and deliberately ignores body bytes. Therefore it cannot protect an agent recommendation against a changed author note. The normal writer guards the full preimage it reads during its own call, but it does not accept the earlier recommendation snapshot’s digest. There remains a read-to-invoke gap in the one-time driver. [Protocol](https://github.com/bobs-org/bob-cli/blob/532d660633bed46e089d1bec68f618d12814078d/src/native/records/protocol.rs#L113), [record fingerprint contract](https://github.com/bobs-org/bob-cli/blob/532d660633bed46e089d1bec68f618d12814078d/docs/records.md#reading-one-record), [staged writer](https://github.com/bobs-org/bob-cli/blob/532d660633bed46e089d1bec68f618d12814078d/src/native/capture/commit.rs#L253).

If this becomes unattended, frequent, or concurrent, that limitation justifies a separate generic guarded note operation: stable note identity, expected body digest, identical-existing-as-no-op, edited-existing-as-conflict, and a bulk preview/result contract. That is a possible later extension, **not a capability of today’s envelope and not necessary to start this supervised content pass**.

**Sources and limits.**

- Shared baseline: audited `sase artifact read research:202612/sase_blog_zettel_anchor_fold_triage/sase_blog_zettel_anchor_fold_triage.md`; [pinned source](https://github.com/bobs-org/bob-cli--research/blob/7be762bee253b02d919ea8bffc6740a8e84ed1e2/202612/sase_blog_zettel_anchor_fold_triage/sase_blog_zettel_anchor_fold_triage.md).
- Author updates: `bob ref show ref/chat/sase_blog_zettel_anchor_fold_triage -c -f markdown`; notably the `mark-future-records` and `tracks-subtracks` tasks. I did not execute or create those tasks.
- Live content: album schema and record checker; path/status/section inventory and Notes via read-only `bob query`; `bob prose outline sase_blog_contents -f json`. Future execution must recheck this live state.
- `%auto`: `bob ref show` for both linked references, saved source from `bob ref code ref/chat/auto_directive_status --source`, and the two independent `sase autonomy explain` calls. Broader metrics in that report were not re-counted here.
- Mechanics: local `docs/records.md`, `src/native/records/{cli,render,protocol,fingerprint}.rs`, and `src/native/capture/commit.rs`; two live **dry runs only**. No UI rendering or real vault-write trial was performed.
- External format check: [Obsidian internal links](https://obsidian.md/help/links) and [tags](https://obsidian.md/help/tags). Core tags organize notes; these docs do not promise Bob-specific `#hide` behavior.

The source triage’s technical corrections are editorial inputs here, not a fresh audit of all SASE claims. This report researches how to produce reliable recommendations; it does not pretend to contain 73 final, independently fact-checked recommendation bullets.

**Recommended solution.**

Proceed with **one concise dated advisory bullet per current record**, plus one frozen inventory used for generation, coverage, and recovery. Use the supplied triage as the default, Bryan’s newer annotations as overrides, and current record content as the final input. Resolve the macros-host contradiction, flatten Fold chains to real Anchors, include the new `%auto` card, and give every record a concrete place—or an explicit reason it has no place—in the post. Apply through the existing record writer with a stable marker and a single executor; leave statuses unchanged, add no schema fields, and do not wait for `#hide`. Then use the notes to make editorial decisions and start writing, rather than maintaining a new recommendation system.
