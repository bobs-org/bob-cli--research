# Automatic `#agent` task link

**Date:** 2026-12-26 · **Task:** `sase_bob.md#^auto-agent-task-link` (bead `bob-cli-183`) · **Researcher:** grk

## Verdict

Build it. Arming a task for an agent should put a dedicated Task Link under today's Pomodoro, in the same write as the tag, when that link is not already there.

The literal brief is the right goal and the wrong shape. A blank "type a block ID" prompt, a soft inbox question, and a link on every writer that adds `#agent` would fight the ledger, the inbox router, and dispatch. The design below keeps the goal, tightens three requirements, and drops two.

Today is not a tag and not a copy of the task. It is an open task with a dedicated Task Link under today's open Pomodoros (`decisions:today-is-read-from-the-ledger`). `#agent` does not create that link. `bob agents bind` / claim raises Ready or Next to In Progress, mints a missing block ID, and writes `*…* — 🤖 name picked up` on the task. Its `task_link` field is the agent note's `[[note#^id]]` pointer, not a Pomodoro bullet. Intake anchors the block ID only after the tag has settled, and it never opens the daily note.

So a launched agent can be In Progress, with a work log, and still be absent from the day. That is the forgetfulness this task is for.

On 2026-12-26 the daily note already contains `[[sase_bob#^auto-agent-task-link]]`. This bead's own task was logged by the existing link gesture. The automation does not exist yet.

## What the pieces do today

| Gesture | Block ID | Inbox | Daily Task Link | Lane |
| --- | --- | --- | --- | --- |
| New task `… %o:agent` | Only if you typed `^id` | Lands in `mac_inbox` unless `@route` names a home | None | Ready, or Next if something else links it |
| `@route+id %o:agent` | Required by the marker | No route prompt. Inbox routing runs only when the checkbox changes | None. The tag edit is specified to succeed with the day file deleted (`existing_task_tag_edit_is_atomic_tag_only_and_needs_no_day_file`) | Unchanged |
| Task Card `g`, Delegate `1`/`2`/`3` | Optional. The New block ID stage exists for other gestures, not for arming | No | None | Unchanged |
| `bob agents anchor` then claim | Minted from the title (`mint_block_id` / `suggest_ids`) if missing | Left where it is | None | Claim: Ready and Next become In Progress. Blocked stays Blocked |

`%o:off`, `%o:on`, and `%o:hide` stay ledger-neutral. Only a newly added `#agent` grows this side effect.

Inbox routing already exists, and it does not cover this case. It fires when a capture changes the checkbox of an existing task in an inbox file. New tasks are not candidates. Linking a task that is already Next is not a candidate (`IR2`). `N=` and Shift+Enter keep the task in the inbox. A move repairs Task Links afterward (`IRA1`).

A Task Link needs `[[note#^id]]`. Dispatch can mint the id later, but a link written at arm time cannot wait for that.

Placement already has a rule, used by Ensure Next and by `!`: the running Pomodoro of the task's type, else the first open exact type, else the first open name that contains the type, else a new `— TYPE` placeholder. With no type, the single open timed entry, else the first open entry. Two open timed entries and no type is a write-free error. A missing daily note or a missing `## Pomodoros` section is a write-free error. Linking a Ready task raises it to Next and stamps `[fresh:: today]` (`decisions:task-lanes-are-sticky`). Going over `plan.max_links` (default 10) warns and lights the Today walk. It does not refuse.

Derived Blocked tasks, recurring tasks, and `^prj` lines are refused by intake. Blocked tasks also keep no Task Links under today's open Pomodoros (`decisions:projects-block-from-prj-line`).

Bob Mac Capture parses nothing. It renders what `bob capture --dry-run` returns and submits one `bob capture` (`decisions:mac-capture-is-a-thin-client`). sase-bob calls bob verbs. It does not write vault markdown. SASE's own decisions do not govern the daily ledger.

A related, separate study (`research:202612/agent_work_skips_gtd_walk/agent_work_skips_gtd_walk__final.md`, bead `bob-cli-17u`) found that a claim often happens within a minute of the link, and that `x*` then drops the task out of Today without stamping `fresh`, so `]s` shows it. This feature creates the link that study assumed was already there. It does not change the walk.

## Recommended solution

One bob writer inserts the link. Capture, the Task Card, and Delegate call it. Claim calls the same inserter as a backstop. sase and sase-bob do not grow a second writer.

### 1. Interactive arm

A human writer newly adds `#agent`:

- capture `%o:agent` on a new task or on `@route+id`
- Task Card Tags (`g`) and Delegate (Do, Plan, Research)
- a split, promote, or carry that creates a task whose text already carries `#agent`

The write is one batch:

1. If the task is in an inbox file, or a new task would be born in one, file it at the chosen area or project first. The link is born at that path.
2. If it has no block ID, write the confirmed or minted id on that line.
3. Add `#agent` (and the recipe, when Delegate or `%sase:` is part of the same item).
4. If today's daily note has no dedicated Task Link to that task under any Pomodoro, open or closed, insert one with the existing typed-placement inserter.

Cancel at any question writes nothing: no move, no id, no tag, no link.

A tag the task already has stays the idempotent success it is now. It does not add a link.

`%o:off`, `%o:on`, and `%o:hide` still do not touch the day file.

### 2. Claim backstop

`bob agents bind`, including claim mode, does one extra thing after its current task-line write. If the task is not in an inbox file, has a block ID, and today's note has no dedicated link to it, insert that link when placement is unambiguous (a typed match, one open entry, or a `— TYPE` placeholder the type can name).

If placement is ambiguous, or the daily note cannot take a link, the claim still succeeds. JSON adds `today_link` as `inserted`, `already`, or `skipped` plus a short reason. The agent chip can say `not on today` when the reason is `skipped`. The agent starts either way.

This covers a tag added yesterday, a hand-typed `#agent`, and a Keep note that `#+name` filed into a real project. It uses the same day capture uses (`BOB_DAY_FILE`, else `<bob-dir>/YYYY/YYYYMMDD.md`, with `BOB_NOW` as the local clock). On a machine in `notes.servers`, the link is queued with the claim and applied on the enrolled machine.

### 3. When the link is skipped on purpose

| Situation | Tag | Link | What the person sees |
| --- | --- | --- | --- |
| Already linked today, including under a closed Pomodoro | Written if it was missing | Left alone | `already on today · FIX` |
| Derived Blocked, recurring, or a `^prj` line | Written, as today | Skipped | `#agent · not on today · blocked` (or the real reason) |
| Still in an inbox after a non-interactive add (Keep, a hand edit) | Left to that writer | Skipped until it has a home and a claim can place it | No prompt. Dispatch is unchanged |
| `#hide` beside `#agent` | Both written | Linked | The day still shows it. Hide skips walks, not the ledger |

Removing `#agent` leaves the link. The link means the task was on the day. Disarming is not an undo of the day. The existing `!` toggle remains the way to take the link off.

No writer invents a Pomodoro span. The log is a Task Link, not a fake 25 minutes.

Going over the link cap warns in the preview (`Today 11/10`) and still links.

A Ready task becomes Next, and the line gains `[fresh:: today]`, because that is what inserting a Task Link already does. Next and In Progress keep their lane. The preview says `Ready → Next · on today under FIX` so the lane change is visible before submit.

## The interaction

The panel should read as one sentence: this task is going to an agent, and it will be on today.

Capture, with a home and a running typed Pomodoro:

```text
Fix the parser @sase %o:agent
────────────────────────────────
#agent · Ready → Next
^fix-the-parser · ⏎ keeps
on today · FIX · 09:20–09:45
```

Return mints that slug when the draft has no `^id`. Typing `^parser` replaces it. `@route+id` already names the id, so that chip stays quiet.

A new task with no route, or an existing inbox task:

```text
Triage the rules %o:agent
────────────────────────────────
Agent tasks live in a project or area
  sase_bob    last used
  work
  health
```

There is no Keep-in-inbox row. The last inbox-route destination stays preselected, which Mac Capture already remembers. Enter files there, then arms, then links. Esc writes nothing.

Two open untyped Pomodoros replace the guess with one picker of those entries. A typed task still lands on `— TYPE` without asking, matching Ensure Next.

The TODO card stays last, and it stays the card that exists now (`decisions:task-todos-ask-but-never-block`). Structural choices (home, id, Pomodoro) come first. A no on the TODO card rolls the whole batch back.

A batch is one card. Each row shows the task, the suggested id, the destination, and the Pomodoro. One Enter confirms the card.

Task Card and Delegate use the same sentences in the footer before commit: `🏷 #agent · on today under FIX`. An id-less task opens the existing New block ID stage, pre-filled, Enter writes, Esc cancels the arm. An inbox task opens the existing route ask, with keep removed for this gesture. The notice after a successful write is `🏷 #agent added · on today under FIX`.

The daily-note link already wears the robot mark once the target is armed (`docs/agents.md`, Agent chip). No new mark. The day ribbon and the Today walk pick the task up because the link is a normal Task Link.

`bob capture` still opens no picker. A real run that would arm an inbox task and has no `-i` answer refuses write-free with `agent_inbox_required` and the existing `inbox_route` payload. Scripts pass `-i 1=work`. A missing block ID is minted and printed (`added ^fix-the-parser`). Dry-run JSON, additive, schema still 1, carries:

```json
"agent_today_link": {
  "action": "insert",
  "block_id": "fix-the-parser",
  "block_id_source": "minted",
  "pomodoro": "FIX",
  "lane_before": "ready",
  "lane_after": "next",
  "already": false
}
```

`action` is `insert`, `already`, or `skipped`. `skipped` includes `reason`. Human output prints the same sentence the panel shows. Parse grammar stays 63. This is a commit rule, not a new sigil.

Per-keystroke capture must keep using the agenda and route snapshot it already holds (`decisions:capture-keystrokes-have-latency-budgets`). The slug is the pure `suggest_ids` function of the title. The destination list is the list the route card already builds, loaded when the arm needs a home, not on each character.

## Adjustments to the requirements

These are deliberate changes to the bead text.

1. **The block-ID prompt is a confirmed mint, and only when an id is missing.** `@route+id %o:agent` already names the id. New tasks and the Task Card are the gap. The mint is the same title slug successor links and the New block ID stage already use. Return accepts it. A blank "invent an id" field is slower and produces worse ids. Headless `bob capture` mints and prints, because that command never opens a picker. That still satisfies "prompt" on the two surfaces that have a person: the capture panel and the Task Card.

2. **Inbox keep is refused, and new tasks count.** The bead says the tag is not added while the task lives in an inbox. Shift+Enter / `N=` would violate that, so this gesture has no keep. A new `%o:agent` with no `@route` would be born in `mac_inbox`, so it asks too. The current detector misses both: it ignores new tasks, and it ignores checkbox-stable Next tasks. The destination set stays areas and wip/waiting projects, never another inbox. The move happens before the tag and the link, inside the same batch.

3. **The link is part of the arm, and claim fills the holes.** "When we add `#agent`" covers the human gestures above. It does not cover a vault scan, a sync merge, or `bob gkeep sync` while the task is still in `gkeep_inbox`. Those stay unlinked until a claim can place them, which matches the goal sentence ("when I launch an agent") for unattended tags. A same-day repeat of a tag that is already present does not link again.

4. **Blocked, recurring, and `^prj` tasks are armed and not linked.** Dispatch will refuse them, and a Blocked link would be stripped. The preview says why. Unblocking does not auto-link (`decisions:unblocked-tasks-are-offered` is about successor picks; this is not one). The claim backstop links later, if a launch happens.

5. **An ambiguous Pomodoro asks; a missing day fails the arm.** Failing the tag because two sessions are open would punish a busy day. The picker is one more row, then the same batch. A missing daily note or a missing Pomodoros section refuses the interactive arm write-free. The point of the gesture is the log. Claim, which must start the agent, skips the link instead of failing.

6. **The lane change and the fresh stamp come with the link.** They are the existing link rules, shown before submit. This feature does not add a second status write.

Left as written: the link is a dedicated Task Link in today's daily file, every surface that performs the gesture shows the sentence, and the task is not copied into the daily note.

## Approaches set aside

| Approach | Why it loses |
| --- | --- |
| Link only inside `%o:agent` | Task Card `g` and Delegate are how armed tasks are edited in Obsidian. Leaving them silent recreates the miss. |
| Link only at claim | A refused or not-yet-settled tag (60s settle, plus a sync) would stay off the day you decided. The human act is the tag. |
| Link from sase-bob at launch | A second writer of the daily note, on the dispatch machine's clock, against `decisions:mac-capture-is-a-thin-client`'s sibling rule that bob owns vault writes. |
| A `#today` tag, or a copy of the task in the daily note | Already rejected by `decisions:today-is-read-from-the-ledger`. |
| Auto-start or auto-close a Pomodoro | Invents time. The work log and the Task Link are the record. |
| Scan every `#agent` line and backfill links | Would pull old armed tasks onto today. Intake already baselines existing tags and fires none of them. |
| Rely on today's inbox router without a new candidate | It does not see new tasks or an already-Next inbox task, and it allows keep. |

## Where the code lives

| Repo | Change |
| --- | --- |
| bob-cli | Shared "link onto today" inserter, used by the `%o:agent` commit and by bind/claim. New inbox candidate `agent_arm` that includes new tasks and rejects keep. Dry-run `agent_today_link`. Human sentence. Tests that `#agent` links and that `%o:hide` still needs no day file. |
| bob-plugins | Task Card Tags, Delegate, and the split/promote/carry arm path call the same rule. Reuse the New block ID stage and the route ask. Footer and notice copy. Then `bob plugins sync`. |
| bob-mac-capture | Render the new dry-run row and the required route card. Submit `-i` and the draft. No grammar of its own. |
| sase, sase-bob | None for the link. Claim JSON gains `today_link`; sase-bob may show `skipped` later and does not have to in v1. |

A decision record has to partly supersede the "preserves the daily ledger" clause of `decisions:capture-tags-existing-tasks` and `decisions:capture-edits-sase-blocks`, for a newly added `#agent` only. The rest of those records stands: other tags, recipe bytes, and `%sase!` stay ledger-neutral. Memory edits need Bryan through `/sase_memory_write`. Docs: `docs/capture.md` (the Tags section currently says an existing-task tag changes nothing else), `docs/agents.md` (claim), the Task Card reference, and the capture JSON reference. Additive JSON, no grammar bump, no CLI flag unless a script needs to override the minted id. Typing `^id` already does that.

## Tests that lock it

- `@work+id %o:agent` on a Ready task with no link inserts `[[work#^id]]` under the typed Pomodoro, sets Next, stamps fresh, and reports `insert`. A second run is `already` and does not write a second bullet.
- The same draft with the day file deleted refuses, and the task line is unchanged.
- `%o:hide` and `%o:off` still succeed with the day file deleted.
- `Buy milk %o:agent` with no `-i` refuses `agent_inbox_required` and writes no inbox task. `-i 1=work` files `work.md`, mints an id, tags, and links.
- `-i 1=` and an inbox destination refuse. An already-Next task in `gkeep_inbox.md` is a candidate.
- A Blocked target gains `#agent` and no link, with `skipped` / `blocked`.
- Two open untyped Pomodoros on the Mac path require a choice. One typed task creates `— TYPE` only when that is the existing placeholder rule.
- Over cap links and sets the Today-walk excess.
- Claim of an unlinked, homed task inserts one link. Claim of an inbox task, or of two ambiguous sessions, returns `skipped` and still binds. A replay is byte-identical.
- TODO confirmation still runs last, and a no writes nothing, including no move.
- An agent signature still cannot add `#agent` (`agent_request_refused`), so it never gains this link either.

## How Bryan checks

Arm a Ready task that has a home and a block ID with `@route+id %o:agent`. The capture sentence says `on today` under the current Pomodoro, and that Pomodoro gains one `[[note#^id]]` bullet. Arm `Something %o:agent` with no route: the panel asks for a project or area and offers no inbox. The task never appears in `mac_inbox.md`.

## Open points, with defaults

1. **Should a gate reply or a review return also pull the task onto today?** Default: no. The arm and the claim cover the goal. A later touch uses the existing link toggle.
2. **Should Keep's `#+name` landing link at import when the destination is a real project?** Default: no. The claim backstop links when the agent starts. An unattended import should not fill today's Pomodoro while the phone is the one capturing.
3. **Should the sibling `!!` draft (clear Task Links for every task that has an agent) ship with this?** Default: no. It becomes more useful once these links exist, and it is a different gesture.

## How sure I am

Checked in this workspace and the opened sase and sase-bob trees: the tag-only test and capture docs, bind's lane and work-log write, anchor's mint, intake's settle-then-anchor order, the inbox-route candidate rules, typed Pomodoro placement, the link cap, and the Task Card / Delegate arm paths. Checked in the vault, read-only: today's daily note contains `[[sase_bob#^auto-agent-task-link]]`, and the task line is In Progress with a pickup at 15:23. I did not trace which gesture wrote that bullet, and I did not run a capture fixture.
