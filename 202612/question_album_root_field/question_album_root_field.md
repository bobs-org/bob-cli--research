# Question album: file each answer under its task's root

> **Research query:** What is the best way to get rid of the question album's `topic` field and
> replace its `area` field with `root`, so that closing a question task automatically stores that
> task's root area or project note on its question record? Is the plan a good idea in general, or
> would a different approach be better? Call out any justified adjustments to the requirements
> clearly, and end with a recommended solution.

![Infographic of the proposal to file answers under the task's root: today's area and topic fields become one root link, one in three filed questions had a topic matching the task's root, when a question can close, and a safe switch that updates every host before migrating four records](question_album_root_field_infographic.png)

## Bottom line

**Build it, with changes.** All four researchers said yes, and so do I. A question record
stores one link, `root: "[[bob]]"`, which Bob fills in from the task. `topic` and `area` go away
on the question album only. `podcasts` and `quotes` keep `area`.

Three things the plan must not miss:

1. **Removing `topic` does not reach the goal by itself.** I reproduced this. In capture, a bare
   `!bob:pair` on an answered question is still refused when nothing is missing, and Bob offers no
   edit to fix it. The plan needs [a new rule](#changes-to-your-requirements): a complete form files
   itself.
2. **That new rule removes a safety net on the Mac.** Today an early Return only gets a refusal.
   With the rule, it would file an answer you have not seen. Mac Capture needs
   [a small guard](#the-mac-guard).
3. **Replacing `area` is the expensive half.** The goal needs only automatic filing. The
   `area` → `root` swap adds a new field kind, three repositories, and a migration. I think it is
   worth it, but there is [a cheaper fallback](#alternatives-considered).

## Is this a good idea?

Yes, but not quite for the reason given. These are all five question tasks in the vault, plus
the one record that has no task:

| Question | Root parent | Topic you picked | Same? |
| --- | --- | --- | --- |
| `bob#^q-gmail-task-cancel-archive` | `bob` | `bob` | Yes |
| `sase_bob#^q-sase-gateway-on-mac` | `sase_bob` | `bob` | No, a different project |
| `dev#^disk-athena-failure-predict` | `dev` | `fleet` | No, the root is broader |
| `sase_bob#^critique-sase-recipes` | `sase_bob` | Answered, not filed | |
| `sase_bob#^q-question-task-edits` | `sase_bob` | Answered, not filed | |
| `question/legends` | No task | `paperclip` | |

So "almost always equivalent" is true for **one of three** so far. That is a tiny sample, but it
means the case has to rest on something else. It can:

- **The topic list is work.** On 23 December you edited it four times (added SASE, reworded SASE
  and Bob, added Fleet) and filed three answers.
- **Its suggestion is a guess.** Bob preselects the most recently used topic in the task's area.
  All four topics are under `dev`. I replayed your album as it stood when you closed the Gmail
  question, and Bob preselected `fleet`. One Enter would have filed it there.
- **The root costs nothing.** Bob already works it out for Pomodoros and Stats, so there is no
  second list to keep.
- **`area` alone is too coarse.** All four records are under `dev`.
- **Now is the cheapest time.** There are four records to change.

**What you lose:** topic labels and emoji, the four generated pages in `question/tracks/topic/`,
and subjects finer than a project. The Athena disk question becomes a plain `dev` question.
To get such a group back, make it a project with `root: true` and put `[root:: NOTE]` on the task.

**How much you save:** less than it looks when the guess is right. The Answer Card already opens
complete then, and takes one Enter. The gain is no wrong guesses, no "create a topic" detour,
and one Return instead of two in capture.

## Alternatives considered

| | Option | Verdict |
| --- | --- | --- |
| A | Keep the schema and create a topic from the root automatically | No. It fills the list you want to delete, and each record needs migrating later |
| B | Drop `topic`, keep `area` | No. Everything lands in one `dev` pile |
| C | Drop `topic`, keep `area`, add `root` as an ordinary link. Bob fills in both | **Best fallback** |
| D | A new field kind, `values: root`, that replaces both | **Recommended** |
| E | Let `values: area` accept projects | No. It loosens `podcasts` and `quotes`, and a field called `area` would hold `[[bob]]` |

**Why C is the fallback.** cld preferred A. I tested C on today's `bob`: the schema is valid, and
each index row shows its root. No host has to be updated before the album changes, and the album
code stays as it is. The stored `root` links are already the right ones, so moving from C to D
later only means deleting `area` and changing the field's kind. The costs are two stored facts
that can drift, no check that `root` names a real root note, and no grouping by root in the index
or the walk.

**Why D anyway.** It is what you asked for, it stores one fact, and Bob can check it. Choose C if
the album work turns out much larger than expected. `FieldKind::Area` appears 38 times in 16
bob-cli files, and most of those places need a matching `root` case.

## Changes to your requirements

| # | Change | Why |
| --- | --- | --- |
| 1 | **CLARIFIED.** "Root area/project note" means [the task's root parent](#which-root-is-stored) (`docs/pomodoro-homes.md`), including a `[root:: NOTE]` field | It is Bob's existing rule. Filing uses the nearest area today and ignores `[root::]` |
| 2 | **ADDED.** A bare `!note:id` files and closes when nothing is missing | Without it, capture cannot reach the goal |
| 3 | **ADDED.** On the Mac, Return files an answer only if the preview showing it was [already on screen](#the-mac-guard) | You are the one accepting the agent's text |
| 4 | **ADDED.** A question whose root is an inbox, or that has no root, still asks | Filing under `mac_inbox` is useless |
| 5 | **ADDED.** You can override the root when filing | The gateway question is a fair example: asked from `sase_bob`, but about Bob |
| 6 | **ADDED.** The album index and walk group by root | Otherwise `question.md` becomes one flat list. First thing to cut if the work grows |
| 7 | **NARROWED.** Only the question album changes | The 52 `podcasts` and `quotes` records have no task to take a root from |
| 8 | **UNCHANGED.** Agents never file. Closing several questions at once still refuses | You may not have read those answers |

## Design

### The root field

```yaml
root:
  label: Root
  description: The area or root project this question belongs to.
  values: root
  required: true
```

| Rule | Behaviour |
| --- | --- |
| Accepted on write | A non-inbox area, or a project that is its own root parent, open or closed |
| Refused on write | Inboxes, `root.md`, sub-projects, missing notes. For a sub-project, the message names its root |
| Offered in menus | Open ones only, 23 today |
| Project later moved under another | The record stays valid, with a warning from `bob records check` |
| Root album rule | Exactly one of `area: {values: area}` or `root: {values: root}`: required, single, no default. Both or neither is an error |
| Schema editor | Locks `root` as it locks `area` today |

### Which root is stored

In this order: the root you name, then the root the record already has, then the task's root parent.
If that gives no usable note, the form reports `root` as missing and says why.
[The root-selection diagram](#figure-question-root) traces the order: a named override, then the
saved root, then the task, with Bob asking only if the task has no usable root.

<div id="figure-question-root">

```mermaid
---
title: "Which root would a question record use?"
accDescr: "The proposal gives an explicit choice priority over a saved root, then uses the task's root parent. An inbox or missing task root prompts a choice."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  NAMED{{"`**Root named at filing?**`"}}
  CHOICE["`**Use named root**<br/>Must be valid`"]
  SAVED{{"`**Root on record?**`"}}
  KEEP["`**Keep saved root**<br/>Even if task moved`"]
  TASK["`**Find task’s root parent**<br/>Honor its root field`"]
  USABLE{{"`**Usable task root?**`"}}
  USE["`**Save task root**<br/>Area or root project`"]
  ASK["`**Ask for a root**<br/>Explain why`"]
  NAMED -.->|"Yes"| CHOICE
  NAMED -.->|"No"| SAVED
  SAVED -.->|"Yes"| KEEP
  SAVED -.->|"No"| TASK
  TASK -.-> USABLE
  USABLE -.->|"Yes"| USE
  USABLE -.->|"No, inbox or missing"| ASK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class NAMED,SAVED,USABLE decision
  class TASK,ASK focus
  class CHOICE,KEEP,USE outcome
  class NAMED,SAVED,USABLE,TASK,ASK,CHOICE,KEEP,USE proposed
```

_A valid filing override would win, followed by the saved root and then the task’s root parent._

</div>

### What you would see

| Surface | Closing a question an agent answered |
| --- | --- |
| Obsidian | `Ctrl+Enter` opens the Answer Card, complete, with the root filled in. One Enter files and closes. The topic field becomes a root field, without the "create" path |
| Capture, Mac | `!sase_bob:pair` previews the whole record. One Return files and closes |
| `bob questions file NOTE:ID` | Works with no other option. `-r/--root` overrides. `-t` and `-D` go away |
| Bullets in a draft | `- root:: sase` replaces `- topic:: …`. An old `topic::` is refused with a message that says so |
| `bob agents accept` | Still says to file first, but the command it prints now runs as is |

Keep the Answer Card even when nothing is missing. It is where you read the answer.

### The Mac guard

Today an early Return only gets a refusal. Once a complete form files itself, an early Return would
file an answer you have not seen, and you are the one accepting the agent's text.

`submitAfterLivePreview` waits for the preview and then submits at once. When that preview reports
`question_filed` for a bare close, stop there and ask for a second Return.
[The Mac Return diagram](#figure-mac-return) contrasts today's refusal with the proposed check that
the answer preview was already on screen when you pressed Return.

<div id="figure-mac-return">

```mermaid
---
title: "When would Return file an answer on Mac?"
accDescr: "Today a bare close fails even with a complete form. Under the proposal, Return must follow a visible answer preview. Either timing leads to a single record and Done together."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 250
---
flowchart TD
  subgraph PLAN["Proposed"]
    P["`**Bare close**<br/>Form complete`"]
    SEEN{{"`**Answer already visible?**`"}}
    WAIT["`**Show the preview**<br/>Wait for confirmation`"]
    SAVE["`**File and close**<br/>Record and Done together`"]
    P -.->|"Return"| SEEN
    SEEN -.->|"Yes"| SAVE
    SEEN -.->|"No"| WAIT
    WAIT -.->|"Second Return"| SAVE
  end
  subgraph NOW["Today"]
    T["`**Bare close**<br/>Form complete`"]
    REFUSE["`**Filing refused**<br/>Nothing to edit`"]
    T -->|"Return"| REFUSE
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class T,P focus
  class REFUSE,SEEN,WAIT decision
  class SAVE outcome
  class P,SEEN,WAIT,SAVE proposed
  style NOW fill:none,stroke:#3B78C2
  style PLAN fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_For a complete `!note:id` close on Mac, an early Return would show the answer and a second Return would file it._

</div>

### The album

- **Walk and index:** areas in tree order, each followed by its root projects.
- **Area Cards:** count each record under the nearest area of its root, worked out when read. Your
  `dev` card keeps showing questions filed under `bob` and `sase_bob`.
- **Project Cards:** listing questions there is a separate task. Backlinks cover it for now.
- **Editors:** the Record Card and Schema Card must handle the new kind in the same epic
  (`decisions:card-editors-cover-authored-type-fields`).

## Order of work

1. **Album support (bob-cli).** The new kind, the either-or rule, walk, index, Area Card counts,
   a capability flag, and a `bob-host-currency` probe. This only adds things, so it can land early.
   **Every host needs it before step 4:** today's `bob` rejects `values: root` and stops updating
   that album.
2. **Cards (bob-plugins).** Record Card and Schema Card support for the new kind.
3. **Questions (all three repositories).** Root from the task, the new form, the bare close, the
   Answer Card, and the Mac preview and guard. This breaks the CLI and JSON contracts, so mark the
   commits `!`. Leave versions and the changelog alone.
4. **Switch the album.** One reviewed [vault commit](#the-vault-commit).
5. **Memory.** A new decision that partly supersedes `questions-file-before-done` (a topic is
   needed to close) and `root-albums-hang-from-vault-root` (`area` is required), plus the Root
   Album glossary entry. Go through `/sase_memory_write`.

### The gap before the album switch

Between steps 3 and 4, any computer already on step 3 refuses to file until the album changes.
Nothing is lost and the questions stay open. Supporting both schemas would avoid the gap, but it
keeps the topic code and its tests alive in three repositories. Get the vault change approved first,
then do steps 3 and 4 back to back. [The album-switch diagram](#figure-album-switch) separates two
risks: old hosts would reject the new field, and new question code would refuse to file on the old
album unless both schemas worked.

<div id="figure-album-switch">

```mermaid
---
title: "Could the proposed album switch block filing?"
accDescr: "They reject the new field. Once every host supports root, the proposed change briefly blocks filing while the album is still old. Supporting both schemas avoids the pause."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 12
    wrappingWidth: 255
---
flowchart TD
  READY{{"`**All hosts support root?**`"}}
  BLOCK["`**Update old hosts**<br/>They reject the new field`"]
  PAUSE{{"`**Can filing pause briefly?**`"}}
  NEXT["`**Proposed rollout**<br/>New code, old album`"]
  GAP["`**Filing blocked until switch**<br/>Questions stay open`"]
  BOTH["`**Alternative**<br/>Support both schemas`"]
  OPEN["`**No filing pause**<br/>Retain topic code and tests`"]
  READY -.->|"No"| BLOCK
  READY -.->|"Yes"| PAUSE
  PAUSE -.->|"Yes"| NEXT
  PAUSE -.->|"No"| BOTH
  NEXT -.-> GAP
  BOTH -.-> OPEN
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class READY,PAUSE decision
  class NEXT,BOTH,OPEN focus
  class GAP,BLOCK risk
  class READY,PAUSE,NEXT,BOTH,OPEN,GAP,BLOCK proposed
```

_Once every host supports root, switching the question code and the preapproved album back to back would limit the filing pause._

</div>

### The vault commit

`bob albums update` cannot do this: `area` is locked, and filled fields cannot be removed. Four
records do not justify a migration tool. The 19 December move to a root album was also one small
commit. Agents may not edit the vault under this bead, so it needs your approval of the exact diff.

| Record | New `root` | Area Card |
| --- | --- | --- |
| Does canceling a gmail task… | `[[bob]]` | `dev` |
| Do I need the sase gateway… | `[[sase_bob]]` | `dev` |
| How much longer… root disk on athena | `[[dev]]` | `dev` |
| Legends | `[[job_2026]]` ([your call](#open-questions-and-defaults)) | `job` |

In the same commit:

- `question.md`: remove `topic`, `area`, and `walk_by: topic`; add `root`; change "organized by
  topic" in the summary.
- `question.base`: group the three views by `root`, and drop the Topic and Area columns.
- Then run `bob albums sync`, which should also delete the old topic pages.

## Open questions and defaults

| Question | Default |
| --- | --- |
| Where does Legends go? | **`[[job_2026]]`.** Its topic was Paperclip interview prep, and `job_2026_paperclip` sits under that project. The reports split between `dev`, `sase`, and `job_2026` |
| Should Obsidian skip the card when nothing is missing? | **No.** Revisit if you never change anything on it |
| Should a whole-Pomodoro close file its answered questions? | **No** |
| Is [a short period when questions cannot be closed](#the-gap-before-the-album-switch) acceptable? | **Yes.** If not, keep both schemas working until step 4 |
| Should there be an optional `topic` for finer subjects? | **No.** Use a root project or search |

**What would change my mind:** if step 1 proves much bigger than expected, ship
[option C](#alternatives-considered).

## Where the reports disagreed

| Question | Reports | My ruling |
| --- | --- | --- |
| Store the link as `root` or `root_parent`? | cdx: `root_parent`, because Obsidian gives each property name one type and projects use `root: true`. Others: `root` | **`root`.** Obsidian's rule is real, but your vault has not assigned `root` a type, and one live note (`sase_blog`) uses the flag. Bob ignores the key on notes that are not projects. Just never set `root` to Checkbox for the whole vault |
| Filing again: keep the record's root, or refresh it? | grk: refresh. Others: keep | **Keep.** `docs/questions.md` already calls the record "the living copy" and keeps its topic. `--root` changes it |
| A question in an inbox | cdx: refuse. Others: ask | **Ask.** The picker replaces the topic picker, so it is little extra work |
| How a bare close files | cdx: add a `file::` bullet that carries the answer's digest. cld, gem: just file. grk: not covered | **Just file,** with [the Mac guard](#the-mac-guard). New grammar is too much for a gap this small |
| Area Card counts | gem: count only the exact note. Others: the nearest area | **Nearest area.** Otherwise `dev` would drop from 4 questions to 1 |
| Index | cdx: flat, with the root shown in each row. cld, gem: group by root | **Group** |
| Support the old and new album at once? | cdx, gem: yes. grk: briefly. cld: no | **No.** See [the gap before the album switch](#the-gap-before-the-album-switch) |

## Notes for the implementer

### Traps

- **The bare close.** `DraftQuestions::file` (`capture/question_answer.rs`) skips items without
  bullets, and `DraftEdit::new` (`questions/draft.rs`) returns nothing when no field is missing.
  Filing must be planned before any other item, so Bob has to learn early that a bare target is a
  question. Ordinary `!note:id` closes must stay inside the 20% latency gate
  (`docs/develop/capture-performance.md` has the baseline lanes).
- **The Mac guard.** It belongs in `submitAfterLivePreview`; see [the Mac guard](#the-mac-guard).
- **One root rule.** Use `HomeResolver::home_for_task` for the task. To check a named note, reuse
  the test in `gcal/root.rs`: a note is a root when its root parent is itself.
- **Archived questions.** `VaultSnapshot` skips `done/`. Resolve the task's root with the lookup's
  disk-backed resolver, and use the snapshot only to check the target note.
- **Retries.** `file_answer` retries with the same `QuestionLookup`, which caches note homes.
  Rebuild it for each attempt, so a project moved in between is noticed.
- **Area Card counts.** `compute_area_slices` returns nothing when an album has no `area` field.

### Tests that decide readiness

- A bare close of an answered question writes one record and Done together. Without an answer it
  still asks for one.
- A counted close, a subtask, a relation, and an agent all still refuse, and write nothing.
- Root from: an area, a top project, a sub-project, a `root: true` project, a `[root::]` field, an
  archived task, an inbox, and an orphan project.
- Filing again after the task moved keeps the record's root.
- `podcasts` and `quotes` produce the same bytes before and after.

### How Bryan checks it

Close `sase_bob#^critique-sase-recipes`. Nothing asks for a topic, the
record says `root: "[[sase_bob]]"`, and the `dev` Area Card counts one more question.

## How this was checked

- **Ran in a scratch vault with the installed `bob`:** a complete form plus a bare close. The dry
  run said `ready: true` with `draft_edit: null`, and the real run exited 1 and changed nothing. I
  also ran option C (valid, flat index), option D (rejected by today's `bob`), and the 23 December
  topic suggestion.
- **Read in the live vault:** the album, its four records and history, `question.base`, all five
  question tasks, their projects' parents, and Obsidian's `types.json`.
- **Read in source, not run:** the Mac's early Return, the Area Card counts, and the cached homes.
- **Not checked:** how Obsidian's own Properties sidebar draws `root` as a link on a record. Open
  one record after the switch and look. I also did not test that `bob albums sync` deletes the
  topic pages.

### Inputs

**Consolidated report** · lead researcher · 2026-12-24

**Task:** `bob.md#^q-area-to-root` (bead `bob-cli-15o`)

**Inputs:** four independent reports (`__cdx`, `__cld`, `__grk`, `__gem`, beside this file) and
my own checks against bob-cli `f4ceee3f8`, `bob-plugins`, `bob-mac-capture`, two scratch
vaults, and the live vault (read-only).

## Recommended solution

1. Add [a field kind](#the-root-field), `values: root`, and let a root album use either `area` or
   `root`. Only the question album moves.
2. When a question is filed, store its task's root parent. Ask only when that is an inbox or
   missing, and accept an override.
3. Let a bare `!note:id` file and close a question that is answered and complete, after its
   preview has been on screen. Keep the one-Enter Answer Card in Obsidian.
4. Ship album support to every host [first](#order-of-work). Then switch the question code, the
   clients, and the four records together, with the vault diff approved in advance.
5. If the album work grows too large, fall back to [option C](#alternatives-considered): automatic
   `area` plus a plain `root` link. It reaches the same goal, and the stored roots carry over.
