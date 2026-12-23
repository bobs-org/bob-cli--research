# Question tasks: answer first, file on Done

> **Research query:** What is the best way to add an intuitive, reliable, and beautiful
> `#QUESTION` task type to Bob, where closing a task from Obsidian or the capture panel
> requires an answer and a topic and adds a linked record to the question album, and where
> agents can easily answer a task and must do so before closing its bead? Is this a good
> idea, or would a different approach be better? Critique the plan, call out any justified
> changes to the requirements, and end with a recommended solution.

![Infographic, a proposal titled "Answer first. File on Done." It notes that 71 of 959 saved agent chats have a question for a title, then shows three steps: answer, where you or an agent add one answer bullet and the task stays open; review, where you confirm the answer and pick or create a topic; and file and close, where Bob saves a record in the question album and links it both ways to the task. It ends with "No record, no Done. Cancel files nothing."](question_tasks_answer_then_file_infographic.png)

## Bottom line

**Build it.** All four researchers said yes, and so do I. The design comes down to one rule:

> **A question can become Done only after its answer is filed as a record.**

Agents and Bryan can both *answer*, by adding one [answer bullet](#the-answer-bullet)
to the open task. Only Bryan's [close](#closing-a-question) *files*: it confirms the
answer, picks a topic, writes the record, links the two, and marks the task Done.
[Every other way to close](#every-other-way-to-close) a question checks the same rule and
refuses, naming the question, if nothing has been filed.

Three things in this report are new, and the plan should not miss them:

1. **A plain `QUESTION` type can be stripped without anyone noticing.** In a scratch vault,
   `^dev:pair#build` rewrote `[type:: QUESTION]` to `[type:: BUILD]`. The answer
   requirement would vanish with it. The type needs protection
   ([the hole in the type](#the-hole-in-the-type)).
2. **The demand is bigger than the reports found, and it already has a home.** 71 of the
   959 agent chats saved under `ref/chat/` are titled with a question. Those answers exist,
   but each one is inside a long document
   ([how big the demand is](#how-big-the-demand-is)).
3. **The bead gate belongs in `sase-core`.** A Python hook would miss the delegated close
   that `bob` beads opt into
   ([making it required](#making-it-required)).

My [changes to the requirements](#changes-to-the-requirements), the
[open questions with defaults](#open-questions-with-defaults), and the
[recommended solution](#recommended-solution) each have their own section.

## Is this a good idea?

Yes. Bryan already asks many questions and gets answers, but the answers are hard to find
again.

### How big the demand is

| What I counted in the live vault | Count |
| --- | --- |
| Reading tasks for saved references, worded as a question | 45, all created since October |
| Ordinary tasks worded as a question | 12 (9 done, 3 open) |
| Saved agent chats titled with a question | 71 of 959 |
| Records in the `question` album | 1, with no answer |

"Worded as a question" means the title starts with a question word and ends in `?`, so
"Figure out how to…" tasks are missed. The [`cld` report](#inputs) left reading tasks out
of its count, which is why its total is lower. All 45 are saved agent chats, such as "Do the dev-z
and bob-cli-11d epics conflict?".

So the feature's value is a **one-line answer you can find by topic**, with a link to the
long version. `cld` found the clearest failure: "How do I configure the SASE gateway to
work with Obsidian agent cards?" is Done after an agent researched it, and the task holds
no answer.

### What worries me

- **It is a large build for a small habit.** The full version touches seven repositories.
  [The build order](#build-order) marks a cut line, so the first five phases are useful alone.
- **Many questions do not deserve a record.** "Is the sase-21s swarm stalled?" is worthless
  a week later. The type must stay an explicit choice, never inferred from a `?`.
- **One question could end up in four places:** task, record, saved chat, and research
  report. The record holds the short answer and links to the long one. It never copies it.
- **The album has one topic.** Until a few more exist, every close means creating one.

### Would I take a different approach?

I would keep the brief's shape. These were the serious alternatives:

| Alternative | Why not |
| --- | --- |
| Put open questions straight in the album | Records have no lanes, schedule, review walk, or `#agent`, so nothing pushes them toward an answer |
| Let agents create the record | Unreviewed answers would reach the permanent album |
| A `#question` tag beside the work type (`grk`) | See [why a configured type](#why-a-configured-type) |
| Improve titles and search for saved chats | Worth doing anyway, but the answer would still be inside a long document |

## Changes to the requirements

Each row changes or adds to the brief. Reject any you disagree with.

| # | The brief says | I recommend | Why |
| --- | --- | --- | --- |
| R1 | Closing requires an answer | **Done** requires one. **Cancel** asks nothing and files nothing | A question that stopped mattering needs an honest exit |
| R2 | Closed "from Obsidian or the capture panel" | One rule on **every** path Bob controls, including the Agent Card's **Accept & close** and Pomodoro closes | Accept is where most agent answers will be closed, and today it would skip the record |
| R3 | Agents answer question tasks | Agents answer, but never pick the topic, file, or close | Agents already cannot accept their own work |
| R4 | An answer bullet | **At most one** per task: one line, with optional details nested beneath | One place to look. The line fills the record's `answer`; the details become its notes |
| R5 | Task and record link to each other | The record's link goes in its **body**, not its frontmatter | Archiving moves closed tasks and repairs body links. It does not repair ordinary frontmatter |
| R6 | A new record on close | Closing a reopened question **updates** its record | Otherwise each reopen creates a duplicate |
| R7 | *(not mentioned)* | Naming or renaming a Pomodoro never changes a question's type | Otherwise the requirement can disappear ([the hole in the type](#the-hole-in-the-type)) |
| R8 | *(not mentioned)* | Fix long record filenames first (`bob-cli-11w`) | Questions are sentences. I reproduced the raw `File name too long` error |
| R9 | A "question task" glossary entry | One entry that also defines "answer bullet" | They only make sense together |

## The question type

### Why a configured type

**Use a configured type, `[type:: QUESTION]`.** Three of the four reports agree, and it is
what the brief asks for. Capture already supports it: once `QUESTION` is in `types:`, `#q`
completes to `#question`. Types can already carry behavior, as `plan.reading_type` shows.

`grk` argued for a reserved `#question` tag so the task keeps its kind of work, such as
`BUILD`. That is a fair point, and it would avoid [the hole below](#the-hole-in-the-type).
But a free-standing `#` in capture means a type, and
`decisions:capture-percent-o-tags-tasks` keeps Bob-owned tags out of `%o:`. The tag would
need new grammar and would read like a type without being one.

### The hole in the type

A type is meant to be easy to change. `docs/task-types.md` says "Naming or
renaming an entry still retypes its linked tasks". I tested two landings:

| Capture | Pomodoro | The question's type afterwards |
| --- | --- | --- |
| `^dev:pair#build` | `BUILD` did not exist, so capture created it | **`BUILD`**: no longer a question |
| `^dev:pair#build` | `BUILD` already existed | `QUESTION`: the Pomodoro became `BUILD + QUESTION` |

**The fix.** For question tasks, always use the second behavior. Only a deliberate type
change (`#fix` on the task, or the Task Card) can stop a task being a question. The rule has
to cover capture's fresh-entry landing and the Pomodoro rename and Alt+Enter gestures in
`bob-plugins`. For `MEET`, whose names never grow, the task keeps its type and Bob warns.
`bob types rename QUESTION …` should refuse, as it does for the reading type.
[The type-protection diagram](#figure-protect-question-type) contrasts the path that strips
`QUESTION` in capture today with the two proposed outcomes that keep it: a combined name, or
a warning for `MEET`.

<div id="figure-protect-question-type">

```mermaid
---
title: "Can naming a Pomodoro remove the question type?"
accTitle: "Current and proposed handling of linked questions"
accDescr: "A new BUILD Pomodoro can retype a question today. Under the proposal, naming preserves QUESTION and Bob warns for MEET."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 14
    wrappingWidth: 200
---
flowchart TD
  subgraph NEXT["Proposed protection"]
    Q2["`**Linked task**<br/>Type QUESTION`"]
    M{{"`**Is it MEET?**`"}}
    WARN["`**Keep QUESTION**<br/>Bob warns`"]
    BOTH["`**Keep QUESTION**<br/>BUILD + QUESTION`"]
    Q2 -.->|"Name or rename<br/>the Pomodoro"| M
    M -.->|"Yes"| WARN
    M -.->|"No, for example BUILD"| BOTH
  end
  subgraph NOW["Today · observed in capture"]
    Q1["`**Linked task**<br/>Type QUESTION`"]
    LOST["`**Type becomes BUILD**<br/>Question type lost`"]
    Q1 -->|"Name a new<br/>BUILD Pomodoro"| LOST
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef proposed stroke-dasharray:5 3
  class Q1,Q2,WARN,BOTH focus
  class LOST risk
  class M decision
  class Q2,M,WARN,BOTH proposed
  style NOW fill:none,stroke:#C0392B
  style NEXT fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```

_The proposal would preserve QUESTION when naming or renaming a Pomodoro, leaving only deliberate edits to the task able to change its type._

</div>

### What counts as a question task

Use the *effective* type, because Bob writes no type
field when a note's default already matches. Exclude recurring tasks, event tasks, reading
tasks, `^prj` lines, and GTD checklist rows.

**One side effect:** time spent on a question is recorded under a `QUESTION` Pomodoro.

## The answer bullet

An answered question, still open (the answer text is only an example):

```markdown
- [/] #task How do I pair the gateway with Obsidian? [type:: QUESTION] ^pair-gateway
	- 🅰️ **ANSWER:** *2026-12-22 19:30 · 🤖 athena.k3* — Run the pair command on athena, then paste the code into settings.
		- Pairing is per device.
		- Long version: [[ref/chat/gateway_pairing|Gateway pairing]]
```

### Why a new managed row

The reports split four ways on its shape. I recommend a **new managed row** (`cld`, `gem`):

| Shape | Problem |
| --- | --- |
| An `Answer` drawer (`cdx`) | Drawers sort below requirements and notes, so the answer sits far from the question |
| A labelled ordinary note (`grk`) | A task's first requirement sweeps loose notes into the Notes drawer, answer included |
| **A new `answer` row** | Costs a registry entry, shared test vectors, and a mark. `decisions:task-block-anatomy` allows exactly this |

The cost is real. The last new row, the SASE block, added about 3,300 lines to bob-cli over
four commits. An answer is one line, not a fenced block, so it should cost less.

### How the row behaves

- **Placement:** directly under the question, after any Cancel Log. This makes eight zones.
- **Mark:** a plain letter **A** in the existing stroke style, with the emoji hidden at rest
  as other managed rows do. Avoid 💡, which already marks Google Keep links in the vault.
- **Emphasis:** normal text color, because the answer is what the reader came for. An open,
  answered question gets a small `ANSWERED` pill on its task line.
- **Overwriting:** an agent may replace an agent's answer, never one Bryan wrote or edited.
- **Safety:** neutralize tags, fields, and block IDs in agent text, but keep links.
- **Dispatch:** leave the bullet out of `intent_digest`. That digest covers child rows, so an
  answer would otherwise look like an edited request.

## Closing a question

```mermaid
---
title: "How does a question task reach Done?"
accTitle: "Question task lifecycle"
accDescr: "An agent or Bryan answers a question task while it stays open. Bryan's close files the record and then marks the task Done. Any other path to Done is refused until a record is filed. Cancelling files nothing."
config:
  flowchart:
    rankSpacing: 30
    nodeSpacing: 34
    wrappingWidth: 240
---
flowchart TD
  OPEN["`**Open question**<br/>typed QUESTION`"]
  ANS["`**Answered, still open**<br/>one signed answer bullet`"]
  FORM["`**Answer form**<br/>Obsidian card or capture draft`"]
  FILED{{"`**Record filed?**`"}}
  DONE["`**Done**<br/>task and record linked`"]
  KEEP["`**Stays open**<br/>Bob names the question`"]
  DROP["`**Cancelled**<br/>no record`"]
  OPEN -->|"agent or Bryan<br/>answers"| ANS
  OPEN -->|"Bryan closes it"| FORM
  ANS ==>|"Bryan closes it"| FORM
  FORM ==>|"answer and topic<br/>confirmed"| FILED
  ANS -->|"any other<br/>close path"| FILED
  FILED ==>|"Yes"| DONE
  FILED -->|"No"| KEEP
  OPEN -->|"Bryan cancels"| DROP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class OPEN,ANS,FORM focus
  class FILED decision
  class DONE,KEEP,DROP outcome
```

**Caption:** Filing a record is the only way into Done. The form files one; every other
close path only checks for one. An answered question can also be cancelled.

### The Answer Card in Obsidian

Ctrl+Enter opens one card, and nothing is written until it is confirmed:

```text
╭──────────────────────────────────────────────────────────────╮
│  QUESTION · sase_bob.md                                      │
│  How do I pair the gateway with Obsidian?                    │
│                                                              │
│  Answer                               🤖 athena.k3 · 19:30   │
│  ┌──────────────────────────────────────────────────────────┐│
│  │ Run the pair command on athena, then paste the code into ││
│  │ settings.                                                ││
│  └──────────────────────────────────────────────────────────┘│
│  + 2 details go into the record's notes                      │
│                                                              │
│  Topic    SASE            files under dev                    │
│                                                              │
│  esc  keep open                         ↵  answer and close  │
╰──────────────────────────────────────────────────────────────╯
```

- **Enter** moves to the next empty field, or closes when nothing is missing. With an agent's
  answer in place and the right topic preselected, that is Ctrl+Enter, read, Enter.
- **Shift+Enter** adds a detail line. **Tab** moves between fields.
- **Topic** lists the task's own area first, most recently used at the top. Typing an unknown
  name offers `Create "Gateway"`, which asks for one sentence and shows the area it will use.
  `decisions:album-choices-carry-descriptions` expects that sentence. The topic is created in
  the same write as the record, so Esc never leaves an orphan.
- **Esc**, `q` outside a text field, and `Ctrl+[` keep the task open. The card remembers what
  was typed until Obsidian restarts.
- **Title** appears only when the filename is already taken by an unrelated record.

**Order:** the email guard, then this card, then Took, then the successor picker. An email
warning should come first, and "I don't know yet" should come before any time bookkeeping.

**Writing:** after the last card, Bob files the topic, record, index, and bullet in one
write. Obsidian's existing close then runs unchanged. If that close fails, the task is still
open with its record linked, and closing again updates the same record.
[The close-and-retry diagram](#figure-obsidian-close-retry) separates a proposed close
stopped with Esc, before anything is written, from one that fails after Bob has filed the
record.

<div id="figure-obsidian-close-retry">

```mermaid
---
title: "What would an interrupted Obsidian close save?"
accTitle: "Proposed Obsidian filing and retry behavior"
accDescr: "Escape before filing leaves the vault untouched. If closing fails after filing, the open task keeps its link and a retry updates the same record."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 26
    wrappingWidth: 250
---
flowchart TD
  FORM{{"`**All cards confirmed?**`"}}
  EARLY["`**Task stays open**<br/>Nothing written`"]
  SAVE["`**One write by Bob**<br/>Topic, record, index, bullet`"]
  CLOSE{{"`**Does the close succeed?**`"}}
  DONE["`**Done**<br/>Record linked`"]
  LATE["`**Task stays open**<br/>Record still linked`"]
  AGAIN["`**Same record**<br/>Bob updates it`"]
  FORM -.->|"No, Esc at any card"| EARLY
  FORM -.->|"Yes"| SAVE
  SAVE -.->|"Obsidian tries to close"| CLOSE
  CLOSE -.->|"Yes"| DONE
  CLOSE -.->|"No, close fails"| LATE
  LATE -.->|"Retry"| AGAIN
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FORM,CLOSE decision
  class SAVE,EARLY,LATE focus
  class DONE,AGAIN outcome
  class FORM,EARLY,SAVE,CLOSE,DONE,LATE,AGAIN proposed
```

_Esc would write nothing, while a failed close after filing would leave the task open and linked so a retry updates the same record._

</div>

`cdx`, `grk`, and `gem` wanted Bob to do the whole close. That is tidier on paper, but it
would rebuild the Obsidian pipeline that
`decisions:closing-a-planned-task-asks-how-long-it-took` chose to keep.

### The draft is the form in capture

```text
!sase_bob:pair-gateway
- answer:: Run the pair command on athena, then paste the code into settings.
- topic:: sase
- Pairing is per device.
```

This is `cld`'s idea with `grk`'s spelling. It is the same `key:: value` grammar that
`@question/` record drafts accept today, so topic completion comes with it. Bob currently
refuses bullets under `!note:id`, so the grammar needs a narrow exception for questions.

- If the task already has an answer, only `topic::` is needed.
- If something is missing, Return adds the missing bullets and puts the caret on the first
  one. Bob supplies that edit; the Mac only applies it. Capture's existing `rewrite` hints
  promise that Return never changes the draft, so this needs its own response field.
- A quoted value creates a topic: `- topic:: "Gateway" — Pairing devices with SASE`. If the
  task is in an inbox, Bob refuses, because an inbox cannot be a topic's area.

I prefer this to a second card on the Mac (`cdx`, `gem`). The Took and email cards already
take about 2,500 lines of Swift, and this form would need a text editor and a topic picker.

### Every other way to close

| Path | What happens |
| --- | --- |
| Accept & close on the Agent Card | Opens the Answer Card, files, then accepts |
| `bob agents accept` in a terminal | Refused until filed |
| Pomodoro closes (`x!1`), counted closes, and closes caused by a relation | Refused until filed, naming the question |
| Cancel, merge, or duplicate | Allowed; nothing is filed and any answer bullet stays |
| Typing `x` by hand, mobile, another device | Cannot be stopped; `bob questions check` lists it |

Capture should enforce this with one final audit of every open-to-closed change, as
`mail_close.rs` does for email tasks. A new close path is then covered without extra work.

## The record

```markdown
---
parent: "[[question]]"
type: "[[record]]"
title: "How do I pair the gateway with Obsidian?"
topic: sase
area: "[[dev]]"
ask: "How do I pair the gateway with Obsidian?"
answer: "Run the pair command on athena, then paste the code into settings."
created: 2026-12-22T19:45:00-0500
---

[[question|↑ Questions]]

## Notes

- *2026-12-22 19:45* — Answers [[sase_bob#^pair-gateway]].
- *2026-12-22 19:30 · 🤖 athena.k3* — Pairing is per device.
```

On the task, the answer bullet gains `· [[question/how_do_i_pair_the_gateway_with_obsidian|❓ record]]`.

- **The record is the living copy.** The task's bullet is what was accepted that day. If they
  differ when a question is closed again, the card starts from the record and shows the
  difference.
- **Keep the link in the body.** `docs/task-archive.md` says ordinary frontmatter is never
  rewritten when a task moves. I archived a closed question to confirm it: the body link was
  repaired, and a `task:` field was left pointing at the old note. `grk` and `gem` proposed a `task:` field. `gem`'s version adds repair code to
  archive, move, and restore; the body link needs none.
- **The index would print each question twice.** With `title` equal to `ask`, my test row read
  "How do I pair…? — How do I pair…? · Run pair". Skip any index value that equals the title.
- **Filename:** the title, shortened at a word boundary. That also settles `bob-cli-11w`.
- **Never adopt a record because its title matches.** Only an existing link counts.

[The record-identity diagram](#figure-record-identity) traces which record the Answer Card
would use, including when the answers differ or an unrelated record holds the filename.

<div id="figure-record-identity">

```mermaid
---
title: "Which record would the Answer Card use?"
accTitle: "Proposed handling of linked records and name collisions"
accDescr: "A link identifies the record to update. If its answer differs, the card starts from the record. A filename taken by an unrelated record brings up the Title field."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 24
    wrappingWidth: 230
---
flowchart TD
  LINK{{"`**Record linked to task?**`"}}
  DIFF{{"`**Answers differ?**`"}}
  COPY["`**Prefill from record**<br/>Show the difference`"]
  UPDATE["`**On close**<br/>Update linked record`"]
  TAKEN{{"`**Filename taken?**`"}}
  FIELD["`**Show Title field**<br/>Keep other record intact`"]
  CREATE["`**On close**<br/>Create a new record`"]
  LINK -.->|"Yes"| DIFF
  LINK -.->|"No"| TAKEN
  DIFF -.->|"Yes"| COPY
  DIFF -.->|"No"| UPDATE
  COPY -.->|"Confirm"| UPDATE
  TAKEN -.->|"Yes"| FIELD
  TAKEN -.->|"No"| CREATE
  FIELD -.->|"Confirm"| CREATE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class LINK,DIFF,TAKEN decision
  class COPY,FIELD focus
  class UPDATE,CREATE outcome
  class LINK,DIFF,COPY,UPDATE,TAKEN,FIELD,CREATE proposed
```

_Only a link would identify a record to update, and its current answer would take precedence if the task’s accepted answer differs._

</div>

## Making agents answer

### One command

```sh
sase bob answer <bead-id> 'Run the pair command on athena, then paste the code into settings.' \
  -n 'Pairing is per device.' -e <evidence ref>
```

It finds the task from the bead, writes the bullet through `bob questions answer`, and then
records the bead's return. Every `bob` bead already needs a return before a done close, so
answering adds no extra step. The return says only "Answered in Bob". The answer itself stays
out of the bead, because bob-cli's bead pages are public.

`gem` planned for agents on machines without the vault. That isn't needed: each machine runs
only the tasks it owns, next to its own vault.

### Making it required

| Layer | What it does | Changes |
| --- | --- | --- |
| 1. Tell | A question bead's instructions give this exact command, and name it as the one exception to "never edit vault files" | `sase-bob` |
| 2. Detect | A done bead with no answer shows as `Failed · no answer`, never Review | `sase-bob` |
| 3. Refuse | A done close without an answer is refused, with the command to run | `sase-core`, `sase`, `sase-bob` |

Layer 2 has a precedent: a research bead with no registered report already becomes `Failed`.
Layer 3 is what the brief asks for, so I would build it, but nothing else should wait for it.

**How to build layer 3.** The return check lives in `sase-core`, in three places: ordinary
close, update-to-closed, and delegated close. The delegated one matters because `bob` beads
close by themselves when a child epic lands, and `cld`'s Python hook would never see that.
Add a per-bead marker beside `close_requires_return`, and an optional answer receipt (a
digest, not the text) on the return. Check both in those three places.
[The answer-receipt diagram](#figure-question-bead-receipt) follows the three close routes
into one proposed check, where only a done return would need a receipt.

<div id="figure-question-bead-receipt">

```mermaid
---
title: "When would a question bead need an answer receipt?"
accTitle: "Proposed answer check for question beads"
accDescr: "Any of three close routes would check the return in sase-core. Done requires a receipt. Partial and declined pass without one."
config:
  layout: dagre
  flowchart:
    rankSpacing: 48
    nodeSpacing: 28
    wrappingWidth: 240
---
flowchart TD
  A["`**Ordinary close**`"]
  B["`**Status update**<br/>Set to closed`"]
  C["`**Delegated close**<br/>Child epic lands`"]
  R{{"`**Return outcome?**`"}}
  P["`**Check passes**<br/>No answer required`"]
  Q{{"`**Receipt on return?**`"}}
  OK["`**Check passes**<br/>Receipt present`"]
  STOP["`**Close refused**<br/>Run sase bob answer`"]
  A -.-> R
  B -.-> R
  C -.-> R
  R -.->|"partial or declined"| P
  R -.->|"done"| Q
  Q -.->|"Yes"| OK
  Q -.->|"No"| STOP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class A,B,C,P,OK focus
  class R,Q decision
  class STOP risk
  class R,Q,P,OK,STOP proposed
```

_On any of the three routes, the proposed check would refuse a done close without an answer receipt, even when a child epic lands._

</div>

- A return with outcome `partial` or `declined` passes without an answer. "I couldn't find
  out" must stay an honest result.
- A later return replaces the earlier one, so it must carry the receipt forward. Otherwise a
  land agent's return would erase the answer's proof.
- `gem`'s version relies on a function for updating bead fields that I could not find in
  `sase`. `cdx`'s adds a verified-delivery event. That guards against forged proof, but the
  real risk is an agent forgetting.

## Build order

| # | Where | Delivers | Size |
| --- | --- | --- | --- |
| 1 | bob-cli | Question settings, type protection ([R7](#changes-to-the-requirements)), the `answer` row and vectors, `bob questions` with `answer` and `check`, the digest exclusion | L |
| 2 | bob-cli | Filing, topic creation, short filenames, the index fix, the Done rule on every Bob path, capture bullets | L |
| 3 | bob-plugins | Answer Card, close guard, type protection, the **A** mark and pill, Agent Card hand-off | L |
| 4 | sase-bob | `sase bob answer`, instructions, layer 2 | M |
| 5 | chezmoi, vault, memory | Turn the type on, add topics, glossary, decision records, docs | S |
| — | | **Cut line: everything above works on its own** | |
| 6 | bob-mac-capture | Apply Bob's draft edit, preview the record, draw the answer row | M |
| 7 | sase-core, sase, sase-bob | Layer 3 | M |

Sizes are judgments. Before phase 6, the Mac panel can still close a question if Bryan types
the bullets himself.

**Turn the type on last.** An older `bob` would treat the answer as an ordinary note and close
questions without asking, so update every machine and both plugins before phase 5.

### Commands

`bob questions` lists open questions, answered ones first. `answer` writes the
bullet, `file` is what Obsidian calls, and `check` finds Done questions with no record. The
plural matches `bob records` and `bob agents`. `bob task` is reserved for commands that
rewrite tasks across the whole vault.

### Tests that matter most

- Both landings in [the hole in the type](#the-hole-in-the-type), plus the Obsidian rename.
- Every row in the ["every other way to close"](#every-other-way-to-close) table.
- Esc at each card writes nothing.
- A failed close after filing, then a retry, leaves exactly one record.
- Archive, then restore, keeps both links working.
- A delegated close without an answer is withheld.

### Glossary draft

> **Question Task** (aka question, answer bullet). A `#task` whose effective [[task-type]] is
> `QUESTION`. Its **answer bullet** is the one managed `🅰️ **ANSWER:**` row beneath it: a
> one-line answer with who wrote it and when, and optional details nested below. Agents or
> Bryan may answer while the task stays open. It becomes Done only once its answer is filed
> as a [[record-note]] in the `question` album under a topic, with links both ways.
> Cancelling files nothing. Not a SASE question, not a Blocked `[?]` task, and never inferred
> from a `?`.

### Decisions

- **New record needed:** the "file before Done" rule, type protection, and the eighth zone.
  It partly supersedes `decisions:task-owned-sase-blocks`, which set seven zones.
- **Followed:** `decisions:task-block-anatomy`, `decisions:mac-capture-is-a-thin-client`,
  `decisions:closing-a-planned-task-asks-how-long-it-took`,
  `decisions:unblocked-tasks-are-offered`, `decisions:answering-advances-the-walk`,
  `decisions:q-and-ctrl-bracket-mirror-esc`, `decisions:album-choice-field-rules`,
  `decisions:album-choices-carry-descriptions`, and
  `decisions:bob-cli-releases-ride-a-daily-train`.

## Open questions with defaults

| # | Question | Default |
| --- | --- | --- |
| 1 | Should Done offer "close without saving" for throwaway questions (`gem`)? | **No.** It breaks the one rule and adds a second button to every close. Use an ordinary task or Cancel. Revisit if Cancel gets used for answered questions |
| 2 | Should layer 3 ship with the first release? | **No, but keep it in the epic.** Layer 2 catches misses until then |
| 3 | Which topics should exist on day one? | **SASE and Bob**, both under `dev`. 43 of the 71 question-titled chats belong to their notes |
| 4 | Is 🅰️ the right raw-text emoji? | **Yes.** It is visible only in source view, on mobile, and on GitHub |
| 5 | Which color for the type? | **`auto`.** All eight colors are taken |
| 6 | May agents suggest a topic? | **Not in the first version.** With a few topics, area and recency are enough |
| 7 | Should old question-titled chats become records? | **No backfill.** File one when it comes up again |

## Recommended solution

Build `QUESTION` as a protected task type with one managed
[answer bullet](#the-answer-bullet). Agents answer with
`sase bob answer`, which also records their return. Bryan closes through one form: a card in
Obsidian and a prefilled draft in capture. That form files a record and links it to the task,
and no path that Bob controls can mark a question Done without one. Plan
[phases 1–7](#build-order) as one epic, with a usable release after phase 5.

**After a month, check three things:** `bob questions check` is empty, most agent-answered
questions close with nothing typed, and Bryan has gone back to at least a few records. If the
last one fails, the album is not earning its cost, and the required topic is the first thing
to drop.

## How this was checked

### Inputs

- **Consolidated report** · lead researcher · 2026-12-22
- **Task:** `bob.md#^question-tasks` (bead `bob-cli-13r`)
- **Inputs:** four independent reports (`__cdx`, `__cld`, `__grk`, `__gem`, beside this file)
  and my own checks against bob-cli `d2e9ebaa`, `bob-plugins`, `bob-mac-capture`,
  `sase-bob`, `sase`, `sase-core`, a scratch vault, and the live vault (read-only).

### What was and was not verified

**Ran in a scratch vault** (`bob 0.10.0+174.gd2e9eba`): both landings in
[the hole in the type](#the-hole-in-the-type); closing a
question today, which completes it without asking anything; bullets under `!note:id`, which
are refused; a `@question/` draft with `topic::`, `ask::`, and `answer::`, which works and
produced the doubled index row; and a very long question as a title, which fails with the raw
filename error. I also archived a closed question that had both kinds of link
([the record](#the-record)).

**Read in source:** the anatomy roles and zones, `mail_close.rs`, `agents/accept.rs`, the
request digest rules, archive link repair, the three `sase-core` close checks
(`close_remove.rs`, two places, and `notes_update.rs`), return validation and replacement, and
`sase-bob`'s instructions and result mapping.

**Taken from the reports, not repeated:** `cld`'s finding on the lost gateway answer. I saw
that the task is Done, but did not re-read its notes.

**Not verified:** anything running on the Mac, how the card looks or feels in Obsidian, and
the phase sizes. I did not test retyping through the Obsidian rename gesture. The docs say it
retypes, so phase 3 should confirm it first.

### Where the reports disagreed

| Topic | cdx | cld | grk | gem | Chosen |
| --- | --- | --- | --- | --- | --- |
| Identity | type | type | tag | type | Type, protected from retyping |
| Answer shape | drawer | new row | labelled note | new row | New row |
| Record → task link | body | body | `task:` field | `task:` field plus repair | Body |
| Capture form | separate input | draft bullets | draft bullets and card | card | Draft bullets |
| Who writes the Obsidian close | Bob | Bob files, plugin closes | Bob | Bob | Bob files, plugin closes |
| Done without a record | no | no | no | yes, second button | No |
| Bead gate | proof event in core | Python hook, later | `sase` calls `bob` | required bead field | Receipt on the return, in core |
| Agent command | `sase bob answer` | `bob questions answer` | `bob question answer` | both layers | Both layers, plural noun |
