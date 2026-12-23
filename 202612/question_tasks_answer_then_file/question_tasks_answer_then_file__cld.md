---
title: "Question tasks: answer first, then close and file"
task: "~/bob/bob.md ^question-tasks"
bead: bob-cli-13r
researcher: cld
date: 2026-12-22
---

# Question tasks: answer first, then close and file

> **Task (`bob.md#^question-tasks`):** add a `#QUESTION` task type with an answer
> bullet. Closing one requires an answer and a topic, and files a linked record in the
> `question` album. Agents get an easy way to answer, and must answer before they close
> the matching `bob` bead.

## TL;DR

1. **Build it, but keep it small and opt-in.** The habit is real, but the volume is low.
   Only 21 of 5,244 completed tasks in the vault end in a question mark, and about five of
   those look worth keeping as knowledge. The rest are checks such as "Did Target joggers
   come in?". The case for building is what agents make possible, not today's backlog.
2. **Separate answering from closing.** An agent (or Bryan) *answers* by adding one answer
   bullet. Only Bryan *closes*, and closing files the record. An agent's wrong answer
   therefore never reaches the permanent album unread.
3. **Give Done and Cancel one meaning each.** Done means answered, and always files a
   record. Cancel means the question no longer matters: it asks nothing and files nothing.
4. **Use one form per surface.** In Obsidian, Ctrl+Enter opens an Answer Card. In capture,
   the draft is the form: `!note:id` accepts the answer and `topic::` as bullets beneath it.
5. **The brief names two close paths, but there are at least seven.** `bob agents accept`
   matters most, because Enter on the Agent Card already means "Accept & close". Every
   path needs the same rule, enforced in bob.
6. **Link back to the task from the record's body, not its frontmatter.** Archiving does
   not repair ordinary frontmatter links, and 15 of 83 agent notes already hold a stale one.
7. **"Agents must answer before closing" needs a small SASE change.** Today SASE can
   require only a *return*. No plugin can add its own check to a bead close.

The full recommendation is in [§8](#8-recommended-solution). My changes to the
requirements are in [§3](#3-changes-to-the-requirements).

## 1. Is this a good idea?

**Yes.** Three things in the vault show the need:

- **An answer was lost.** `sase_bob.md#^how-to-sase-gateway` asks "How do I configure the
  SASE gateway to work with Obsidian agent cards?". An agent researched it and the task is
  Done, but the task holds no answer. You have to follow its `LINKED FROM` line to a
  report. It is also typed `TEST`, because no type fits.
- **The format already exists by hand.** `mac.md` and `security.md` hold
  `**QUESTION**: …` bullets with a nested `**ANSWER**: …`.
- **The conversion was already done by hand.** A Keep task about Legends was cancelled
  with "Obsoleted by [[question/legends]]!", which is the album's only record.

**What worries me:**

| Concern | Evidence | What I do about it |
| --- | --- | --- |
| Few questions deserve a permanent record | A census found 21 completed tasks ending in `?`, 13 of them opening with a question word; most are status checks | The type is always explicit. Bob never infers it from a `?` |
| Too many cards on one close | Ctrl+Enter can already show the email guard, the Took card, and the successor and requirement card | Put the answer first, prefill everything, and make an answered question cost one extra Enter |
| Topic friction on day one | The album has one topic, `paperclip`; `topic=sase` is refused today | Seed a few topics before launch, and allow creating one inside the close |
| Two homes for one answer | The task and the record would both hold the text | The record is the living copy. The task's bullet is a snapshot that links to it |

The census only counts titles that end in `?`, so it misses questions phrased as
"Figure out…" or "Research…". Treat it as a lower bound.

### Would I take a different approach?

I considered four, and kept the brief's shape with changes:

| Option | Verdict |
| --- | --- |
| **No new type: put open questions straight in the album** | Works today, and suits questions for *other people*, like Legends. But records have no lanes, schedule, walk, or `#agent`, so nothing would drive them to an answer |
| **Agents create the record directly** with `bob records new question` | Also works today with no code. It files unreviewed answers and leaves the task without one. It makes a good trial, not a design |
| **A `#question` tag beside the type** | A question could then keep a type such as `BUILD`. But `#QUESTION` in Bob's grammar means a type, finding an answer is a kind of work, and `#q` already completes to it |
| **An `Answer` drawer** (`- **Answer**`) | Needs no new row kind, but splits a short answer over two rows and has no place for who answered or the record link |

## 2. What already exists

The design is mostly assembly. These pieces ship today:

- **The album.** `question` is a root album with a required `topic` that always sets
  `area`, a required `ask`, and an optional `answer` ("the current best answer in brief").
- **The type.** In a scratch vault with `QUESTION` added to `types:`,
  `#question How do I …? @dev^pair` wrote `[type:: QUESTION]` with no code change.
- **A guard that covers every close.** The [Mail Close Card](https://github.com/bobs-org/bob-cli/blob/main/docs/mail-close-card.md)
  already intercepts nearly every interactive close of an email task in Obsidian, capture,
  and the Mac app, from one Rust rule with shared test vectors.
- **A card that asks before it writes.** The Took card has the right contract: nothing
  changes on disk until you answer, and Esc leaves the task open.
- **Field completion in capture.** `topic::` values, with descriptions, already complete
  inside record drafts.
- **Signed agent notes.** Bob already stamps agent text as
  `*2026-12-22 19:30 · 🤖 athena.k3* — …`.

Three gaps showed up when I tried it:

1. `!dev:how-to-gw` with bullets beneath it is refused: "must be the whole capture item;
   remove its child lines".
2. Capture can already add an answer-looking note, but the stamp lands first
   (`*…* — 🅰️ **ANSWER:** …`), so it is only an ordinary note. Agents need a real command.
3. A long question used as a record title fails with a raw `File name too long`. This is
   the known bug `bob-cli-11w`.

## 3. Changes to the requirements

Each of these is my change. Reject any you disagree with.

| # | Brief | Change | Why |
| --- | --- | --- | --- |
| A1 | Closing requires an answer | **Done** requires one; **Cancel** does not | A question that stopped mattering needs an honest way out. Otherwise people type "n/a" into the album |
| A2 | Closes "from Obsidian or the capture panel" | **Every** close path follows one rule | Accept, Pomodoro closes, successor picks, and relation closes would otherwise skip it ([§6](#6-every-way-a-task-can-close)) |
| A3 | Agents answer question tasks | Agents **answer**, but never close or file | Matches today's rule that agents cannot accept their own work |
| A4 | An answer bullet | **At most one per task**, with details nested beneath it | One place to look. The first line fills `answer`; the details become record notes |
| A5 | Task and record link to each other | Task → record on the answer bullet; record → task in the record **body** | Archive and move repair body links, not ordinary frontmatter ([§5](#5-the-answer-bullet-and-the-record)) |
| A6 | Select or create a topic | Also **suggest** one, and create it in the same write | Nothing is left to type in the common close, and a failed close leaves no orphan topic |
| A7 | *(not mentioned)* | If the answer bullet or question already links a `question/` record, **update** that record | Reopening and closing again must not duplicate. It also lets an album question become a task |
| A8 | A "question task" glossary entry | Add **"answer bullet"** too, and update Task Type and Record Note | The bullet is a new part of a task block, which is a closed, documented set |
| A9 | *(not mentioned)* | Fix `bob-cli-11w`, and name records after the task's block ID | Questions are sentences, so the filename bug would hit often |

## 4. How it feels to use

```mermaid
---
title: "How does a question task become a question record?"
accTitle: "Question task lifecycle"
accDescr: "An open question gets an answer from an agent or from Bryan. Only Bryan's close files the record. Cancelling files nothing."
config:
  flowchart:
    rankSpacing: 26
    nodeSpacing: 30
    wrappingWidth: 240
---
flowchart TD
  OPEN["`**Open question**<br/>task typed QUESTION`"]
  ANS["`**Answered, still open**<br/>answer bullet, signed by agent`"]
  READY{{"`**Answer and topic?**`"}}
  FORM["`**Ask for what is missing**<br/>Obsidian card or capture draft`"]
  FILE["`**File the record**<br/>topic, record, index, both links`"]
  DONE["`**Task done**<br/>answer bullet links the record`"]
  DROP["`**Task cancelled**<br/>no record`"]
  OPEN -->|"agent runs<br/>bob questions answer"| ANS
  OPEN -->|"Bryan closes"| READY
  ANS ==>|"Bryan closes"| READY
  READY -->|"No"| FORM
  FORM -->|"filled in"| FILE
  READY ==>|"Yes"| FILE
  FILE ==>|"same gesture"| DONE
  OPEN -->|"Bryan cancels"| DROP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class OPEN,ANS,FORM focus
  class READY decision
  class FILE,DONE,DROP outcome
```

**Caption:** Agents and Bryan can both answer, but only Bryan's close files the record. In
Obsidian the card always appears on a single close, already filled in when there is an
answer.

### Ask

```text
#q How do I pair the SASE gateway with Obsidian? @sase_bob
```

`#q` completes to `#question`. Add `%o:agent` to hand it to an agent.

### Answer (agent)

```sh
bob questions answer sase_bob:how-to-sase-gateway \
  'Run `sase gateway pair` on athena, then paste the code into Bob settings.' \
  -n 'Pairing is per device.' -n 'Source: [[sase_gateway_pairing]]' -t sase
```

The task stays open and gains one bullet. `-t` must name an existing topic; an unknown one
is refused with the list. If none fits, the agent leaves it off and Bryan picks. (These
examples assume a `sase` topic has been added.)

### Close in Obsidian

Ctrl+Enter opens the Answer Card before anything is written:

```text
╭──────────────────────────────────────────────────────────────╮
│  QUESTION · sase_bob.md                                       │
│  How do I configure the SASE gateway to work with Obsidian    │
│  agent cards?                                                 │
│                                                               │
│  ANSWER                               🤖 athena.sase-223 13:20 │
│  ┌──────────────────────────────────────────────────────────┐ │
│  │ Run `sase gateway pair` on athena, then paste the code…  │ │
│  └──────────────────────────────────────────────────────────┘ │
│  + 2 details become notes                                     │
│                                                               │
│  TOPIC   SASE  → dev                   Tab to change or create │
│  FILES   question/how-to-sase-gateway                          │
│                                                               │
│  [Answer & close ↵]                         [Keep open esc]   │
╰──────────────────────────────────────────────────────────────╯
```

- **Enter** moves to the next missing field. When nothing is missing, it closes the task.
- **Shift+Enter** adds a detail line. **Tab** moves between Answer and Topic.
- **Topic** is a fuzzy list. Typing a new name offers `Create "SASE" · sets area dev`,
  using the task's own area, plus an optional one-line description.
- **Esc** keeps the task open and writes nothing. The card remembers typed text until
  Obsidian restarts, so a stray Esc loses nothing.
- The card ignores the Ctrl+Enter that opened it until the keys are released, as the Mail
  Close Card does.

The Answer Card comes after the email guard and before Took and the successor card. It is
the only one that can reveal "I don't know this yet", so it should come before any
bookkeeping.

### Close in capture

```text
!sase_bob:how-to-sase-gateway
- Run `sase gateway pair` on athena, then paste the code into Bob settings.
- topic:: sase
```

If something is missing, bob refuses with `question_answer_required` and returns the draft
with the missing bullets added. The Mac panel applies that edit and puts the caret on the
first gap. If an agent already answered, plain `!sase_bob:how-to-sase-gateway` is enough.

I prefer this to a second card on the Mac. It keeps the panel a thin client of bob, reuses
the `topic::` menu, works the same from a terminal, and gives the answer the full editor:
links, snippets, and `%c`. A quoted value creates a topic (`topic:: "SASE"`), matching how
a quoted name already creates a drawer.

## 5. The answer bullet and the record

Open and answered:

```markdown
- [/] #task How do I configure the SASE gateway …? [type:: QUESTION] ^how-to-sase-gateway
	- 🅰️ **ANSWER:** *2026-12-21 13:20 · 🤖 athena.sase-223* — Run `sase gateway pair` … [topic:: sase]
		- Pairing is per device.
```

After the close, the bullet swaps its topic for the record link:

```markdown
	- 🅰️ **ANSWER:** *2026-12-21 13:20 · 🤖 athena.sase-223* — Run `sase gateway pair` … · [[question/how-to-sase-gateway|❓ record]]
```

The record:

```markdown
---
parent: "[[question]]"
type: "[[record]]"
title: "How do I configure the SASE gateway to work with Obsidian agent cards?"
topic: sase
area: "[[dev]]"
ask: "How do I configure the SASE gateway to work with Obsidian agent cards?"
answer: "Run `sase gateway pair` on athena, then paste the code into Bob settings."
created: 2026-12-22T19:45:00-0500
---

[[question|↑ Questions]]

## Notes

- *2026-12-22 19:45* — Answers [[sase_bob#^how-to-sase-gateway]].
- *2026-12-21 13:20 · 🤖 athena.sase-223* — Pairing is per device.
```

**Placement.** The bullet sits directly under the question, after any Cancel Log and before
the managed links, so the block reads question, then answer. Task blocks have a closed set
of row kinds and seven ordered zones, so this needs a new `answer` kind, an eighth zone,
shared test vectors, and a mark before anything writes it.

**The mark.** Draw a plain letter **A** in the existing stroke style, in the same ink as a
requirement diamond. Avoid `?`: it already means Blocked (`[?]`), "needs you", and
"unknown". `💡` is taken by Google Keep links. No vault note uses `🅰️` today. An open,
answered question also gets a small `ANSWERED` pill on its task line, styled like the
`TODO` pill.

**Who can overwrite an answer.** An agent can replace an agent's answer with `-r`. It can
never replace one Bryan wrote or edited.

**Agent text is untrusted.** Bob should neutralize tags, inline fields, comments, and block
IDs in answers. Unlike other agent text, answers should keep links, because sources matter.

**An answer must not look like a new request.** Dispatch uses `intent_digest` to notice
edited tasks. It already ignores Bob's own `⚠️ AGENT:` rows and must ignore the answer
bullet too.

**Why the back-link goes in the body.** Archive and move rewrite links in note bodies, but
skip frontmatter except for agent notes. Even that exception leaks: 15 of 83 agent notes
have a `task:` link to a note where the task no longer lives (13 of them to `sase#^bob`).
A `task:` field on the record would go stale on the first nightly archive. I did not find
out whether those 15 predate the exception.

## 6. Every way a task can close

A question is **ready** when it has an answer and a topic. One rule in bob covers all of
these: file first, then close, in one all-or-nothing write where bob owns the close.

| Close path | Not ready | Ready |
| --- | --- | --- |
| Ctrl+Enter, checkbox click, or cycling to Done | Answer Card | Answer Card, filled in; Enter confirms |
| `!note:id` in capture or on the Mac | Refused, with the missing bullets added to the draft | Preview shows the record; Return files and closes |
| `bob agents accept` / Agent Card | Agent Card opens the Answer Card | Accept files and closes |
| Pomodoro close (`x!N`), successor picks, counted closes | Refused, naming the question | Files and closes |
| Relation close (`implemented by`, `verified by`, `extended by`) | Same as the gesture that made the link | Files and closes |
| Cancel, by any path, including `duplicate of` | Cancels; no question asked | Cancels; the answer bullet stays |
| Hand-typed `x`, mobile, another device | Cannot be intercepted; `bob questions check` lists it | `bob tick` files the record later |

**In Obsidian the order matters.** The plugin saves the note, bob writes the topic, record,
index, and answer bullet together, and then Obsidian's existing close runs. If the close
fails after that, the task is still open with its record linked. Pressing Ctrl+Enter again
updates the same record. The reverse order could leave a Done question with no answer.

**Reopening** keeps the record and the link. Closing again updates it. Bob never deletes a
record on reopen.

**Exempt:** recurring tasks, event tasks, reading tasks, `^prj` tasks, and GTD checklist
rows, even if a note's default type would make them questions.

## 7. Making agents answer

The brief wants agents to answer *before* they close the bead. Today:

- SASE refuses a `done` close without a return, which is a fixed set of fields. It cannot
  ask for anything else.
- Plugin finalizers exist, but they run at the end of the turn, after the bead is closed.
- One pre-close Python check already exists for leftover epic symbols
  (`refuse_leftover_epic_symbols`), and both close commands call it. A plugin hook could
  sit beside it.

I recommend three layers. Each is useful without the next:

1. **Tell them.** For a question task, sase-bob's instructions include the exact
   `bob questions answer …` command with the task filled in. The instructions currently say
   "Never edit vault files", so they must name this one exception.
2. **Notice.** When a run settles, sase-bob re-reads the task. A `done` return without an
   answer shows as `✓ review · no answer` in amber. This needs only sase-bob and bob.
3. **Refuse.** Add a small SASE hook that lets a plugin refuse a `done` close. sase-bob
   refuses when the task is a question with no answer, and prints the command to run. A
   cancelled bead and a `declined` return are exempt, because "I couldn't find out" must
   stay an honest outcome. If bob cannot be reached, warn and allow; layer 2 catches it.

Even with no layers, Bryan's own close still asks for an answer, so an unanswered question
cannot slip through a normal close.

**Keep answers out of beads.** The answer is vault text, and bob-cli's bead pages are on
GitHub. The bead should record only *that* the task was answered.

## 8. Recommended solution

**Build A1–A9 as one epic.** bob owns every rule. Obsidian, the Mac app, and sase-bob only
present it.

### Commands

| Command | Does |
| --- | --- |
| `bob questions` | Lists open questions, answered ones first (read-only default) |
| `bob questions answer TASK TEXT [-n NOTE]… [-r] [-t TOPIC]` | Writes the answer bullet; never closes. The only verb agents need |
| `bob questions check` | Lists closed questions with no answer or no record |
| `bob questions file TASK … [-d]` | Used by Obsidian: writes topic, record, index, and links together; refuses agents |

A top-level `questions` group fits better than `bob task answer`, because `bob task` is
reserved for commands that rewrite tasks across the whole vault.

### Configuration

```yaml
types:
  QUESTION: auto        # all eight colors are taken; let Bob pick
questions:
  type: QUESTION
  album: question
```

With no `questions:` block, nothing changes.

### Phases

| # | Repo | Delivers | Size |
| --- | --- | --- | --- |
| 1 | bob-cli | `questions:` config, the answer row kind, zone and vectors, `bob questions` / `answer` / `check`, a `question` object in `bob agents requests`, and the `intent_digest` exclusion | L |
| 2 | bob-cli | Filing in one write, topic creation, block-ID filenames (with `bob-cli-11w`), the close rule on every bob path, `!` drafts with bullets, `accept`, and the `tick` backstop | L |
| 3 | bob-plugins | Answer Card, close guard, the A mark and `ANSWERED` pill, and the Agent Card hand-off | L |
| 4 | sase-bob | Layers 1 and 2 | S |
| 5 | bob-mac-capture | Apply the returned draft and show the record in the preview | M |
| 6 | sase, sase-bob | Layer 3, the close hook | M |
| 7 | chezmoi, vault, memory | Turn on the type, seed topics, glossary, decision records, docs | S |

Phases 1 and 4 alone deliver "agents can answer". Phases 2 and 3 deliver filing. Update bob
on every machine before phase 7 turns the type on, because an older bob would treat the
answer bullet as an ordinary note.

### Glossary draft

> **Question Task** (aka question). An open or closed `#task` whose effective
> [[task-type]] is the configured question type (`QUESTION`). It is Done only when it has
> an [[answer-bullet]] and a topic; that close files or updates one [[record-note]] in the
> `question` album and links the two. Cancelling one files nothing. Agents may answer it
> but never close it. Not a SASE question (`/sase_questions`), not a Blocked `[?]` task,
> and never inferred from a `?`.

> **Answer Bullet** (aka answer). The one managed `🅰️ **ANSWER:**` child of a
> [[question-task]]: the answer in one line, with who wrote it and when, and details nested
> beneath. Before the close it may carry a suggested topic; afterwards it links the filed
> record, which is the copy to keep current. Not a [[note-bullet]] or a [[task-drawer]].

### Decisions this touches

- **Extends** `decisions:task-block-anatomy` and `decisions:task-owned-sase-blocks`, with a
  new row kind and an eighth zone. This needs a new decision record.
- **Follows** `decisions:mac-capture-is-a-thin-client`,
  `decisions:closing-a-planned-task-asks-how-long-it-took` (ask first, write last),
  `decisions:answering-advances-the-walk`, `decisions:q-and-ctrl-bracket-mirror-esc`,
  `decisions:album-choices-carry-descriptions`, `decisions:album-choice-field-rules`, and
  `decisions:task-lines-carry-birth-and-close-minutes`.

### Questions for Bryan

1. **Which topics should exist on day one?** I suggest SASE and Bob: 8 of the 13
   questions above came from their notes.
2. **Is phase 6 worth it now?** I would ship phases 1–5 first, and add the hook only if
   `no answer` shows up in practice. That means "required" is *detected*, not *blocked*,
   until then. If you want it blocked from day one, move phase 6 next to phase 4.
3. **Is `🅰️ **ANSWER:**` right?** It shows only in raw Markdown, on mobile, and on GitHub.
   Desktop Obsidian draws the A mark instead.

### How to tell it worked

- After a month, `bob questions check` is empty.
- Most agent-answered questions close with nothing left to type.
- If most questions end in Cancel, or records are never reopened, the album is not earning
  its keep. Drop the required topic first.

## 9. How I checked this

- **Read:** the task and bead, the decisions roster, the governing records and glossary
  terms, and the docs and code for capture, records, agents, close guards, task anatomy,
  archive, and move. I also read the Obsidian close pipeline, the Mac card docs, and the
  close paths in sase-bob and sase.
- **Ran in a scratch vault:** `#question` capture, a `!` close with bullets, an
  answer-shaped note, a record with an unknown topic, and a record with a very long title.
- **Counted in the live vault, read-only:** question-shaped tasks and stale agent-note
  links. The census skips reading, GTD, project, and email tasks when it looks for `?`, but
  its 5,244 total includes them.
- **Not verified:** anything on the Mac, how the Answer Card looks or feels, and whether a
  SASE hook would cover close paths other than the two commands I found. The sizes are
  judgments, not measurements.
