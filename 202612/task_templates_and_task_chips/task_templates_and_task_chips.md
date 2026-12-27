# Task templates, and a task chip that adds their tasks

> **Research query:** What is the best way to implement better task templates in Bob: configurable templates that are
> incredibly easy to create tasks from in Obsidian and the capture panel, plus a "new task chip" that adds one or more
> tasks, with the `gtd_daily` copy chips as its first use case? Is this plan a good idea, or would you take a different
> approach, and what should these templates and chips be called, given the `%t` templates Bob already has? The design
> should be intuitive, reliable and beautiful, with any justified changes to the requirements clearly called out.

![Infographic: a pink Week review chip written add: week-review creates a Sunday summary task and then a weekly review that waits for it. Cmd+Enter adds missing tasks, Ctrl+Enter finishes the chore, and Ctrl+T picks a template. Pressing twice adds once, because Bob checks dated IDs in the note and archive. Before moving 7 of 8 copy chips, test one summary in a private gtd project.](task_templates_and_task_chips_infographic.png)

## Bottom line

**Build it, [templates first and the chip last](#recommended-solution).** It is a good idea, and Bob already has most
of the parts. One capture draft can create several tasks, tag them, give each a recipe, and link them with "starts
after". What is missing is a **name** for a draft and a **safe way to press it twice**.

- **A [task template](#the-template) is a named capture draft** in `~/.config/bob/config.yml`. There is no second task
  language.
- **A [task chip](#the-chip) names a template:** `` `add: week-review` ``. It never holds task text.
- **A block ID with a date in it means "once".** `^day-{yesterday}` can exist only once per day, so a second press
  adds nothing and takes you to the task you already have.

Two things outside this feature decide whether your `gtd_daily` chores can move, and no chip design fixes them:

1. **`gtd_daily` has no SASE project.** An `#agent` task there would be refused today.
2. **Bob tells every dispatched worker "Never edit vault files".** These workers must save a draft into the vault.

[Test both by hand](#do-these-first) before building anything. The weekly chore is due tomorrow, Monday, December 28.

## Changes to your requirements

| # | You asked for | I recommend | Why |
| --- | --- | --- | --- |
| 1 | `Ctrl+Enter` activates the chip | **`⌘↵`** | On these rows `Ctrl+Enter` means "this chore is done", which must still work when the summary already exists. `⌘↵` already runs command chips from anywhere on the row. |
| 2 | A `sase` block that is probably empty | **A one-line recipe** | Bob refuses an empty block. The worker is also told to treat the task's own text as data and never run commands in it, so the instruction has to be in the recipe. |
| 3 | Chips add tasks, perhaps from templates | **Always from a template** | The prompt lives in one place. Today the same "last-week prompt" [exists twice](#figure-weekly-prompt), and only one copy sets the model. A synced note also can't bring in its own agent prompt. |
| 4 | The current file, or any target | **The draft's own `@route`; with none, the chip's note** | Capture already has this. The chip needs no target setting. |
| 5 | Migrate the chips that benefit | **[Seven of the eight copy chips](#moving-the-gtd-daily-chores)** | `bob gcal ack -n 7` needs a terminal, so it stays a copy chip. |
| 6 | Obsoletes "forever tasks" | **Only its first half** | Templates pull tasks in on demand. They don't count repetitions or show red badges. Keep that task open for tracking only. |
| 7 | (not mentioned) | **[Adding twice is harmless](#the-command)** | You will press it twice, and the weekly template overlaps the daily one. |

### A different approach

Would I take a different approach? For the daily summary, yes, eventually. All 12 days from December 15 to 26 have a
summary, each drafted the next morning. A step you never skip doesn't need a button. Once adding is safe to repeat,
`bob tick` on the Mac could add the summary each morning and the week review on Mondays, and two chores would
disappear. Do that only after the chip has earned your trust.

### The cost to accept

Each of these agent tasks comes back to you for review, which a pasted prompt never did. `%o:hide` keeps them out of
the REVIEW lane, but `]a` still counts them.

## Names

| Thing | Name | Why |
| --- | --- | --- |
| The saved definition | **Task template** | It is your word, and it covers one task or several |
| The chip | **Task chip**, written `add:` | A verb, like `copy:` and `run:` |
| Entries on today's `%t` shelf | **Recent templates** | They are a history, not something you named |

Avoid *recipe*, *stamp*, *snippet* and *macro*, which Bob or SASE already uses. *Routine* fits the tracking half of
"forever tasks" better. The Copy Card docs use "task templates" for copy formats in one place; reword that.

### Compared with `%t`

| | `%t` today | Task template |
| --- | --- | --- |
| What fills the gaps | Rows you type: `{0}`, `{1}` | The calendar: `{yesterday}`, `{last-week}` |
| What you get | One shape, many rows | One task, or several different ones |
| Where it is kept | One machine, by recent use, 36 at most | Your config, until you remove it |

Keep `%t` exactly as it is. The two share a shelf in the capture panel and nothing else.

## Design

Everything in this section is proposed.

### The template

```yaml
task_templates:
  - id: day-summary
    name: Day summary
    key: d
    draft: |
      Summarize {yesterday} ^day-{yesterday} %o:agent %o:hide %sase: Run `bob periods brief {yesterday}` and follow it. Save only with `bob periods draft`, the one vault write this task allows. Return only the word count.

      @@gtd_daily
  - id: week-review
    name: Week review
    key: w
    draft: |
      Summarize {last-week.sunday} ^day-{last-week.sunday} %o:agent %o:hide %sase: Run `bob periods brief {last-week.sunday}` and follow it. Save only with `bob periods draft`, the one vault write this task allows. Return only the word count.

      Draft the {last-week} review ^week-{last-week} %o:agent %o:hide ~^day-{last-week.sunday}|"starts after" %sase: Run `bob periods brief {last-week}` and follow it. Save only with `bob periods draft`, the one vault write this task allows. Return only the word count.

      @@gtd_daily
  - id: walk
    name: Take a walk
    key: k
    draft: Take a walk @body
```

- **Dates become real dates when you press**, using the calendar `bob periods` already has. An agent that starts
  after midnight still summarizes the right day.
- **The week template asks for that week's Sunday, not "yesterday".** They match on Monday. On Tuesday, "yesterday"
  would summarize Monday and leave the week without its Sunday. Three of the four reports had this bug.
- **Only known names in braces are replaced.** A recipe's `{{ bead_id }}` must survive, so don't copy the `%t` rule
  that turns `{{` into `{`.
- **No ID means a new task every time.** That suits a walk or a glass of water.

[The day-and-week overlap diagram](#figure-day-before-week) shows the proposed week template reusing Sunday's task on
Monday and adding it on Tuesday, when a fresh, open day summary is the only task there.

<div id="figure-day-before-week">

```mermaid
---
title: "Proposed overlap of day and week templates"
accDescr: "Starting with no prior tasks and leaving the new day task open, Monday gives both templates the same Sunday. On Tuesday the day task covers Monday. The weekly review waits for Sunday either way."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 30
    wrappingWidth: 260
---
flowchart TD
  FIRST["`**Neither task exists**<br/>Add yesterday’s summary`"]
  DAY{{"`**Which day is it?**`"}}
  SUN["`**Yesterday was Sunday**<br/>Sunday’s task is open`"]
  MON["`**Yesterday was Monday**<br/>Sunday’s task is missing`"]
  REUSE["`**Add only the review**<br/>Wait for the open summary`"]
  BOTH["`**Add both tasks**<br/>Wait for Sunday’s summary`"]
  OPEN["`**Open the weekly review**<br/>Add nothing`"]
  FIRST -.->|"Press Week review while<br/>the day task is open"| DAY
  DAY -.->|Monday| SUN
  DAY -.->|Tuesday| MON
  SUN -.->|"Same dated ID"| REUSE
  MON -.->|"Different dated IDs"| BOTH
  REUSE -.->|"Press again"| OPEN
  BOTH -.->|"Press again"| OPEN
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FIRST,SUN,MON focus
  class DAY decision
  class REUSE,BOTH,OPEN outcome
  class FIRST,SUN,MON,REUSE,BOTH,OPEN proposed
```

_In either case the review waits for Sunday’s summary, and pressing the chip again opens the review._

</div>

### The command

```text
bob templates                      list them (default, read-only)
bob templates show week-review     print the draft as it would be added now
bob templates check                find mistakes in every template
bob templates add week-review      add what is missing
```

`show` turns a template into an ordinary capture draft that holds only the missing tasks. `add` captures that draft
in one write, so all of it lands or none does. The chip, the panel and the terminal all use this one path.

For each task with an ID, Bob looks in the note **and** its `done_tasks` archive:

| Bob finds | It does |
| --- | --- |
| Nothing | Adds the task |
| An open task | Skips it, and points "starts after" at the existing one |
| A closed or archived task | Skips it, and drops the link |

`check` is what makes this reliable. It refuses a template when:

- any item does something other than create a new task, such as closing one or reading the clipboard;
- a link or tag in the draft is missing from the parsed result (see [what I tested](#what-i-tested));
- an `#agent` task has no ID, or a name in braces is unknown.

It warns when an ID has no date in it, because that task could be added only once, ever.

### Adding from the keyboard

| Where | Keys |
| --- | --- |
| Capture panel | `Ctrl-T`, `w`, `⏎` |
| Obsidian, anywhere | `Ctrl+T`, `w`, `⏎` |
| Obsidian, on a chore with a chip | `⌘↵` |

In the capture panel, named templates sit above the recent ones on the shelf you already have. A letter inserts the
draft as normal text, so you see the usual preview, can edit it, and press Return. If every task already exists,
Return opens the last one instead, as the chip does. Nothing is added to capture's typing rules, so typing gets no
slower.

In Obsidian, `Ctrl+T` opens a small card with the same letters and a preview. The key is free in your hotkeys, the
plugin defaults and your vimrc, though in Vim's insert mode it would replace "indent".

### The chip

| State | Looks like | `⌘↵` or click |
| --- | --- | --- |
| Ready | `[＋┃ Week review · 2 ]` | Adds both |
| Partly there | `[＋┃ Week review · 1 of 2 ]` | Adds the missing one |
| Adding | Spinner in place of the `＋` | Nothing |
| All there | `[✓┃ Week review ]`, quieter | Opens the template's last task, here the week's |
| Can't add | `[⊘┃ Week review ]`, dashed | Says why |

- **Look.** The same two-part capsule as your other chips, in **pink** (`--color-pink`). I rendered pink, jade,
  green, indigo and orange beside your copy and command chips. Indigo is hard to tell from the command chip's
  purple. Green and orange already mean "completed" and "needs attention" on command chips. Jade reads well, but no
  theme defines it. Pink stays clear on white and dark, and on the light red Blocked rows, where it is weakest.
- **The key hint says what will happen before you press:** `⌘↵ Add 2 · starts agents`.
- **Hovering lists the tasks,** which ones exist, and what each waits for. `⇧Click` opens the full preview, and
  `⌥Click` edits the chip.
- **The ✓ means the task exists, not that the draft is good.** Opening the task shows whether its agent failed.
- **State is read, never stored.** Bob lists each template's IDs for today, and the plugin looks for them in
  Obsidian's index. Drawing a chip runs no command.
- **Same safety rules as command chips.** Nothing runs on mobile or from `mail/`, `ref/` and similar folders. A row
  with two action chips asks you to move onto one.
- **Adding never completes the chore.** The daily routine becomes `⌘↵`, then `Ctrl+Enter`.

## Moving the GTD daily chores

What each `gtd_daily` chore becomes:

| Chore | Today | Becomes |
| --- | --- | --- |
| Summarize yesterday | summary prompt | `add: day-summary` |
| Start last week's review draft | last-week prompt | `add: week-review` |
| Weekly review | the same prompt, without the model | `add: week-review` |
| Start last quarter's draft; Quarterly review | last-quarter prompt | `add: quarter-review` |
| Start last year's draft; Yearly review | last-year prompt | `add: year-review` |
| Ack external events | `bob gcal ack -n 7` | No change |

If this ships, record one new decision: a chip names a template and never holds task text.
[The weekly-prompt diagram](#figure-weekly-prompt) contrasts today's two differing prompt copies with the proposed task
chips, which would both name one template in Bob's config.

<div id="figure-weekly-prompt">

```mermaid
---
title: "Where does the weekly prompt live?"
accDescr: "The two copy chips each carry a prompt. Under the proposal either task chip would name the same week-review template in Bob’s config, which supplies the agent recipe."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 16
    wrappingWidth: 260
---
flowchart TD
  subgraph NOW["Today · Copy chips in the note"]
    direction TB
    A["`**Start draft**`"]
    B["`**Weekly review**`"]
    X["`**Prompt copy**<br/>Model specified`"]
    Y["`**Prompt copy**<br/>Model omitted`"]
    A -->|holds| X
    B -->|holds| Y
  end
  subgraph NEXT["Proposed · Either task chip"]
    direction TB
    D["`**Weekly review**`"]
    C["`**Start draft**`"]
    T["`**week-review template**<br/>Recipe in Bob’s config`"]
    D -.->|names| T
    C -.->|names| T
  end
  NOW ~~~ NEXT
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,B,X,Y muted
  class C,D focus
  class T outcome
  class C,D,T proposed
  style NOW fill:none,stroke:#6B7280
  style NEXT fill:none,stroke:#3B78C2
```

_Either chip would use one shared recipe, keeping the agent’s instructions out of the synced note._

</div>

- **Quarter:** two tasks. The quarter's draft starts after the draft of **that quarter's last week**
  (`{last-quarter.last-week}`). The quarter brief stops if any week has no review, so the order matters. On
  January 4 the week's task will usually exist already, and Bob just links to it.
- **Year:** one task with no link. Its chore says to finish the quarterly review yourself first, and "starts after"
  waits only for an agent.
- **`%m:@xlarge` can go.** It is already the default model for dispatched tasks.

A migrated chore gets short:

```markdown
**Summarize yesterday**: `add: day-summary` · done once the agent runs, or when the summary is already drafted or edited.
```

### Do these first

1. **Create a private SASE project named `gtd`.** Its name matches the `gtd` note above `gtd_daily`, so tasks route
   there with no other setting. Don't use `dev` or `bob-cli`: their beads are public, and a return could repeat what
   your notes say. Creating it needs your approval:
   `sase project create bbugyi200/gtd -v private` (add `--check` to see the plan first). Check that its beads and
   agents repos are private too.
2. **Add `gtd_daily` to `bob_sase.private_sources`.** Bob will then refuse any public route for these tasks. Listing
   `gtd` itself would also block GTD tasks you might want to send to a public project.
3. **Capture one summary task by hand** and see whether the worker saves its draft. If it refuses, add an exception
   in sase-bob for a `bob periods draft` that the recipe names. Question tasks already have one like it.

[The summary-save test diagram](#figure-summary-save-test) follows the proposed trial to its outcomes: the day and week
chores can move, or a refusal leaves a choice between a narrow exception and copy chips.

<div id="figure-summary-save-test">

```mermaid
---
title: "Proposed test for migrating review chores"
accDescr: "Proposed migration test. A private project and a successful summary save allow the first chores to move. A refusal requires a narrow exception or a fallback to copy chips."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  SAFE["`**Set up private gtd**<br/>Verify private beads and agents repos`"]
  ROUTE["`**Restrict gtd_daily**<br/>Block public routes`"]
  TEST["`**Capture one summary**<br/>Test by hand`"]
  SAVED{{"`**Does the worker save?**`"}}
  MOVE["`**Migrate in stages**<br/>Day and week first`"]
  EXCEPT{{"`**Allow a narrow exception?**`"}}
  LIMIT["`**Allow bob periods draft**<br/>only as the recipe specifies`"]
  KEEP["`**Keep copy chips**<br/>Build templates for<br/>tasks without agents`"]
  SAFE -.-> ROUTE
  ROUTE -.-> TEST
  TEST -.-> SAVED
  SAVED -.->|Yes| MOVE
  SAVED -.->|Worker refuses| EXCEPT
  EXCEPT -.->|Yes| LIMIT
  EXCEPT -.->|No| KEEP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class SAVED,EXCEPT decision
  class SAFE,ROUTE,TEST focus
  class MOVE,LIMIT,KEEP outcome
  class SAFE,ROUTE,TEST,MOVE,LIMIT,KEEP proposed
```

_If the worker refuses to save, allow only the draft command named in the recipe or leave the period chores on copy chips._

</div>

## What I tested

All dry runs, in a throwaway vault with the installed `bob 0.10.0+304`:

| Check | Result |
| --- | --- |
| The week template's two tasks, dates filled in, sent to one note with `@@gtd` | Works, and the second waits for the first |
| "Starts after" a task already in the note, written `~^id` | Refused: `local_ref_unknown` |
| The same, written `~gtd:id` | Works. This is the form `show` must write |
| The same, written `~gtd^id` or `~gtd+id` | **Reports success, but the link, tag and ID all become title text** |
| An ID already in the note | Refused |
| An ID already in the archive | Allowed, so Bob would add a finished task again |
| `%sase:` with nothing after it | Refused |
| `::week` | Refused. A leading `:` already opens the task picker |

The row in bold is why [`check`](#the-command) must compare the result with what the draft asked for. "It parsed" is
not enough.

**Not tested:**

- **The full draft with both `%o:agent` and `%sase:`.** Bob refuses recipes from an agent, and I left that guard
  alone. The cdx report ran a similar pair in its own test vault, with a model-only recipe, and it worked.
- **A real launch**, or whether a worker will save the draft.
- **Speed** on the Mac.

## Where the reports disagreed

| Question | Decision | Why |
| --- | --- | --- |
| `Ctrl+Enter` inside the chip (cdx, grk) or `⌘↵` (cld, gem)? | `⌘↵` | Moving the cursor into a chip turns it back into raw Markdown, so you would press `Ctrl+Enter` on source text. |
| Config (cdx, gem), a vault note (cld) or `.bob/` (grk)? | Config | Your agent recipes and copy templates are there. A synced note can't change what an agent is told. The cost is that you can't save a template from the panel. |
| A capture draft (cld, grk, gem) or typed fields (cdx)? | A draft, limited by `check` | cdx is right that a draft can do more than add tasks. Refusing the rest is simpler than a second format. |
| Confirm before starting agents (cdx)? | No | The key hint names the effect, repeats are harmless, and a daily confirmation becomes a reflex. |
| One press that also completes the chore (cld)? | Not yet | Two keys keep one meaning each. Add it if the second press annoys you. |
| `::` or `%t:name` in the editor? | Neither | `Ctrl-T` takes fewer keys and changes no grammar. |
| Leave the recipe out (gem)? | No | The instruction would sit in the title, which the worker is told not to act on. |
| Move only the day and week (cdx)? | Move all seven | Do day and week first. The others wait until those work. |

One claim I dropped: gem found your `%t` shelf empty, but the shelf is kept per machine and that wasn't the Mac's.

## Recommended solution

Build **task templates** in Bob's config, a `bob templates` command that adds only what is missing, and a pink
**task chip** (`add:`) on `⌘↵`. Each step is useful alone:

1. **[Prove the route by hand](#do-these-first).** Private project, `private_sources`, one captured summary. No code.
2. **[`bob templates`](#the-command)** in bob-cli: config, dates, `list`, `show`, `check` and `add`. Move the day and
   week chores to ordinary command chips such as `` `run[Week review]: bob templates add week-review` ``.
3. **[`Ctrl-T`](#adding-from-the-keyboard)** in the capture panel and in Obsidian.
4. **[The task chip](#the-chip)**, then move the quarter and year chores and replace the step 2 command chips.
5. **Later, if you want it:** [let `bob tick` add](#a-different-approach) the daily and weekly tasks.

If step 1 fails and you don't want the sase-bob change, steps 2 to 4 are still worth building for tasks without
agents. Leave the period chores on copy chips.

If you want less, stop after step 2. You lose the quick keys and the chip that knows whether its tasks exist.

### Test before calling it done

- press twice;
- press the day, then the week;
- press the week on a Tuesday;
- press after the task is archived;
- press across midnight;
- week 53;
- a template with a typo in its link;
- and a chip in last week's completed chore.

### Questions for you

| Question | Default |
| --- | --- |
| Is `⌘↵` right, instead of `Ctrl+Enter`? | Yes |
| Will you create a private `gtd` project? | Yes. Without it the seven chores can't move |
| Is `Ctrl+Enter` as a second press fine for finishing the chore? | Yes |
| Should "forever tasks" stay open for counts and badges only? | Yes |

## Decisions this follows

- `decisions:mac-capture-is-a-thin-client`: Bob expands templates; the apps only show the result.
- `decisions:capture-keystrokes-have-latency-budgets`: nothing new runs while you type.
- `decisions:same-capture-dependencies` and `decisions:agents-wait-on-their-tag`: how the week waits for its Sunday.
- `decisions:agent-tasks-land-in-today`: an `#agent` task needs a home and an ID, and is linked into today.
- `decisions:task-owned-sase-blocks`: one recipe per task, never empty.
- `decisions:answering-advances-the-walk` and `decisions:ctrl-enter-leaves-pre`: what `Ctrl+Enter` means here.
- `decisions:bob-owns-recurring-occurrence-spawn`: links don't carry over to the next occurrence, so they belong on
  the added tasks, not on the chore. It also rejects hidden template objects behind recurring tasks; these templates
  are visible and own no series.
- `decisions:servers-queue-note-writes`: any automatic adding has to run on the Mac.
- `decisions:task-card-agent-stage`: only one deliberate key launches an agent, with the effect shown first.

## Sources

**Date:** 2026-12-27 · **Task:** `bob.md#^better-task-templates` (bead `bob-cli-18s`)

**Merges:** the cdx, cld, grk and gem reports in this folder, plus new checks in the code and a throwaway vault

- **bob-cli** `21e50e823`: `docs/capture.md`, `docs/periods.md`, `docs/walks.md`, `docs/tick.md`,
  `src/native/periods/{calendar,draft,instructions}.rs`
- **bob-plugins** `327dfce3`: `docs/bob-chips.md`, `docs/bob-command-mode.md`,
  `plugins/task-status-cycler/src/140-plugin-vim.js`
- **bob-mac-capture** `8ca55d24`: `docs/saved-templates.md`, `docs/keyboard.md`
- **sase-bob** `76a92e7`: `docs/commands.md` (Route), `docs/dispatch.md`, `src/bob_sase/{draft,prompt,scan}.py`
- **chezmoi** `09505b42`: `home/dot_config/bob/config.yml`, `home/dot_config/sase/sase.yml`
- **Live and read-only:** open `gtd_daily` chores, `sase project list`, `sase bob preview`, and the daily notes'
  `summary_drafted` dates
- **This folder:** the four reports, and cdx's [clickable demo](task-templates-and-add-chips__cdx.html), which uses
  different keys and colors from this report
