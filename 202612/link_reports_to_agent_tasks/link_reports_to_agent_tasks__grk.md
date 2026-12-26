# Link a research reading task to its `#agent` task

Research for bead `bob-cli-188` (`sase_bob.md#^link-ref-agent-tasks`). Researcher `grk`. 2026-12-26.

Question: when SASE's research file hook files a report with `bob ref create`, should the new reading task gain a relation to the Bob task tagged `#agent`, and if so how?

**Recommendation: yes, build a narrow version.** Birth one unlabeled `LINKS` child on the new reading task, pointing at the block link stored on the vault agent note whose stem is the bead id. Leave the label off. Bryan adds `implemented by` later, on purpose, with the chord he already uses. Do not auto-complete the reading task, do not call `bob task relate` from the hook, and do not look the target up by the producing agent's display name.

## What he asked for

The note on the task, 2026-12-26:

- Change how `bob ref create` is called from SASE's commit hook (he thought the hook lived in chezmoi).
- Use a relation with no label, from the ref task to the agent task, so `Ctrl+Shift+L` then `Ctrl+Enter` can add the `implemented by` label he already uses on ref tasks.
- Decide whether this is worth building, and make it intuitive if it is.

Two of those three instincts are right. The third names the right command and the wrong call shape.

## Verdict on the idea

This is a good idea, and it is a small one. Producer attribution already lands on the reference note (`agent` / `agent_url` frontmatter). The Ref card and the Mac refs inspector already show it. That metadata does not put a row in the Links stage, so the chord has nothing to relabel. A live example is `ref/chat/agent_task_today_links`: `bob ref show` reports `agent: research.bob-cli-183.linker`, reading task `[[bob#^ref-agent-task-today-links]]`, and `tasks: []`. The agent note `agents/2026/bob-cli-183.md` separately stores `task: [[sase_bob#^auto-agent-task-link]]`. Nothing connects those two tasks.

The useful moment is the one he described: the report is filed, the reading task appears, and one key opens the existing pair so he can mark the reference implemented by the agent task when he is done with it. That is worth a birth-time plain link. It is not worth a new label, a picker special case, a backfill, or a second writer of vault notes.

What I would not do is treat "link them" as "close the reading task when the PDF is filed." Filing means the report exists. `implemented by` means he is done with the reference. Those are different events, and the current relation rules already separate them. Keep that separation.

## Critique of the sketched plan

**The hook is real, and it is not a git commit hook that shells out to `bob ref create`.** Chezmoi `home/dot_config/sase/sase.yml` sets:

```yaml
file_hooks:
  - use: sase-research-artifacts@research-highlights
    command: bob_research_capture
    timeout: 300s
```

`sase file-hook list` shows that effective hook as source `user`, command `bob_research_capture`. The command is `chezmoi/home/bin/executable_bob_research_capture`. It derives a hash-free `-N` stem, follows `bob ref show` to the newest reading, then calls `bob ref create` with `--include-id`, `-P`, optional `-g`/`-u`, and either `-f` (first capture and reread) or `-f=overwrite`. Hooks are post-write and non-gating. The installed template's agent-name vetoes (`!research.*.cdx`, `.cld`, `.grk`, `.mus`, `.gem`) keep swarm-member reports out; the canonical report is captured once. Do not widen those filters so member reports also link.

**Changing only the argv is not enough, and a follow-up `bob task relate` is the wrong second step.** `notes.servers` is `[athena, apollo]`. On those hosts `bob ref create` files the PDF and the reference immediately and queues the reading task. `decisions:servers-queue-note-writes` exists because 8 of 15 both-modified vault conflicts were a server `bob ref create` adding a reading task. The queued payload is `Operation::InsertReading`, and its `block` is the full task text plus children (`reading_queue.rs`). Until the enrolled Mac applies that queue, there is no reading-task line for `bob task relate` to edit. A relate from the server would also write the parent note and, for the mirror, the agent task's note. That is the conflict class the queue was built to stop. "Only these two writers move": anchor/claim/refuse, and the reading task. This feature must stay inside the reading-task write.

**The unlabeled direction is right, and the label must stay off at birth.** `Ctrl+Shift+L` is `task-card-links`: Links to, the outgoing stage (`bob-plugins/docs/bob-navigation-hotkeys.md`). `Ctrl+Shift+Alt+L` is Linked from. The edge has to be reading task → agent task, which is the direction he named.

`implemented by` is already a `relations.complete_labels` entry with `dependents: move` (chezmoi `home/dot_config/bob/config.yml`). "S implemented by T" marks S Done the way Ctrl+Enter / capture `!` would, and moves S's open dependents onto T (`docs/task-relations.md` §18 and MD1). That fires only on an explicit gesture: capture `~` / `~~`, the nav Links and Linked-from stages (including counted and marked batches), and `bob task relate`. It does not fire on reconcile, hand edits, agent edits, birth-time LINKS children, or an unchanged re-add. The Highlights annotation path is the documented precedent: `highlights.annotation_task_relation: inspired by` writes a LINKS child at creation and is not an explicit gesture, so §17/§18 never fire. Meeting birth does the same with one inert LINKS child (`meeting_birth.rs`).

So there are two ways to get the label wrong:

1. `bob task relate -l "implemented by"` from the hook is an explicit gesture. The reading task would complete at filing, and its open dependents would move onto the agent task.
2. Writing `implemented by` into the birth LINKS line does not complete anything. The next `Ctrl+Enter` on that same label is an unchanged re-add, which also does not complete. His chord would stop working for the label he cares about.

An unlabeled birth is the only shape that lets the later relabel *into* `implemented by` fire. Confirm, as a product fact rather than a surprise: when he does add that label, the reading task closes and its dependents move. That matches the words he used. If he wanted a pointer that never closes the reference, this label is the wrong one, and the build should stop. I am treating his wording as the confirmation.

**The chord does not type the label.** On a CURRENT row, Enter unlinks and Ctrl+Enter opens the relation-label stage (`bob-plugins/docs/task-relations.md`). Row zero is the typed label or a plain link. Tab accepts the top visible match. Enter commits what was typed. Empty Enter stays plain. The pre-link removes the target search. It does not default the field to `implemented by`, and the picker should not grow a `#ref` special case. Catalog ranking already surfaces labels he uses. `decisions:relation-labels-carry-descriptions`: do not invent a label. `implemented by` already has a configured effect, so it needs no new sentence.

**The target is not a note named after the producing agent.** This is the correction that most changes the design. `bob agents show -a research.bob-cli-183.linker` returns `agent_note_missing` ("no agent note named `research.bob-cli-183.linker`"). The same for `.plan` and `.final`. `bob agents show -a bob-cli-183` succeeds: stem `bob-cli-183`, `task: [[sase_bob#^auto-agent-task-link]]`. `bob agents show -a bob-cli-188` succeeds: `task: [[sase_bob#^link-ref-agent-tasks]]`, `mode: research`, `parent: [[sase_bob]]`. sase-bob `claim.py` sets `note_stem` to `req.bead_id` (the claim result, the already-attached path, and the macro stem fallback `result.note_stem or bead_id`). `fanout.py` `owner_of` picks the planner when `plan=true`, else `.final`. That owner is who runs the bead. The vault note is still named by the bead id. Matching the hook's `SASE_FILE_HOOK_AGENT` string, or trying `.plan` then `.final` as note stems, finds nothing.

The hook already parses `research.<bead>.linker` when a sibling `__final.md` exists, rewrites attribution to `research.<bead>.final`, and passes `-g` / `-u`. That rewrite is ref-note frontmatter. Keep it. Do not use it as the relation target. The bead id in the middle is the lookup key, and it is stable across the linker/final rewrite. Bead ids in this scheme have no dots (`bob-cli-188`, `sase-254`). A dotted middle segment should fail closed: skip the link, still capture.

## Recommended design

```mermaid
flowchart TD
  hook["research-highlights file hook"] --> script["bob_research_capture"]
  script --> show["bob agents show -a bead-id"]
  show -->|"agent_note.task is a block link"| flag["bob ref create --link-task"]
  show -->|"missing note, no task, bad name"| plain["bob ref create without the flag"]
  flag --> birth["Insert reading task with one plain LINKS child"]
  plain --> birth2["Insert reading task with no relation"]
  birth --> queue["On athena and apollo the child rides inside the queued block"]
  queue --> mac["Mac vault-sync writes the task; reconcile paints LINKED FROM"]
  mac --> later["Later, on the reading task: Ctrl+Shift+L, Ctrl+Enter, implemented by"]
```

### bob-cli: one optional flag, plain only

Add something like `bob ref create --link-task LOCATOR`. The name is not sacred; the constraints are.

- Locator is an existing task address: `[[note#^block-id]]` or `note:block-id`. No label argument. A label argument is how someone passes `implemented by` through a path that must not complete.
- bob does not resolve agents, beads, or SASE names. It canonicalizes the locator against the destination note, including the same-note `[[#^id]]` form the meeting formatter already uses (`format_links_line` with an empty label).
- Append one child through `ReadingInsertInputs.extra_children`, the slot whose comment already says meeting LINKS lines go here (`reading_execute.rs`). `reading_lines` already places those children after any warning. `sync.rs` currently fills the slot only from `meeting_birth_children`. A link child is a second source of the same slot, and it still has to be copied into `queue_reading_insert`, because that function renders `reading_lines` and stores `reading_block` as `InsertReading.block`. Do not redesign the queue key. The key is `"{reference} {block} {times}"`; a stable child keeps retries identical.
- Insert only: first capture and reread. Overwrite keeps the live reading task and must not rewrite its children from a server. Passing the flag on overwrite is a documented no-op inside bob. Adopting an orphan and line-edits do not add a second LINKS line. Meeting birth already has that rule; copy it.
- Unresolvable, self-link, or not-a-block-link: warn and file the reference with no LINKS child. Meeting birth files a missing event the same way. Do not mint a block id on the target. Do not fail the create.
- Book projects ignore the flag with a warning. One plain link per new reading task. A reread births a new reading task (`Title (vN)` / `ref-<root>-vN`) and that new task gets its own edge. Several reports over time therefore produce several plain edges onto the same agent task. Ctrl+Shift+L on one reading task shows that one outgoing link.
- Reconcile on the Mac owns the stored `LINKED FROM` mirror. Do not write the target note from the server. Live chips can render both ends from the relation index once the LINKS line exists; the stored mirror may lag until reconcile. That is the same split the annotation path already accepts.
- A plain link is fragile in one documented way: a later dependency between the same pair absorbs it (`docs/task-relations.md` §22). A labelled non-complete link would survive that fold. He asked for no label, and a dependency between a reading task and its agent task is unlikely. Mention the fold in the flag's help. Do not pick a dummy label to dodge it.
- An optional flag that older callers can omit is not a contract break. If create's JSON gains a field, check `sase/memory/cli_rules.md` for whether that field needs a `!` mark. Do not edit `Cargo.toml` versions or `CHANGELOG.md`. Read `sase/memory/docs.md` before user-facing help.

### chezmoi: resolve, then pass the flag

`create_with_metadata` is the only argv builder. After the existing `-g` / `-u` capability check:

1. Parse `research.<bead>.<role>` from `SASE_FILE_HOOK_AGENT`. The last segment is the role (`plan`, `final`, `linker`, …). The middle is the bead id. The current linker regex `research\.([^.]+)\.linker` is the right bead rule; generalize it off the `.linker` suffix only. Do not require the role to be `linker` or `final`. The bead id is what is shared.
2. `bob agents show -a <bead-id> -f json`. If `agent_note.task` is a block wikilink, pass `--link-task` with that value. If the note is missing, ambiguous, damaged, or has no block link, warn on stderr and omit the flag. Capture still proceeds. Do not require `state` to be `running` or `review`. Move and archive update `task:`; trust the field.
3. Pass the flag only when `bob ref create --help` advertises it, same as `-g` / `-u`, so an older bob still captures.
4. Do not shell-evaluate. Argv stays a list. Do not call `bob task relate`. Do not read sase-bob's sqlite, `request_for_bead`, or `external_ref`. `bob:req:<digest>` is a request id, not a task address, and coupling `bob ref create` to the bead store is a layering break. `decisions:machine-owns-agent-request` stays the rule for dispatch writes. This path is a read of an agent note plus a reading-task child.
5. Non-`research.<bead>.<role>` producers skip the link. Research for a bead with no vault agent note (`sase-*`, `dev-*`, and anything not claimed into `agents/<year>/`) skips cleanly. Recent research refs are a mix of `.final` and `.linker` names across bob-cli and non-bob beads; absence is normal.
6. Extend `chezmoi/tests/bash/bob_research_capture_test.sh`. That file already asserts `--include-id`, `-g` / `-u`, `-f` versus `-f=overwrite`, and the hook's create shape. Do not add a second runner.

### What stays untouched

- sase-bob. The note stem is already the bead id. No new CLI.
- bob-plugins. The chord, the label stage, and ranking already do the gesture.
- The file-hook filters. Member reports stay excluded.
- Ref-note `agent` / `agent_url`. Keep passing them. They answer "who filed this," not "which task it implements."
- Annotation follow-ups. They already link *to* the reading task with `inspired by`, the other direction, and only when Highlights sync creates them. This feature does not link those.
- Backfill of refs captured before the flag exists. That would edit parent notes from a server, or need a separate Mac-side dry-run of an unlabeled `bob task relate`. Out of scope. A later reread, once overwrite is no longer eligible, links the new reading task. An untouched ready snapshot that only ever overwrites stays unlinked. That is acceptable.

## Requirement adjustments

These replace the note's sketch. Each one is a change to the request, not an elaboration.

1. The hook command is `bob_research_capture`, not a raw `bob ref create` in a commit hook. The new flag is added inside `create_with_metadata`.
2. The link rides inside the queued reading-task block. A follow-up `bob task relate` is refused by this design, on every host.
3. Resolve with `bob agents show -a <bead-id>` and `agent_note.task`. Do not match the producing agent's display name, and do not look for notes named `research.<bead>.plan` or `.final`. Those notes are not created.
4. The relation is unlabeled because the later explicit relabel is what completes the reading task. Writing `implemented by` at birth makes that same-label chord a no-op.
5. `Ctrl+Shift+L` opens Links to on the reading task. `Ctrl+Enter` on the CURRENT row opens the label stage. It does not insert `implemented by`. Tab takes the top suggestion; Enter takes the typed value.
6. Adding `implemented by` later marks the reference Done and moves its open dependents onto the agent task. That is the intended confirmation, called out here so it is not discovered in the vault.
7. No backfill, no new relation label, no picker default, no sase-bob change, no plugin change.
8. A missing agent note, a missing task link, a bad locator, a book, or an older bob never fails capture. The PDF and the reading task still file.
9. Overwrite does not add or rewrite the link. First capture and reread do.
10. Do not move the reference's parent as a side effect. `decisions:reference-parent-is-projected-eagerly` keeps residence, embed, and `parent:` on the reading task's existing writers.

## Tests the implementation owes

- Birth insert includes one plain `LINKS` child when the flag is set, and omits it when the flag is absent.
- The queued `InsertReading.block` contains that child. The server test must show the parent note and the target note were not written.
- Overwrite, line-edit, and orphan adoption do not add or duplicate the line.
- A reread's new reading task gets its own edge. The previous reading task is unchanged.
- A bad locator warns and create still succeeds, with no LINKS child.
- A complete label is not applied at birth, and a birth-time plain link does not mark the source Done (`LR26` is the reconcile analogue; birth needs its own assertion).
- Self-link is refused. No block id is minted on the target. Same-note links use the canonical short form.
- The book path warns and ignores the flag.
- The hook passes `--link-task` only after `bob agents show` returns a block task link, and omits it for `agent_note_missing`, a non-`research.<bead>.<role>` name, a missing `task`, and a bob whose `--help` lacks the flag.
- The hook never invokes `bob task relate`.
- Complete-label config is not consulted by the new flag. There is no label to consult.

Implementing checks go through `sase tool run check`, not a hand-rolled parallel script. Workers read `sase/memory/cli_rules.md` and `sase/memory/docs.md` before the flag and its help. `sase/memory/sase_artifacts.md` is not on this path.

## Decisions

- `decisions:servers-queue-note-writes` — the child has to travel inside the queued reading block. A second server write of the parent or the agent note is the failure this record exists to prevent.
- `decisions:references-are-ingested-at-birth` — partly superseded for the reading task only. The server still files the PDF and the reference.
- `decisions:relation-labels-carry-descriptions` — no new label. `implemented by` already has an effect, so it needs no sentence.
- `decisions:unblocked-tasks-are-offered` — Bob stages a choice and does not auto-apply the consequence. The plain edge is the staged pair. The complete label stays a later explicit gesture. The record itself is about successor offers; the cite is that precedent, not a claim that it governs relation labels.
- `decisions:machine-owns-agent-request` — dispatch writes stay owner-checked. This feature must not become one. The hook only reads `bob agents show`.
- `decisions:reference-parent-is-projected-eagerly` — do not move or reparent the reading task because a link was added.

`decisions:relation-equals-alias-and-flips` is about `=` as an alias for `~`. It does not govern this link. `decisions:synced-meetings-link-by-phase` is about Meet pomodoros, not the meeting-birth LINKS child; the code precedent is `meeting_birth.rs` and `meetings/birth.rs` `meeting_links_child`, not that decision.

## What I would hand a planner

Build the flag and the hook lookup. Ship them together: a flag nobody calls does not help, and a hook that calls `bob task relate` will mis-fire on athena and apollo. Leave the label, the picker, sase-bob, and the plugin alone. Tell Bryan, in the plan's user-visible note, that the chord still needs him to choose `implemented by`, and that choosing it closes the reading task.
