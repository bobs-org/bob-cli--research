# Linking report reading tasks to the agent tasks that asked for them

*Research for bead `bob-cli-188` (`sase_bob.md#^link-ref-agent-tasks`) · researcher `cld` · 2026-12-26*

## Answer

**Build it, with an unlabelled link as you proposed. Change one thing: `bob ref create` must write the link when it creates the reading task. The hook should not add it afterwards.**

- **It is worth building.** 28 reports came out of `#agent` research swarms from December 21 to 26. You linked 27 of them by hand to exactly the task the swarm was launched for, and all 27 say `implemented by`.
- **A follow-up command would fail.** Since December 25, athena and apollo queue new reading tasks for the Mac to write. When the hook finishes, the reading task is not in its note yet, so `bob task relate` has nothing to link.
- **The change is small.** It needs one new `bob ref create` option in bob-cli and about 25 lines in your chezmoi hook. sase, sase-bob, and bob-plugins stay as they are.

The keys afterwards are `Ctrl+Shift+L`, `Ctrl+Enter`, `Tab`. The third key matters: `Enter` there keeps the plain link.

## What happens today

1. A swarm commits its report. The `research-highlights` file hook runs `bob_research_capture`, which is in your chezmoi repo. This is a SASE *file hook*, not the commit hook (`commit_hooks.before` runs `sase_git_fix`).
2. The script calls `bob ref create … -g <agent> -u <url>`, so the reference already records which agent wrote it.
3. Bob files the PDF and the reference note. On a server it queues the reading task, and the Mac adds it to the note.
4. You read the report, open Links, search for the agent's task, and label the link `implemented by`. That label also closes the reading task.

Only the search in step 4 can be automated safely.

## Evidence

I matched each credited agent name to its agent note, read that note's `task`, and compared it with the links you made. All of this was read-only.

| Reports | Count | Your link |
| --- | --- | --- |
| From `research.<bead>.final` or `.linker`, with an agent note | 28 | 27 to the matched task, all `implemented by`; 1 has no link |
| All credited reports whose agent has a note, including the 28 | 35 | 32 to the matched task; 1 to another task; 2 have no link |

- **The match is good but not perfect.** Of the 33 linked reports, 32 point where the rule says. The exception is `sase-23j`: its agent worked on `^settle-ci-repairs`, and you linked the report to `^release-next-version`.
- **You already do this by hand.** `bob_macro_agnostic_recipes` is unread and carries a plain link to `^q-macro-agnostic`.
- **The link has to be there early.** Those 28 reading tasks closed a median of 45 minutes after creation, and the fastest took 5. An hourly job would often be too late.
- **71 credited reports have no agent note.** Nothing in Bob names their task, so they keep today's manual flow.

## Critique of the plan

**Right: no label.** `implemented by` is in `relations.complete_labels`, so committing it closes the reading task. Applied automatically, it would either close a report you have not read or leave an open task with a closing label. Meeting notes already refuse closing labels at creation. A plain link also makes a wrong guess harmless.

**Right: from the reading task to the agent task.** All of your links go this way. Bob then adds the reverse `LINKED FROM` line, so the agent's task gets a link to its report.

**Needs changing: where the link is written.** Changing only the hook is not enough, because of the queue described above. I confirmed that the queue is active, and that `bob task relate` fails with `relate_plan_failed` when the reading task is missing. Waiting in the hook is no fix, because the Mac may be asleep.

**The keystrokes are one longer than your note says.** After `Ctrl+Shift+L` and `Ctrl+Enter`, the first row is "Plain link (no relation)". `Tab` takes the top suggestion, which is `implemented by` (334 uses). I read this in the plugin code and did not run it in Obsidian.

## Changes to the requirements

1. **Write the link at creation**, in the same step as the reading task.
2. **Match on the agent note, not the `#agent` tag.** Bob removes the tag when an agent picks the task up. The note keeps the task's address and follows it when it moves.
3. **Cover every agent that writes a report**, not only swarms. The same rule matched single agents such as `sase-244` and `dev-1v--1`.
4. **Write it once.** If you remove the link, nothing puts it back. Replacing a PDF leaves the task alone; a reread creates a new task, which gets its own link.
5. **Never block a capture.** If no task is found, file the report as today and say so in the hook log.

## Recommended solution

### bob-cli: `bob ref create -R, --relate-to <TASK>`

- Takes `note:block-id` or `[[note#^block-id]]`. `-R` is free.
- When the reading task is created, it gets one child line:

  ```markdown
  - [ ] #task #ref [[ref/chat/some_report|Some report]] … ^ref-some-report
  	- 🪢 **LINKS:** [[sase_bob#^link-ref-agent-tasks]]
  ```

- **Follow the meeting-notes code.** `meeting_birth.rs` already creates a reading task with a `LINKS` line, passed through `extra_children` in `sync.rs`. The queue stores the task and its children as plain text, so its format does not change and the Mac needs no new operation type.
- **Keep the target in the PDF marker**, as meetings do with `event`. Otherwise a PDF that waits in `xlib/` loses its link. Do not copy it to the reference note, where it would go stale when the task moves.
- **Look up the target with queued changes included.** The agent task's own block ID can still be in the queue while the Mac sleeps. The meeting code checks only the file, so copying that check would drop valid links.
- If the target cannot be found, warn, create the task without a link, and exit 0.

`bob task reconcile` adds the `LINKED FROM` line on its normal 15-minute run. Your keystrokes do not depend on it.

### chezmoi: `bob_research_capture`

Look for an agent note with `bob agents show -a <name> -f json`, and use the first one that has a `task`:

1. the agent's exact name;
2. the name without a `--…` suffix;
3. for `research.<id>.<member>`: `<id>`, then `research.<id>.plan`, then `research.<id>.final`.

Pass the result as `--relate-to`. Check first that this bob supports the option, as the script already does for `-g` and `-u`. The two repos can then ship in either order. Do not filter on the agent's state: you linked the report of a dropped run (`sase-249`) too.

### Tests that matter

- The link arrives when the task is written directly, when it is queued on a server, and when the PDF waited in `xlib/`.
- The target is in the same note, archived, missing, or has a queued block ID.
- An overwrite adds nothing, and a reread adds one link.
- The hook handles each name form, a missing note, and an older bob.
- `scripts/dev/ref_agent_acceptance` gains a case for the full chain.

### How you check it

Launch a research swarm from a Bob task. When its report shows up, the reading task should already have a `LINKS` line that names your task. Press `Ctrl+Shift+L`, `Ctrl+Enter`, `Tab`: the label becomes `implemented by` and the reading task closes.

## Alternatives I would not choose

| Alternative | Why not |
| --- | --- |
| Run `bob task relate` in the hook | The reading task is usually still queued on athena and apollo |
| Let Bob work it out from `-g` | Smallest change and a close second. But Bob would have to know how SASE names agents, which both repos rule out, and a credit option would gain a hidden effect |
| Have sase-bob add the link on its tick | It needs a new queued write type, and it can arrive after you have read the report |
| Add a `sase bob` command for the lookup | Cleaner ownership, but only one script needs it. Move the lookup there when a second one does |
| Export the bead ID from sase to file hooks | Sturdier than parsing names, but only some of this week's runs record one, and the names were enough for every match here |
| Label the link automatically | It closes or mislabels unread reports |
| Show the connection without storing it | `Ctrl+Shift+L` works on stored links |

## Risks

- **An occasional wrong target**, about 1 in 33 so far. Press `Ctrl+Shift+L`, then `Enter` on the link to remove it.
- **An extra note on beads.** sase-bob's documentation says that a linked task without a bead adds one "Linked since dispatch" note after the run ends. Your manual links should trigger the same note. I found none on the seven beads I checked. If they become noise, sase-bob could skip reading tasks.
- **No disturbance to running agents.** Managed link lines are not part of the task text that sase-bob watches, so the new `LINKED FROM` line does not count as a task change.

## Governing decisions

- `decisions:servers-queue-note-writes`: the reason the link must be written at creation.
- `decisions:references-are-ingested-at-birth`: the creating host files the reference.
- `decisions:relation-labels-carry-descriptions`: a plain link needs no description.

None of them has to change. A short new record is worth adding: *a report's reading task links its agent's task at creation, without a label, once.*

## Sources

- **bob-cli:** `src/native/highlights_ref/{meeting_birth,reading_queue,reading_execute,sync}.rs`, `src/native/note_queue/reading.rs`, `src/native/agents/queued.rs`, `docs/task-relations.md` (§4, §7, §8, MD9), `docs/highlights-create.md`, `docs/agents.md`
- **chezmoi:** `home/bin/executable_bob_research_capture`, `home/dot_config/sase/sase.yml`, `home/dot_config/bob/config.yml`
- **sase-bob:** `src/bob_sase/{fanout,swarm_owner,late_links}.py`, `docs/bob-contracts.md`, `docs/dispatch.md`
- **sase:** `docs/reference/config/prompts-and-tools.md`, `src/sase/file_hooks/runner.py`
- **bob-plugins:** `plugins/bob-navigation-hotkeys/src/{426-picker-relation-stage,428-picker-relation-label-vocabulary,450-picker-keydown}.js`
- **Live, read-only:** `bob ref list`, `bob agents list`, `bob query`, `bob relations list`, `bob vault-sync status`, `bob task relate --dry-run`
