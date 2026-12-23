# Question tasks should be a reserved tag that files the existing Questions album

Researcher: `grk`. Independent report. Do not treat this as the swarm synthesis.

- **Question:** What is the best way to add a question task so that closing one files a record in the Questions album, agents can answer it before they close the matching Bob bead, and the result is intuitive, reliable, and beautiful? Critique the request and recommend a solution.
- **Evidence:** live vault via `bob albums list`, `bob records show question`, `bob records show question legends -f json`, and a Dataview task scan on 2026-12-22; `bob types list` and `bob tags`; `docs/task-types.md`, `docs/records.md`, `docs/capture.md` (typing `#<type>`, tags, `-T/--took`), `docs/mail-close-card.md`, `docs/reference/plugins/task-status-cycler.md`; `src/native/task_anatomy.rs`, `src/native/task_children.rs`; sase-bob `src/bob_sase/claim.py`, `enforcement.py`, `reactions.py`; glossary `task-type`, `album-note`, `record-note`, `note-bullet`, `chapter-task`, `gmail-task`; decisions `task-block-anatomy`, `capture-reserves-clock-tags`, `capture-sigils-say-where-what-how`, `mac-capture-is-a-thin-client`, `album-choice-field-rules`, `album-fields-carry-descriptions`, `root-albums-hang-from-vault-root`, `closing-a-planned-task-asks-how-long-it-took`, `took-record-carries-only-closed-task-links`, `unblocked-tasks-are-offered`, `answering-advances-the-walk`, `existing-task-links-carry-notes`, `task-lines-carry-birth-and-close-minutes`, `bob-cli-releases-ride-a-daily-train`; CLI and docs memory `cli_rules`, `docs`.
- **Date of evidence:** 2026-12-22.

## Bottom line

Yes, build this. The Questions album is already the library, and a task is the right working copy. No, do not build it as a pomodoro task type named `QUESTION`.

A question task is an ordinary `#task` that wears the reserved tag `#question`, the same kind of exception clock tags already are. Its work type stays `FIX`, `BUILD`, `READ`, or whatever the work actually is. Closing it (Ctrl+Enter, capture `!`, or the capture panel) opens one Question card, then the existing Took card when that close is eligible, then files the album in the same transaction as the complete. Agents write the answer bullet with `bob question answer` and may close the Bob bead only after that bullet exists. Agents do not pick the topic and do not create the record. Bryan does, at close.

The album to file is the one already at the vault root: `question/` (❓ Questions, noun `question`, one record). Do not create a second album.

## What is already true

**The album is real, and it is empty of answers.** `bob albums list` shows a root album `question/` with one record, grouped under Paperclip, last touched four days before this task. `bob records show question` gives the schema Bryan already designed:

| Field | Kind | Required | Rule |
| --- | --- | --- | --- |
| `topic` | single choice | yes | `always_sets: [area]`. One choice today: `paperclip` (📎 Paperclip), which `set`s `area` to `[[dev]]`. |
| `area` | area | yes | Locked while a topic rule sets it. Description: the life area this question belongs to. |
| `ask` | text | yes | The exact question, as a standalone question. |
| `answer` | text | no | The current best answer, empty until the question is resolved. |

The only record is `question/legends.md` (created 2026-12-18). Its title is `Legends`, its topic is `paperclip`, its area is dev and locked by that topic rule, its ask is a longer how-would sentence, and its `answer` property is absent. `dated_notes` is on. Nothing in the record points at a task.

**There is no question task yet.** A vault task query for `#question` / `#QUESTION` hits only this bead's own task, because those characters appear in its title and requirements. The line is a normal in-progress `#task` with an agent card, requirement checkboxes, a Notes drawer, and a Work Log. No task wears a question tag.

**`#QUESTION` is not a free name in capture.** With a configured `types:` vocabulary, a free-standing `#question` at an item edge is a task-type marker and writes `[type:: QUESTION]` only when `QUESTION` is configured. It is not configured. The nine configured types are `PLAN`, `BUILD`, `READ`, `FIX`, `CHORE`, `MEET`, `WRITE`, `CLEAN`, and `TEST`. An unknown marker refuses with `type_not_configured`. A configured type of the same spelling also wins over a personal tag, so a later `QUESTION` type and a `#question` tag cannot share a name. `docs/records.md` already separates the two nouns: record types are album schemas, and they are not task types.

**Special task kinds are structural, and they keep their work type.** A chapter task is `#task #chapter` plus `[type:: READ]`. A Gmail task is a `#task` wired to a mail note. A project task is the `^prj` line. None of those is "whatever `[type::]` says." The work type is the Pomodoro name, the hue, and the budget. It is the wrong slot for "this row files an album when it closes."

**Close already has two cards, and they compose badly if a third is bolted on beside them.** Ctrl+Enter on a task completes like capture `!`. When the task is linked under today's untimed placeholder, the Took card asks how long it took before anything is written (`decisions:closing-a-planned-task-asks-how-long-it-took`). A Gmail task shows the Mail Close Card first, and only a deliberate `y` confirms. Successor offers are chosen before the managed Done write (`decisions:unblocked-tasks-are-offered`). `bob task reconcile` does not invent Took rows. Capture `!` items do not take child bullets as notes (`decisions:existing-task-links-carry-notes`). Mac Capture renders what bob returns and submits one capture (`decisions:mac-capture-is-a-thin-client`).

**An answer cannot be a new anatomy role without paying for one.** Every list line under a `#task` has one role from a closed set. An unrecognized row is a note. A new managed row needs a registry entry, shared vectors, and a mark before any writer emits it (`decisions:task-block-anatomy`). Notes live loose under a task with no requirements, and in a `- **Notes**` drawer once the task has a requirement. Labelled prose bullets already exist: buffer reasons are labelled bullets, not a new role.

**Agents close a bead, not the vault task.** sase-bob binds a `bob` bead to the vault task and tells the worker to finish with `sase bead return` and `sase bead close` (`claim.py`). Harvest can close a dropped bead through its own API (`reactions.py`). Nothing in that path reads an answer bullet. Delegated parent close can complete the sponsoring vault task after an epic (`enforcement.py`). That path must not grow a silent album write.

## Is this a good idea?

Yes. The album is a library of questions worth keeping. A task is how a question gets answered: scheduled, handed to an agent, linked under today's Pomodoro, closed when Bryan is satisfied. Those are different lifetimes. The hand-made `legends` record shows the gap already: the question is filed, the answer is empty, and no task is doing the work. Connecting a completed question task to that album is the missing bridge, and the schema is already shaped for it (`ask`, `answer`, `topic` that places the area).

The request is right about four things.

- **Filing happens at close, on the human's gesture.** An answer that lands in the album while the task is still open becomes a second source of truth. The task holds the draft. The record holds the resolution.
- **Close must collect an answer and a topic.** `answer` may be empty on a hand-made record. A record born from a close should not be. `topic` is required, and because of `always_sets`, it is also how `area` gets its value.
- **The two sides should point at each other.** A record with no task, and a closed task with no record, will drift. The `legends` record is already the first half of that drift.
- **Agents need one command, and a hard gate.** A prompt that says "please add a note" will be skipped. sase-bob already learned this with returns: when enforcement is on, a missing return is a state, not a wish.

I would not build the literal reading, and I would not build a new store.

## Adjustments to the requirements

These are changes to the bead's requirements. Each one is load-bearing.

**Adjustment 1. `#question` is a reserved tag, not a pomodoro type.** The glossary entry is a Question Task, kin to Chapter Task and Gmail Task. Capture accepts `#question` at either item edge and writes the tag onto the new task. It does not write `[type:: QUESTION]`. The spelling is reserved in `types:`, the way `#off` and `#agent` are, so a future type cannot steal it. `%o:question` writes the same tag. The work type stays the inherited or explicit work kind, so an hour spent answering still lands on `BUILD` or `READ`.

**Adjustment 2. The close confirms the answer bullet. It does not ask Bryan to type a second answer.** If the bullet is already there, the card shows it for edit. If it is empty, the card collects it and the close writes the bullet. Same text, two homes: the bullet is the draft, the record's `answer` field is the filed copy.

**Adjustment 3. "Create a topic" means `choice.add` on the existing choice field, not a free-text topic.** `topic` is a closed choice list with `always_sets: [area]` (`decisions:album-choice-field-rules`). A new topic needs a label, a one-sentence description, and an area, because every choice must set `area` and a new choice requires a description (`decisions:album-fields-carry-descriptions`). The card's New topic row collects those three and no schema editor. Area is not a separate question when the chosen topic already sets it. The card shows the consequence ("Files under dev").

**Adjustment 4. Do not ask for `ask` or a title as extra required questions.** The record needs both. The task text is the ask, and it is also the default title. The card shows the question as read-only text. A short title is asked only when the filename stem collides or Bryan opens "Short title." Bob already refuses duplicate stems instead of adding a suffix. The hand-made `legends` record is why this matters: its title and its ask are different, and a naive stem of a long task text must not clobber it. On a collision with an unlinked record, the card asks for a title. It never offers "update Legends" unless the task already links that record.

**Adjustment 5. Only a completing close files a record.** Cancel (`Alt+[`, capture cancel) does not open the card and does not file. A withdrawn question is not an answered record. Reopen leaves the record in place. A later complete updates the linked record. `bob task reconcile`, archive, merge retirement, and any other silent writer stay byte-identical and mint nothing (`decisions:took-record-carries-only-closed-task-links` is the precedent).

**Adjustment 6. The answer bullet is a labelled note, not a new anatomy role.** One bullet, in the note home the task already uses (loose, or the Notes drawer once a requirement exists). The writer owns this shape:

```markdown
- *2026-12-22 19:40 · 🤖 apollo.grk* — **Answer:** Paperclip would keep each legend on the task it names.
```

The classifier reports it as a note with kind `answer`, and the anatomy mark replaces the dot with a quiet reply mark on that bullet only. Plugins off, the bold label is still readable. A second answer bullet is a finding, not a merge. This keeps `decisions:task-block-anatomy` intact: no new zone, no new transfer rule.

**Adjustment 7. The link is a record field plus a chip, not a sentence inside the answer.** Add an optional link field `task` to the album (`values: link`), description "The question task this record answers, as a block link." Optional, so `legends` stays valid. Every task-born record sets it to `[[note#^id]]`. On the task, the close appends a trailing wikilink to the answer bullet, `[[question/<stem>|<title>]]`, and the answer parser strips that link before copying the body into `answer:`. Putting the link in the prose would file it into the album's answer text.

**Adjustment 8. Agents answer. Bryan files.** `bob question answer` writes or replaces the bullet. It does not set a topic, create a record, or complete the task. Delegated parent close, which can complete a sponsoring vault task after an epic, refuses to complete a `#question` task and leaves it open for Bryan. The bead may still close once the bullet exists. Closing the bead does not close the vault task and does not file the album.

**Adjustment 9. A question task does not recur.** Capture refuses `#question` together with a recurring recipe. One task files one record. An occurrence chain would mint a record per close without a design for which occurrence owns the link.

**Adjustment 10. Leave the hand-made record alone.** No backfill, no invented task for `legends`. A command that turns an unanswered record into a task is a follow-up, not this bead.

## Recommended design

### Identity

A Question Task is a checkbox `#task` whose own line carries the exact tag `#question`. Deeper bullets, code spans, and the word "question" in the title do not qualify. The tag is reserved: edge `#question` writes it, `types:` rejects the name, and the built-in tag catalog lists it with a one-line description and menu accelerator `q` (free on the built-in tags and on the nine configured types). Edge `#q` does not expand. The full word is the marker, so a future type can still own the letter `q` inside `#<type>` prefixes that are not this reserved word.

Capture of a new question looks like any other task:

```text
How would Paperclip implement Legends? #question @dev
```

That writes a `#task` with `#question` on the line and whatever effective work type `@dev` implies. It does not write `[type:: QUESTION]`.

### The answer bullet

`bob question answer <locator> --text <text>` (`-t`) is the agent command. `bob question show <locator>` is the read. Both sit in the Tasks and projects help section. Subcommands are `answer` then `show`. There is no bare default: `show` takes a locator, so it is not a flag-only read (`cli_rules`). Every long option has a short alias. Options stay alphabetical.

`answer` refuses `not_question`, `task_closed`, and `empty_answer`, writes nothing, and exits 2. On success it ensures exactly one answer bullet in the task's note home, stamps it the way capture stamps task notes, and agent-signs it when `agent.name_env` resolves. The same text is a no-op. A new text replaces the body and refreshes the stamp. It never appends a second bullet. JSON is additive `schema_version: 1` with `ok`, `replaced`, and the stored text.

`show --require-answer` (`-r`) exits 2 with `question_unanswered` when the task is a question task and the bullet is missing. That is the predicate the bead gate calls.

### The Question card

A completing close of a question task is incomplete until it has an answer and a topic. Interactive surfaces (Obsidian Ctrl+Enter, the capture panel) render one card from a dry-run object. Enter commits when both are valid. Esc cancels the whole gesture, including a Took card already reached, and writes nothing. This is the Took card's contract, not the Mail Close Card's. The user already asked to complete. The card is there to collect the filing, not to talk them out of it. An empty answer keeps Enter in the field.

The card shows:

- The task text, as the question, read-only.
- The answer, prefilled from the bullet.
- Topic chips from the album, plus New topic.
- One quiet line for the area the topic sets. New topic expands in place: label, one sentence, area. Emoji stays optional.

```text
╭──────────────────────────────────────────────────────────╮
│  ❓  File this question                                  │
│      bob.md · closes, and files under dev                │
│                                                          │
│  How would Paperclip implement Legends?                  │
│                                                          │
│  Answer                                                  │
│  Paperclip would keep each legend on the task it names.  │
│                                                          │
│  Topic                                                   │
│  [📎 Paperclip]   [+ New topic]                          │
│                                                          │
│  Files under dev · the topic sets the area               │
│                                                          │
│  [Keep open  esc]                 [File and close  ↩]    │
╰──────────────────────────────────────────────────────────╯
```

Capture `!` on a question task accepts only these child bullets, and only these:

```text
!bob:the-question
- answer:: Paperclip would keep each legend on the task it names.
- topic:: paperclip
```

`answer::` may be omitted when the bullet is already on the task. `topic::` is always required at close. An optional `title::` overrides the record title. Any other child still refuses. A non-question `!` item is unchanged, children and all. A non-interactive `!` with a missing answer or topic refuses `question_needs_answer` or `question_needs_topic` and teaches the bullets. It does not prompt.

Dry-run JSON adds `question_close` on that item: the prefilled answer, the topic choices with their `set` area, `missing`, the planned stem, and a collision when the stem is taken. Commit re-checks the album fingerprint. A topic list that changed since the dry run refuses rather than filing under a stale choice.

### One transaction

The figure's question is what a close writes. Each arrow is one path. Two arrows into one box mean either path is enough.

```mermaid
---
title: "What does closing a question task write?"
accTitle: "Question task close flow"
accDescr: "A completing close of a question task opens a card for the answer and topic, then optionally the Took card, and writes the bullet, record, and links in one transaction. Escape writes nothing."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TD
  CLOSE["`**Complete gesture**<br/>Ctrl+Enter, capture, panel`"]
  Q{{"`**Question task?**`"}}
  PLAIN["`**Ordinary close**<br/>No album write`"]
  CARD["`**Question card**<br/>Answer and topic`"]
  OPEN["`**Stays open**<br/>Nothing written`"]
  TOOK{{"`**Took eligible?**`"}}
  TOOKCARD["`**Took card**<br/>How long it took`"]
  WRITE["`**One transaction**<br/>Bullet, record, links, done`"]
  CLOSE --> Q
  Q -->|No| PLAIN
  Q -->|Yes| CARD
  CARD -->|Esc| OPEN
  CARD -->|Enter| TOOK
  TOOK -->|No| WRITE
  TOOK -->|Yes| TOOKCARD
  TOOKCARD -->|Enter or 0| WRITE
  TOOKCARD -->|Esc| OPEN
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class CLOSE,CARD,TOOKCARD focus
  class Q,TOOK decision
  class WRITE,PLAIN,OPEN outcome
```

Closing a `#question` task collects the answer and topic, then writes the bullet, the album record, and both links in the same transaction as the complete. Escape writes nothing.

Rendered with mermaid-cli 12.0.0 at 549.6×1002 px, fit 89.1%. The PNG matches the source: Esc from either card lands on "Stays open," and both the skip-Took path and the Took commit land on one transaction.

Successor offers stay where they are. When the close unblocks work, Bryan picks them after the Question card and the Took card and before this same commit (`decisions:unblocked-tasks-are-offered`). They are omitted from the figure so the album write stays the picture. A question task that is also a Gmail task shows the Mail Close Card after the Question card and before Took. One gesture, one confirm, then one write. A failure rolls the bullet, the record, a brand-new topic choice, and the checkbox back together.

A new topic is a `choice.add` staged inside that write, including its description and `rules.set.area`. An empty choice must not survive a failed close. If the album envelope and the capture transaction cannot share one lock, the fallback is to refuse New topic on the card and teach `bob albums update` first. Do not leave a half-applied choice as the default.

Order inside the commit, all or nothing:

1. Topic choice, only when it is new.
2. Record create, or update when the task already links a `question/` record.
3. Answer bullet, including the record chip.
4. The ordinary complete: `[closed_at::]`, requirement settlement, link retirement, Took row, successor links.

The record is:

| Record field | Source |
| --- | --- |
| `title` | Task text, one line. `title::` or the collision prompt when the stem is taken. |
| `ask` | The task text, unchanged. Bob does not rewrite it into a politer question. |
| `answer` | The bullet body, label and record chip removed. |
| `topic` | The chip or the new choice. |
| `area` | The topic rule. The card does not write a contradicting area. |
| `task` | `[[<note>#^<id>]]` |
| `created` | The close minute, on create only. |

A second complete follows the chip and updates `answer`, `ask`, and `topic` on that record. It does not create a sibling. The album index, area slices, and walk lines stay the ones `bob records` and `bob albums sync` already maintain. No new cabinet.

### Agents and the bead

The worker that owns the Bob bead runs `bob question answer` with the answer, then returns and closes the bead as it does today. The claim instructions in sase-bob say this when the anchored task wears `#question`, and they say the bead close leaves the vault task open.

The hard gate is on `sase bead close` for a `bob` bead whose anchor is a `#question` task: call `bob question show --require-answer`. `question_unanswered` refuses the close. The worker writes the bullet and closes again. sase-bob's drop path (`reactions._close_bead`) is a cancel of a launch, not an answer, and it stays exempt. A prompt with no refusal will be skipped; the return-enforcement story in sase-bob is why the gate has to be in the close, not only in the instructions.

`#question` and `#agent` together are the normal dispatch case. An agent still may not add `#agent` or `#question`. Bryan tags the question. The answer command refuses a task that is not already one.

### Surfaces

| Surface | Behavior |
| --- | --- |
| Obsidian Ctrl+Enter | Question card, then the cards that already follow, then one bob complete. Esc does not advance the `]s` walk (`decisions:answering-advances-the-walk`). |
| Capture panel | Renders `question_close` from the dry run and submits one draft. It does not parse the album. |
| `bob capture` | Bullets above, or a refusal that teaches them. |
| `bob question answer` / `show` | The agent writer and the bead predicate. |
| Cancel, reconcile, archive | Unchanged. No card, no record. |

### Glossary

Add `glossary:question-task` (`sase/memory/glossary/question-task.md`) with aliases `question task` and `#question`. The body should say: a `#task` wearing `#question`; the single answer bullet; a completing close files `question/` through the Question card; the record's `task` field and the bullet's chip point at each other; agents use `bob question answer` and cannot close the Bob bead unanswered; cancel does not file; this is not a task type (`glossary:task-type`) and not the hand-made record by itself (`glossary:record-note`, `glossary:album-note`). The bead asks for this strand. The plan's memory decision for it defaults true, with that requirement quoted.

Also record the identity and close rule as a decision strand. The claim is Adjustment 1 through Adjustment 8. Rejected alternatives: a `QUESTION` pomodoro type; a new anatomy role; filing at answer time; free-text topics; agents creating records; a second album. Cost: a reserved capture spelling, a capture-grammar revision, one album field, a card on every complete surface, and a sase close check. Reopen when questions need recurrence, or when Bryan wants the agent to file the topic. That decision is new guidance. The plan should still carry it, defaulted true, because the bead's close and answer-bullet requirements are the request and a pomodoro-type implementation would make them false. Quote those requirements in `requested:`.

### Docs and release shape

Contract page `docs/question-tasks.md` for the tag, the bullet, the card, the record mapping, and the refusals. Update `docs/capture.md` where `!` gains question bullets, `docs/records.md` for the `task` field, and the cycler reference for Ctrl+Enter. `just docs-gen` picks up `bob question`. A short guide is a candidate ("Ask a question, hand it to an agent, file it on close"), not a blocker for the contract. No README growth (`docs` memory).

Do not edit `Cargo.toml` or `CHANGELOG.md` (`decisions:bob-cli-releases-ride-a-daily-train`). The new command and the additive `question_close` object are not a global break. The behavior change is local: `!` on a `#question` task refuses until answer and topic are present. There is no such task today. Say so in the contract. No `!` marker on existing flags.

The land agent applies the album field with `bob albums update`, as a vault migration bob owns, not a hand edit of `question.md`. `legends` stays valid because `task` is optional.

### Repos

- **bob-cli** owns the tag, the note kind, the capture planner, `bob question`, and the dry-run object.
- **bob-plugins** owns the Ctrl+Enter card and the reply mark. Shared vectors for `question_close`, copied the way the mail-close vectors are.
- **bob-mac-capture** renders the object and submits one capture. No album parsing.
- **sase** refuses `sase bead close` on an unanswered question anchor.
- **sase-bob** teaches the command in the claim instructions and leaves drop-close exempt.

## What I would not build

- A `QUESTION` entry in `types:`, a type lead, or a type accelerator.
- A second album, or a redesign of `topic` into free text. The choice outline is how a question finds its area.
- A new anatomy role, zone, or drawer named Answer.
- Filing the record when the agent writes the bullet, or when the bead closes.
- Agent-created topics. The taxonomy sets area, and Bryan owns that.
- A backfill that turns `legends` into a task, or a suffix that dodges a stem collision.
- An interactive prompt inside non-interactive `bob capture`.
- A mail-style "only `y` confirms" on a close the user just asked for.

## How to tell it worked

1. `How would Paperclip implement Legends? #question` captures a task with `#question` and no `[type:: QUESTION]`. Its Pomodoro type is still the note's work type.
2. `bob question answer <locator> -t '…'` leaves one labelled answer bullet. A second run with new text replaces it. A non-question refuses.
3. `sase bead close` on that bead refuses before the bullet exists and succeeds after it. The vault task is still open, and `question/` still has one record.
4. Ctrl+Enter shows the card with that answer filled in. Esc leaves the task open and adds no record. Enter on Paperclip creates `question/<stem>.md` with `ask`, `answer`, `topic: paperclip`, `area: [[dev]]`, and `task` pointing at the block. The bullet gains the record chip. The task is done, with `[closed_at::]`.
5. New topic asks for a sentence and an area, and a failed close leaves the choice list untouched.
6. A stem collision with `legends` asks for a title and does not overwrite `question/legends.md`.
7. Cancel files nothing. A second complete updates the same record.
8. The capture panel and Obsidian show the same fields the dry run reported, and a plain `!` without `answer::` / `topic::` refuses with the teaching error.
