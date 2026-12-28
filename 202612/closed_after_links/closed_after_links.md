# Close a task when the task it waits on is finished

> **Research query:** What is the best way to add support for a configurable relation label that causes a source
> task to be closed when the destination task is closed, so that the feature is intuitive, reliable, and beautiful?
> Critique the plan in general: is it a good idea, or would a different approach be better? Make any justified
> adjustments to the requirements, call them out clearly, and end with a recommended solution.

![Design proposal infographic titled Closed after: adding the link leaves both tasks open, and finishing the work in Bob can close the linked reading task too. The report waits for all of several links, waits for a replacement if the task was replaced, and stays open with a reason if the task was cancelled or your input is needed. 38 of 39 work reports closed before the work, so use closed after; 6 of 11 question reports stayed open after the question closed, so keep a plain link.](closed_after_links_infographic.png)

## Bottom line

**Build it, with two changes to what you asked for.**

1. **Reports that answer a question keep a plain link.** You [usually read those *after*](#what-the-vault-shows) you
   close the question, so a default there would mark unread reports as read.
2. **If the other task is cancelled, Bob leaves the waiting task open and tells you.** This one is
   [your call](#your-call).

The rest is small. A `closed after` link does nothing when you add it. When you finish the other task in
Bob, Bob finishes the waiting task too and says so. If closing the waiting task by hand would have needed
something from you, Bob [leaves it open and says why](#what-bob-leaves-open).

[One planner in bob-cli](#one-planner-in-bob-cli) should make that decision for every app. Nothing is built yet.

## What you would see

In this report, the **waiting task** holds the label. The **other task** is the one it links to.

An agent files a report, and its reading task arrives already linked:

```markdown
- [ ] #task #ref [[ref/chat/some_report|Some report]] … ^ref-some-report
  - 🪢 **LINKS:** closed after [[bob#^build-it]]
```

The other task shows what will happen before you close it:

```text
🪢 linked from   closes (○ Some report)
```

You can still close the report early with `Ctrl+Enter`. If you leave it alone, it closes with the work:

```text
✓ Build it · also closed “Some report”
```

When Bob holds it back, the same line gives the reason:

```text
✓ Build it · “Some report” stays open: it is in today's plan
```

## Is it a good idea?

Yes, for reading tasks. Of your 344 `implemented by` links, 339 sit on a `#ref` reading task.

### What the vault shows

| What the vault shows | Number | What it means |
| --- | ---: | --- |
| Reports for **work** that were closed before the work was | 38 of 39 | Finishing the work is a safe moment to mark them read |
| Reports for a **question** that outlived the question | 6 of 11 | The same default would be wrong here |
| Usual gap between closing a work report and closing the work | about 23 hours | You close reports early because nothing closes them later |
| Agent tasks you finished with the Agent Card's **Accept** | 4 of 132 | You nearly always close the task itself, so that path matters most |
| Reports added after their task was already closed | 1 of 61 | A late report is rare |

I rebuilt the first two rows with my own script, and they match what cld found (40 of 41, and 6 of 9). The
question sample is small, but the mistake would be quiet: the report would leave your list unread.
[Sources and method](#sources-and-method) explains how the rows were counted.

### What you gain and what it costs

**What you gain is modest.** Since `bob-cli-188`, one `Ctrl+Enter` already closes a report you have read.
This saves that step, and it stops a report from being marked done for work that later gets dropped.

**What it costs.** Waiting reports stay in your lists until the work is finished. If your recent
`implemented by` tasks had waited instead, about 9 would have been open at once, and 20 at most (cld).

**When to use something else.** If the first task is a piece of the second, make it a requirement. If its
own work is finished now, `implemented by` is still right.

## Changes to your requirements

| # | You asked for | I recommend | Why |
| --- | --- | --- | --- |
| 1 | `closed after` by default on reports from agents | The same, **except when the agent's task is a question** | 6 of 11 question reports outlived their question |
| 2 | Close when the other task is **closed** | Close when it is **done**. If it is cancelled, leave the waiting task open and name it | See [your call](#your-call) |
| 3 | — | If the other task was replaced, wait for its replacement | It happened last night: `closed-after` was replaced by `closed-after-2`, and its report is still useful |
| 4 | — | With several `closed after` links, wait for all of them | One finishing says nothing about the others |
| 5 | — | Leave the waiting task open if closing it needs you ([list](#what-bob-leaves-open)) | Bob must not skip a question you would have been asked |
| 6 | — | Adding the link never closes anything, even if the other task is already done | One rule to remember. It also protects a report that arrives late |

Rows 1 and 2 change what you wrote. The others fill gaps.

## Your call

1. **When the other task is cancelled, should the waiting task be cancelled too?** I recommend **no**.
   - Cancelling a reading task records the report as `abandoned`. With this default on, an open report may be one you
     have already read, and Bob cannot tell.
   - I found no report that you abandoned because its task was cancelled. Of the four whose task was cancelled, three
     were already read and the fourth's task had been replaced.
   - The case for yes is real: it is closer to your words, and three of the four reports prefer it. It is also rare, so
     either answer is cheap.
2. **Should reports that answer a question keep a plain link?** I recommend **yes**.

## The rule

> When you finish a task in Bob, Bob also finishes each open task whose `closed after` links have now all
> been met.

- **Met** means the other task is Done. If it was handed on by a label that moves its dependents
  (`superseded by`, `verified by`, `implemented by` and so on) or by a merge, it means the replacement is
  Done. Agents that wait with `starts after` already follow replacements this way.
- **It fires once.** If you reopen the waiting task, it stays open. No background job closes it again.
- **Chains work.** If A waits for B and B waits for C, finishing C finishes all three. Each task is visited
  once, so a loop is harmless.
- **They share one minute.** Tasks that close together get the same `closed_at`.
- **The waiting task closes normally otherwise.** Tasks that depended on it are unblocked. It is never
  offered as your next task in the same step.

[The waiting-task checks diagram](#figure-waiting-task-checks) traces the order of the checks: links first, against the
original task or its replacement, and prompts or unfinished work only once every link is met.

<div id="figure-waiting-task-checks">

```mermaid
---
title: "Would Bob finish the waiting task?"
accDescr: "On a finish in Bob, check each closed after link against its original task or its replacement. All must be done and the waiting task must need no input and have no unfinished work."
config:
  layout: dagre
  flowchart:
    rankSpacing: 26
    nodeSpacing: 24
    wrappingWidth: 260
---
flowchart TD
  LINK["`**On completion in Bob**<br/>Check each “closed after” link`"]
  REPLACED{{"`**Linked task replaced?**`"}}
  NEW["`**Replacement**<br/>Use its status`"]
  ORIGINAL["`**Original task**<br/>Use its status`"]
  ALL{{"`**All targets Done?**`"}}
  WAIT["`**Leave open**<br/>Wait for the rest`"]
  SAFE{{"`**Input needed or<br/>work unfinished?**`"}}
  HOLD["`**Leave open**<br/>Show the reason`"]
  DONE["`**Finish together**<br/>Say what closed`"]
  LINK -.-> REPLACED
  REPLACED -.->|Yes| NEW
  REPLACED -.->|No| ORIGINAL
  NEW -.-> ALL
  ORIGINAL -.-> ALL
  ALL -.->|No| WAIT
  ALL -.->|Yes| SAFE
  SAFE -.->|Yes| HOLD
  SAFE -.->|No| DONE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class LINK,NEW,ORIGINAL,WAIT,HOLD focus
  class REPLACED,ALL,SAFE decision
  class DONE outcome
  class LINK,NEW,ORIGINAL,REPLACED,ALL,SAFE,WAIT,HOLD,DONE proposed
```

_Bob would follow replacements and finish the waiting task only when every target is Done and no prompts or unfinished work remain._

</div>

### What Bob leaves open

Bob closes a task for you only if closing it by hand would ask you nothing and leave nothing unfinished. So
it stays open, with the reason shown, when it:

- still depends on another open task
- has an open requirement or subtask
- is linked in one of today's unfinished Pomodoros
- repeats
- is a question, an email task, a calendar event, or a project
- has an agent that is requested, running, or waiting for your review

The Pomodoro row settles a disagreement. cdx would hold any task in progress, but a report you read last week
would then never close. cld would close even a planned one. A live link in today's plan is the clearest sign
that you are about to read it, and closing it by hand would normally open the Took card. Only 1 of the 61
reports I matched was ever linked in a December daily note, so this will rarely show up.

### Limits

- Finishing the other task without Bob does nothing. That covers a raw checkbox click, a phone, and a calendar event Bob
  settles later. The chip then shows the other task as done.
- A report still in the queue when its task closes arrives open and stays open.
- Two tasks share one label. Changing `closed after` to `implemented by` replaces it and closes the task now.

## Alternatives

| Option | Verdict |
| --- | --- |
| **Close reports on Accept, with no label** | Smallest, but it would almost never run ([4 of 132](#what-the-vault-shows)) |
| **Do nothing** | Reasonable. You would keep pressing `Ctrl+Enter` once per report |
| **A background check that closes it later** | Rejected. It would close a task again each time you reopened it |
| **Put the label in `complete_labels`** | Rejected. Those labels act the moment you add them |
| **Ask each time, as `starts after` does** | Rejected. You answered when you chose the label |
| **Embed the report under the agent's task** | Works today (cld tested it), but you edit the other note by hand each time |

## How to build it

### One planner in bob-cli

cdx, cld, and gem recommend this. grk and the earlier bead-194 report prefer a second copy in Obsidian. I side
with one planner:

- `decisions:project-cancel-takes-its-work` already rejected a JavaScript twin for a close that spreads across
  notes, because two engines drift.
- This rule has to follow replacements and chains and check every reason to hold. That is a lot to keep in step.
- `task-status-cycler` has about 60 KB left under its size limit, and `bob-navigation-hotkeys` about 14 KB.

The price is that in Obsidian the waiting task closes a moment after the other one, not in the same `Ctrl+Z`.
The nearest existing command, a `bob task relate` dry run on your vault, takes 0.3 to 0.4 seconds on apollo.

| Where you finish a task | What happens |
| --- | --- |
| Obsidian: `Ctrl+Enter`, `Alt+]` | It closes as now. Then Obsidian saves the note and runs `bob task close-after` |
| Capture: `!`, closing a Pomodoro, `implemented by` and similar | Waiting tasks join the same all-or-nothing write, and the preview lists them |
| Agent Card **Accept** (`bob agents accept`) | Waiting tasks join the same locked change |
| By hand | `bob task close-after bob:build-it`, with `-d` to preview. Use it after a click Bob did not see |

### The Obsidian path

**Build and test the Obsidian path as the main one.** cdx suggests starting with Accept, but only
[4 of 132](#what-the-vault-shows) finished agent tasks went through it.

**Obsidian needs a precise check before it calls bob.** With this default on, some report will nearly always be
waiting, so "does any task have this link?" (cld) would call bob on almost every close. Looking only at the
closed task's own incoming links (gem) misses replaced tasks. Check the links into the closed task, *and* into
any task it replaced. The relation index already holds both in memory. If the index is not ready, call bob.
[The Obsidian call diagram](#figure-obsidian-call) shows both paths that would trigger a call: no ready index, or a
waiting link to the closed task or one it replaced.

<div id="figure-obsidian-call">

```mermaid
---
title: "When would Obsidian call bob-cli?"
accDescr: "After a close Obsidian calls Bob if the index is unavailable or if any closed after link points to the closed task or a task it replaced. A failed call leaves the waiting task open."
config:
  layout: dagre
  flowchart:
    rankSpacing: 26
    nodeSpacing: 26
    wrappingWidth: 260
---
flowchart TD
  READY{{"`**Relation index ready?**`"}}
  CHECK["`**Check incoming links**<br/>Closed task and any it replaced`"]
  HIT{{"`**Any “closed after” links?**`"}}
  SKIP["`**Skip the call**<br/>No matching links`"]
  CALL["`**Save the note**<br/>Run bob task close-after`"]
  PLAN["`**Shared planner**<br/>Check waiting tasks`"]
  FAIL["`**Show a notice**<br/>Work stays closed<br/>Waiting task stays open`"]
  READY -.->|Yes| CHECK
  CHECK -.-> HIT
  HIT -.->|No| SKIP
  HIT -.->|Yes| CALL
  READY -.->|No| CALL
  CALL -.->|Succeeds| PLAN
  CALL -.->|Fails or missing| FAIL
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class CHECK,SKIP,CALL,PLAN focus
  class READY,HIT decision
  class FAIL risk
  class READY,CHECK,HIT,SKIP,CALL,PLAN,FAIL proposed
```

_Obsidian would skip the call only when a ready index rules out waiting links to the closed task and any task it replaced._

</div>

The call must not delay the review walk. If bob fails or is missing, the other task stays closed, the waiting
task stays open, and the notice says so.

### Where it plugs in

| Piece | Where |
| --- | --- |
| Config list and overlap check | `src/native/config/relations.rs`; `overlapping_effect_keys` in `task_merge/retirement.rs`. Add a `LabelEffect` whose `close_effect()` is `None` |
| Following replacements | `replacements` in `src/native/agents/waits.rs`. Share it, do not copy it |
| Closing one task | `complete_task_tree` in `src/native/task_complete/tree.rs` |
| Capture | Next to the successor pass in `src/native/capture/task_complete.rs` |
| Accept | `settle_bound_task` in `src/native/agents/accept.rs` |
| Command shell | Follow `src/native/task_relate.rs` for the lock, dry run, retry, and `write_images` |
| Obsidian | `finalizeClosedTasks` in `task-status-cycler`, calling a ledger-tools API modelled on `projectLifecycle` and `taskRelate` |
| Reverse wording | `closed after` ↔ `closes` in `task_relations/inverse.rs` and its JavaScript copy |

Three traps:

- `capture/relation_sources.rs` stops early when no successor labels are configured or `link_unblocked` is off.
  This feature must not depend on either setting.
- Accept writes its files one at a time. Write the other task first. If it stops halfway, the waiting task is left
  open, never the reverse, and `bob task close-after` finishes the job.
- `meeting_birth.rs` refuses labels with an effect. It should refuse this one too.

### The report default

`bob ref create -R` already writes the link when the reading task is created. It only needs a label.
[The new-report links diagram](#figure-new-report-links) follows each branch of the proposed default: question reports
keep plain links, work reports get `closed after`, and late arrivals stay open.

<div id="figure-new-report-links">

```mermaid
---
title: "How would Bob link a new report?"
accDescr: "Question reports and reports with no configured label get plain links. Unsafe labels fall back with a warning. With the proposed closed after setting, even a late work report arrives open."
config:
  layout: dagre
  flowchart:
    rankSpacing: 26
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  PLAIN{{"`**Question report or<br/>label unset?**`"}}
  NORMAL["`**Plain link**<br/>File the report`"]
  BAD{{"`**Invalid label or<br/>immediate close?**`"}}
  WARN["`**Plain link**<br/>File and warn`"]
  LABEL["`**Use the label**<br/>In this case, “closed after”`"]
  LATE{{"`**Work already closed?**`"}}
  OPEN["`**Report stays open**<br/>No automatic close`"]
  WAIT["`**Report starts open**<br/>Wait for the work`"]
  PLAIN -.->|Yes| NORMAL
  PLAIN -.->|No| BAD
  BAD -.->|Yes| WARN
  BAD -.->|No| LABEL
  LABEL -.-> LATE
  LATE -.->|Yes| OPEN
  LATE -.->|No| WAIT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class NORMAL,LABEL,OPEN,WAIT focus
  class PLAIN,BAD,LATE decision
  class WARN risk
  class PLAIN,NORMAL,BAD,WARN,LABEL,LATE,OPEN,WAIT proposed
```

_Bob would use a plain link for questions, warn about unsafe labels, and leave late reports open even with “closed after”._

</div>

- Add a config key, `highlights.report_task_relation`, next to `annotation_task_relation`.
- `-R` already reads the other task's line. Check there whether it is a question (`questions::is_question_task`),
  and keep the link plain if so.
- A bad label, or one that closes tasks as soon as it is added, must not hold the report back. File it with a plain
  link and a warning.
- The queue from your servers to the Mac carries the finished line as text, so its format does not change. Your
  chezmoi hook does not change either. A report still in the queue when its task closes [stays open](#limits).
- Do not relabel old reports. Four work reports are open beside open tasks today, and you can change those by hand.

I would skip the extra `-E` option that cdx and gem propose. The hook is the only caller of `-R` I found, and one
config key is easier to change.

### Config in chezmoi

```yaml
relations:
  # Finishing T also finishes every open S with "S closed after T".
  # Adding the link closes nothing.
  close_after_labels: [closed after]
highlights:
  # The label a report's reading task gets for the task that asked for it.
  # A question's report keeps a plain link. Leave unset to keep every link plain.
  report_task_relation: closed after
```

Then describe the label:
`bob relations describe "closed after" "It is finished once the other task is."`

### Words on each surface

Keep it calm. Green appears only when something has just closed. Waiting is grey.

| Where | Text |
| --- | --- |
| Label list | `closed after   ✓ completes later   ⇄ closes` |
| Before you add the link | `✓ Completes “Some report” when “Build it” is done` |
| …the other task was replaced | `✓ Completes “Some report” when “Build it v2” is done · it replaced “Build it”` |
| …it is already done or cancelled | `“Build it” is already closed · “Some report” won't close by itself` |
| On the Agent Card, above Accept | `Accepting also closes “Some report”` |
| When you cancel the other task | `“Some report” was waiting for this · still open` |

Name two tasks at most, then `and 3 more`. Do not add a new confirmation step. grk proposes one, but it would put back
the keystroke this feature removes.

### Undo

Pressing `Ctrl+Enter` again on the other task should bring back what closed with it, as long as you have not edited
those tasks since. The Took card already works this way within a session. After a restart, the notice names the tasks
that stay closed.

### Order of work

1. **bob-cli:** [the rule](#the-rule), shared test cases, `bob task close-after`, capture, Accept, and the `-R` label.
   With no config, nothing changes.
2. **bob-plugins:** the call after a close, the notice and undo, the chip, and the label row.
3. **bob-mac-capture:** one badge. bob sends the wording.
4. **chezmoi:** the [two settings and the description](#config-in-chezmoi), last.

Update `docs/task-relations.md`: §2 says closes "never act on a relation line", and §14 says closing changes nothing.
Update `docs/highlights-create.md` and the `-R` help, which both say the link has no label. The change also deserves its
own decision record.

### Tests that matter

1. Finishing the other task by each route closes the waiting task once, with the same minute.
2. Reopen the waiting task and run reconcile. It stays open.
3. A replaced task holds the close until its replacement is done, including from Obsidian.
4. Every reason in the [held list](#what-bob-leaves-open) leaves the waiting task unchanged, byte for byte.
5. A work report is born with `closed after`, and a question's report with a plain link.
6. Cancelling the other task leaves the waiting task open and names it.
7. An ordinary close with nothing waiting never starts bob.

## Where the reports disagreed

| Question | Views | My choice |
| --- | --- | --- |
| Other task cancelled | cdx, grk, gem: cancel the waiting task too. cld: leave it open | Leave it open |
| Several links | grk: the first one is enough. The others: wait for all | Wait for all |
| Chains | cdx: one step only. The others: follow them | Follow them |
| Replaced task | cld: wait for the replacement. The others: treat it as cancelled, except that gem leaves the task open after a merge | Wait for the replacement |
| Linking to a task that is already done | cld, grk: close at once. cdx, gem: do nothing | Do nothing |
| Question reports | Only cld raised it | Plain link, confirmed by my own count |

Other disagreements are covered where they apply, including [tasks in progress](#what-bob-leaves-open) and
[where the planner lives](#one-planner-in-bob-cli). grk's report does not cover the report default you added at 22:08.

## Recommended solution

Add `relations.close_after_labels` and `bob task close-after`, with one planner in bob-cli that Obsidian, capture, and
Accept all use. When you finish the other task, it finishes the waiting task, following replacements and waiting for every
link. It leaves open anything that would have needed you. Give `-R` a configured label, and keep question reports on a plain
link. Turn both on in chezmoi last.

## Sources and method

Lead report for bead `bob-cli-195` (`bob.md#^closed-after-2`), 2026-12-28. It merges four independent
reports (cdx, cld, grk, gem) with my own checks of the code and the vault.

- **Questions the lead report set out to answer.** Should Bob support a configurable relation label, `closed after`, that
  closes a task when the task it links to is closed? Should reports from agents get that label by default? If so, what is
  the best way to build it, and what should change in the plan?
- **My vault check, read only, 2026-12-28.** I matched each `ref/chat` report to its agent's note and that note's `task:`,
  using the same name rules as your hook. That gave 61 reports: 44 for work and 17 for questions. The table counts only
  pairs where one side closed first: 39 for work and 11 for questions. In the other 11, both tasks are open or a minute is
  missing. The 23 hours is the median of the 31 work pairs with both minutes.
- **Accept count.** Agent notes whose task is Done: 128 still say `review` or `review_thin`, and 4 say `accepted`.
- **From cld, not rechecked:** the "9 at once" estimate and the embed test.
- **Code read, not run:** bob-cli `747567317`, bob-plugins `f3fd5b92`, chezmoi `d06a8c2c`. Size limits come from
  `scripts/plugin-bundle-budgets.json`.
- **Decisions:** `project-cancel-takes-its-work`, `agents-wait-on-their-tag`, `questions-file-before-done`,
  `closing-a-planned-task-asks-how-long-it-took`, `task-reqs-are-met-with-their-task`, `unblocked-tasks-are-offered`,
  `servers-queue-note-writes`, `relation-labels-carry-descriptions`.
- **Source reports:** `closed_after_links__cdx.md`, `closed_after_links__cld.md`, `closed_after_links__grk.md`, and
  `closed_after_links__gem.md`, beside this file. The earlier bead-194 report is
  `research:202612/closed_after_relation_label/closed_after_relation_label.md`.
