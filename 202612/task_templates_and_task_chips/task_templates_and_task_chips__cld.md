# Named task templates, and a chip that adds their tasks

Researcher `cld`, 2026-12-27. Brief: bead `bob-cli-18s`.

Read at bob-cli `21e50e823`, bob-plugins `327dfce3`, bob-mac-capture `8ca55d24`, sase-bob `76a92e7`.
Anything marked **proposed** does not exist yet.

## Short answer

**Build it, but build the template first and the chip last.**

- **A task template is a capture draft with a name.** Its body is what you would type in the capture
  panel. One draft can already create several tasks, tag them `#agent`, give each a recipe, and link
  them with "starts after". No second language is needed.
- **A task chip names a template:** `` `add: week-review` ``. It never holds task text itself.
- **Block IDs with a date in them make it safe to press twice.** `^day-{yesterday}` can exist once per
  day, so a second press adds nothing, and the chip can show that the work is already there.

Three parts of the brief need to change:

1. **The key should be `⌘↵`, not `Ctrl+Enter`.** `Ctrl+Enter` completes the task under the cursor.
2. **The `sase` block can't be empty.** Bob refuses one. These tasks also need text in it.
3. **`gtd_daily` has no SASE project, so `#agent` tasks there are refused today.** It needs a private
   project first. This blocks the migration, and no chip design fixes it.

## Is it a good idea?

Yes. The copy chips in `gtd_daily` make you carry a prompt to another app, and afterwards nothing in
the vault says that the agent ran. A real task gives you the agent chip, today's link, and "starts
after".

Three costs to accept knowingly:

- **More review.** Each agent task comes back to you for review, which a pasted prompt never did. The
  daily summary adds one stop a day. `%o:hide` should keep it out of the REVIEW lane, while `]a` still
  counts it (`docs/walks.md`).
- **One press starts an agent.** Athena runs these tasks by default and has `approved_launch` on, so
  nothing asks again. That is why a chip may only name a template.
- **The daily summary may not need a press at all.** All 12 days from December 15 to 26 have one. Once
  adding is safe to repeat, `bob tick` could do it. I would wait until the chip has earned trust.

### Other approaches

| Approach | Verdict |
| --- | --- |
| Put `#agent` on the recurring chore itself | Dispatch refuses recurring tasks (`scan.py:425`), and so does `bob agents accept`. Changing both is a larger job in guarded code |
| Use only today's command chip: `` `run[Week review]: bob templates add week-review` `` | **Good first step.** It needs the new command but no plugin work. It can't show whether the tasks exist |
| Put the task text inside the chip | Hard to read in a chore, and any synced note could then carry a prompt that launches an agent |
| Extend the saved `%t` shelf only | It is a history: unnamed, kept per machine, and it drops the oldest past 36 |

## What I checked

| Fact | How |
| --- | --- |
| One draft creates three tasks, each "starts after" the one before it in the same draft | Dry run on the real vault |
| `^week-2026-W52` and `^quarter-2026-Q4` are valid block IDs | Dry run |
| Bob refuses an ID that is already in the note, but **not** one that was archived to `done/` | Dry run of both cases |
| An empty `sase` fence is refused: "block cannot be empty" | Dry run; `sase_block.rs:969` |
| `::` at the start of a draft can't be captured today, so it is free to claim. It opens the task link picker | `capture-parse` and `capture-complete` |
| `` `add: …` `` appears in no code span in the vault | Search |
| No enabled SASE project matches `gtd_daily` or its parent `gtd` | Project list, route config, and note properties |
| `⌘↵` runs command chips, and `Ctrl+Enter` completes | Vault hotkeys and plugin docs |

**Not run:** the same draft with `%o:agent` and `%sase:`. Bob refuses both from an agent, and I left
that guard alone. The docs describe the combination, and `agent_waits.rs` tests a tagged task that
waits for one in the same draft.

## Naming

| Thing | Name | Why |
| --- | --- | --- |
| The saved set of tasks | **Task template** | You already say it, and it is the same idea as `%t` |
| The chip | **Task chip**, written `add:` | A verb, like `copy:` and `run:`. Named for what you get, like "command chip" |
| Entries on today's shelf | **Recent templates** | They are a history, and this separates them from named ones |

Avoid *recipe*, *stamp*, *seed*, *spawn* and *mint*. Bob already uses each of them for something else.
*Routine* fits the tracking half of "forever tasks" better; see [below](#forever-tasks).

### How this relates to `%t`

Both are drafts with holes. They differ in what fills the holes.

| | `%t` today | Named template (proposed) |
| --- | --- | --- |
| Holes filled by | Rows you type: `{0}`, `{1}` | The calendar: `{yesterday}`, `{last-week}` |
| Tasks | One shape, many rows | Several different tasks |
| Kept | Automatically, per machine | On purpose, in the vault, on every machine |
| Used from | The `Ctrl-T` shelf | The shelf, `::`, a chip, or the terminal |

A named template may also use `{0}`. Picking it then opens a normal `%t` draft that waits for rows, and a
chip refuses it with "needs rows".

## Design

### 1. The template (proposed)

Templates live in one vault note, `_templates/tasks.md`, with one heading each:

````markdown
## Day summary

```bob-template
Summarize {yesterday} @gtd_daily^day-{yesterday} %o:agent %o:hide %sase: +gtd Run `bob periods brief {yesterday}` and follow it. Save only with `bob periods draft`. Keep note contents out of your return.
```

## Week review

```bob-template
::day-summary

Draft the {last-week} review @gtd_daily^week-{last-week} %o:agent ~^day-{yesterday}|"starts after" %sase: +gtd Run `bob periods brief {last-week}` and follow it. Save only with `bob periods draft`. Keep note contents out of your return.
```
````

- **Why a vault note and not `config.yml`:** it syncs already, you can edit it in Obsidian, a chip can open
  it, and the panel can save to it. `config.yml` is managed by chezmoi, so a save from the panel would
  drift. Bob's task scans already skip `_templates/`.
- **Dates** use the names `bob periods` knows: `today`, `yesterday`, `last-week`, `last-quarter`,
  `last-year`. They become real dates when the task is added, so an agent that starts after midnight
  still summarizes the right day.
- **Only those exact names are replaced.** Recipes can hold `{{ bead_id }}`, which must survive. The `%t`
  rule that turns `{{` into `{` would break it.
- **A template can include another** with `::name`. A loop is an error.
- **No `@route`** means "the note I am in". The capture panel has no such note, so it asks.

### 2. The command (proposed)

```text
bob templates                      list them (default, read-only)
bob templates show week-review     print the draft with dates filled in
bob templates add week-review      create what is missing
bob templates check                find mistakes in every template
```

`add` goes through the normal capture writer, so all tasks land or none do. It has one new rule:

> **A task whose block ID already exists is skipped, and links to it still work.**

- It must look in the note **and** its `done/` archive. Today's guard misses the archive, so an
  archived summary could be created again.
- A task without a block ID is always new. That suits things you do several times a day.
- `check` warns about a fixed ID with no date in it, because that task could be added only once.
- `--again` adds a second copy on purpose, with a `-2` ID.

### 3. The capture panel (proposed)

| Way in | Keys after the panel opens |
| --- | --- |
| Shelf | `Ctrl-T` `w` `⏎` |
| Typed | `::` `w` `⏎` |

```text
╭─ TEMPLATES ─────────────────────────────────────────────╮
│ NAMED                                                    │
│  d  Day summary       1 task  · gtd_daily · 🤖           │
│  w  Week review       2 tasks · gtd_daily · 🤖  1 exists │
│ RECENT                                                   │
│  1  Apply to {0}!     3 fields · job                     │
╰─ ⏎ insert · ⇥ unfold to edit · ⌘S name this draft ──────╯
```

The draft keeps the short `::week-review`, and the normal preview shows the tasks. `Tab` unfolds it into
plain text when you want to change something once. Bob does all of this, and the Mac app only draws it.

### 4. The chip (proposed)

| State | Looks like | `⌘↵` |
| --- | --- | --- |
| Ready | `[＋┃ Week review · 2 ]` | Adds both |
| Partly there | `[＋┃ Week review · 1 of 2 ]` | Adds the missing one |
| Adding | Spinner in the well | Nothing |
| All there | `[✓┃ Week review ]`, quiet | Jumps to the first task |
| Can't add | `[⊘┃ Week review ]`, dashed | Says why |

- **Look:** the same two-part capsule as the other chips, in pink. Blue means copy, the accent color means
  run, and red, green and yellow are lanes. A chip that adds several tasks gets a faint second edge, like a
  stack of cards. The `＋` and the count carry the meaning without color.
- **State is read, never stored.** Bob gives the plugin today's block IDs for each template. The plugin
  looks for them in Obsidian's own index, so painting a chip runs no command.
- **Hover** shows what will be created, before you press:

```text
╭─ ＋ WEEK REVIEW ───────────── adds 1 to gtd_daily ─╮
│ ✓ Summarize 2026-12-27          🤖 running          │
│ ＋ Draft the 2026-W52 review     🤖 gtd              │
│    ⧗ starts after Summarize 2026-12-27              │
╰─ ⌘↵ add · ⇧Click preview · ⌥Click edit template ───╯
```

- **Same safety rules as command chips:** no action on mobile or in `mail/`, `ref/` and similar folders. A
  line with two action chips asks you to move onto one.
- **`add!:` also finishes the chore (proposed).** Several chores end with "done once the agent runs". With
  the `!`, one `⌘↵` adds the tasks, completes the chore, and moves the walk on. If adding fails, the chore
  stays open. Without the `!`, adding never completes anything.
- **Without a chip:** `ga` opens a small card where one letter adds a template. It pairs with `gy`, and
  I found nothing bound to it.

## Moving `gtd_daily`

Eight copy chips are in open tasks. Seven should move.

| Chore | Today | Becomes |
| --- | --- | --- |
| Summarize yesterday | summary prompt | `add!: day-summary` |
| Start last week's review draft | last-week prompt | `add!: week-review` |
| Start last quarter's review draft | last-quarter prompt | `add!: quarter-review` (includes the week) |
| Start last year's review draft | last-year prompt | `add!: year-review` |
| Weekly, quarterly and yearly review | the same prompts, "still empty? launch…" | The same templates with plain `add:`. They show whether the draft exists |
| Ack external events | `bob gcal ack -n 7` | **Stays a copy chip.** It needs a terminal |

The year needs care. Its chore says to finish the quarterly review first, but "starts after" waits only for
the quarter's **agent**. Keep that chore a week later, as it is now, or use `Depends On`.

### Do these first

1. **Create a private SASE project for `gtd`.** Set `sase_project` on the `gtd` note and add `gtd` to
   `private_sources`. Don't route these tasks to `dev`: its beads are public, and an agent's return could
   repeat what your notes say.
2. **Say in the recipe that `bob periods draft` is allowed.** Every bead tells its worker "Never edit vault
   files" and treats the task's text as data. An instruction in the task's own notes might be ignored.
3. **Drop `%m:@xlarge`.** It is already the dispatch default.

## Changes to your requirements

| # | You asked | I suggest | Why |
| --- | --- | --- | --- |
| 1 | `Ctrl+Enter` activates the chip | `⌘↵`, with `add!:` to finish the chore too | `Ctrl+Enter` completes the chore. One press still does everything |
| 2 | An empty `sase` block | A one-line recipe | Bob refuses an empty one, and the worker needs the instruction |
| 3 | Chips create tasks, perhaps from templates | **Always** from a template | Safer, shorter, and fixed in one place |
| 4 | Target is the current or any file | The template's `@route`, else the chip's note | Works the same from every surface |
| 5 | — | Adding twice is harmless | You will press it twice, or on two machines |
| 6 | Obsoletes "forever tasks" | Only the first half | See below |

### Forever tasks

That task asks for two things. Templates deliver the first, pulling tasks in with `::`. They do **not**
deliver the second: daily and period counts with red badges. Keep that task open, narrowed to tracking,
and call it *routines*. Something you do eight times a day probably wants a counter, not eight tasks.

## Risks

| Risk | Guard |
| --- | --- |
| You press on two machines before a sync | Both write the same IDs, so the merge should keep one. **This needs a test** |
| A template breaks unnoticed | `bob templates check`, and the chip shows `⊘` with the reason |
| `::` slows typing | It reads one small note. Measure it against the capture latency budget |
| An older Bob on one machine | The chip stays readable as code. Update every machine before moving the chores |

## Recommended solution

Build it in this order. Each step is useful alone.

1. **Prove the route.** Create the private project, then capture the two tasks by hand on a Monday. This
   needs no new code, and it tests the riskiest part: whether the agent can save the draft.
2. **`bob templates`**, with dates, includes, and skip-if-present. Move the daily and weekly chores onto
   ordinary `run[…]:` chips.
3. **Capture panel:** `::`, named templates on the `Ctrl-T` shelf, and `⌘S` to name a draft.
4. **Task chips:** `add:`, `add!:`, the hover card, and `ga`. Swap the `run[…]:` chips and move the rest.
5. **Later, if you want it:** let `bob tick` add the day summary, and design routines separately.

Good real tests are coming: week and quarter reviews both fall on Monday, January 4, and the year on
January 11.

If you want less, stop after step 2. It gives you most of the value, and you lose only the chip that knows
whether its tasks exist.

### Questions for you

1. Is `⌘↵` right, or did you want `Ctrl+Enter` itself to change? I recommend `⌘↵`.
2. Is a new private `gtd` project fine? I recommend it over borrowing one of your other private projects.
3. Should one press also finish the chore where the chip says `add!:`? I recommend yes.

## Decisions this follows

- `decisions:mac-capture-is-a-thin-client`: Bob owns the grammar and the writes.
- `decisions:agents-wait-on-their-tag`: "starts after" holds the agent, not the task.
- `decisions:agent-tasks-land-in-today`: each new agent task needs a home and a block ID, and is linked today.
- `decisions:task-owned-sase-blocks` and `decisions:capture-edits-sase-blocks`: one recipe per task.
- `decisions:same-capture-dependencies`: tasks in one draft can link to each other.
- `decisions:ctrl-enter-leaves-pre`: what `Ctrl+Enter` does on these chores.
- `decisions:bob-owns-recurring-occurrence-spawn`: it rejects hidden template objects for recurring tasks.
  Templates here are visible and never own a recurring series.
- `decisions:capture-keystrokes-have-latency-budgets`: the `::` menu has to state its cost.

If this ships, record one new decision: a chip names a template and never holds task text.

## Sources

- bob-cli: `docs/capture.md` (bulk templates, saved templates, recipes, agent homes), `docs/agents.md`,
  `docs/periods.md`, `docs/walks.md`, `docs/command-catalog.md`
- bob-plugins: `docs/bob-chips.md`, `docs/bob-navigation-hotkeys.md`
- sase-bob: `docs/dispatch.md`, `docs/commands.md`, `src/bob_sase/scan.py`, `src/bob_sase/draft.py`
- Earlier research: `202610/capture_template_shelf/`, `202611/obsidian_command_chips/`
