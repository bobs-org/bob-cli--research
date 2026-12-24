# Launching SASE agents from Google Keep notes

> **Question.** What is the best way to let a Google Keep note tagged `#sase` and
> `#+<project>` launch a SASE agent? Is it a good idea, and what should change?
>
> Lead report, 2026-12-23, for bead `bob-cli-15g`. It merges four independent reports
> (`cdx`, `cld`, `grk`, `gem`, beside this file) with new checks of the source, the vault
> and the Keep library.

## Verdict: build it

**Keep the request on the phone and the work in Obsidian.** A tagged Keep note becomes an
ordinary Bob task with `#agent` and a `sase` block. The dispatch loop you already run
launches it. Bob then writes the agent's name and start time into the Keep note's title,
and the next `bob gkeep pull` archives the note without importing it.

![Four Google Keep cards: just typed with no mark, handed over with a queued time, launched with an agent name and start time, and a problem card naming an unknown project](keep_notes_launch_agents_cards__final.png)

*Mock-up of one note at each stage. The mark always sits at the start of the title.*

Four things to know before you approve it:

1. **`#+project` alone will help you more often than `#sase`.** The vault holds 314 tasks
   that came from Keep since September, about 90 a month. Five of them ever got an agent.
   Ship the routing first.
2. **It is not instant.** Expect about 15 minutes from typing to a running agent, and
   nearly 30 when the queue is busy. Most of that is the launch queue you have today.
3. **Your notes can become public.** A launched note's text and pictures go into that
   project's bead. The bead repos for `bob-cli`, `sase`, `dev` and `actstat` are public.
   That is already true of `#agent` in Obsidian, but it is easier to forget on a phone.
4. **One bug must be fixed first.** Bob forgets that a Keep note is shared after its cache
   is saved and reloaded (`bob-cli-15h`). Until that is fixed, someone you share a note
   with could launch agents on your machines.

## Is it a good idea?

Yes. You already capture on the phone, Keep works offline and holds pictures, and nearly
everything after the task exists. For the four Keep tasks with both times recorded, the
gap from note to agent was 1.6 to 28 hours, with a median of 14. That is a tiny sample,
but the delay is the wait for you to reach the Mac.

The weak points, and what the design does about them:

| Weakness | Answer |
| --- | --- |
| A phone offers no completion or preview, so typos are silent | Bob writes the problem into the note's title |
| Keep syncs while you type | Bob waits until a note has gone two minutes without an edit |
| The Keep library is unofficial and could break | The task is saved in the vault before Bob touches Keep |
| Whoever can edit the note can launch an agent | Shared notes never launch |

**Alternatives I would not pick:**

- **Launch straight from Keep with no Obsidian task.** Accept, redo, drop and the agent
  card all belong to a task. This would need a second dispatcher and a second review place.
- **Import and archive at once, with no mark.** This is the simplest version, but the
  phone never tells you whether an agent started, which is what you asked for at 19:54.
- **Run the full `pull` on a schedule.** It would also drain ordinary notes and clip web
  pages while you are not looking.

## Changes to your requirements

| # | You asked for | I recommend | Why |
| --- | --- | --- | --- |
| 1 | Stamp notes "instead of" pulling them in | Stamp them **and** file one task | The agent needs a Bob task. `pull` still never imports the note a second time |
| 2 | `pull` deletes these notes | `pull` **archives** them and says "not imported" | Keep empties its trash after [seven days][trash], which would lose the note behind the task's 💡 link. Bob also promises it never deletes from Keep |
| 3 | Text after `#+<project>` is the `sase` block | Text after the **whole tag group** is the block | You also want tags in any order. Read literally, `#+bob #sase #plan` would put `#sase` inside the recipe |
| 4 | Launch if both tags are found on the note | Both must sit **together**, or be real Keep labels. If they are apart, Bob asks in the title | A note *about* these tags should not launch, and a stray tag should not be ignored |
| 5 | Add `+<project>` only for an alias | Same, but skip it when the note's `sase_project:` already names that project | Bob does not know SASE's project list, so it cannot tell that `bob-cli` is already the default on `bob.md`. An extra `+bob-cli` is harmless |
| 6 | Configure `athena` as the default machine | Nothing new: `agents.writer` is already `athena` | A second setting could disagree with the first |
| 7 | *(not covered)* | A note launches **one agent at most** | An edit after handoff must not start another run. Use redo in Obsidian |

## How it works

### Writing a note

| Tag | Meaning |
| --- | --- |
| `#+name` | The area or project note that gets the task. Works alone |
| `#sase` | Give the task to an agent. Needs `#+name` |
| `#@machine` | Run it there instead of on athena |

- **Before the tags** is the task: the first line names it and the rest become notes.
- **After the tags** is the recipe, copied exactly. It may be empty.
- If nothing comes before the tags, the recipe's first line of prose names the task.
- Tags go in any order, on one line or several. Case does not matter.
- A real Keep label counts as the same tag. With labels only, all the text is the task.

This note:

```text
Rotate the relay key
Last done in June.
#sase #+tailnet #@apollo #plan Check the runbook first.
```

becomes this task in `dev.md`, because `tailnet` is an alias there:

````markdown
- [ ] #task Rotate the relay key #agent [💡](…) [created_at:: 2026-12-23T19:58] [created::2026-12-23] ^rotate-relay
	```sase @apollo
	+tailnet #plan Check the runbook first.
	```
	- Last done in June.
````

If your recipe already starts with a `+project`, Bob adds nothing.

### From note to agent

A new command, `bob gkeep sync`, runs on athena every five minutes. The name matches
`bob gmail sync` and `bob gcal sync`. It touches only notes that carry both tags.

| Title starts with | What happened | What `pull` does |
| --- | --- | --- |
| *(no mark)* | Not picked up yet | Leaves it |
| `⏳ Queued Dec 23 20:02 —` | The task is filed. Edits here no longer reach the agent | Leaves it |
| `🤖 bob-cli-15k · Dec 23 20:14 —` | The agent started. Shows `@apollo` when it ran there | Archives it |
| `⚠️ No project "bbo" —` | Nothing was filed. Fix the tag and Bob tries again | Leaves it |
| `⚠️ Not launched: <reason> —` | The task is in Obsidian with the reason under it | Archives it, with a warning |

A note is normally marked twice, then left alone. If you close the task or remove
`#agent` before anything launches, `pull` archives the note and says so. Pinned and shared
notes never launch, so pinning a note is a handy way to hold a draft.

If you edit a note after handoff, `pull` files the new text beside the first task as a
`· revised` task without `#agent`. This is how edited notes work today.

### `#+project` without `#sase`

Nothing happens until you run `pull`, which files the task in that note instead of
`gkeep_inbox.md`. An unknown name goes to the inbox with a warning row, as Gmail routing
does today. A note with `#sase` but no `#+project` is imported as usual, with a hint.

### What `pull` prints

```text
Google Keep → 2 to import · 2 already with an agent · 1 waiting

Imported
  ✓ Call the dentist           gkeep_inbox.md · archived
  ✓ Buy wood screws            dev.md · archived

Archived, not imported · an agent already has these
  🤖 Pager jumps when I resize  bob-cli-15k · Dec 23 20:14 · bob#^pager-jumps
  🤖 Rotate the relay key       tailnet-3p @apollo · Dec 23 21:02 · dev#^rotate-relay

Left in Keep
  ⏳ Speed up bank import       queued 20:31 · no agent yet

✓ 2 imported · 4 archived · 1 left in Keep
```

`pull -d` prints the same groups with "would". A tagged note that has waited over 30
minutes with no mark gets an amber line pointing at `bob gkeep doctor` on athena. The Keep
badge in Obsidian and Mac Capture stops counting launched notes, since they need nothing
from you.

## Where the reports disagreed

| Question | Positions | Decision and evidence |
| --- | --- | --- |
| Mark the title or the body? | Title: cdx, cld. Body: gem. Both: grk | **Title.** In an offline test, a title edit uploads exactly the one record that archiving a note uploads today. A body edit also resends the text, which the library's maintainer says [breaks formatting][rich] |
| Archive or trash? | Trash: cdx. Archive: the rest | **Archive**, for the reasons in change 2 |
| Typed tags or real labels? | Labels required: gem. Either: the rest | **Either.** Google documents a [50-label limit][labels] but nothing about `+` or `@` in hashtags, so typed text has to be enough |
| Which machine checks Keep? | Mac `bob tick`: grk. Athena: the rest | **Athena.** The Mac sleeps, and being away from it is the whole point |
| How often? | 2, 5 or 10 minutes | **5.** A [comparable integration][ha] defaults to 15, and one user's reported limit was [150 requests a minute][quota]. Back off when throttled |
| Write the task first, add `#agent` later? | Two steps: cdx. One: the rest | **One step**, recording the task's block ID before the write. After a crash Bob looks for that ID and never files twice |

## For the planner

**Reuse**

- `parent_notes` resolves names and reports stem or alias. Gmail's `RouteContext` and
  `RouteVerdict` already do label routing with typed problems.
- `render_sase_fence_lines` writes the block. `capture::insert_task_line` places the task,
  and `pull` already uses it.
- `status` already has the unattended token read, the lock and the back-off.

**Rules to keep**

- **Receipts decide, marks only display.** To compare a note with its receipt, strip Bob's
  own mark from the title and fingerprint the rest. No second record is needed. A marked
  note without a receipt is held: either the vault has not synced or the note is a copy.
- **Only the `agents.writer` host hands notes over.** `pull` on any host leaves unlaunched
  ones alone, so two machines cannot import the same note.
- **Receipts gain optional fields** for the handoff and block ID. `pull` writes one file
  today, so routing needs one transaction per destination and recovery across all of them.
- **The mark is guarded by title only.** A body edit must not block it.
- **Mark the first launch only.** A later redo never changes the title. Read the name and
  `launched_at` from the agent note, which reaches athena by sync for apollo tasks.
- **A note that already has a task is never handed over.** Its mark says to add `#agent`
  in Obsidian.
- **Escape a typed `#agent`.** Today only `#task` is escaped, so an ordinary `pull` can
  write a live request from a note title.
- **Agents cannot run `sync`.** Reuse `refuse_agent_requests`.
- **One switch:** `gkeep.sync: on`, default off, shared by every machine. While it is off,
  `#sase` notes are filed by `#+project` as ordinary tasks.
- **Schedule** with a systemd user timer beside `bob-ref-intake.timer`. After 15 minutes of
  failures, send one alert. A reboot locks the stored Keep token until you unlock it once.

**Decisions that govern this**

- `decisions:machine-owns-agent-request` and `decisions:task-owned-sase-blocks` cover the
  machine and the block.
- `decisions:servers-queue-note-writes` queues only claims and reading tasks, so `sync`
  writes directly, as `bob capture` does.
- `decisions:task-lines-carry-birth-and-close-minutes` lets Keep's own time be the birth
  minute.
- `decisions:bob-cli-releases-ride-a-daily-train` sets how versions reach each machine.
- Record a new decision for the tag rules and "receipts decide, marks display".

**Tests that matter most:** a half-typed note does not launch; a shared note never
launches, with a fresh or an old cache; a crash at any step files one task; a Mac `pull`
during handoff files nothing; a wrong project reaches the title; a body edit after handoff
survives `pull`; an apollo task gets its mark.

## Evidence and limits

**Checked for this report:** the Keep adapter, planner, receipts and escaping in bob-cli;
routing and exposure rules in sase-bob; the timers and machine settings in chezmoi. I ran
the pinned `gkeepapi` 0.17.1 offline: one collaborator became zero after a save and reload,
as `cdx` and `cld` also found. From claim to running took a median of 8 minutes over 85
dispatches, 19 at the 90th percentile and 123 at worst.

**Launch times are wrong today.** `sase-bob` labels New York time as UTC, so start times
read five hours early (`bob-cli-139`). The mark would show the wrong time until it is fixed.

**Not checked:**

- Nobody touched live Keep. Whether a title edit is safe while the note is open on your
  phone needs your test.
- Older articles say Keep turns typed hashtags into labels. I found nothing current, and
  nothing on `#+name` or `#@name`.
- The 15 and 30 minute figures add up measured and designed waits. No full run was timed.

## Questions for you

1. **Archive instead of delete?** *Default: archive.*
2. **Is a five-minute check fast enough?** *Default: yes. The queue takes longer.*
3. **Is it fine that `#sase #+bob` publishes the note?** *Default: yes, as with `#agent`
   today. Tasks under body, cash, job and love are already refused for public projects.*
4. **Which project names do you want on the phone?** Only `bob-cli` and `tailnet` are
   aliases today. `roost`, `snipstop`, `actstat`, `sase-bob` and `sase-spotify` match no
   note. *Default: add them as aliases on `dev.md`.*
5. **Where should `#+sase_bob` run?** Today it falls through to the `dev` project. You
   typed `+bob-cli` by hand on this very task. *Default: set `sase_project: bob-cli` on
   `sase_bob.md`.*

## Recommended solution

Build **"request in Keep, task in Obsidian"** in this order. Each step is useful alone.

| Step | Repo | Work | Size |
| --- | --- | --- | --- |
| 1 | bob-cli, sase-bob | Fix shared notes (`bob-cli-15h`) and launch times (`bob-cli-139`). Escape `#agent` | small |
| 2 | bob-cli | Read the tags. `#+project` files the task in that note, and `list` shows where each note will go | medium |
| 3 | bob-cli | `bob gkeep sync`: hand over quiet notes, once each, from athena only | large |
| 4 | bob-cli | Title marks, the new `pull` groups, and the badge count | medium |
| 5 | chezmoi | Update Bob on every machine, then turn on `gkeep.sync` and athena's timer | small |

An older Bob would read a marked note as edited and import it again, so every machine must
be updated before step 5. Before turning it on, try one throwaway note while it is open on
your phone. If the title edit disturbs what you are typing, drop the title marks. Notes
still launch, `pull` still clears them, and only the phone loses the receipt.

[trash]: https://support.google.com/keep/answer/6262765?hl=en
[labels]: https://support.google.com/keep/answer/6191044?hl=en
[rich]: https://github.com/kiwiz/gkeepapi/issues/177
[quota]: https://github.com/kiwiz/gkeepapi/issues/126
[ha]: https://github.com/watkins-matt/home-assistant-google-keep-sync
