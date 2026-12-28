# Closing a task when the task it waits on is done

*2026-12-28 · researcher cld · for `bob-cli-195` (`bob.md#^closed-after-2`) · research only, nothing is built*

## Answer

**Build it, with one important change to your 22:08 note.** Use `closed after` by default for reports
from agents that did work. Do not use it for reports that answer a **question**, because you often read
those after you close the question. A default there would mark unread reports as `read`.

The rest is a small feature:

- A link labelled `closed after` does nothing when you add it.
- When you finish the other task through Bob, Bob closes the waiting task too and tells you.
- If closing the waiting task by hand would have asked you something, Bob leaves it open and says why.
- One planner in bob-cli decides this for every app. Obsidian asks bob; it does not get its own copy.

Two choices are yours. They are under [Your call](#your-call).

## What you would see

Below, the **waiting task** is the one the label is written on. The **other task** is the one it links to.

An agent files a report. Its reading task arrives already linked:

```markdown
- [ ] #task #ref [[ref/chat/some_report|Some report]] … ^ref-some-report
  - 🪢 **LINKS:** closed after [[bob#^build-it]]
```

You read it whenever you like, and you can close it early with `Ctrl+Enter`. You no longer need to relabel it
to `implemented by`. If you do nothing, it closes when you accept the agent's work:

```text
✓ Build it · also closed “Some report”
```

If Bob holds it back, the same notice says so:

```text
✓ Build it · “Some report” stays open: it still waits for “Ship it”
```

## Is it a good idea?

Yes. Today your only choice is to close the reading task early, usually with `implemented by`. I counted
every link in the vault on 2026-12-28 (673 links).

| What I found | Number | What it means |
| --- | ---: | --- |
| `implemented by` links that sit on a `#ref` reading task | 339 of 344 | This is a feature for reading tasks. Keep it small. |
| How long the first task was closed before the other one | 22 hours (median of 75 `implemented by` pairs) | You close early because nothing closes later |
| Reading tasks marked Done whose other task ended up cancelled | 14 of 339 | Those are wrong today |
| Other tasks that were themselves closed by a link, such as `verified by` | 26 of 339 | Bob must follow the replacement |
| Tasks finished Dec 23–27 through a Bob gesture | 216 of 217 | Acting at the moment of the close is reliable |

The last row counts tasks with a `closed_at` minute, which Bob writes only when it witnesses the close.

**The cost.** Waiting tasks stay open, so they stay in your lists. If the `implemented by` tasks since
December 17 had waited instead, about 9 would have been open at a time, and 20 at most. You can close any
of them early.

**When not to use it.** If the first task is only a piece of the second, make it a requirement. If its own
work is finished now, `implemented by` is still right.

## The finding that changes your default {#questions}

I matched each report to the task its agent worked for, then compared when each one closed.

| The agent's task was… | Report closed first | Report outlived the task |
| --- | ---: | ---: |
| Work (build, plan, research) | 40 | 1 (this feature's own first report; its task was replaced) |
| A question | 3 | **6** |

One example: you closed `q-macro-agnostic` at 14:34 on December 26. By 15:23 its report was in that day's
Pomodoros, and the next day's note says "Finish reading research on macro-agnostic sase blocks!". With
`closed after` as a blanket default, Bob would have marked that report `read` at 14:34 and it would have
left your list.

The question sample is small (9), but it points one way, and the mistake is quiet. A finished question
means you have the short answer. It does not mean you have read the report.

## Changes to your requirements

| # | You asked for | I recommend | Why |
| --- | --- | --- | --- |
| 1 | `closed after` by default on reports from agents | The same, **except when the task is a question**. Those keep today's plain link | 6 of 9 question reports outlived the question |
| 2 | Close when the other task is **closed** | Close when it is **done**. If it is cancelled, leave the waiting task open and name it | Cancelled work finished nothing, and a silent close can lose a task |
| 3 | — | If the other task was replaced, wait for its replacement | 26 of 339 were closed by a link. `starts after` agents already follow replacements this way |
| 4 | — | With several `closed after` links, wait for all of them | One finishing says nothing about the others |
| 5 | — | Close only what needs nothing from you ([list below](#held)) | A cascade must never skip a question you would have been asked |
| 6 | — | Linking by hand to a task that is already done closes the waiting task at once, and the label row says so first | Otherwise that link could never do anything |
| 7 | — | A report that arrives after its task is done stays open | Filing a report is not you saying it is dealt with |

Rows 1 and 2 change what you wrote. The rest fill gaps.

## The rule

> When a Bob gesture finishes a task, Bob closes each open task whose `closed after` links are now all
> finished, if they were not all finished before.

- **Finished** means Done. If a link such as `verified by` or `superseded by` handed the work on, it means
  the task it was handed to is finished. This applies to labels with `dependents: move`, plus merges.
- **It fires once.** Bob compares before and after the gesture. If you reopen the waiting task, it stays open.
- **Chains work.** If A waits for B and B waits for C, finishing C closes all three. A loop is harmless,
  because the label never blocks anything.
- **One shared minute.** Tasks that close together get the same `closed_at`.
- **Tasks that depended on the waiting task are unblocked,** as for any close.

### What Bob leaves open {#held}

Bob closes a task for you only if closing it by hand would ask you nothing and leave nothing unfinished.
So it stays open, with the reason, when it:

- still depends on another open task
- has an open requirement
- repeats
- is a question, an email task, or a calendar event
- has an agent that is requested or running
- is a project with open tasks

None of the 339 reading tasks above had open requirements, repeated, or had an agent. So this list should
almost never show up for reports, and it keeps the feature simple: no extra cards, no merged questions.

## How to build it

### One planner, in bob-cli

This is where I would choose differently from the usual pattern of a Rust rule with a JavaScript twin.

Your latest decision on a close that spreads across notes, `decisions:project-cancel-takes-its-work`,
rejected a twin, because two engines would drift and the plugin had no room for a planner. Drift is the
bigger risk here: the rule needs replacements, chains, and every reason to hold a task. Room is limited too.
`task-status-cycler` has 60 KB left under its size limit, and the navigation plugin has 14 KB.

| Where you finish a task | What happens |
| --- | --- |
| Capture: `!`, closing a Pomodoro, `implemented by` and similar | The waiting tasks join the same all-or-nothing write |
| Accepting an agent's work (`bob agents accept`) | They join the same locked change |
| Obsidian: `Ctrl+Enter`, `Alt+]` | The close happens as now. Then Obsidian saves the note and runs `bob task close-after` |
| By hand | `bob task close-after bob:build-it`, with `-d` to preview. It closes whatever is ready, even a task you had reopened |

The Obsidian side has one entry point. Every Bob close I traced there ends in `finalizeClosedTasks` in
`task-status-cycler`. It should call bob only when some open task has such a link, so an ordinary close
costs nothing extra. Bob reads every relation in the vault in about 0.1 seconds (one run on apollo).

**If bob fails or is missing,** the other task stays closed, the waiting task stays open, and the notice says
so. You can then run the command by hand.

### Where it plugs in

| Piece | Seam |
| --- | --- |
| Config list | `src/native/config/relations.rs`: one more list through `parse_effect_labels`, in the same overlap check |
| Following replacements | `src/native/agents/waits.rs`, `replacements`. Share it rather than copy it |
| Closing one task | `complete_task_tree` in `src/native/task_complete/tree.rs`. A Blocked waiting task needs the `Explicit` policy, after checking that no other prerequisite is open |
| Agent accept | `settle_bound_task` in `src/native/agents/accept.rs` |
| Command shell | Copy `src/native/task_relate.rs`: lock, dry run, retry, one commit |
| Obsidian call | A ledger-tools API like `projectLifecycle` and `taskRelate`. Save first, as the Took card does (`164a-plugin-completion-took-settle.js`) |
| Reverse wording | `closed after` ↔ `closes` in `task_relations/inverse.rs` and its JavaScript copy |

`docs/task-relations.md` needs a new section, and its "closes never act on relations" lines need changing
(§2 and the table in §8). The change deserves its own decision record.

### The report default

`bob ref create -R` already writes the link when the reading task is born. It only needs a label.

- Add `highlights.report_task_relation`, next to the existing `highlights.annotation_task_relation`.
- `-R` already reads the other task's line, so it can check there whether it is a question
  (`questions::is_question_task`) and write a plain link if so.
- The queue from server to Mac stores the finished line as text, so it does not change. Neither does your
  chezmoi hook script.
- Do not backfill. Only two open reports would get the label today, and you can relabel those by hand.

### Config, in chezmoi

```yaml
relations:
  # Linking S with one of these labels to T closes S when T is done. Nothing
  # happens when the link is added, unless T is done already.
  close_after_labels: [closed after]
highlights:
  # The label a report's reading task gets for the task that asked for it.
  # A question's report keeps a plain link. Unset keeps every link plain.
  report_task_relation: closed after
```

Then give the label its sentence:
`bob relations describe "closed after" "It is finished once the other task is, and closes with it."`

Land this last, after bob-cli, the plugins, and the Mac badge. I tested today's bob in a throwaway vault: it
ignores `close_after_labels` without a warning, and the link does nothing. So an older machine is safe.

### Words on each surface

Keep it calm: the Done green appears only when something closes now. Waiting is grey.

| Where | Text |
| --- | --- |
| Label list | `closed after   ✓ completes later   ⇄ closes` |
| Before you press Return | `✓ Completes “Some report” when “Build it” is done` |
| …the other task is done already | `✓ Completes “Some report” now · “Build it” is already done` |
| …it was replaced | `✓ Completes “Some report” when “Build it v2” is done · it replaced “Build it”` |
| …it is cancelled | `“Build it” is cancelled · “Some report” would never close by itself` |
| On the other task's `LINKED FROM` chip | `closes “Some report”` |
| On the Agent Card, above Accept | `Accepting also closes “Some report”` |
| When you cancel the other task | `“Some report” was waiting for this · still open` |

The Agent Card line matters most. It shows the effect before you press the button.

### Undo

Reopening the other task should bring back what closed with it, or a mistaken `Ctrl+Enter` would lose tasks.
Use the guarded Undo that Obsidian already has for `bob task relate`: it restores a waiting task only if you
have not edited it since. After a restart, the notice names the tasks that stayed closed.

### Tests that matter

1. Finishing the other task by each route closes the waiting task once, with the same minute.
2. Reopen the waiting task and run reconcile: it stays open.
3. A replaced task holds the close until the replacement is done.
4. Every reason in the [held list](#held) leaves the waiting task byte-identical.
5. A question's report is born with a plain link, and a work report with `closed after`.
6. If the second write fails, the other task is closed and the waiting task is open, never the reverse.

## Alternatives

| Option | Verdict |
| --- | --- |
| **Embed the report under the agent's task** (`![[note#^id]]`) | Works today, even across notes; I tested it. But the task is drawn in full there, and Blocked tasks are skipped. |
| **Close reports on Accept, with no label** | Smallest. But the link would not show it, you could not opt out per task, and it would hit question reports. |
| **A background check that closes it later** | Rejected. It would close a task again each time you reopen it, and would have helped 1 of the last 217 closes. |
| **A timing option on `complete_labels`** | Rejected. That list means "closes now". Mixing two times in it is easy to misread. |
| **Ask each time, like `starts after`** | Rejected. You answered when you chose the label. |
| **The same rule written twice, in Rust and JavaScript** | Rejected, for the reasons under [One planner](#one-planner-in-bob-cli). It would give one `Ctrl+Z` and work on mobile. |

## Limits

- Closing the other task without Bob does nothing. That covers a raw checkbox click, a phone, or a calendar
  event that Bob settles later. The waiting task's chip then shows the other task as done.
- In Obsidian the waiting task closes a moment after the other one, not in the same `Ctrl+Z`.
- The Took card asks only about the task you closed. A waiting task's link in today's plan is just struck.
- A pair of tasks holds one label. Relabelling to `implemented by` replaces `closed after` and closes now.

## Compared with the earlier report (bead 194)

I checked its numbers with my own script. The main ones agree. I also agree with its rules on Done only,
replacements, waiting for all links, and no background check. I differ on three points:

- **Reports by default.** Your note came after that report, so it does not cover the question problem.
- **One planner.** It recommends a second copy in Obsidian and rejects calling bob. The project-cancel
  decision points the other way.
- **Requirements.** It adds the waiting task's requirements to the same card. I would hold the task open.

## Your call

1. **When the other task is cancelled, should the waiting task close too?** I recommend no: leave it open
   and name it. Eight of the 339 were cancelled with no finished replacement, so either answer is cheap.
2. **Should reports that answer a question keep a plain link?** I recommend yes.

An optional one: `closes after` would pair with `starts after` and read true while the task is still open.
No link uses either label yet, so choosing now is free. I kept `closed after` because you named it.

## Recommended solution

Add `relations.close_after_labels` and the command `bob task close-after`, with one planner in bob-cli that
capture, Accept, and Obsidian all use. It closes a waiting task when the other task is done, follows
replacements, waits for every link, and leaves open anything that would have needed you. Give `-R` a
configured label, and keep question reports on a plain link. Set both to `closed after` in chezmoi, last.

## Sources and method

- **Vault, read only.** I parsed every `LINKS` line and task field in `~/bob` on 2026-12-28. For the
  [question table](#questions) I read `agent:` from each `ref/chat` note, found that agent's note, and took
  its `task:`. That gave 58 reports. One work report closed on the same day as its task with no recorded
  minute, and I left it out. In the other 7, both tasks are still open.
- **Tested** in a throwaway vault with bob `0.10.0+321.g941629f`: today's bob ignores the new config key, and
  closing a task closes a task embedded from another note.
- **Read, not run:** the Obsidian and Mac code. Bundle room and seams are from bob-plugins `caef84ee`;
  bob-cli is `747567317`.
- **Contracts:** `docs/task-relations.md` §§2, 8, 18, 20, 23, 24; `docs/highlights-create.md` "Link to the
  task that asked"; `docs/task-instants.md`.
- **Decisions:** `project-cancel-takes-its-work`, `agents-wait-on-their-tag`, `unblocked-tasks-are-offered`,
  `relation-labels-carry-descriptions`, `closing-a-planned-task-asks-how-long-it-took`,
  `task-reqs-are-met-with-their-task`, `servers-queue-note-writes`.
- **Earlier research:** `research:202612/closed_after_relation_label/closed_after_relation_label.md` and
  `research:202612/link_reports_to_agent_tasks/link_reports_to_agent_tasks.md`.
