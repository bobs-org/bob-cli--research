# Launch on a stable read, then follow the task

**Question.** How should every later Obsidian edit of a Bob task reach its `bob` bead, and how should `#agent` start an agent quickly without bringing back vault-sync conflicts?

**Recommendation.** Keep one bead for the run. Launch it from a read-only snapshot as soon as the owning machine can see a finished capture, or a hand edit whose note has stayed still. Queue the block id and the agent link only for that same stable intent, and let the enrolled machine apply the queue during vault sync. After the bead exists, fold authored edits into its Bob Task, Instructions, and Linked Tasks sections, plus one coalesced bead note. The agent already learns about that note at the next `sase` command and must read it before finishing. Leave the running agent on the recipe it started with.

This is a good idea. The shipped mirror is a photograph taken at draft time, and the launch waits on the vault write that photograph is tied to. Those two choices are what make the tag feel slow and what make a note added during the run invisible. Separating the launch from the vault write is the way to get the speed without a new writer racing Obsidian.

## What ships today

`#agent` becomes a request on the machine that owns the task. `bob_dispatch` runs every 60 seconds. A tag settles only after two sightings at least `dispatch.settle_seconds` apart (default 60) with one `intent_digest`. The routine's own description says a tag becomes a reserved request within about two minutes. A `%o:agent` capture uses that same two-sighting rule. The first intake run with the switch on only records a baseline and fires nothing.

Settling is what allows the vault write. Intake then calls `bob agents anchor`, which mints `^id` on the task line, and later `bob agents bind`, which adds the agent link and a Work Log pickup. On a server those three dispatch edits (anchor, bind, refuse) are planned against the notes and either written immediately or queued for the enrolled machine. Readers already see queued edits as present, so a second tick does not claim the task twice. The enrolled machine applies the queue under the vault-sync lock. A change that cannot be applied safely stays an open conflict. There is no timeout that turns it into a direct write.

That queue exists because real collisions showed up. Of 15 both-modified conflicts in the sync log, 4 were claims on athena or apollo. Block merge now keeps edits to different parts of a note, and a real disagreement on one block is set aside and stays lit until Bryan answers it. Agents may list those conflicts and may not answer them. The dependency `bob-cli-13q` is the work that made this recoverable. The remaining hazard is enqueueing an anchor whose `intent_digest` no longer matches the line: the queue looks the twin up by that digest, and a missing twin is held rather than guessed.

The bead is a snapshot of that settled line:

- `bob_task` is the cleaned mirror: title, locator header, metadata, requirements, and notes. Managed links, the agent link, refusal rows, and logs are outside it. The SASE block is its own field, and `intent_digest` includes the raw fence bytes.
- `agent_instructions` and `linked_tasks` are copied at draft. The dispatch contract says a bead keeps the instructions it was drafted with, and keeps the linked-task rows and files it was drafted with.
- Later links are scanned about once an hour, until three days after the run ends. A new linked task with no bead of its own waits while an agent is running, because a bead note was expected to make that agent stop and read it.
- `mirror_digest` is stored on the ledger row (schema v11) so a later render can be compared. Nothing in the draft path writes `bob_task` again after create. `sase bob mirror` only prints the comparison.

Before launch, any `intent_digest` change holds the request as `task changed`, and only from `reserved`, `drafted`, `claimed`, or `gated`. Once the request is `launched`, that hold does not apply. The edit is not copied onto the bead either. So a running agent keeps the photograph, and an agent that has not launched yet can be parked on a stale photograph.

The reminder path for bead changes is already the right one, and it is the path this task's 09:00 note is pointing at. SASE's `live-bead-not-snapshot` decision says a running agent answers for the bead as it is now. Someone else's note, title change, description change, or task-type field change has to be read before the agent finishes. The host checks at the end of a turn. A change that arrives after finishing starts is too late. The reminder itself is one stderr notice after an agent's `sase` command: what changed, who did it, and `sase bead read`. It does not change the exit code. Quoting the note inside that notice was rejected, because the audited read would then look optional. `sase bead note -i` is the separate interrupt, and only a person asks for it. A person canceling the bead stops the agents; that is the one change that does not wait to be read.

This bead, `bob-cli-16u`, was created at 2026-12-25 14:07 UTC, after the 08:56 requirement and the 09:00 note were already on the task. The swarm can see them because draft happened to run after the edits. An edit after launch would not have taken the same path.

## Critique

Propagating task edits is the right product. Bryan writes the task in Obsidian, then keeps writing it. A bead that freezes at draft makes him re-tag, redo, or accept an agent that is solving the previous sentence. The live-bead rule already says the bead is the statement of the work. The missing piece is a writer that puts Obsidian's authored text onto that bead while the run is alive.

"All changes," taken literally, is the part to narrow. A recipe swap, a move to another machine, a cancel, and a route change are already identity events with careful outcomes. Copying those onto a running worker as if they were another note would start a second job inside the first one, or would move a run that the current rule deliberately leaves in place.

Making the launch as fast as possible is also right, and the dangerous version of it is the obvious one: set `settle_seconds` to 0 and anchor on the first sighting. That writes `^id` onto a line Obsidian may still be saving, which is the same-line disagreement block merge sets aside. The two-minute wait is doing two jobs at once, and only one of them needs a wait:

1. The user may still be composing. A finished `%o:agent` capture is one completed gesture. A hand-typed tag is not finished until the note stops changing.
2. The vault annotation has to land on the line that was actually read. That write is what conflicts. The bead store is not the vault. `sase bead work` does not need the `^id` to be on disk first, as long as the ledger remembers the request and readers treat a queued annotation as present once it is queued.

So the speed comes from waking the owner sooner, launching from the read, and keeping today's queue for the write. It does not come from a new direct writer, and it does not come from beating vault sync. If the owner is another machine, the tag is invisible there until sync delivers the note. That delivery is the floor.

I would not restart the agent on each edit, and I would not push the new paragraph into the middle of the current model call. Both throw away a turn or cut it. The single-turn rule already checks the bead at the end of the turn. The stderr reminder is the nudge during the turn. That matches "remind, and do not interrupt."

I would also not open a second channel beside the bead. The live-bead decision rejected that. The note and the updated sections are the message. The reminder names the event. The agent reads the bead.

## Adjustments to the requirements

These are changes to the wording of the task. Each one is a narrowing or a reversal of a sentence in the current dispatch contract.

1. **Authored content follows the bead. Identity keeps today's rules.** Propagate the title, notes, requirements, checklists, subtasks, attachments, inherited instructions, and linked tasks. A cancel still stops the agents. A move to another machine before launch still drops the request. After launch, a moved task still keeps running on the machine that started it. A SASE-block change after launch is recorded and does not retarget the worker. Before launch, a recipe edit is still composition: update the unlaunched bead and launch that recipe.
2. **An ordinary edit before launch refreshes the bead and continues.** Today's `task changed` hold is for a line that no longer matches the reserved request. Use it for identity drift: machine, route, exposure, a `$(...)` block that needs its confirmation gate, a closed or canceled task. An added note or a rewritten requirement updates `bob_task` and leaves the request on its way to launch.
3. **The compose window stays, and it applies to hand edits.** A capture whose write is the latest revision of that note on the owning machine launches on the first look. A hand edit launches after the note revision has stayed still for a short configurable pause (`compose_seconds`, starting at 8). Eight seconds is a starting point for a pause between saves, not a measured constant. Do not implement the speedup by setting `settle_seconds` to 0.
4. **The vault write stays behind the stable intent, on the existing queue.** Anchor and bind are enqueued for the digest that was launched. If the intent moved, do not enqueue that digest. Update the bead, wait until the new text is still, and enqueue the new digest. A non-enrolled machine does not gain a direct write. The 60-second routine stays as the backstop.
5. **Instructions and later links update the live bead, including during the run.** This reverses two current sentences: "a bead keeps the instructions it was drafted with," and "a bead keeps the linked-task rows and files it was drafted with." The hourly late-link pass can remain a backstop for the three-day tail. The common case belongs on the same quiet-burst pass as notes. Writing the bead note while the agent runs is the reminder. The older late-link comment that a note would make the agent stop is the finish-time read the live-bead rule already requires.
6. **One note per quiet burst.** A typing session becomes one reminder, with the new bullets listed once. The reminder text stays the generic change notice. The prose lives in the bead note, which is what `sase bead read` shows. Do not pass `-i`. Do not quote the note body in the stderr reminder.
7. **Bryan is not paged for his own edit.** Do not light the agent walk, do not raise Review, and do not send a notification. The agent card stays on its current running state. The bead note is the history.

## Recommended design

### Wake the owner, then read

Three events run the same single-instance tick on the machine that owns the task:

- `bob capture` committed a task that arms `#agent`, and this machine owns it.
- Vault sync on this machine applied a note whose `#agent` intent is new or changed, and this machine owns that task.
- A one-shot armed by the previous tick, `compose_seconds` after a hand edit that was still moving.

The 60-second routine still runs when none of those fire. A foreign task does not wake this machine; the owner's own sync will.

The fast observe records the sighting and returns. It does not anchor. A line that is not quiet yet arms the one-shot and writes nothing. That keeps the long harvest work off the hot path, and it keeps the ledger lock from sitting across the pause.

### Launch from the snapshot

A finished capture, or a hand edit that stayed still, drafts or refreshes the one `bob` bead from the current mirror and claims the request in the ledger. The worker starts through the existing launch path, including the launch gate and the `$(...)` confirmation gate when those already apply. The first-enable baseline stays: tags that were already present when intake was turned on do not fire until they disappear and return.

The bead id remains `external_ref: bob:req:<digest12>` for that request. A second tick joins the live generation. It does not draft another bead.

### Queue the link only for the digest you read

After launch, compare the live `intent_digest` with the snapshot just launched.

- It matches. Enqueue anchor and bind through `bob agents`, exactly as now. On the enrolled machine the command may write during sync; on a server it queues. Readers see the queued link, so the launch re-check still finds this request's link.
- It differs. Enqueue nothing for the old digest. Render the new mirror, update the bead, append one note, and arm the compose wait. When the new text stays still, enqueue that digest.

This is the conflict boundary. The queue holds a missing twin instead of inventing a match. Refusing to enqueue a stale digest is what keeps that hold from being created by the speedup. Block merge and the conflict alarm remain the recovery for anything that still races. They are not a license to write the task line from a second machine.

### Propagate authored edits onto the same bead

On the same wake, re-render every live request whose task this machine owns. Compare the new `mirror_digest` plus the instruction text and the linked-task section with what the ledger stored.

When the authored content changed, in one bead write:

- Replace `bob_task` with the new mirror, using the same privacy rules as draft. A link that would have to be withheld stays withheld. Say so in the note. Do not trip intake because an update was sanitized.
- Replace `agent_instructions` and `linked_tasks` when those sources changed.
- Upload a new attachment under the same audience rules. A withheld attachment is a sentence in the note.
- Update the bead title from the rendered title, so the bead list still names the task.
- Update the TODO count sentence in the description when `todo_count` changes. Leave the rest of the description. The count is derived, and a stale number would tell the worker the wrong question.
- Append one bead note for the burst. Origin is the bridge, which the reminder already renders as the user.

Agent links, refusal rows, and Work Log pickups stay out of the snapshot today, so our own annotation does not look like Bryan editing. Keep that filter. A SASE-block change is visible in `intent_digest` and is handled by the identity rule above, not by silently rewriting the running recipe.

Do this for a launched request and for one that is only reserved or drafted. The pre-launch editorial hold goes away for these fields. Identity drift still holds.

### The note

The note is the part Bryan and the agent actually read. One quiet burst, one note, plain speech, and the new text fenced as data:

```text
Bryan updated this task while you are working it.

Added under Notes:
- Think hard about the quiet window.

The Bob Task section is the task as it reads now. Read it before you finish, and keep going with what still holds.
```

A requirement change says "A requirement changed" and quotes the new row. An instruction change names the note it came from (`sase_bob`, for example) and says the later note wins, which is the rule the worker already has. A recipe change after launch says the run keeps the recipe it started with, and points at the new block without installing it.

The stderr reminder then looks like the notices the agent already gets:

```text
◈ BEAD CHANGED · bob-cli-16u · 1 unread change
  + note from the user          09:14
  Read it before you continue:
    sase bead read bob-cli-16u -r "Review bead changes"
```

The first notice lists the change. Later commands, until the bead is read, repeat one line. Finishing still refuses while that event is unread, then retries once. A change that lands after finishing starts does not fail the run. Nothing in this path calls `sase bead note -i`, and nothing restarts the session.

## What this refuses to do

- A direct vault write from a machine that is not enrolled, in order to save a sync round trip.
- `settle_seconds: 0` as the speedup.
- A second bead, or a redo, for an ordinary edit.
- Hot-swapping mode, model, destination, or the SASE block after launch.
- An interrupt of the current turn, a hijack, or a provider-specific live input.
- A Bryan-facing alarm for an edit Bryan just made.
- Quoting the task inside the stderr reminder.
- Letting the propagation write loop on itself. The bead update does not change the vault. The bridge-origin note is someone else's change for the agent session, which is why the agent has to read it, and the dispatch process is not that session.

## How Bryan checks

1. Capture `Fix the sink %o:agent` on the owning machine. The bead is drafted and the worker is queued on that first look, without a second sighting a minute later. The task line gains `^id` and the agent link only through the current anchor and bind path, applied on vault sync when this machine is not the enrolled writer.
2. In Obsidian, type `#agent` and keep typing for a few seconds. No anchor is queued while the note revision is still changing. After the pause, one bead launches from the text that stayed still.
3. While that agent is running, add a note and a requirement. One bead note appears, `bob_task` matches `sase bob mirror`, and the agent's next `sase` command prints the reminder. The agent is still the same run. The vault has no new conflict in `_conflicts/`.
4. Change the SASE block after launch. The bead note says the run kept its original recipe. A second worker does not start.
5. Add `#agent` and then, before the pause elapses, delete it. Nothing launches.

## What a plan's workers need

Governed by `decisions:machine-owns-agent-request`, `decisions:servers-queue-note-writes`, `decisions:sync-merges-task-blocks`, `decisions:conflicts-stay-lit-until-answered`, `decisions:task-owned-sase-blocks`, `decisions:task-todos-ask-but-never-block`, and, in the sase repo, `decisions:live-bead-not-snapshot`, `decisions:single-turn-agents`, and `decisions:canceled-bead-stops-agents`.

- **bob-cli.** A committed-gesture mark on the request record for a capture that armed `#agent`, carrying that write's note revision. A wake of the owning machine's dispatch tick from capture commit and from vault sync when an owned `#agent` intent is new or changed. No new direct writer.
- **sase-bob.** The two settle classes, the one-shot re-wake, launch before enqueue, enqueue only on a matching digest, and the propagation pass that updates the three sections and appends one note. Fold the common late-link case into that pass. Keep the hourly pass as the tail. Update the dispatch doc sentences that say instructions and linked tasks are frozen at draft.
- **sase.** No change expected. The reminder, the finish-time read, and `-i` already behave as this design requires. Touch sase only if a worker finds a `bob` field edit that the live-bead rule does not already treat as must-read.

Tests belong with those seams: capture launches on one sighting; a moving hand edit enqueues nothing; a stable hand edit enqueues the digest that was launched; a post-launch note updates `bob_task` once per burst and does not hold or relaunch; a post-launch recipe change does not swap the worker; an agent link and a Work Log line do not change `mirror_digest`; a private link stays withheld.

## Figure

**Reader question.** When does `#agent` launch, and when does the vault change?

**Caption.** A finished capture launches on the first look. A hand edit launches only after the note stays still, and until then the vault is left alone. The link is queued during vault sync when the intent still matches; a changed intent updates the bead and waits for the new text to stay still. Arrows are one step each, and either Yes into "Launch the bead" is enough.

![When #agent launches, and when the vault changes](launch_without_early_vault_write__grk.png)

Rendered with Mermaid CLI 12.0.0. Measured size 570.891×960 px, fit 93.0%.

```mermaid
---
title: "When does #agent launch, and when does the vault change?"
accTitle: "Launch from a stable read, queue the vault link only when intent still matches"
accDescr: "A finished capture launches on first look. A hand edit launches after the note stays still. The vault link is queued only if intent still matches. A changed intent updates the bead."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 28
    wrappingWidth: 210
---
flowchart TD
  SEE["`**See the tag**<br/>Read only, on the owner`"]
  CAP{{"`**Finished capture?**`"}}
  QUIET{{"`**Note stayed still?**`"}}
  WAIT["`**Keep reading**<br/>No vault write yet`"]
  LAUNCH["`**Launch the bead**<br/>From this snapshot`"]
  SAME{{"`**Intent still same?**`"}}
  QUEUE["`**Queue the link**<br/>During vault sync`"]
  PROP["`**Update the bead**<br/>One reminder note`"]
  SEE --> CAP
  CAP -->|Yes| LAUNCH
  CAP -->|No| QUIET
  QUIET -->|Yes| LAUNCH
  QUIET -->|No| WAIT
  LAUNCH --> SAME
  SAME -->|Yes| QUEUE
  SAME -->|No| PROP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class SEE,LAUNCH focus
  class CAP,QUIET,SAME decision
  class QUEUE,PROP outcome
  class WAIT focus
  class WAIT proposed
```
