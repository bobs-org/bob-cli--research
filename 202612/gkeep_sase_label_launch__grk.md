---
title: "Launch a SASE agent from a labeled Google Keep note"
author: grk
bead: bob-cli-15g
date: 2026-12-23
---

# Launch a SASE agent from a labeled Google Keep note

Researcher `grk`, for bead `bob-cli-15g`. This is a design recommendation for the planner. It does not implement the feature.

## Verdict

Build it as two small doors on the Keep drain that already exists, not as a new importer and not as a delete button.

1. A project label files the note into that area or project note.
2. A sase label, together with a project label, files the note the same way, arms `#agent`, writes one SASE block, and leaves the Keep note in place with a visible agent stamp.
3. `bob gkeep pull` never imports a sase note. Once launch has filed it, pull archives it and says, in the same sentence, that it was not imported.

The phone note is a capture card. The Obsidian task is the work. The Keep stamp is the receipt you can see without opening the vault. Dispatch, the agent card, and the work log already know how to run a task that has `#agent` and a SASE block. Keep should hand them that task and then get out of the way.

## The request, one reading

The task was refined four times on 2026-12-23. Read as a sequence, it says:

| When | What it adds |
| --- | --- |
| Headline | Automatically take a Keep note when it has both a sase label and a project label. |
| 15:21 | Text after the project tag is the SASE block. |
| 19:45 | The project label chooses the area or project note. A project label alone is enough for `bob gkeep pull` to file there. A `+` token is written into the SASE block only for an alias such as `+tailnet`, which files in `dev` and prepends `+tailnet`. |
| 19:50 | An `@machine` label chooses the machine. `athena` is the fleet default, configured in chezmoi. The sase label and the project label may appear in either order. |
| 19:54 | Do not clear a sase note off the phone when the agent starts. Stamp it with the agent name and the time, the way an Obsidian task gains `🤖 name`. `bob gkeep pull` removes those notes and does not import them, and its output must say so. |

That is a good idea. The Keep note that became this very task already shows the hole: the drain can turn a phone note into a vault task, and a person still has to move it, write the recipe, and arm the agent. The labels are the missing instructions, written where the note is born.

## What I would not build

**Keep as the only queue.** A stamp on the phone with no Obsidian task would be easy to see and hard to run. Claiming, binding, the work log, redo, and the agent card all hang off a `#task` line and its Zone 4 SASE block (`decisions:task-owned-sase-blocks`, `decisions:machine-owns-agent-request`). The task has to exist.

**Capture grammar typed into Keep.** `@route`, `%sase:`, and `%o:agent` already create this task from a keyboard. A phone note is a title, a few lines, and chips. Teaching the Keep body the capture grammar would duplicate `bob capture` and punish a small keyboard. Labels plus one recipe body match the note Bryan actually writes.

**Permanent delete.** `docs/gkeep.md` promises that nothing is ever deleted from Keep. The adapter archives under a content guard and has no delete operation. Archive is the removal Bryan will see in the Keep inbox, and `bob gkeep list -a` can still find the note. The output should say "archived, not imported" so the word he used, deleted, is answered without a new destructive operation.

**Folding launch into `bob gkeep pull`.** Pull clips URL-only notes, copies images, commits, and archives. `bob tick` leaves that step `manual` because of the clipping (`docs/tick.md`). Launch does none of that clipping. It needs its own command and its own tick step.

## Adjustments

Each item states the rule to build. The quote under it is the task wording it changes.

### 1. Archive a filed sase note. Do not delete, and do not archive early

`bob gkeep pull` archives a sase note only after a launch receipt proves the vault task exists. The human line says the note was not imported, names the destination file, and names the agent when one has picked the task up. An unfiled sase note stays in Keep. Pull prints that `bob gkeep launch` owns it.

> "These notes should just be deleted by the `bob gkeep pull` command, not pulled in."

Archiving an unfiled note would drop the only copy of a request launch has not taken. Permanent delete would drop it forever. The content guard already refuses to archive a note that changed since we read it. Launch and pull share that guard and the existing pull lock.

### 2. Two commands

`bob gkeep launch` files sase notes, arms them, and stamps Keep. It does not archive and it does not clip.

`bob gkeep pull` keeps today's drain for ordinary notes, files a project-only note into that note's area or project, and treats a sase note as in adjustment 1.

> "automatically pull in" and, later, "instead of removing/pulling in".

The headline and the 19:54 note are both kept: launch pulls the work into the vault, and the phone note stays until an explicit pull archives it.

### 3. Chips and typed tokens are the same three controls

Accept either surface. Bryan can apply Keep labels or type the tokens in the title or body. He does not have to do both.

| Meaning | Label chip | Typed token |
| --- | --- | --- |
| Launch | `sase` | `#sase` |
| Project | `+tailnet` | `#+tailnet` or `+tailnet` |
| Machine | `@apollo` | `#@apollo` |

Matching is case-insensitive. A single leading `#` on a chip is accepted and ignored, so a chip named `#sase` still works. The word `sase` in a sentence is not a control. Typed `+name` and `@name` are controls only in the header, defined below, so a recipe can still say `+other` or mention a host.

The account cache from 22 Dec has only the labels `a`, `b`, and `c`, and no note body containing `#sase`. This grammar is new. Inline tokens work before any chip is created. Chips are worth creating because the Keep list can then be filtered to `sase`.

> "the `#sase` and `#+<project>` labels" and "placed before or after".

### 4. The project tag splits the recipe. A chip with no typed tag uses the body

When a typed project token appears, the SASE payload is the text after the first one. `#sase` and machine tokens are stripped wherever they sit, including after that split, so their order does not matter. A later `+name` stays in the payload. That is how a note filed by the stem `dev` can still carry a hand-written `+tailnet` line.

When the project is only a chip, the Keep title is the task title and the whole body is the payload. A chip has no position, so "text after the tag" cannot apply to it.

The title, with control tokens removed, is the task title. Text before the typed project token becomes description lines under the task, not recipe text. Nothing the user wrote is dropped on the floor.

> "All text after the `#+<project>` tag should be treated as part of the sase block."

### 5. Prepend `+alias` only when the route matched an alias

Resolve the project token with the existing parent resolver (`resolve_parent` in `src/native/parent_notes.rs`). It already distinguishes a stem match from `project_name_aliases`.

- Stem, such as `+dev` → file in `dev.md`. The payload does not gain `+dev`.
- Alias, such as `+tailnet` → file in the note that owns the alias. `dev.md` owns `tailnet` today. Prepend a line `+tailnet`, using the spelling stored in frontmatter. If that line is already the first payload line, do not write it twice.
- Several tokens that resolve to one note, and at least one is an alias, file there and prepend that alias. `+dev` and `+tailnet` together mean "the dev note, SASE project tailnet".
- Two destinations, an unknown name, an ambiguous alias, or a closed project: hold the note in Keep and print the resolver's existing hint. Do not create a note. Do not fall back to `gkeep_inbox.md`.

Areas and project notes both qualify. An area is always an open destination. A project note whose `^prj` is done or canceled is a hold.

> "add the task to the dev file, but prepend `+tailnet`".

No second mapping table. The alias field is already that table, and Gmail routing uses it the same way (`docs/gmail.md`, `docs/projects.md`).

### 6. The machine is the fence opener. The default is already `athena`

A known machine becomes the fence info string `sase @apollo`, written by `canonical_opener_info`. No machine becomes a bare `sase` opener. The payload does not contain `@apollo`, and the task does not gain a machine tag.

Chezmoi already sets this. `home/dot_config/bob/config.yml` in the chezmoi repo has `agents.writer: athena` and machines `athena` and `apollo`. That writer owns every request that names no machine (`decisions:machine-owns-agent-request`). Do not add a `gkeep.default_machine` key.

An unknown machine, or two different machines, holds the note. The in-vault rule falls an unknown name back to the default so the default host can write a refusal. At the Keep door the note has not been written yet, so the safer act is to leave it and name the typo. A task that is already in the vault keeps today's fallback.

> "the default, which should be configured (in my chezmoi repo) to be `athena`".

### 7. Arm `#agent`, and hold a TODO instead of asking a headless tick

A SASE block without `#agent` launches nothing. The sase label means arm `#agent` on the new task line. Do not write the retired `#agent_plan` or `#agent_research` tags.

The TODO detector already counts a recipe. A headless launch that would newly arm a TODO holds the note and prints `TODO in the recipe`. `bob gkeep launch -y` is the yes for the notes in that run. The tick step never passes `-y`. A later edit of the recipe is a new question (`decisions:task-todos-ask-but-never-block`).

A signed agent cannot run launch. Pull already refuses a write that would add an `#agent` family tag while `agent.name_env` is set (`refuse_agent_requests` in `src/native/gkeep/pull.rs`). Launch uses that same refusal and writes nothing.

### 8. One filing. An edit after launch does not start a second agent

The import ledger keys on the Keep id, as it does today. Launch writes one receipt kind, `launched`. A second launch pass refreshes the stamp and does not append another task.

If the user edits the Keep note after that receipt, launch prints `edited after launch` and leaves both the note and the original task alone. A new agent is an explicit `bob gkeep launch --redo ID`, which files a new task only when Bryan asks. Silent relaunch is how a phone typo becomes two agents.

### 9. Pinned sase notes launch. Shared notes never do. URLs are not clipped

A pin means "do this". Launch includes pinned sase notes. Ordinary pinned notes stay out of pull unless `--include-pinned`, which is today's rule.

A shared note stays out of both new paths. Collaborators are not a dispatch source.

A sase note whose body is a URL becomes a task whose recipe is that URL. Launch does not run the reference clipper. A project-only URL note still clips, and the project label is the parent, ahead of `-P` and the prompt. That matches today's rule that a valid `@route` on the note beats `-P`.

### 10. Ordinary unlabeled notes are unchanged

No project label and no sase label: `bob gkeep pull` still appends to `gkeep_inbox.md` and archives after the vault proves the write. Launch ignores those notes.

## How a phone note should look

The layout to teach, chips or typed tokens:

```text
Title: Fix stubby timeouts

#+tailnet #@apollo
Compare the two stubby configs and propose the smaller change.
```

The same note with chips `sase`, `+tailnet`, and `@apollo`, and a body that is only the sentence, means the same thing.

What lands in `dev.md`:

```markdown
- [ ] #task Fix stubby timeouts #agent [💡](https://keep.google.com/u/0/#NOTE/…) [created_at:: 2026-12-23T20:04] [created::2026-12-23]
	```sase @apollo
	+tailnet
	Compare the two stubby configs and propose the smaller change.
	```
```

`+tailnet` is there because `tailnet` is an alias of `dev`, not the file stem. `@apollo` is on the opener only. The birth minute is Keep's own created time, which is the exception `decisions:task-lines-carry-birth-and-close-minutes` already grants this importer. The fence is the one `render_sase_fence_lines` already emits: lowercase `sase`, a run of backticks longer than anything in the payload, tab-indented, Zone 4.

A stem label is quieter. Chips `sase` and `+dev`, body `Sketch the launch output`, file in `dev.md` with opener `sase` and a payload of that one sentence. There is no `+dev` line. The unwritten machine is athena, because `agents.writer` is athena. The opener stays bare so a reader can see that nobody overrode the default.

A project-only note has no fence and no `#agent`. Pull files it and archives it:

```text
Title: Buy wood screws
Chip: +dev
Body: 1 inch, box of 100
```

That becomes an ordinary task under `dev.md`, then leaves the Keep inbox.

## Stamp

The Obsidian stamp, from `docs/agents.md`, is the link `[[agents/2026/bob-cli-15g|🤖 bob-cli-15g]]` plus a work-log line `*2026-12-23 20:04* — 🤖 bob-cli-15g picked up on athena`. The agent name does not exist when launch files the task. Bind writes it later, possibly on apollo, after apollo's dispatcher claims an `@apollo` task. Launch should not pretend to know the name, and bind should not grow a Keep client.

Two passes of the same `bob gkeep launch` command:

| Pass | Keep title prefix | First body line |
| --- | --- | --- |
| Just filed | `⏳ apollo · Fix stubby timeouts` | `*2026-12-23 20:04* — queued for apollo` |
| Agent link seen on the task | `🤖 bob-cli-15g · 20:04 · Fix stubby timeouts` | `*2026-12-23 20:04* — 🤖 bob-cli-15g picked up on apollo` |

The title prefix is what the Keep list shows without opening the note. The body line matches the work log, so the phone and the vault say the same sentence. The pickup line replaces the queued line. The original title is preserved after the prefix.

The receipt stores the exact title and body we last wrote. A note that still equals that image is ours. A note that equals the pre-stamp source is waiting for a stamp retry. Anything else is a user edit, and adjustment 8 applies. The archive guard compares against the current text, including the stamp, so pull can archive a stamped note and will refuse one Bryan is editing.

Coloring the Keep note was considered and left out. The title prefix is visible in the list, and a color fights a color the user picked.

## What pull and launch print

Use the glyphs `ui.rs` already pins: `✓` `!` `✗`.

Launch:

```text
✓ queued for apollo · dev · via alias tailnet
  Fix stubby timeouts
  ⏳ left in Google Keep

✓ stamped · 🤖 bob-cli-15g · 20:04 · apollo
  Fix stubby timeouts

! held · unknown project "nope"
  left in Google Keep
  hint: to accept this name, add `project_name_aliases: ["nope"]` to …

2 queued · 1 stamped · 1 held
```

Pull, when one of those notes is already filed:

```text
✗ not imported · archived
  Fix stubby timeouts
  already filed in dev · 🤖 bob-cli-15g

✓ filed in dev · archived
  Buy wood screws

✓ filed in gkeep_inbox · archived
  Call the dentist

1 archived without import · 2 filed
```

A sase note launch has not filed yet:

```text
✗ not imported · left in Google Keep
  Fix stubby timeouts
  bob gkeep launch owns this note
```

`-f json` adds an action `launch` on the launch command, and on pull an action `archive_only` with `skip_reason: sase_launch` for a filed sase note and `skip_reason: sase_pending` for an unfiled one. Existing actions keep their meaning. Notes with these labels do not exist in the account yet, so this does not reinterpret a stored pull result. Document the new strings in `docs/gkeep.md`. A `!` release mark is not warranted while no current action changes its meaning.

`bob gkeep list` grows four states beside today's `new` / `pending` / `revised`: `launch`, `queued`, `stamped`, `held`. The NOTE hint shows `→ dev · via alias tailnet · @apollo`, with `@apollo` in the machine color from `agents.machines`.

`bob gkeep status`, and the Keep footer that speaks its sentence, split the counts: `2 to pull · 1 to launch`. A sase note is not "to pull". Otherwise the badge stays lit for a note the drain will refuse to import.

`bob gkeep doctor` gains one row, `sase labels`, reading `writer athena · machines athena, apollo · routes use note stems and project_name_aliases`.

## Holds

Launch prints `! held` and writes nothing. Pull does not archive these, and does not import a note that has a sase label.

| Condition | Line |
| --- | --- |
| `#sase` and no project | `needs a project label` |
| Project token does not resolve | the parent resolver's hint |
| Two project destinations | `two projects` |
| Closed project | `closed project` |
| Unknown or second machine | `unknown machine` or `two machines` |
| Label and typed token disagree | `project label and text disagree` |
| Payload empty after stripping | `empty recipe` |
| TODO in the recipe, no `-y` | `TODO in the recipe` |
| Edited after a launch receipt | `edited after launch` |
| Shared | today's shared skip |

A project-only note with a bad project label is also a hold for pull. Sending it to the inbox would file it somewhere the label said not to.

## Lifecycle

```mermaid
---
title: "When does a sase Keep note leave the inbox?"
accTitle: "Sase Keep note lifecycle"
accDescr: "Launch files the note and stamps it. Pull archives it later and does not import it. A hold stays in Keep."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TD
  OPEN["`**Open**<br/>sase label in Keep`"]
  HOLD["`**Held**<br/>stays in Keep`"]
  QUEUED["`**Queued**<br/>task filed, hourglass stamp`"]
  STAMPED["`**Stamped**<br/>agent name and time`"]
  ARCHIVED["`**Archived**<br/>pull says not imported`"]
  OPEN -->|"route fails"| HOLD
  OPEN -->|"launch files it"| QUEUED
  QUEUED -->|"bind has a name"| STAMPED
  QUEUED -->|"pull"| ARCHIVED
  STAMPED -->|"pull"| ARCHIVED
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class OPEN decision
  class QUEUED,STAMPED,ARCHIVED outcome
  class HOLD risk
```

**When does a sase Keep note leave the inbox?** Launch files it and leaves it visible. Pull is the later cleanup, and it archives rather than imports. A note that cannot be routed stays open.

![When does a sase Keep note leave the inbox?](gkeep_sase_label_launch__grk_lifecycle.png)

Measured with Mermaid CLI 12.0.0: 456×670 px, fit 100%. I read the PNG. Open branches to Held when the route fails and to Queued when launch files the note. Queued goes to Stamped once bind has a name. Pull from either Queued or Stamped ends at Archived.

## Routing

```mermaid
---
title: "Where does a labeled Keep note go?"
accTitle: "Keep label routing"
accDescr: "No project label keeps today's inbox drain. A resolved project label files the note. A sase label on that route launches an agent instead of archiving immediately."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 240
---
flowchart TD
  Q1{{"`**Project label?**`"}}
  Q2{{"`**Resolves?**`"}}
  Q3{{"`**Sase label too?**`"}}
  INBOX["`**Inbox drain**<br/>file, then archive`"]
  HOLD["`**Hold in Keep**<br/>print the reason`"]
  FILE["`**File in that note**<br/>pull archives it`"]
  LAUNCH["`**Launch**<br/>arm agent, stamp, leave`"]
  Q1 -->|No| INBOX
  Q1 -->|Yes| Q2
  Q2 -->|No| HOLD
  Q2 -->|Yes| Q3
  Q3 -->|No| FILE
  Q3 -->|Yes| LAUNCH
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class Q1,Q2,Q3 decision
  class INBOX,FILE,LAUNCH outcome
  class HOLD risk
  class FILE,LAUNCH,HOLD proposed
```

**Where does a labeled Keep note go?** A project label chooses the note. Adding sase launches an agent and leaves the Keep note up. Anything that does not resolve stays in Keep with a reason. The inbox drain remains the path for a note with no project label.

![Where does a labeled Keep note go?](gkeep_sase_label_launch__grk_routing.png)

Measured with Mermaid CLI 12.0.0: 677×736 px, fit 96.4%. I read the PNG. The three questions branch to the inbox drain, a hold, a project filing, and a launch. Arrowheads match those edges. The file, launch, and hold nodes are marked proposed in the source. Their rendered borders read as solid. The caption is what distinguishes today's inbox drain from the new paths.

Arrows in both figures are "any": one answer chooses the next box.

## Scheduler, writer, and limits

Add a tick step `gkeep_launch` whose child is `bob gkeep launch -q`. Default cadence `5m`, which is the tick minimum. Leave the existing `gkeep` step on `manual`. Launch does not clip, so it is safe to repeat. It still takes the pull lock, so a manual pull and a launch pass cannot interleave.

Run it on the tick writer, the same host pin `bob tick` already uses. That host is the one that writes vault notes. `decisions:servers-queue-note-writes` keeps note writes on the enrolled machine. Apollo does not file the task. Apollo's dispatcher claims an `@apollo` request after the task exists, which is the rule in `decisions:machine-owns-agent-request`.

Cap one launch pass at 20 notes, oldest first, and print `N more waiting` when the cap binds. The next pass takes the rest. A mistyped label should not arm an unbounded set of agents in one minute.

Images follow pull's copy path. A picture that cannot be downloaded holds the whole launch note for the next pass. Launch grows no `--no-images` flag in the first version.

Control labels are consumed. They do not reappear on the `🏷` child. Any other Keep label still does, which is today's render.

## Build on these pieces

| Piece | Use |
| --- | --- |
| `resolve_parent` | Stem versus alias, hints, closed and ambiguous results. |
| `render_sase_fence_lines` | The only fence writer. |
| `canonical_opener_info` / `machine_slug` | `sase` or `sase @name`. Unknown names do not reach the writer. |
| Import ledger and journal | New event `launched`, same Keep id, same crash recovery as a pull write. |
| `refuse_agent_requests` | Signed agents write nothing. |
| TODO detector | Hold unless `-y`. |
| Archive content guard | Reuse for the stamp write and for pull's later archive. New adapter op `stamp`, not a delete op. |
| Pull lock | Shared with launch. |
| `bob gkeep` fake adapter | Every new test. No live Keep. |

`bob gkeep launch` belongs between `doctor` and `list`. Flags, each with a short alias, alphabetical in help: `--bob-dir`, `--dry-run`, `--format`, `--id`, `--limit`, `--quiet`, `--redo`, `--yes`. Help examples should show the dry run first, then a real pass, and one sentence that launch leaves notes in Keep.

The behavior contract is `docs/gkeep.md`, plus the generated CLI reference. The phone layout in this report belongs in that contract as one worked example. A separate guide is not required for the first version. The status sentence and the footer indicator update with the new counts. CLI help stays on the canonical command names (`cli_rules`).

Record a decision. Suggested claim: a Keep project label files the note into the area or project it resolves to; a sase label also arms `#agent` with one Zone 4 SASE block and leaves the Keep note stamped until pull archives it without importing it; an alias prepends `+alias` and a machine is only the fence opener; the default machine remains `agents.writer`.

## Tests that lock the recommendation

- `+tailnet` files in `dev` and the payload starts with `+tailnet`. `+dev` files in `dev` and the payload does not.
- `#@apollo` and a following `#sase` produce `sase @apollo`. Neither token remains in the payload.
- Text before the project token is description. Text after it is payload. A second `+name` after the split stays.
- Chip-only sase note: title is the task, body is the payload.
- Unknown project, two destinations, unknown machine, empty payload, TODO, shared, and a signed agent each write nothing.
- Second launch does not append a second task. A changed body after receipt does not either.
- Pull of a filed sase note archives, writes no markdown, and the human output contains `not imported`.
- Pull of an unfiled sase note leaves it and says launch owns it.
- A note with no labels still files in `gkeep_inbox.md`.
- Stamp retry is a no-op when the note already equals the stored image, and it refuses when the note changed underneath.

## Out of scope

Checked Keep list items as requirements, relaunch from a phone edit, Keep note color, a capture-grammar parser, permanent delete, and creating area or project notes that do not exist yet.
