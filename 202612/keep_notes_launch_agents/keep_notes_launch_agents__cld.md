# Launching SASE agents from Google Keep

> **Question.** What is the best way to let a Google Keep note tagged `#sase` and
> `#+<project>` launch a SASE agent? Is it a good idea, and what should change in the
> requirements?
>
> Researcher `cld`, 2026-12-23. Source task: `sase_bob#^sase-gkeep-tag` (bead `bob-cli-15g`).

## Short answer

**Build it, as a thin layer over the `#agent` loop you already have.** The Keep note
becomes an ordinary Obsidian task that carries `#agent` and a `sase` block. The existing
loop launches it. Bob then writes the agent's name and launch time into the Keep note's
title, and the next `bob gkeep pull` clears the note without importing it again.

- **The task goes in Obsidian and the receipt stays in Keep.** Your last note can be read
  as "skip Obsidian entirely". I advise against that, because review, redo, drop and the
  agent card all hang off a Bob task.
- **Stamp the title, not the body.** A title edit does not resend the note's text, so it
  cannot overwrite what you are typing.
- **Fix one bug first.** Bob forgets that a Keep note is shared after its first cached
  read. With this feature, a collaborator on a shared note could launch agents.
- **Expect about 15 minutes from typing to a running agent, and 25 or more when the queue
  is busy.** About half of that is the existing launch queue. For something urgent, Telegram already launches agents at once.

![Four Google Keep cards: just typed with no mark, picked up with the agent name and queued, launched with the agent name and time, and a problem card naming the wrong project tag](gkeep_sase_agent_launch_mock__cld.png)

*Mock-up of the same note at each stage. The mark is always at the start of the title.*

## What exists already

Most of the feature is built. These facts were checked in source or on athena today.

| Need | Already there |
| --- | --- |
| Launch from a task | `sase-bob` runs any `#agent` task every minute, on athena and apollo |
| Recipe and machine | A task's `sase @apollo` block holds both; `agents.writer: athena` is the default machine |
| `#+name` to a note | `resolve_parent` matches a note's name, then `project_name_aliases`, ignoring case |
| "Clear, don't import" | A Keep note whose exact content has an import receipt is archived only |
| Unattended Keep login on athena | The token is in `pass`, and the gpg cache lasts 400 days (a reboot still needs one unlock) |
| Vault sync from athena | `bob-vault-sync` runs continuously |

Three things are missing: reading the tags, something that checks Keep on athena, and
writing the stamp. The Keep adapter can only read, download pictures and archive today.

## Is it a good idea?

Yes, for work you want started while you are away from the Mac. Keep is already where
your phone ideas land, it works offline, and it carries pictures.

It has real weaknesses, and the design below answers them:

- **A phone gives no completion or preview.** A typo in a project or machine would be
  silent. So Bob writes the problem back into the note's title.
- **Keep syncs while you type.** A naive check could launch half a prompt. So Bob waits
  until a note has been unedited for two minutes.
- **The Keep library is unofficial.** The official API is for Workspace administrators and
  has no way to edit a note ([guide][api], [methods][rest]). Google could break this at
  any time, so losing Keep must never lose a task.
- **A note becomes a way to run code.** Whoever can write to the note can launch an agent.
  See [Safety](#safety).

### Alternatives

| Option | Verdict |
| --- | --- |
| **Task in Obsidian, receipt in Keep** | **Recommended.** Reuses the whole review loop |
| Launch straight from Keep, no Obsidian task | Rejected. Requests are identified by a task, so this needs a second dispatcher and has no place to accept, redo or drop the result |
| Import and archive at once (your first idea) | Works and is simplest, but the phone never shows whether an agent started |
| Telegram | Best when speed matters: it already launches agents from text or photos. It creates no Bob task. A Telegram command that runs `bob capture` would fix that and is worth a separate task |

## Changes to your requirements

| # | You asked for | I recommend | Why |
| --- | --- | --- | --- |
| 1 | Maybe no import at all | Import the task at handoff; `pull` never imports it a second time | The agent needs a Bob task |
| 2 | Text after `#+<project>` is the `sase` block | Text after the **last tag in the group** is the block | You also want tags in any order. Read literally, `#+bob-cli #sase #plan` would put `#sase` in the recipe |
| 3 | `pull` deletes these notes | `pull` **archives** them | Keep empties its trash after [seven days][trash], which would likely break the task's 💡 link. Bob's rule that it never deletes from Keep also stays true |
| 4 | `pull` removes every such note | Only **launched** notes. Others stay, with the reason shown | Clearing an unlaunched note would lose the request |
| 5 | Stamp the agent's name and time | Two stamps: queued, then launched | Queued to running took a median of 8 minutes over 84 past requests, and 19 at the 90th percentile |
| 6 | Add `+<project>` only when needed | Add it when the name is an alias, unless the note's `sase_project:` is that name | Bob cannot otherwise tell the cases apart. `bob-cli` on `bob.md` and `tailnet` on `dev.md` look the same in the vault |
| 7 | Configure a default machine | Reuse `agents.writer` | It is already `athena`, and a second setting could disagree |
| 8 | (not covered) | One Keep note launches at most one agent, ever | A later edit must not start a second run |

For #6, adding `sase_project: bob-cli` to `bob.md` keeps `#+bob-cli` clean. Without that
line it gets a harmless `+bob-cli`. If your recipe already starts with a `+project`, Bob
leaves it alone, since SASE refuses two.

## The design

### Writing a note

| Tag | Meaning |
| --- | --- |
| `#+name` | Which area or project note gets the task. Works alone |
| `#sase` | Hand the task to an agent. Needs `#+name` |
| `#@machine` | Run it on that machine instead of the default |

- Tags can be in any order, but must sit together. Case does not matter.
- Text **before** the tags is the task: the first line is its name, the rest its notes.
- Text **after** the tags is the recipe, copied exactly.
- If nothing comes before the tags, the recipe's first line of prose also names the task.
- Real Keep labels count too, when the text lacks that kind of tag. Text wins if they
  differ. Keep allows only [50 labels][labels], so typed text has to be enough.
- `#sase` without `#+name` does nothing, and `bob gkeep list` says what is missing.

This note:

```text
Rotate the relay key
Last done in June.
#sase #+tailnet #@apollo #plan Check the runbook first.
```

becomes this task in `dev.md`:

````markdown
- [ ] #task Rotate the relay key #agent [💡](…) [created_at:: 2026-12-23T19:58] [created::2026-12-23] ^rotate-relay
	```sase @apollo
	+tailnet #plan Check the runbook first.
	```
	- Last done in June.
````

### From note to agent

A new command, `bob gkeep sync`, runs on athena every five minutes. It looks only at notes
with both `#sase` and `#+name`, and each run does whatever is still undone:

1. **Hand over.** Take notes left unedited for two minutes. Write and verify the task,
   save its receipt with the task's block ID, and commit.
2. **Let the existing loop work.** `sase-bob` needs no change.
3. **Stamp.** Find the task by its block ID, read its agent note, and update the title.

| Title starts with | Meaning | What `pull` does |
| --- | --- | --- |
| *(no mark)* | No agent yet | Leaves it |
| `⏳ bob-cli-15k queued —` | The agent has a name but has not started | Leaves it |
| `🤖 bob-cli-15k · Dec 23 20:14 —` | Launched. `@apollo` follows the name when it is not the default | Archives it |
| `⚠️ Not launched: no project bob-cl, try bob-cli —` | Nothing was filed. Fix the tag and it tries again | Leaves it |
| `⚠️ Filed, not launched: task is blocked —` | The task is in Obsidian and needs you there | Archives it, with a warning |

Rules that keep this reliable:

- **Receipts decide, stamps only display.** Bob strips its own stamp before comparing a
  note with its receipt. A stamped note with no receipt, such as a copy made in Keep, is
  held and never launched.
- **Only athena hands notes over.** A `pull` on the Mac leaves unlaunched ones alone, so
  the two cannot both import a note.
- **Edits after handoff are kept.** `pull` files the new text as a `· revised` task beside
  the first, without `#agent`. This matches how edited notes work today.
- **A stamp is guarded like an archive.** If the note changed since Bob read it, Bob skips
  the stamp and tries on the next run.

Why the title: I ran the pinned `gkeepapi` offline. Setting a title sends only the note's
header. Setting the text also resends the whole body, and the library's maintainer says
that [breaks existing formatting][rich]. Colour is no substitute, since one report says
[colour changes do not show][color] in Keep's apps.

### What `pull` prints

```text
Google Keep → 1 to pull · 2 launched · 1 waiting

  ✓ Call dentist            written → gkeep_inbox · archived

Launched from Keep: archived, not pulled (the tasks are already in Obsidian)
  🤖 Pager jumps on resize  bob-cli-15k · Dec 23 20:14 · bob#^pager-jumps
  🤖 Rotate the relay key   tailnet-3p @apollo · Dec 23 21:02 · dev#^rotate-relay

Left in Keep
  ⏳ Speed up bank import   no agent yet · athena checks every 5 minutes

✓ 1 written · 3 archived · 1 left in Keep
```

`pull -d` prints the same groups with "would archive". The Keep badge in Obsidian and Mac
Capture should not count launched notes, because they need nothing from you.

## Safety

- **Shared notes must never launch, and today's check is unreliable.** `gkeepapi` loads
  collaborators from `roleInfo` but saves them as `collaborators`. In an offline test, a
  shared note went from one collaborator to none after one save and reload. The adapter
  reloads saved state on every run.
- **`#agent` typed in a Keep note is not escaped today**, so an ordinary pull would write a
  live request. Escape it, so `#sase` is the only way to launch from Keep.
- **Existing protections still apply**, because launches go through the normal loop:
  private notes never reach public projects, and `$(…)` always asks you first.
- **Agents cannot use this path.** Bob already refuses a pull that adds `#agent` when an
  agent runs it. `sync` needs the same check.
- **Checking Keep more often is a policy change.** Five minutes is 288 checks a day.
  `bob gkeep status` limits itself to 48, and a comparable Home Assistant integration
  [defaults to every 15 minutes][ha]. One user hit Google's limit at [150 requests a
  minute][quota], far above this. Reuse the existing back-off, and keep the short-lived
  access token between runs so Bob does not log in 288 times a day.

## Evidence and limits

**Checked today:** the Keep adapter, import receipts, classifier and agent guard in
bob-cli; routing and block rules in sase-bob; both machines' settings in chezmoi; 84
dispatched agent notes for launch delays; the pinned `gkeepapi` source plus two offline
tests. SASE's own analyzer accepts `+tailnet` alone or first in a recipe, and refuses it
later in the line.

**Launch times are wrong today.** On 75 of 89 dispatched notes, `launched_at` is earlier
than the pickup, because New York time is labelled as UTC. It is already filed as
`bob-cli-139`. Stamps would show the wrong time until it is fixed.

**Not checked:**

- I did not touch live Keep. A real title edit, including one made while the note is open
  on a phone, needs your test.
- I found no source on how Keep treats `#+name` or `#@name`. Typed text should work either
  way, but whether Keep offers them as labels is unknown.
- I found no source on whether a Keep link opens a trashed note.
- The 15 and 25 minute figures add about 7 minutes of waiting (quiet period, five-minute
  check, pickup) to the median and 90th percentile queue times. No end-to-end run was
  measured.
- While searching beads I saw the title of `bob-cli-15h`, which describes the shared-note
  bug. I did not open it, and the test above is my own.

Relevant decisions: `decisions:machine-owns-agent-request`,
`decisions:task-owned-sase-blocks`, `decisions:servers-queue-note-writes` and
`decisions:bob-cli-releases-ride-a-daily-train`. The third covers dispatch and
reading-task changes, not new tasks, so the plan should say that `sync` writes directly.

## Recommended solution

Build **"task in Obsidian, receipt in Keep"** in this order. Each step is useful alone.

| Step | Repo | Work | Size |
| --- | --- | --- | --- |
| 1 | bob-cli, sase-bob | Make shared notes stay shared; escape `#agent`; fix `bob-cli-139` | small |
| 2 | bob-cli | Read the tags. `#+name` alone files a pulled task in that note; `list` explains problems | medium |
| 3 | bob-cli | `bob gkeep sync`: hand over quiet notes from one host, one launch per note | large |
| 4 | bob-cli | Title stamps, and the new `pull` groups and badge count | medium |
| 5 | chezmoi | Update Bob on every machine, then set `gkeep.agents: on` and add the athena cron job | small |

An older Bob would treat a stamped note as edited and import it again, so every machine
must be updated before step 5.

**Test before relying on it:** a note edited mid-check launches once and whole; a shared
note never launches; a crash between writing the task and saving the receipt creates one
task; a Mac `pull` during handoff creates no duplicate; a wrong project name reaches the
title; an apollo note is stamped after its vault change syncs back.

**Questions for you**, with my defaults:

1. Is archiving fine in place of deleting? *Default: archive.*
2. Is a five-minute check fast enough? *Default: yes. Waiting for the agent takes longer.*
3. Will you add names for projects with no Bob note or alias? `roost`, `snipstop`,
   `actstat`, `sase-bob` and `sase-spotify` do not resolve today. *Default: add them to
   `project_name_aliases` on `dev.md`. The `sase_actstat` project is closed, so it cannot
   take new tasks.*

[api]: https://developers.google.com/workspace/keep/api/guides
[rest]: https://developers.google.com/workspace/keep/api/reference/rest
[trash]: https://support.google.com/keep/answer/6262770?hl=en
[labels]: https://support.google.com/keep/answer/6191044?hl=en
[rich]: https://github.com/kiwiz/gkeepapi/issues/177
[color]: https://github.com/kiwiz/gkeepapi/issues/184
[quota]: https://github.com/kiwiz/gkeepapi/issues/126
[ha]: https://awesome.ecosyste.ms/projects/github.com%2Fwatkins-matt%2Fhome-assistant-google-keep-sync
