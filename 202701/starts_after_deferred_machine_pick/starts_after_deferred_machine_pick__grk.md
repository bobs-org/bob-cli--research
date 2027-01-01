# Pick the machine when the agent can start

**Question.** When a task is tagged `#agent`, addressed with `%sase:auto`, and linked to an unfinished task by an agent-wait label such as `starts after`, when should Bob choose the machine, and what should the note, the capture panel, and dispatch show until then?

**Answer.** Keep the launch rule that already shipped. Choose the machine at the moment the agent is actually allowed to start, and until then store the word the person typed: `sase @auto`. That word is a deferred address. No machine owns it, no bead is created, and no capacity is reserved. The same picker that `%sase:auto` uses today runs once, under the vault lock, when every wait is finished and nothing else holds the launch. It writes a real name. From that moment the task behaves exactly as a paced capture does today.

This is a good idea, and the note on bead `bob-cli-1by` has the right shape. A few requirements should change. They are called out below. The auto-launch itself should not change.

## What already happens

Two features meet here, and they were designed apart.

**The agent already waits, and already launches.** `decisions:agents-wait-on-their-tag` says that task B, linked "starts after" task A and tagged `#agent`, keeps the tag and has no agent, bead, workspace, or claim until A's work has landed. Landed means A is Done, or A's agent is in Review or accepted with outcome `done`. A failed, partial, declined, or canceled run holds B. B itself is never Blocked. `bob agents requests` reports each link in `waits_for[]`. sase-bob launches only when every one is `finished` (`src/bob_sase/waits.py`, `src/bob_sase/scan.py`). The words are already in the product: the capsule tooltip says `Will run on apollo after “Fix the parser” lands`, and a completion that releases B lists it in `agent_starts[]` (`docs/task-relations.md` §24).

**The machine is chosen too early.** `decisions:capacity-pacing-picks-at-capture` says `%sase:auto` is resolved once, when the capture is saved, and the note receives `sase @<machine>`. A preview shows the likely pick. A saved task moves only when `%sase:auto` is typed for it again. The rejected alternative in that decision is the one this task asks for: keep `@auto` in the note and pick later. It was rejected because every recipe reader would have to learn a new word, and no machine would own the request until one was chosen.

That rejection is right for a task that can start immediately. It is the wrong trade for a task that is not allowed to start yet. The pick can be days old. A morning where apollo is the freest machine stamps every successor onto apollo, and they all become launchable together when the predecessor lands. Waiting tasks do not consume SASE capacity — there is no bead — so the harm is a stale assignment and a stampede, which is the case the pacing decision itself names as a reason to reopen ("Bryan wants a saved task to move by itself").

The title of this task, "the starts after relation should result in an agent auto-launching," describes the behavior that already shipped. The note's second bullet is the real gap: make the machine choice as fresh as the launch.

## Critique

The proposal is the right mechanism, scoped too loosely in three places.

**"When the target task is closed" is later than the launch, and also earlier than it.** B launches when the wait is `finished`, which includes an agent that reached Review with outcome `done` while the checkbox is still open (`docs/task-relations.md` §24.1, reason `agent_done`). Resolving only on a checkbox close would leave `@auto` on a task sase-bob is already allowed to launch. The other direction matters too. A finished predecessor can still leave B unlaunchable: B can be Blocked, carry a `TODO`, or carry a `⚠️ AGENT:` row (`can_start` in `src/native/agents/requests.rs`). Naming a machine at the predecessor's close and then leaving B blocked for days recreates the stale pick. Place the machine when dispatch would start B, which is the predicate `agent_starts[]` already uses.

**Persisting `@auto` on every starts-after link would spread a new word for no pacing benefit.** A task with no `#agent` does not wait and does not take a slot. A link whose target has already landed does not wait either. Both should keep today's save-time pick. The hold comes from `relations.agent_wait_labels`, which today contains `starts after`. A later label in that list deserves the same deferral. A `starts after` that is only a successor label, and not an agent-wait label, launches nothing and should not defer.

**Writing the word `auto` into the opener is safe only if dispatch treats it as unowned.** Today an unknown explicit name stays on the report and the default machine owns the refusal (`decisions:machine-owns-agent-request`, `MachineRouting::for_block`). `auto` is a legal slug (`sase_opener::machine_slug`) and is reserved so it can never be a configured row. Left to the current rule, athena would own `sase @auto` and sase-bob would classify it `unknown_sase_machine` (`src/bob_sase/scan.py`). That writes a refusal row onto a task that is doing exactly what it was asked to do, and the row would hold the launch after the real name was written.

A new `machine.source` value is the wrong way to mark it. sase-bob accepts only `"block"` and `"default"` (`MACHINE_SOURCES` in `src/bob_sase/models.py`). One unexpected source fails `RequestsReport.from_json` for the whole list. Every machine's dispatch would stop on the first deferred task. A schema bump has the same blast radius: the bridge accepts requests schema 3 and 4 only.

## Adjustments to the requirements

These replace the second bullet of the task note. Each one is a change to what was asked.

| Asked | Recommended | Why |
| --- | --- | --- |
| Persist `auto` whenever the task starts after an open task | Persist `@auto` only when the task is tagged `#agent`, pacing is on, and at least one agent-wait is unfinished | Anything else can start now, and today's pick is the honest one |
| Resolve when the target is closed | Resolve when every agent-wait is `finished` and `can_start` is true: eligible lane, no refusal row, no `TODO` | That is the moment the agent launches. A checkbox close, a Review outcome, a later unblock, and a cleared `TODO` all qualify. A park does not |
| Resolve to the most appropriate machine | Use the existing picker, unchanged: room, then percentage free, then the shortest line, with the same fallback when no reading is usable | A second rule would drift from `%sase:auto` and from `bob agents capacity` |
| _(implicit)_ the default machine can hold the task meanwhile | `@auto` has no owner. `owned` is false on every host. No refusal row is written | The default machine would otherwise refuse the word `auto` or launch the task itself |
| _(implicit)_ one successor, one pick | A batch that releases several deferred tasks promises one unit to each machine it has just chosen, in note order | Ten successors must not all read the same "freest" row |
| _(implicit)_ pacing off means "use the default" | While pacing is off, or every machine is excluded, leave `@auto` in place and show an amber line that names the setting. Do not launch | The capture-time fallback exists so a keystroke is not lost. This task is already saved. Guessing would hide the switch |
| _(implicit)_ a dead gateway waits forever | When pacing is on and no reading is usable, use the documented fallback (the default if it is allowed, otherwise the first allowed machine) and say so | A dark gateway should not pin a successor that is ready to work. This matches the capture rule |

Left as they are, and worth saying so:

- The agent still does not start before the predecessor's work has landed. No bead, workspace, or claim is created early. A held claim was already rejected in `decisions:agents-wait-on-their-tag`.
- Parking the predecessor still only offers B as a successor. It does not place a machine and does not launch.
- A person can still type a machine name. That pin sticks.
- Typing `%sase:auto` again is still the only way to ask for a new pick. While a wait is open, that retype returns the opener to `@auto`. After the name is written, it sticks until `auto` is typed again.
- `hypnos` stays out of the pick because the picker is unchanged.
- Removing the link, or the tag, still means what §24 already says: remove the link to start now (and place immediately, because the task can start), remove the tag to cancel the agent.

## Alternatives

**Keep today's pick.** Honest and small. It is also the bug: the machine is chosen when the link is written, and the agent runs when the predecessor lands. I would not ship that for waiting tasks.

**Re-pick at launch but store a real name plus a flag.** The note would say `sase @apollo` while apollo must not launch and must not be the only writer allowed to rename the opener. `decisions:machine-owns-agent-request` gives every other host `wrong_machine`. The capsule would say "Will run on apollo" and then jump. The flag is a new word in all but spelling. `@auto` tells the truth in the slot where the machine already lives.

**Pick inside sase-bob and skip the note.** Two bridges can see the wait clear on the same tick. The note would not say where the run went until `dispatch_host` was stamped. Bob is already the only reader of capacity (`decisions:bob-reads-capacity-from-the-gateway`). The bridge should call Bob, then launch the name Bob wrote.

**Rebalance `@auto` on a timer while the task waits.** The note would move under the reader's hands, and the sync queue would carry the churn. The live hint can show the current lean without a write.

**Block B with Depends On until A is done.** That blocks the task, drops it from today's plan, and changes the walk. The agent-wait was built so B stays a normal task. Keep that.

## Recommended solution

### The note

A deferred recipe is an ordinary SASE block whose opener is exactly `sase @auto`. The payload is untouched. Logged blocks stay history and are never placed.

`bob agents requests` reports that opener as:

```json
"machine": {
  "name": "auto",
  "source": "block",
  "known": true,
  "owner": null,
  "owned": false,
  "deferred": true
}
```

`source` stays `"block"` because that is the word the current bridge accepts, and it is true: the opener names this token. `known: true` means the word is intentional, so the unknown-machine warning (the `@zeus` treatment) stays reserved for typos. `deferred: true` is additive. Today's sase-bob ignores it. `owner: null` and `owned: false` are what keep the default machine from claiming the task.

`MachineRouting::for_block` grows one special case, ahead of the unknown-name fallback. The word `auto`, in any case, takes this shape. Every other unknown name still falls back to the default and still gets a refusal row.

### Who writes the real name

One command, `bob agents place`, does the whole decision. It is idempotent and it does not claim, bind, or launch.

Under the vault lock it re-reads the task. Then:

1. The opener is not `@auto`: report `changed: false` and write nothing.
2. Any agent-wait is unfinished, or `can_start` is false: write nothing. A refused link (`canceled`, `missing`, `loop`) stays `@auto` and keeps the amber "can't start" copy that already exists.
3. Pacing is off, or no machine allows it: write nothing, and let the requests text name the setting.
4. Otherwise run `pick_machine` on a fresh reading. Rewrite that one opener to `sase @<name>`. Several tasks in one call promise a unit each, in note order, the way one draft already does (`src/native/capture/machine.rs`).
5. No usable reading, pacing still on: the documented fallback, plus the same warning capture already prints.

A server queues the note write (`decisions:servers-queue-note-writes`). Two hosts that call `place` together serialize on the lock. The second sees a real name and stops. The opener edit changes `intent_digest`, so a claim that raced the rewrite fails closed and retries against the new name.

Two callers:

- **The same save that makes B launchable.** `bob capture` and `bob task relate` already compute `agent_starts[]`. That commit should place those tasks before it returns, so the preview can say the machine and the agent does not wait for a tick. Machine resolution today runs before the wait is judged (`capture/plan.rs` calls `machine::resolve` on the raw parse). The deferral decision has to use the draft's resulting notes, including a predecessor this same draft creates or closes.
- **The dispatch tick, as the backstop.** sase-bob already skips a task whose waits are unfinished. Once they are finished, a deferred task is the one case it must not launch. The updated bridge calls `bob agents place` and then reads requests again. The machine that now owns the task launches on its tick. Obsidian checkoffs and `agent_done` never pass through capture, so this path is required. A predecessor that lands on another machine still waits for vault sync, which is the pace §24.7 already states.

Until sase-bob knows `deferred`, a current bridge sees `owned: false` and records `wrong_machine` ("belongs to auto"). That path skips the task and does not write a refusal row (`src/bob_sase/tick.py`). So a bob-first deploy stalls the successor after the predecessor lands. It does not launch on the wrong machine, and it does not take dispatch down. Ship the bridge's recognition first anyway: `place` against a bob that has no such command fails closed, and the status line can say "picks a machine when the wait ends" instead of "belongs to auto".

A hand-typed `sase @auto` with nothing left to wait for is placed on the next tick. A hand-typed `sase @auto` that still waits is left alone. Both are the same rule.

### What Bryan sees

The keyboard does not change. `%o:a` and `%sa` still expand to `%sase:auto`. Backspace still peels `auto` and opens the MACHINE menu. Escape still removes the recipe line. The menu's last row is still `auto`, with a gray dot and no letter.

The preview changes only while the task would actually wait.

| Draft | Preview |
| --- | --- |
| `%sase:auto`, nothing to wait for | Today's line: `runs on ● apollo · auto · 40% free` |
| `%sase:auto`, waiting on one open task | `picks when “Fix the parser” lands · ● apollo is free now` |
| Waiting on several | `picks when “Fix the parser” and 1 more land · ● apollo is free now` |
| The same draft closes the last predecessor | The first line. This save writes `sase @apollo` |

`apollo` in the second and third rows wears apollo's hue and is a lean, refreshed from the cache, never a promise. The sentence is Bob's `machine_pick.summary`. The lean's name and hue ride on the pick. Mac's preview line today always says `runs on` plus `capture.machine` (`SaseMachinePreviewLine` in `Sources/CaptureCore/SaseMachinePresentation.swift`). A deferred pick has to take a different verb, or an old build will say `runs on auto`. The notification follows the same split. Today's title is `🟠 apollo · Task captured` because that is the machine that was saved (`docs/settings.md`). A deferred save has no saved machine: title `Task captured`, body leading with `picks when “Fix the parser” lands`. Copying the task text keeps `auto` and that sentence, and does not name the lean as if it were chosen.

On the task, after save:

```text
- [ ] #task Write the notes #agent ^notes
	- 🪢 **LINKS:** starts after [[bob#^parser]]
	```sase @auto
	#plan Draft the notes from the parser's result.
	```
```

The violet capsule reads `agent` plus a muted `auto`, with a hollow dot in the muted ink. It does not borrow a machine color, and it does not use the dotted warning underline. That underline means "this name is a typo." The tooltip keeps its two lines. The machine line becomes:

```text
#agent · armed for SASE dispatch
Picks a machine when “Fix the parser” lands. Apollo is the freest right now.
Links in when it starts
```

The `⧗ after “Fix the parser”` chip stays as it is. Waiting and placement are different facts, and they already have different homes: the chip and the capsule.

When the predecessor lands, one write changes the opener to `sase @apollo`. The capsule takes apollo's color. The completion line that already says `· starts 1 agent` gains `· on apollo`. Then the ordinary launch runs, and the agent reads the task as it is then, including any edit made during the wait.

If pacing is turned off while `@auto` is stored, the capsule stays muted and the tooltip says `Name a machine. Capacity pacing is off.` Nothing launches.

### Decisions

Record a new decision. Leave `decisions:capacity-pacing-picks-at-capture` in place for every `%sase:auto` that is not an unfinished agent-wait. The new record should say:

- An `#agent` task with an unfinished agent-wait may keep `sase @auto`.
- That address has no owner and creates no bead.
- Bob replaces it once, with the existing picker, when the task becomes launchable.
- After that write, the task moves only when `%sase:auto` is typed again.

That is a narrow departure from clause 1 of `decisions:capacity-pacing-picks-at-capture` ("the note gets `sase @<machine>`, never `@auto`") and from `decisions:machine-owns-agent-request` (an explicit name with no owner). Both departures apply only to this token. Unknown names still fall back to the default.

`decisions:agents-wait-on-their-tag`, `decisions:mac-capture-is-a-thin-client`, and `decisions:bob-reads-capacity-from-the-gateway` stay as they are. Bob writes every word and runs the only picker. The bridge and the two apps render what Bob reports.

The Capacity Pacing glossary sentence "It chooses once, when the capture is saved, and the task never moves by itself" gains the waiting case: a tagged task that still waits keeps `@auto` until it can start, and Bob picks then.

### What has to change, by repository

| Repository | Change |
| --- | --- |
| sase-bob, first | Treat `deferred: true` as unowned and unlaunchable. When every wait is finished, call `bob agents place`, then read requests again. A missing command fails closed. Status copy names the wait, not a machine called auto |
| bob-cli | The ownership special case. `place`. Capture and relate place inside the save that releases the agent, and they persist `@auto` when the draft still waits. Preview, notification fields, and `machine_pick.deferred`. Docs for agents, capture, and §24. Vectors for the capsule and the waits |
| bob-plugins | The muted `auto` capsule and the tooltip sentence. The `@zeus` warning stays for real unknown names |
| bob-mac-capture | Deferred preview verb, lean hue, and notification copy. The menu, Backspace, and `%o:a` / `%sa` expansion stay |

No SASE scheduler change. Deferred tasks never become queued agents, so they stay out of the capacity file until the named machine claims them.

### Figure for the lead

Three states of one task, same capsule and same chip, so the only thing that moves is the machine slot:

1. **Waiting.** Hollow muted dot, the word `auto`, chip `⧗ after “Fix the parser”`, a dim colored lean `apollo is free now`.
2. **Landed.** The opener has become `sase @apollo`. The dot takes apollo's hue. The line under the close reads `starts 1 agent · on apollo`.
3. **Refused.** The same muted `auto`, with the existing amber `can't start`, and no lean presented as a promise.

## How to know it works

- With apollo freer, a new `#agent` task that starts after an open task saves `sase @auto`. No configured machine name is in the opener. `bob agents requests` shows `deferred: true`, `owner: null`, and `owned: false` on every host.
- The preview says `picks when “…” lands` and names the live lean. Backspace still opens the menu. A task whose predecessor has already landed still saves `sase @apollo` and still says `runs on ● apollo · auto · 40% free`.
- Closing the predecessor, or its agent reaching Review with outcome `done`, rewrites the opener to the machine the picker would choose at that moment. A second deferred task in the same release does not always land on that same machine when the first one filled the room.
- A current sase-bob, against a bob that already writes `@auto`, does not launch the task and does not write a `⚠️ AGENT:` row. An updated sase-bob places, then the named machine launches.
- `hypnos` is never chosen. With the gateways dark and pacing on, the fallback machine is written and the warning is the capture warning. With pacing off, the opener stays `@auto` and nothing launches.
- A typed `sase @apollo` on a waiting task is never rewritten. Typing `%sase:auto` while the wait is open puts `@auto` back.
- Parking the predecessor offers the successor and leaves `@auto` in place.
- The capture benchmark's per-keystroke lanes stay inside their budgets. The extra work is a wait verdict at save time, which capture already computes, and a place call on the tick that already reads requests.

## What I am less sure of

- **How long the bob-first window feels.** The stall is safe, and the status line on an old bridge says "belongs to auto," which is a bad sentence for a day. Shipping the bridge first avoids it. I have not measured how the two release trains line up.
- **The lean will sometimes be wrong, on purpose.** Ten waiting tasks can all say "apollo is free now," because none of them reserves a unit. The batch promise only applies when they release together. If that sentence reads as a promise, the tooltip copy is the thing to soften, not the accounting.
- **A TODO holds placement because it holds launch.** `decisions:task-todos-ask-but-never-block` says a TODO never blocks the task. `can_start` still refuses to launch while one is open. I followed the launch gate. If a TODO is later allowed to launch, placement should follow it, in the same function.
