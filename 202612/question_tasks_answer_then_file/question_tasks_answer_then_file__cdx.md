# Question tasks • answer once, file on Done

Independent design study for `bob-cli-13r` · cdx · 22 December 2026

**Build this for questions worth finding again.** A task is a reminder to find out. Its answer belongs beside the work while Bryan checks it. The record is what Bryan wants to find six months later. An agent can propose an answer while Bryan decides what to publish. Make the human's familiar Done gesture the moment those two views come together.

The highest-value path is short. Type `#q` in Capture, ask a question, and move on. When an answer comes back, press Ctrl+Enter, read it, pick a topic, and file. No second title, no slug, no repeated answer, no choice of album. If it was a passing curiosity, an ordinary task still works.

## What I verified

I inspected the current sources and used read-only `bob query` for vault facts. I ran the installed `bob 0.10.0+174.gd2e9eba` against disposable, isolated fixtures with their own home, settings, clock and note tree. Each experiment with a write-capable Bob command used dry run. The interfaces below are proposals unless identified as existing. I did not change the vault, configuration, code, memory or bead, or run a live UI or agent dispatch.

**The album already exists.** A query for the root-level `question.md` returned a root album with `dated_notes: true`. Its required `ask` is a standalone question. Its optional `answer` is the current best brief answer. Required `topic` is a single choice with `always_sets: [area]`. Required `area` is a live area link. I saw one topic, `paperclip`, mapping to `[[dev]]`, and one file directly under `question/` with no answer. That is a useful counterexample to making every record require an answer. Preserve direct capture of open questions and every existing record. Do not silently adopt a similarly titled record.

**The type is missing from configuration.** The chezmoi source has nine configured types, no QUESTION or other Q prefix, and no claimed `q` accelerator. The eight named colors are already in use. A raw task-text query detected a literal `#QUESTION` on `bob.md` line 45 and no canonical `[type:: QUESTION]` there. A feature request mentioning the syntax must never trigger this feature. This text check cannot resolve inherited types.

### Experiments that changed the design

Synthetic input used `dev.md` with a live area, `^stable-id`, and a root `question` album with `tools → [[dev]]`. The archive test moved a dated, completed `^old-id` in preview. Each row below reports current behavior.

| Probe | Observation | Design consequence |
|---|---|---|
| Capture `#QUESTION Which ID is stable? @dev` | Missing catalog entry gave `type_not_configured`. With `QUESTION: auto` it wrote `[type:: QUESTION]` in preview, without a block ID. | Enable in configuration last. Ensure an ID before linking. |
| Complete `#q` at byte 2 with QUESTION configured | `capture-complete` offered automatic `#question ` expansion. Raw `bob capture` with just `#q` as type refused. | Use the existing picker. Document the full CLI spelling. |
| Set the area's default to QUESTION | Explicit and unmarked captures produced identical task lines with no type field. | Use Bob's effective type resolver. A regex loses valid questions. |
| Preview `!dev:stable-id` | Planned `completed` with no answer and no topic. Extra text or a child bullet on that item refused. | Add a real precondition and a separate structured submission. Keep the whole-item grammar. |
| File a note via `@dev+stable-id#answer` | Created the bold `Answer` drawer, key `ANSWER`, and a stamped agent note. A test answer ending in `%s #fix` acquired a scheduled field. | Reuse the note shape. Never splice answers into capture language. |
| Dry-run a single three-item draft containing that drawer note, the close, and `@question/` creation | Returned `sub_bullet`, `task_complete` and `record_note` together. The planner even allowed different text in the bullet and record. | Reuse the batch machinery and feed both destinations from one accepted value. |
| `capture-complete -F topic` on a record draft, then `records new` | Candidates supplied labels, descriptions and `rule_effects`. Choosing `tools` filled `area`. Omitting `answer` also succeeded. | Reuse choice data and require an answer at task completion only. |
| Preview `choice.add` with `description: null` | Without a rule, `album_rule_incomplete`. Adding `rules.set.area: "[[dev]]"` succeeded. | Creating a topic is a schema edit with an area decision. |
| Preview `task archive -n -t 1 -f json` with the same aliased backlink in two separate fixtures | Body bullet in `question/old.md` produced one link repair in that file. A YAML-only link produced zero. | Put the return link in the record body. |

The three-item experiment is a useful integration test scaffold. As an implementation it would make every caller escape arbitrary text correctly, know the final filename up front, and remember every required write. A watcher that runs after the checkbox changes would also lose cancellation, stale-input protection and the ability to stop an invalid close.

## Product decisions and adjustments to the brief

1. **Use a real Bob type.** Add `QUESTION: auto` to `types:` with no forced lead word. The user should be free to start with “Why”, “Which” or a quotation. Resolve an open task's effective type immediately before its Done transition, using the staged residence, roots, task fields and defaults. Match the normalized QUESTION key. A trailing question mark, literal hash tag, `[?]` Blocked checkbox, album name, drawer or SASE bead type carries no such meaning. Honor legacy type syntax. Refuse conflicting type fields with a repair hint.
2. **Make the trade-off explicit.** A Bob task has one work type. Choosing QUESTION changes ledger placement, statistics and potentially the clock rule. It cannot simultaneously be READ. Naming a linked Pomodoro can retype its tasks, and a move can change inheritance. Surface “Will start/stop asking for an answer” before such changes, preserve existing answer history and links, and require deliberate resolution if a bound request or previously filed pair would be orphaned. Keep global and broad area defaults unchanged. If real use frequently needs “a question while reading”, choose an orthogonal `%o:question` trait in a subsequent design decision. Two independent triggers now would create conflicting authority.
3. **“Closed” means newly Done.** Cancel, merge retirement, Drop, park, snooze, unlink and deleting a task do not assert knowledge. Keep their history without manufacturing a record. A prior Done retried creates nothing. Reopen retains the pair. Recompletion reviews and reuses that record, with explicit confirmation of edits. A genuinely new investigation gets a new task.
4. **Separate answer from acceptance.** An agent proposes a signed bullet while the Bob task stays open. A verified proposal is required for successful completion of the corresponding new question bead. Bryan can use, revise or replace it, then choose a topic. No AI-driven schema edits, acceptance or publication. The feature should equally support a human with no agent.
5. **One concise answer, optional supporting material.** Use a nonblank, single logical line that wraps visually. Long findings and evidence belong in supporting notes or the linked agent result. Never truncate silently. A pasted paragraph can be folded to a single line with a visible preview or sent back for editing. Obsidian treats text properties as single lines and leaves Markdown formatting unrendered. [Obsidian Properties](https://obsidian.md/help/properties)

### Proposed glossary wording

> **Question Task** · A Bob task whose effective [[task-type]] is `QUESTION`. An answer bullet is a [[note-bullet]] in its Answer [[task-drawer]]. A person or agent can propose an answer while the task stays open. Marking it Done confirms an answer and a topic, files one [[record-note]] in the `question` [[album-note]], and links the two in both directions. Cancellation files nothing. The [[capture-panel]] spelling is `#QUESTION`.

The future plan can cover the single `glossary:question-task` strand with the explicitly requested memory decision, then regenerate through SASE. The bullet stays a note in the existing drawer zone. No new classifier role, timeline log, text sigil, checklist state or global reservation of the word “Answer” is needed.

## What it should feel like

Keep the question in place as the headline. Use one card in the current surface. The following example uses the synthetic topic from the probes.

```text
  QUESTION     Dev  /  Tools project

  Which ID should the backlink use?

  Answer                                      Proposed by atlas
  ┌────────────────────────────────────────────────────────────┐
  │ Use the task's block ID with its note path.                │
  └────────────────────────────────────────────────────────────┘

  Topic      too│
             ▸ Tools                                  dev
               Developer tools
             + Create “too”…

  Esc  Back                    ↵  Choose topic       [Save & close]
```

Keep **Save & close** disabled until the answer and topic are valid. The headline comes from the cleaned task description, with an unobtrusive **Edit question** affordance for shorthand such as “Does that work?”. Show the home as context without copying it into the answer. Seed both `title` and `ask` with the confirmed question. Leave the original task title alone. Do not require punctuation or run a writing assistant.

- **Enter from familiar places.** Ctrl+Enter on the row or its Task Link in desktop Obsidian, Return on a whole-item `!note:id` in Mac Capture, and **Accept & close** on the Agent Card all enter the same review. An unanswered row focuses Answer. A single verified current proposal is visible in full and editable, with focus on Topic. Several unbound drafts require choosing one. Never choose the last line by position alone. A draft without a filing link carries no acceptance state.
- **Make selection deliberate.** Rank live choices from the task area first, followed by the rest in album order. Show the derived area on the right and the selected description below. Arrows or Ctrl+N/P move, Return chooses the highlighted row, and Tab advances. Highlighting never commits. Even a sole choice needs confirmation. A second Return on the focused action files, or continues to an existing prompt. Omit redundant confirmation sheets.
- **Create in place.** A distinct last row expands to a label, an area picker and an optional description. Show the effect as “Builds → dev · Adds a topic to Questions”. Suggest the task's resolved area when eligible, and require confirmation. No default for an unknown or inbox area. Send explicit null for a skipped description. Never create on blur, typo, cancellation or mere selection. Derive the key in Bob. Show exact or near matches before permitting a duplicate.
- **Preserve the surrounding gesture.** Keep Mac's editor, draft, caret and open-after-capture intent. Use its auxiliary region and fixed footer. In Obsidian restore focus to the original row on cancel. Esc backs out one layer, as do Ctrl+[ and `q` outside text controls. Preserve unsaved answers in this interaction across Back and refresh. Show **Continue** when Took, a mail guard, requirements or Pull-In still need input. No early file write. Hold rapid repeats until the gesture settles.
- **Finish quietly.** Use the standard type tint, regular foreground, one accent action, visible focus and the existing drawer tray and note dot. A success notice such as “Filed in Tools · Open record” is enough. Include it in the existing walk toast and advance exactly once only on a qualifying committed landing. Preserve jump choices. Announce focus, selected area and inline errors, support keyboard-only navigation, VoiceOver, dark mode, narrow cards and enlarged text. [W3C combobox guidance](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/) and [dialog focus guidance](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) inform these interactions.

For a multi-close, show one review with a progress count and a list of questions still missing answers. One gesture means one final write. Give a safe exit such as **Back to selection**. If a surface cannot collect all required answers, refuse the gesture before changing anything and identify the affected tasks. Never skip one silently or file another question's answer.

## A durable pair in plain Markdown

A human-only example follows, abbreviated to omit routine timestamps on the task line. The task already belongs to `dev.md`. Both links are usable with Bob's visual enhancements disabled.

```markdown
- [x] #task Which ID should the backlink use? [type:: QUESTION] ^stable-id
	- **Answer**
		- *2026-12-22 10:20* — Use the task's block ID with its note path.
			- Filed in [[question/which_id_should_the_backlink_use|Questions]]
```

```markdown
---
parent: "[[question]]"
type: "[[record]]"
title: "Which ID should the backlink use?"
ask: "Which ID should the backlink use?"
answer: "Use the task's block ID with its note path."
topic: tools
area: "[[dev]]"
created: 2026-12-22T10:20:00-0500
---

[[question|↑ Questions]]

## Notes

- *2026-12-22 10:20* — From [[dev#^stable-id|Source task]]
```

- **Answer ownership.** Reuse a unique case-folded Answer drawer under this owner only. A direct note inside it is a candidate. The selected note gets the nested filing link, displayed as a quiet **Open record** action. Preserve signed bytes, sibling notes, requirements, discussion, recipe and work logs. A human edit to a signed proposal creates a fresh human bullet. An unchanged proposal needs only the child link. Duplicate drawers, multiple filing markers, nested subtask lookalikes and damaged links must never pick a winner by guessing. Include `task tidy`, split, merge, promotion and drawer rename in coverage. Block a destructive transformation of a paired marker until it can preserve or explicitly resolve ownership.
- **Link semantics.** Use ordinary non-embedded links with an exact vault-relative path and a task block ID. These are navigation links with no task relation, dependency or Pomodoro effect. The record keeps its generated walk first. The backlink is an ordinary dated Notes entry outside YAML, where move, archive and restore can repair it. The standard `#^` form supports a single list item. [Obsidian internal links](https://obsidian.md/help/links)
- **Identity.** Mint an ID for new question tasks at birth via Bob's allocator. Accept a unique existing ID. For an ID-less Obsidian row bind a preview to exact note revision, line, occurrence and task digest, reserve an ID and stage it on confirmed close. Mac already has an explicit Add block ID action for existing task picks. Keep that distinct action clear if retained. Refuse ambiguity. A title or bare block ID is never globally unique.
- **One pair per task.** First consult both sides. A reciprocal link is the durable identity, independent of mutable title and filename. For a new pair let the record planner derive the stem. If occupied by another task or unlinked record, show the conflict and offer a distinct safe stem, with preview. Never adopt by title, silently append a second record on retry, or overwrite an unpaired file. Check same-batch reservations too. A one-sided match calls for **Repair link** after explicit inspection.
- **One live answer.** After filing, the record is editable knowledge. The task bullet is the accepted snapshot at that time. Reopening never erases the record or rolls back later edits. Reclosing starts with the live record, shows any differences, and offers **Keep record** or explicit **Update record** against its revision. Keep one active nested marker, moving it to a new accepted bullet when appropriate. Preserve authored record notes, original creation time and prior task text. Never run two-way text synchronization.

## One Bob-owned completion operation

### Contract

Use an additive, versioned `question_close` object on aggregate dry-run JSON. Absent for ordinary work. Return an ordered set of unique transition keys, cleaned asks, draft proposals with provenance, existing pair state, schema fingerprint, a revision-bound token, and the topic choices with descriptions and derived effects. Share the topic list once. Fetch larger detail or new-topic area candidates only on demand. A dry run with missing answers can still show the intended close and report `needs_input`. A real write without valid answers must fail closed.

For example, keep `!dev:stable-id` intact and propose `bob capture -Q - -f json -- '!dev:stable-id'` with the structured input on stdin. `-Q/--question-input FILE` also accepts a file when stdin holds the capture draft. Do not allow two stdin consumers. Use one envelope with all responses.

```json
{
  "schema_version": 1,
  "expect": "opaque-preview-token",
  "answers": [{
    "key": "opaque-transition-key",
    "ask": "Which ID should the backlink use?",
    "answer": "Use the task's block ID with its note path.",
    "topic": {"key": "tools"}
  }]
}
```

A new choice uses `topic.create` with `label`, `area` and `description` in place of `topic.key`. A retained proposal includes its opaque revision. Use typed inputs through the whole path. Reject blank values, unknown fields, duplicate or stale keys, missing or extra answers, conflicting topic definitions and incompatible album schemas. Treat text as data, with no template, directive, task, agent tag or embedded-close side effects. Escape structural syntax in task Markdown or explain what needs editing. Preserve literal text in the record through the typed YAML writer. Return actual task and record paths, topic, area and disposition for each pair, with actionable errors such as `question_input_required`, `question_changed` or `question_link_conflict`. Never retry by dropping the option.

### Where the guard goes

| Surface or bypass | Integration point and required behavior |
|---|---|
| Capture completion and relation effects | `src/native/capture/task_complete.rs::complete_existing_task` and `task_complete/tree.rs` plan ordinary close effects. Collect transitions including embedded targets. Check before the `already_done` fast path accepts an inconsistent pair. |
| Multi-item, Pomodoro selection, offered work | `capture_pomodoro_close/linked_tasks.rs`, `task_complete/offer_close.rs` and `capture/plan.rs`. Discover the actual Done set after user choices, including `x!`, numbered picks and `--complete-offer`. Re-preview if a choice adds a question. Preserve each close policy. |
| Desktop Obsidian | In `task-status-cycler/src/160-plugin-completion.js` and `161-plugin-completion-links.js` intercept before the local checkbox flip. Reuse `164-plugin-completion-took.js` view divergence and save checks, covering every touched open view. Delegate question writes to Bob, refresh and restore the editor, then continue navigation. Never run local closure, successor retirement or Took settlement a second time. Guard cycling, transclusions, relation and offer actions as well. |
| Mac Capture | `Sources/BobMacCapture/CapturePanelModel.swift::continueSubmit`, `CaptureCore/CaptureTookSubmission.swift` and `BobProcessClient.swift` demonstrate draft, generation, request and executable binding. Insert the question review before Took, carry answers across subsequent prompts, and submit one aggregate capture. Swift renders Bob's model. |
| Human Agent Card | `bob-ledger-tools/src/271l-plugin-agent-card.js` invokes a different command. `src/native/agents/accept.rs` today completes the tree and then writes the agent note separately. Add the same preview and question input here under the existing lock, preserving review-state and human-only checks. Stage acceptance with the pair, or leave Review intact. |
| Unsupported and unmanaged writes | Explicitly refuse unsupported combinations such as recurring question roots until spawn can strip answer state. Exclude automatically reconciled Event Tasks and special project lifecycle rows from assignment in v1. Keep existing Gmail restrictions. A raw Markdown edit or third-party checkbox can bypass Bob. Offer a read-only integrity finding for Done without a valid pair and guided repair. Never infer an answer or undo the edit silently. |

The backstop is a final transition audit patterned on `capture/mail_close.rs::detect_mail_close`. Reconcile planner events with staged originals and final rows. Do not copy Gmail's exemptions for newly created rows or its inclusion of Cancel. Carry identity through moves, changed IDs and same-draft creation. Recheck effective type against the pre-Done snapshot. The audit must reject an unmatched Done even if a new writer forgets the prompt. For Obsidian actions that still write locally use a preflight on the complete affected set, with shared fixtures and a safe refusal where Bob cannot yet reproduce local semantics.

### Write and recover

1. Resolve the close set and offers on a dry run. Bind the token to the operation and revisions that matter, including task blocks, inherited type sources, proposal, linked record, chosen offers and schema. Avoid volatile timestamps in identity. Revalidate after later choices. Hold no lock while waiting for a person.
2. On submission, replan under the applicable vault lock in a defined order, without recursively invoking another CLI. Use `albums/update/plan.rs::plan_update` and `choice.add` operations for new topics. Deduplicate identical new choices in a batch. Expose the edited schema to the in-memory album registry and record catalog. Coalesce album schema, final index and walk changes against one original preimage. A standalone `albums update` followed by closure would leave orphan topics on cancel or failure.
3. Factor the typed parts of `capture/record_note.rs::plan_record_create_item` around `records::plan_create_with_identity` and reuse the existing update planner on reclose. Stage the note, both links, any ID, task close, ledger and other normal effects in one overlay. Do this before task preview finalization and `stage_record_walks`. Use the later mail-check stage only for the audit. Regenerate projections through their normal owners. Verify every planned pair against final bytes before installation.
4. `capture/commit.rs` checks preimages, stages files and attempts rollback on errors. Sequential replacements can still be interrupted. Reuse the intent and recovery pattern in `vault_rewrite/recovery.rs` without forcing a global rename's Git/sync workflow on Capture. Journal only affected batches outside the vault. On retry or before sync, recognize a fully verified after-state as success, an unchanged before-state as retryable, and restore a partial state only if every affected path matches a known image. Stop on a third-party edit and identify the paths. Keep unrelated files untouched. A local lock cannot serialize offline changes across machines. Post-sync checks must flag duplicate origins, conflicting topic rules and missing backlinks.
5. Bind retries to the same request. Return the existing result after a lost response, with no repeat Took, toast, bullet, record or walk advance. Keep the draft on validation or I/O failure. A stale preview should say what changed and offer **Refresh** without discarding typed text.

## Make an agent answer easy and enforceable

**Proposed agent experience** — `sase bob answer <bead-id>` reads one brief answer from stdin, with `-d/--dry-run` and `-f/--format json` for tooling. It reports “Answer added · awaiting review” and the bound task. The worker then gives its normal return with evidence. This keeps a 160-character summary, verification instructions, a report and an actual answer distinct. A simple human draft can still use the existing drawer UI.

**Route through the responsible machine.** `sase-bob/src/bob_sase/cli.py` already mounts `sase bob`. Add a narrow bridge to a proposed `bob agents answer` operation. The wrapper resolves the owning project, active sponsor, `bob:req:<digest12>`, full request, generation, authorized delivering run and bound agent note. Bob resolves its live task under the vault lock and checks the binding, `dispatch_host`, expected question revision, open state and effective type. Use the existing task-note formatter with explicit provenance even in the birth minute. Protect recipe bytes and refuse agent-request tags or structural injections. A signer label alone has no authority. Neither a pasted locator nor a line in the quoted task grants permission.

**Record one proposal per delivery.** Bind the idempotency key to the sponsor, request and generation. Verify the written note by reading it back. The same answer after a timeout returns the same proof. A different answer needs an explicit revision-checked correction. A redo creates a new generation whose proposal must be distinguishable from earlier ones. Never overwrite a human edit. Stale owner, unavailable machine, reworded question, changed type, closed task or moved target with broken binding should stop and explain the conflict. Follow a verified moved binding. Persist a proposal identifier with the signed note, for example a Bob-allocated answer block ID associated with the bound request in the agent note. A worker can then retry after a crash between the Bob write and SASE acknowledgement without adding a second bullet.

### Where the requirement must live

I found a structural gap. `bob agents requests` v3 has flags for mail, recurrence and project rows. Snapshot metadata can expose an explicit type but cannot prove inheritance. `sase-bob` builds a `bob` bead with optional return enforcement. Its `enforcement.py` decides Review after completion. In `sase-core`, `TaskTypeCloseWire` currently exposes `require_evidence` and `delegated_parent_close`. The Done check tests whether a return exists. A generic return, even one explaining absent evidence, does not prove that a specific task received a bullet. Rejecting Review after closure is too late.

I would implement the following narrow extension.

1. Bob reports authoritative `question` facts and a semantic ask revision on requests. `sase-bob` rechecks them at claim and launch. Snapshot the delivery requirement **per new question request** alongside existing enforcement, keeping `task_type=bob`. Do not infer it from the sanitized task mirror, apply it to every Bob bead or retrofit in-flight work. Update the generated instructions to authorize only this command for the delivering owner, retaining the ban on direct edits.
2. Persist a generic required delivery and a verified delivery event in SASE. Only the trusted host adapter can acknowledge the event after verifying Bob's result against the current binding. Keep proof limited to identity, generation, open epoch, question revision and answer digest. Keep answer text out of operational logs and proof metadata. A user-editable field, evidence URL or claim in prose must not satisfy the check. A new generation or reopened bead needs fresh proof. Record the acknowledgement separately from free-form task fields and ordinary evidence, so replacing a return cannot fabricate proof. An acknowledgement proves delivery at that time. It cannot prevent a later manual deletion, so recheck at review and block filing on drift.
3. Use a common Rust predicate for a newly Done transition. Require an ordinary successful return and matching delivery proof for these beads. Call it from explicit close, update-to-closed or resolution change, batch close, and delegated parent rollup. Surface the same refusal at finalizer preflight. Let a completed child land while withholding an unproven sponsor with a precise note, as with missing returns today. Preserve canceled and superseded exits. Partial or declined work must have an honest route out without inventing an answer. If the worker needs Bryan, keep the question open.
4. Require the direct worker or designated delivering owner only. For a planning swarm that is the planner or authorized child lander on the sponsor's behalf. For a research-only swarm respect the configured lead/linker delivery contract. Independent researchers and ordinary phase workers cannot publish answers for the sponsor. Keep canonical research registration and return evidence requirements intact.
5. Gate dispatch of new agent questions on compatible Bob, bridge and SASE support, including return enforcement. If those are unavailable, hold the request with a diagnostic and leave human answering available. A prompt-only pilot may test ergonomics, but it cannot meet the enforcement requirement.

This is the largest part of the request. If changing SASE core is out of budget, ship human filing first and keep automated question dispatch disabled until the invariant is enforceable. Avoid a new SASE task type or a general workflow language.

## How to decide that it is ready

| Test | Passing result |
|---|---|
| Clean human close, existing and new topic | One card for the common case. One accepted answer, one record, two working links. New choice and area appear together only after success. |
| Agent proposes, revises, human accepts or edits | Task remains open until human Done. Original attribution survives. One active filing marker. The saved record reflects exactly what was approved. |
| Wrong response, bad album, duplicate drawer, missing ID, stale choice, editor drift, Back or Esc at each prompt | No close side effects. Correctable message, typed answer and original capture retained. |
| Tree, selected link, status cycle, Pomodoro wildcard, relation completion, Pull-In Done, Accept, repeated target | Every actual new Done either has a valid pair or the operation refuses before writing. No duplicate ledger settlement. Ordinary tasks retain prior behavior. |
| Move, archive, restore, reopen, later record edit, same-title different task | Backlink resolves to the final task ID. Reclose preserves the same record and later work. Collision never overwrites. |
| Crash at each file install, competing close, lost response, offline conflict | Recover or clearly hold, never blind rollback over another edit. Retrying an intact pair is idempotent. |
| Bare return, wrong sponsor, stale redo, ordinary close, status update, host finalizer, delegated land | No successful sponsor close without a verified answer. Non-question beads and legitimate non-Done resolutions remain unaffected. |

Roll out the guarded Bob contract and fixture vectors first, then Obsidian and Mac presentation, then enforced agent delivery. Enable the configured type after writers on all active hosts are ready. Existing binaries can still close a typed row without this guard. Until coordinated rollout, use isolated fixtures. Measure before/after Mac p95 with the existing capture benchmark and performance report. Do no additional full-vault scan on a keystroke. Load album detail on review, reuse per-draft data and validate on submit. Include build and cross-client contract checks, generated plugin parity, accessibility trials, and the Mac repository's pre-land and landed CI checks. These checks are for the implementation phase.

### Evidence map for implementation

| Checkout and inspected revision | Relevant sources |
|---|---|
| `bob-cli` `d2e9eba` | `docs/capture.md`, `docs/task-types.md`, `docs/records.md`, `docs/task-archive.md`, `docs/agents.md`. Under `src/native/` see `pomodoro_themes/suggest.rs::effective_type_key`, `task_anatomy.rs`, `capture/plan.rs`, `capture/commit.rs`, `albums/update/plan.rs`, `records/rules.rs`, `agents/requests.rs`, `agents/accept.rs` and the sites above. |
| `chezmoi` `7d81beb` | `home/dot_config/bob/config.yml`, type leads, accelerators and palette. |
| `bob-plugins` `0d00aef` and `bob-mac-capture` `ce274e6` | Plugin source fragments above, `task-status-cycler/src/164b-plugin-completion-took-lifecycle.js`, Mac `docs/protocol.md` and `Sources/CaptureCore/BobProcessClient.swift`. |
| `sase-bob` `54fe24c` | `docs/bob-contracts.md`, `docs/dispatch.md`, `src/bob_sase/{draft,task_types,enforcement,bob_client}.py` and `ledger/rows.py`. |
| `sase` `448bf2e` and `sase-core` `c93dba5` | `src/sase/bead/_project_mutations_crud.py`, `src/sase/task_types/fields.py`. Under `crates/sase_core/src/` see `task_type/spec.rs`, `bead_action/policy.rs` and `bead/mutation/{return_record,close_remove,notes_update}.rs`. The latter close and update files also matched the SASE pin `15db61c`. Coordinate the Rust binding, pin, event projection and Python caller. |

Governing Bob decisions include `decisions:task-block-anatomy`, `decisions:task-owned-sase-blocks`, `decisions:task-reqs-are-met-with-their-task`, `decisions:open-pomodoro-names-follow-task-links`, `decisions:root-albums-hang-from-vault-root`, `decisions:album-choice-field-rules`, `decisions:machine-owns-agent-request`, `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:closing-a-planned-task-asks-how-long-it-took`, `decisions:unblocked-tasks-are-offered`, `decisions:answering-advances-the-walk` and `decisions:q-and-ctrl-bracket-mirror-esc`. SASE's `decisions:rust-core-required`, `decisions:plugin-commands` and `decisions:host-owned-completion` govern the enforcement split.

## Recommended solution

Ship QUESTION as a configured Bob type with a familiar **Answer** drawer. Let agents lodge a verified proposal through `sase bob answer`. Give Bryan a single **Answer & file** review on Done, prefilled with that answer and the album's real topic choices. Have Bob commit the close, optional new topic, record and reciprocal body links together. Reuse the same record on reclose. Keep the human interaction small and spend the engineering effort on the two places where a mistake could silently lose work — the vault write and the sponsoring bead's Done check.
