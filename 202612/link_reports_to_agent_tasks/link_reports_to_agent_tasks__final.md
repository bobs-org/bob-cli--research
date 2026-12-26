# Link each report's reading task to the agent task that asked for it

> **Research query:** Should Bob automatically link a new `#ref` reading task to the Bob task whose
> `#agent` run produced the report? If so, what is the best way to do it, what should change in the
> original plan, and what do you recommend?

Lead report for bead `bob-cli-188` (`sase_bob.md#^link-ref-agent-tasks`), 2026-12-26. It merges four
independent reports (cdx, cld, grk, gem) with my own checks of the code, the vault, and the hook logs.

## Bottom line

**Build it.** It is a good idea, and a small one. Your two main choices are right: the link has no label,
and it points from the reading task to the agent task.

**Change one thing: write the link when the reading task is created, not in a second step.** Your servers
no longer write reading tasks into notes. They queue them, and the Mac adds them later. When the hook
finishes, there is no reading task to link yet.

The work is one new option on `bob ref create` and a short lookup in your chezmoi hook. sase, sase-bob,
and bob-plugins stay as they are.

## What you would see

A new report's reading task arrives with the link already on it:

```markdown
- [ ] #task #ref [[ref/chat/some_report|Some report]] … ^ref-some-report
  - 🪢 **LINKS:** [[sase_bob#^link-ref-agent-tasks]]
```

After you read the report, put the cursor on that task and press:

1. `Ctrl+Shift+L` to open Links. The agent task is already selected.
2. `Ctrl+Enter` to change its label.
3. `Tab` to take the top suggestion, which is `implemented by` today (334 of your 541 links).

**The third key is the one your note left out.** `Enter` at that point keeps the link plain. I read this in
the plugin code and did not run it in Obsidian.

`implemented by` also closes the reading task and moves any open tasks that wait on it to the agent task.
That already happens today when you add the label by hand.

The agent task gets a `LINKED FROM` line pointing back at its report, so you can go either way.

## Is it worth building?

Yes. You already make this link by hand almost every time. I matched every credited report in `ref/chat`
to its agent note, then compared that note's task with the link you made.

| Reports whose agent has a note | Count | Linked to that exact task | Rest |
| --- | ---: | ---: | --- |
| Research swarms | 30 | 28, all `implemented by` | 1 is unread, 1 has no link |
| Single agents | 6 | 4 (3 `implemented by`, 1 plain) | 1 links to another task, 1 has no link |

- **The match is reliable.** 32 of the 33 linked reports point where the rule would. All four researchers
  found the same pattern. Their totals differ by one or two because they counted slightly different names.
- **The slow part is finding the task.** That is the part a program can do safely. Choosing the label is
  your judgment that the report is dealt with.
- **It has to be early.** cld measured a median of 45 minutes from a report's arrival to you closing it, so
  an hourly job would often be too late.
- **71 other credited reports have no agent note.** Nothing in Bob says which task they came from, so they
  keep today's manual flow.

## Critique of the original plan

| Your idea | Verdict |
| --- | --- |
| A link with no label | **Right.** `implemented by` closes its task, so adding it at birth would misstate an unread report. It would also break your shortcut: choosing the same label again does nothing, so the task would never close. |
| From the reading task to the agent task | **Right.** Closing labels act on the task they are written on, and all 32 of your links go this way. |
| Change how the hook calls `bob ref create` | **Right place, with a new option.** It is a SASE *file hook* (`research-highlights`, which runs `bob_research_capture` from chezmoi), not the commit hook. |
| Match tasks tagged `#agent` | **Needs changing.** Bob removes the tag when an agent picks up the task. The agent note keeps the task's address, and follows it when the task moves or is archived. |

The figure shows why the link has to be part of the create step.

```mermaid
---
title: "When does the reading task get its link?"
accTitle: "How the link reaches the reading task"
accDescr: "The hook finds the task, Bob on the server queues the reading task with its link, and the Mac adds both to the note later."
config:
  sequence:
    actorMargin: 30
    messageMargin: 24
---
sequenceDiagram
  autonumber
  participant H as Research hook
  participant S as Bob on the server
  participant M as Bob on the Mac
  H->>S: Which task started<br/>this agent?
  S-->>H: The task's address
  H->>S: Create the reference<br/>with that link (new)
  S->>S: File the PDF,<br/>queue task + link
  Note over H,S: The hook ends here.<br/>No note has the task yet.
  S->>M: Git sync, once<br/>the Mac is awake
  M->>M: Add the task,<br/>link on it
```

*The reading task reaches its note only after the hook has ended, so the link has to travel with it.*

## Changes to the requirements

1. **The link is written at creation,** in the same step as the reading task.
2. **The match uses the agent note,** not the `#agent` tag.
3. **Every agent with a note counts,** not only research swarms. A wrong guess is a plain link that does
   nothing and takes two keys to remove.
4. **The link is offered once.** If you remove or relabel it, nothing puts it back. Replacing a PDF leaves
   the task alone. Reading a report again creates a new task, which gets its own link.
5. **A missing match never blocks a report.** It is filed as it is today, and the hook log says why.
6. **Old reports are not backfilled.**

## Recommended design

### bob-cli: `bob ref create -R, --relate-to <TASK>`

- **Input.** `note:block-id` or `[[note#^block-id]]`. There is no label argument, so nothing can close a task
  by accident. `-R` is free on this command.
- **Where it is written.** Add one child line through `ReadingInsertInputs.extra_children`
  (`sync.rs:2946`). Meeting notes already put their `LINKS` line there. Both the direct write and the server
  queue use it, and the queue stores the lines as plain text. The queue format does not change, and the Mac
  needs no upgrade first.
- **How it gets there.** Pass it beside `birth_minute`, which already carries one-time facts from create to
  birth (`create.rs:319` → `intake.rs:192` → `model.rs:47` → `sync.rs:2872`). Apply it only in the
  `Insert` branch, and only when `kind == ReadingTaskKind::Birth`. Both checks matter: an adopted task is also a
  `Birth`, and a reopened one is also an `Insert`. Overwritten, adopted, and reopened tasks then stay as they are.
- **Always write the note name in the link.** Use `cross_note_link`, not `canonical_link`. The short form
  `[[#^id]]` is wrong if the Mac adds the task to a different note than the server planned, which
  `note_queue/reading.rs` allows. `cross_note_link` exists for this case.
- **Look up the target with queued changes included** (`note_queue::Projection`). The agent task's own block
  ID may still be queued while the Mac sleeps. The meeting code reads only the file and matches the ID as a
  substring, so do not copy that check.
- **When it cannot link.** A malformed address exits 2 before any work. A task that cannot be found, or the
  reading task itself, prints a warning and files the report without a link. Books and meetings ignore the
  option with a warning.
- **Output.** Print the linked task, and add a field to the dry-run JSON.

### chezmoi: `bob_research_capture`

1. Take the name in `SASE_FILE_HOOK_AGENT`, before the script swaps the linker for the lead. Try these in
   order:
   - the exact name, which also covers agents you bound by hand;
   - the name without a `--…` suffix, such as `dev-1v--1`;
   - for `research.<bead>.<role>`, the `<bead>` part.
2. Run `bob agents show -a <name> -f json` and use the first `agent_note.task`. It answers in about 15 ms.
3. Pass it as `--relate-to` on a first capture or a reread, not on an overwrite.
4. Check that `bob ref create --help` lists the option, as the script already does for `-g` and `-u`. The two
   repos can then ship in either order.
5. Any failure, timeout, or missing note means no link. Never retry the create.

Do not filter on the agent's state. You linked the report of a dropped run (`sase-249`) too.

**This lookup misses, but does not guess.** All 137 dispatched agent notes are named exactly after their
bead. A name that parses wrongly finds no note, so the report is simply filed without a link.

## Where the reports disagreed

| Question | Positions | Decision |
| --- | --- | --- |
| How to find the task | cld, grk: read it from the agent name. cdx, gem: have sase export the bead ID. | **Agent name.** Since December 24, sase has recorded the bead on all 37 lead, linker, and planner runs I could check on apollo, and it equals the one in the name every time. The export would add a repo and change no result today. |
| What the notes are called | cld also tries `research.<id>.plan` and `.final`. grk says those notes do not exist. | **grk is right.** Only the bead's own name is needed. |
| Queue format | cdx: a new version that checks the claim on the Mac. Others: no change. | **No change.** cdx's concern is real, but writing the full note name fixes most of it (see Limits). |
| PDFs left in `xlib/` | cld, gem: store the target in the PDF. cdx: keep it in local state. | **Neither.** All 155 successful December captures on apollo were filed at once. A late one loses its link, as it already loses its creation time. |
| Which agents | cdx: research only. Others: all. | **All.** Research links were exact 28 of 28 times, single agents 4 of 5. |
| sase-bob | gem: a new `resolve-task` command. | **Not now.** One script needs it. |

## Alternatives I would not choose

- **Run `bob task relate` from the hook.** It fails on athena and apollo, where the reading task is still
  queued.
- **Let Bob work it out from `--agent`.** Bob would have to know how SASE names its agents, and an option
  that gives credit would gain a hidden effect.
- **Add the link later from sase-bob.** It needs a new kind of queued change, and often arrives after you
  have read the report.
- **Add `implemented by` automatically.** It would misstate unread reports.
- **Change the picker so `Enter` picks `implemented by`.** `Tab` already does it, and `Enter` should not
  close a task by surprise.

## Limits and risks

- **The target can move before the Mac adds the task.** If the agent task is moved or archived in that gap,
  the link is broken and needs fixing by hand. The gap is usually about a minute, or longer while the Mac
  sleeps.
- **A later dependency replaces the link.** If you make either task wait on the other, Bob drops the plain
  link, as it does for any plain link.
- **Beads may get one more note.** sase-bob's hourly check can add a "Linked since dispatch" note to the bead
  after its run ends. Your manual links can already trigger it. I found none on the five beads I read.
- **Running agents are not disturbed.** A link to another task does not count as a change to the task's text
  (`decisions:task-text-stays-live-on-its-bead`).
- **A change to swarm names would stop the links without an error.** Reports would still be filed. If that
  happens, or a second tool needs the lookup, export sase's `launch_bead_id` to file hooks. Keep it out of
  the hook's batch ID, as cdx warns, or old reports could be captured again.

## Tests and rollout

- **bob-cli:** the link arrives on a direct write and through the server queue (`tests/cli/reading_queue.rs`).
  Also cover a target in the same note, an archived target, a target whose ID is still queued, a missing
  target, and a parent note renamed before the Mac syncs. An overwrite, adoption, or reopen adds nothing. A
  reread adds one link and leaves the old task alone. A plain link closes nothing.
- **chezmoi:** extend `tests/bash/bob_research_capture_test.sh` with each name form, a missing note, a
  timeout, an overwrite, and an older bob.
- **Whole chain:** add a case to `scripts/dev/ref_agent_acceptance`.
- **Docs:** `docs/highlights-create.md`, and a row in the writers table in `docs/task-relations.md` §8.
- **Rollout:** ship bob-cli on the daily release, then apply chezmoi on athena and apollo.

**How you check it:** start a research swarm from a Bob task. When its report arrives, the reading task should
already have a `LINKS` line naming your task. Press `Ctrl+Shift+L`, `Ctrl+Enter`, `Tab`. The label becomes
`implemented by` and the reading task closes.

## Open questions, with defaults

| Question | Default |
| --- | --- |
| Link reports from single agents too? | Yes |
| Name of the option | `-R, --relate-to` |
| Hide reading tasks from sase-bob's late-link notes? | No, unless they become noise |
| Backfill old reports? | No. Use `bob task relate` for any you want |
| Record a decision? | Yes, one short record: *a report's reading task links to its agent's task at birth, without a label, once* |

## Recommended solution

**Build it in two parts.** Add `bob ref create --relate-to`, which writes one plain link as the reading task
is created. Then have `bob_research_capture` look up the agent's task and pass it in. Leave the label, and the
closing that comes with it, to you.

## Sources

**Decisions:** `decisions:servers-queue-note-writes` is why the link must travel with the task.
`decisions:references-are-ingested-at-birth` covers filing on the creating host.
`decisions:relation-labels-carry-descriptions` does not apply to a plain link. None of them has to change.

**Code read:**

- bob-cli `1e4e7f702`: `src/native/highlights_ref/{create,intake,meeting_birth,model,reading_execute,reading_queue,sync}.rs`,
  `src/native/note_queue/{projection,reading}.rs`, `src/native/task_dependencies/format.rs`, and
  `docs/task-relations.md` §2, §4–8, §18, §22, §23
- sase `667e4b5f0`: `src/sase/file_hooks/{dispatch,runner}.py`, `src/sase/agent/launch_bead.py`
- sase-bob `eafaa87`: `src/bob_sase/{claim,enforcement,late_links}.py`, `docs/bob-contracts.md`
- sase-research-artifacts `12d9110`: `provider.py`, `xprompts/research_swarm.md`
- bob-plugins `6f56d96a`: `426c-relation-label-rows.js`, `428-picker-relation-label-vocabulary.js`
- chezmoi: `home/bin/executable_bob_research_capture`, `home/dot_config/bob/config.yml`

**Live data, read only:** `bob ref list`, `bob agents list` and `show`, `bob relations list`, and, on apollo
only, the file-hook logs and agent metadata.

**Researcher reports:** `link_reports_to_agent_tasks__cdx.md`, `__cld.md`, `__grk.md`, and `__gem.md` in this
folder.
