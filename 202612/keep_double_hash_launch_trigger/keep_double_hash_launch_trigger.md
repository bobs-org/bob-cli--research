# Using `##` to launch agents from Google Keep

> **Research query:** What is the best way to use `##` instead of `#sase` to trigger agent
> launches for Google Keep notes, and to allow it anywhere, including on notes that are only
> labeled `##`, with all text after `#+<project>` treated as the task's sase block and macros
> expanding properly whether or not they are Keep labels? Is this plan a good idea, or would
> you take a different approach? Which adjustments to the requirements are justified, and
> what solution do you recommend?

![Infographic: a yellow Keep note reads "Fix the pager #+sase #grill #plan ##" and becomes the agent recipe "#grill #plan". A ## at the end of a line or beside another hashtag, or a Keep label named # or ##, requests a launch. The recipe starts at the first typed #+project. A "## Goals" heading alone starts nothing, ##grill in a recipe asks for a correction, and changing labels after the handoff never starts a second agent. The model was tested on 26 notes; live Keep still needs testing.](keep_double_hash_launch_trigger_infographic.png)

## Bottom line

**Build it, but not as a rename.** All four researchers and I agree on this. `##` is quicker
to type than `#sase`, it does not look like `#+sase`, and SASE gives a bare `##` no meaning.
The work is one medium change in bob-cli. `sase` and `sase-bob` need no code.

- **The solution:** build [six rules](#recommended-rules) in `tags.rs`, with
  [two adapter fixes](#two-gaps-in-the-keep-connection), as one bob-cli change. `##` or the
  `#` label says *whether* an agent runs. The first `#+name` says *where* the recipe starts.
- **Why not a rename:** swapping the token alone
  [breaks your first screenshot](#a-token-swap-loses-the-macros). You would ask for a plan and
  get an agent that goes straight to work.
- **What changes in your request:** a typed `##` counts only at the end of a line or next to
  a `#word`, and there are [other adjustments](#changes-to-your-requirements).
- **What could go wrong:** there are [three reservations](#merits-and-reservations), and Keep
  launches are already live, so the change needs a [careful rollout](#rollout).
- **What I need from you:** answers to [four questions](#questions-for-bryan), each with a
  default.
- **What is untested:** live Keep and the rules in Rust. See [what was not checked](#not-checked).

## Facts behind the design

Four facts shape the design.

### A token swap loses the macros

**Swapping the token alone breaks your first screenshot.** Macros sit between `#+sase` and
`##`, so Bob no longer sees one tag group: `main_group` returns no group when every separated
tag is also a label. Because all the tags are also labels, he then treats the whole note as
the task and sends an **empty recipe**. You would ask for a plan and get an agent that goes
straight to work. [The project-split diagram](#figure-project-split) compares both readings of that
note: the token swap ends in an empty recipe, while splitting at the first typed
`#+sase` keeps both macros.

<div id="figure-project-split">

```mermaid
---
title: "Why would swapping #sase for ## lose the plan?"
accTitle: "Two ways to parse the same Keep note"
accDescr: "When all four tags are labels, changing the trigger alone gives an empty recipe. The proposed split keeps both macros."
config:
  flowchart:
    rankSpacing: 32
    nodeSpacing: 36
    wrappingWidth: 260
---
flowchart TD
  NOTE["`**Keep note**<br/>#+sase #grill #plan ##<br/>All four tags are labels`"]
  subgraph SWAP["Token swap only"]
    direction TB
    OLD["`**Boundary**<br/>No single tag group`"]
    TASK1["`**Task**<br/>The entire note`"]
    BLOCK1["`**Empty recipe**<br/>Work starts without planning`"]
    OLD -->|"Tags split by macros"| TASK1
    TASK1 -->|"No text left"| BLOCK1
  end
  subgraph SPLIT["Proposed split"]
    direction TB
    NEW["`**Boundary**<br/>First typed #+sase`"]
    TASK2["`**Task**<br/>Text before #+sase`"]
    BLOCK2["`**Recipe**<br/>#grill #plan`"]
    NEW -.->|"Split at the project"| TASK2
    TASK2 -.->|"Drop the final ##"| BLOCK2
  end
  NOTE --> SWAP
  NOTE -.-> SPLIT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class NOTE focus
  class OLD,TASK1,BLOCK1 risk
  class NEW,TASK2,BLOCK2 outcome
  class NEW,TASK2,BLOCK2 proposed
  style SWAP fill:none,stroke:#C0392B
  style SPLIT fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_The proposed split keeps `#grill #plan` together even when both macros separate the project from the trigger._

</div>

### Keep names the label with one hash

**The label is named `#`, not `##`.** Keep's chip is the hashtag without its first `#`. Both
screenshots show the chips `#`, `+sase`, `grill` and `plan`.

### A launch has already lost its macros

Today at 11:45 athena handed over your note "Rename Tailnet project to Fleet". Its labels were
named `#grill` and `#plan`, so Keep typed `##grill ##plan`. SASE finds no macros in that text,
and `bob-cli-15w` started in **direct** mode instead of planning. Your screenshots show the
labels already renamed.

### Keep launches are live

Chezmoi turned `gkeep.sync` on at 09:39 today. This change therefore needs a
[careful rollout](#rollout).

## Recommended rules

**Rule 1. A note asks for an agent when it has the label `#` (or `##`), or a typed `##` that
counts.** A typed `##` counts when it is the last word on its line or stands next to another
`#word`.

| Typed | Result |
| --- | --- |
| `#+sase #grill #plan ##` | Counts |
| `## #+sase #plan`, or `##` alone on a line | Counts |
| `Fix the pager ##`, with `#+sase` on a later line | Counts |
| `## Goals` on a line without `#+name` | A heading. It stays as text and Bob asks nothing |
| `Use ## instead of the old tag`, with `#+sase` below | Unclear, so Bob asks |
| `## Fix the pager #+sase` | Unclear, so Bob asks |
| `` `##` ``, `##foo`, `###`, or `##` inside a code fence | Ordinary text |

"Bob asks" means the existing title mark, `⚠️ Put ## and #+sase together`. Nothing starts
until you fix the note. With the `#` label on, nothing is unclear and the note launches.
[The trigger-warnings diagram](#figure-trigger-warnings) shows which of the two proposed
warnings a trigger label resolves and which remains: a word like `##grill` in the recipe still
makes Bob ask.

<div id="figure-trigger-warnings">

```mermaid
---
title: "What can a Keep trigger label resolve?"
accTitle: "Proposed warnings for unclear triggers and malformed macros"
accDescr: "With an unclear double hash, Bob asks unless a trigger label is present. Even with a label, a malformed macro in the recipe still needs correction."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  TEXT["`**Unclear ##**<br/>Use ## instead of the old tag<br/>#+sase`"]
  CHIP{{"`**Label # or ##?**`"}}
  MARK["`**Title warning**<br/>Clarify the trigger`"]
  BAD{{"`**Recipe contains ##name?**`"}}
  FIX["`**Title warning**<br/>Correct the malformed macro`"]
  GO["`**Launch requested**<br/>The label settles intent`"]
  TEXT -.->|"Proposed check"| CHIP
  CHIP -.->|"No"| MARK
  CHIP -.->|"Yes"| BAD
  BAD -.->|"Yes, like ##grill"| FIX
  BAD -.->|"No"| GO
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class TEXT,CHIP,BAD decision
  class MARK,FIX risk
  class GO outcome
  class CHIP,BAD,MARK,FIX,GO proposed
```

_A trigger label would settle launch intent, but Bob would still flag `##grill` in the recipe before starting anything._

</div>

**Rule 2. The first typed `#+name` splits the note.** Text before it is the task. Text after
it is the recipe, copied exactly except for Bob's own tags. If `#+name` is only a label, all
the text is the task.

**Rule 3. `##` and `#@machine` are taken out wherever they count.** Both follow the position
rule above, so `#+tailnet #plan #@apollo ##` works. A `##` left in the recipe would become
part of the prompt, and `#research_swarm:: look into this ##` would pass it to the swarm.

**Rule 4. A label counts like its hashtag, macros included.** On a note that asks for an
agent, a label shaped like a macro name (`plan`) is added to the recipe as `#plan`, unless the
recipe already has it. It goes at the front, but behind a leading `+project`. Other labels,
such as `Work` or `to do`, stay on the `🏷` line. Labels already in the recipe leave it. See
[why a label-only macro should run](#why-a-label-only-macro-should-run).

**Rule 5. A word like `##grill` in the recipe makes Bob ask.** It is never a macro today, and
it is the one mistake that has [already cost you a plan](#a-launch-has-already-lost-its-macros).

**Rule 6. `#sase` stops being a trigger.** It becomes ordinary text, with no alias.

### Results

I ran these rules as a throwaway model on 26 notes and passed each non-empty recipe to
SASE's real analyzer. This tests the rules, not the Rust code that still has to be written.

| Note | Labels | Task | Recipe |
| --- | --- | --- | --- |
| Screenshot 1 | all four, or none | `foobar`, `- Some note..` | `#grill #plan` |
| Screenshot 2 | all four | the same | `#grill #plan` |
| Only `foobar`, `- Some note..` | all four | the same | `#grill #plan` |
| `Fix` / `#+sase #plan` / `## Details` / `Check X` | `#` | `Fix` | `#plan`, then the heading and its text |
| `Fix it` / `#+sase #plan #@apollo ##` | none | `Fix it` | `#plan`, on apollo |
| `Design` / `## Goals` / `Ship it` / `#+bob` | none | An ordinary task in `bob` | – |
| `Rename` / `#+bob-cli ##grill ##plan` | today's four | Bob asks | – |

## Changes to your requirements

| You asked for | I recommend | Why |
| --- | --- | --- |
| The note is *labeled* `##` | Accept the labels `#` and `##` | Keep names the chip `#`. Looking only for `##` breaks screenshot 2 |
| `##` anywhere | Any label. Typed, it ends a line or touches a `#word` | A pasted heading, or a note *about* `##`, must not start an agent. A launch cannot be taken back |
| All text after `#+<project>` is the block | The same, without Bob's own tags | Otherwise `##` and `#@apollo` reach the agent as text |
| Macros expand, label or not | Typed macros are copied. A macro that is only a label is added | See [question 1](#questions-for-bryan) |
| _(not covered)_ | Ask about `##name` | It already happened once |
| `##` instead of `#sase` | Exactly that, with no transition period | You said "instead". Two triggers need twice the rules, and notes about SASE could still launch |

One false alarm remains. `Explain ##` with `to people using #+bob` on the next line would
launch. That is the price of "anywhere".

## Merits and reservations

Is it a good idea? Yes, with three reservations:

- **It reverses a rule accepted yesterday.** `decisions:keep-notes-launch-one-agent` says
  tags must sit together. It rejected launching from tags "anywhere", because a note about
  the tags would launch. It also rejected starting the recipe right after `#+name`, because
  `#sase` could end up inside. [Rules 1 and 3](#recommended-rules) answer both objections.
- **Your notes can become public.** A launched note's text and pictures go to the project's
  bead, and some bead repos are public. A shorter trigger makes that easier to forget.
- **`##foo` may become recipe syntax.** Your open task `sase_bob.md#^sase-recipes` suggests
  it. Bare `##` does not clash. Bob should still ask about `##grill` rather than rewrite it
  to `#grill`, and rule 5 goes away when recipes ship.

I would not choose another trigger. `#go` or `#run` avoid the heading problem, but they are
longer, and rule 1 already solves it. A label-only trigger is the safest option and a good
fallback if typed `##` causes trouble.

## Questions for Bryan

1. **Should a macro that is only a label run?** *Default: yes.* The other choice is that
   macros must be typed after `#+name`, and a lone `plan` label only shows on the `🏷` line.
2. **Should an unclear `##` ask on the title?** *Default: yes.* The other choice is to file
   the note as an ordinary task without telling you.
3. **Should Bob ask about `##grill`?** *Default: yes*, until recipes give it a meaning.
4. **Should `#sase` stop working at once?** *Default: yes.*

## Where the reports disagreed

| Question | Positions | Decision |
| --- | --- | --- |
| Is `gkeep.sync` on? | `cld`: off, so nothing depends on `#sase`. `gem`: on | **On.** `cld` read apollo's deployed config, which is out of date. Chezmoi commit `793ce5b0` turned it on |
| Which typed `##` counts? | `cdx`: any outside headings and code. `grk`: on the tag line. `gem`: after `#+name`, or alone. `cld`: ends a line or touches a tag | **`cld`'s rule**, because Bob asks when unsure. Under the others, some notes launch by surprise or are silently ignored |
| Does a heading with `#+bob` ask? | `cld`: yes. The rest: no | **No**, unless `#+name` is on the same line. An ordinary note should not get stuck in Keep |
| Does a label-only macro run? | `cld`: yes. The rest: no | **Yes.** See [below](#why-a-label-only-macro-should-run) |
| Keep `#sase` as an alias? | `grk`: yes. The rest: no | **No.** Only one note was ever handed over, and its receipt protects it |
| Rewrite or question `##grill`? | `gem`: ask. The rest did not see it | **Ask**, for any `##name` in the recipe |

### Why a label-only macro should run

This goes against three of four reports. Their concern is that an ordinary label such as
`errands` or `file` would end up in the prompt.

- *Ordinary labels do not occur.* I checked all 331 tasks in your vault that came from Keep.
  The only labels ever imported are today's `#grill` and `#plan`.
- *The two mistakes are not equal.* Ignoring a `plan` label starts unsupervised work.
  Adding a stray label puts one odd word in the prompt, or at worst runs a macro you did
  not mean.
- *Bob stays out of SASE's grammar.* He checks only the shape of the name, not SASE's macro
  list. He already adds `+project` to recipes the same way.

The cost is a refusal in one case. A `plan` label on a note with `#research_swarm` makes
SASE refuse the block with `planner_with_dispatch_macro`. That is visible and starts
nothing. The rule stands alone, so you can drop it without touching the others.
[The plan-label diagram](#figure-plan-label) traces both routes to that refusal: Bob would keep
a typed `#plan` or add it from the label, and SASE refuses the pair either way.

<div id="figure-plan-label">

```mermaid
---
title: "What would a Keep label named plan do?"
accTitle: "Proposed handling of a Keep label named plan"
accDescr: "Bob would keep an existing #plan or add it. Either way, SASE refuses a recipe that pairs #plan with #research_swarm."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 24
    wrappingWidth: 260
---
flowchart TD
  HAS{{"`**Recipe contains #plan?**`"}}
  KEEP["`**Keep #plan**<br/>Avoid a duplicate`"]
  ADD["`**Add #plan first**<br/>After any leading +project`"]
  DISPATCH{{"`**Recipe includes #research_swarm?**`"}}
  BLOCK["`**SASE refuses the recipe**<br/>No agent starts`"]
  PLAN["`**Planning requested**<br/>The recipe includes #plan`"]
  HAS -.->|"Yes"| KEEP
  HAS -.->|"No"| ADD
  KEEP -.-> DISPATCH
  ADD -.-> DISPATCH
  DISPATCH -.->|"Yes, conflict"| BLOCK
  DISPATCH -->|"No"| PLAN
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class HAS,DISPATCH decision
  class KEEP,ADD,PLAN outcome
  class BLOCK risk
  class HAS,KEEP,ADD proposed
```

_Under the proposal, either route includes `#plan` without adding a duplicate, and pairing it with `#research_swarm` stops the launch._

</div>

## Two gaps in the Keep connection

Making a label the trigger exposes both. The fixes are small and belong in this change.

- **The two-minute wait may miss label changes.** Bob waits on Keep's `userEdited` time.
  Nobody could confirm that adding a label moves it. If it does not, a sync could take the
  note after you add `#` and before you add `plan`. *Fix:* the adapter also reports
  `updated`, and Bob waits on the later of the two.
- **A removed label may still count.** gkeepapi 0.17.1 drops the `deleted` time when it
  loads a note's labels (`node.py`, `NodeLabels._load`). Whether Google sends such rows is
  unknown. *Fix:* the adapter skips labels with a real `deleted` time.

### Phone test for Bryan

Run this after the upgrade. No agent may do this. Use a private note and the label `+nosuch`.
No project has that name, so nothing can launch. Preview with `bob gkeep sync -d -i REF` on
athena.

1. Leave the untagged note alone for three minutes. Add the labels `#` and `+nosuch`, and
   preview at once. It should say `edited in the last 2 minutes`. If it says
   `No project "nosuch"`, the wait missed the label change.
2. Remove the `#` label and preview. It should say that the note has no `##`.
3. Type a hashtag from Keep's suggestions, then delete the text. See whether the chip stays.
   Google's help does not say. If it stays, you cancel a macro by removing its chip.

If step 1 fails even with `updated`, launch a note armed by a label only after two runs in a
row have seen the same labels. That adds about five minutes.
[The label-wait diagram](#figure-label-wait) follows the test from the private note to its two
possible preview results, and shows which one would call for this fallback.

<div id="figure-label-wait">

```mermaid
---
title: "What if Keep’s timestamps miss a label edit?"
accTitle: "Phone test for the proposed two-minute wait"
accDescr: "After the upgrade, a private note with a nonexistent project tests the later of two timestamps. If the preview misses the edit, the fallback requires identical labels on consecutive runs."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 30
    wrappingWidth: 260
---
flowchart TD
  CLOCK["`**Proposed two-minute wait**<br/>Later of userEdited and updated`"]
  NOTE["`**Private untagged note**<br/>Wait three minutes`"]
  EDIT["`**Add labels # and +nosuch**<br/>Preview immediately on athena`"]
  RESULT{{"`**Preview result?**`"}}
  OK["`**Edit detected**<br/>Two-minute wait applies`"]
  MISSED["`**Edit missed**<br/>The wait failed`"]
  BACKUP["`**Require matching labels**<br/>Two consecutive runs`"]
  CLOCK -.->|"Post-upgrade test"| NOTE
  NOTE -.-> EDIT
  EDIT -.-> RESULT
  RESULT -.->|"Edited in the last<br/>2 minutes"| OK
  RESULT -.->|"No project “nosuch”"| MISSED
  MISSED -.->|"Label-only fallback"| BACKUP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class CLOCK,NOTE,EDIT,RESULT decision
  class OK,BACKUP outcome
  class MISSED risk
  class CLOCK,NOTE,EDIT,RESULT,OK,MISSED,BACKUP proposed
```

_If the preview misses the edit, waiting for matching labels on two consecutive runs would add about five minutes for label-only triggers._

</div>

## What to build

One plan for bob-cli, committed as `feat(gkeep)!`, because the trigger and the hints change.
Do not touch `Cargo.toml` versions or `CHANGELOG.md`.

| Where | Change |
| --- | --- |
| `src/native/gkeep/tags.rs` | The six rules. Split at `#+name` instead of using `main_group`. Remove counted tags inside the recipe and close the gaps. Drop a line that held only `##`. Add a problem kind for `##name` |
| `src/native/gkeep/marks.rs` | A title shape for the new problem. `Put ## and #+sase together` already matches |
| `scripts/gkeep_adapter.py`, `model.rs` | Report `updated` as an optional field and skip deleted labels. Cover both in the adapter self-test |
| `src/native/gkeep/sync.rs` | Wait on the later time. Update `#sase needs #+project` and `no #sase tag` |
| `src/native/gkeep/render.rs` | Escape a leading `#` in `label_child`. Today `🏷 #grill, #plan` reached the bead as `🏷 ,` |
| Tests | Both screenshots word for word, with and without labels, and [every row above](#recommended-rules). Also `gkeep_list`, `gkeep_pull_routes`, `gkeep_sync`, `gkeep_drill` and `gkeep_queue` |
| Docs | `docs/gkeep.md`, the phone and drain guides, `docs/agents.md`, the configuration and JSON references, and the CLI help followed by `just docs-gen` |
| chezmoi | The comment above `gkeep.sync` that names `#sase #+project` |
| Decision record | A new record that partly supersedes `decisions:keep-notes-launch-one-agent`: claim 1, and the `#sase` wording in claim 2. This changes SASE memory, so the plan needs Bryan's approval for it |

Notes for the workers:

- `main_group` returning no group is the [empty-recipe bug](#a-token-swap-loses-the-macros),
  so test it first.
- The property test `nothing_is_lost` assumes the recipe is the unbroken end of the note.
  Restate it: every word is in the task, in the recipe, or is one of Bob's tags, and any
  word added to the recipe comes from a label.
- Five existing tests encode the old rules, according to `cld`'s prototype on the real
  `tags.rs`. Change them on purpose, not until they pass.
- Test a generated task through `bob agents requests` and check the exact block text.
  Checking only the mode would miss a leftover `##`.
- Leave zero-width characters inside a recipe alone. `gem` suggests stripping them, but one
  of them (U+200D) joins emoji.

**What stays the same.** One agent per note, ever. Only the `agents.writer` host hands notes
over. Pinned, shared and archived notes never launch. Receipts decide, and labels stay
outside a note's fingerprint, so changing one after the handoff starts nothing. Without
`##`, `#+name` only files the task. `decisions:task-owned-sase-blocks` and
`decisions:machine-owns-agent-request` hold unchanged.

## Rollout

1. Install the new bob on **athena, apollo and the Mac**.
2. Run `chezmoi apply` on apollo. Its config still says `sync: off`, so a
   `bob gkeep pull` there files a tagged note as an ordinary task and starts no agent. This
   is a problem today, with or without `##`.
3. Look for waiting notes with `bob gkeep list`. Retag any that still use `#sase`.
4. Only then use `##`. An older bob does not know it, and its `pull` would archive the note
   as an ordinary task.
5. Run the [phone test](#phone-test-for-bryan) above.

## Recommended solution

**Build the [six rules](#recommended-rules) in `tags.rs`, with the
[two adapter fixes](#two-gaps-in-the-keep-connection), as one bob-cli change.** `##`
or the `#` label says *whether* an agent runs. The first `#+name` says *where* the recipe
starts. Keeping those two questions apart is what makes both screenshots work.

It is done when both screenshots give exactly `#grill #plan`, a pasted heading starts
nothing, and changing a label after the handoff never starts a second agent.

## Not checked

- Live Keep, including the three [phone-test](#phone-test-for-bryan) points. No agent may use
  your account.
- Which bob versions athena and the Mac run. Apollo has `0.10.0+247.g8054e65`.
- The rules in Rust. My model was Python. `cld`'s prototype used the real `tags.rs`, with
  slightly different rules.

## Evidence

- **Today's lost macros:** `bob.md#^tailnet-project`, its import receipt
  `14fbe9d6e89dea6d` (athena, 16:45 UTC), and bead `bob-cli-15w`, whose block is
  `+bob-cli ##grill ##plan` and whose mode is `direct`.
- **SASE:** `analyze_sase_block` finds both macros in `#grill #plan` and none in
  `##grill ##plan`. It rejects `#plan +sase go` with `misplaced_project_override` and only
  warns about an unknown macro such as `#home`.
- **Bob:** `tags.rs` (`from_label`, `main_group`, `read`), `sync.rs` (`QUIET`, `standing`),
  `render.rs` (`label_child`), `model.rs` (`KeepNote`), `docs/gkeep.md` § Tags.
- **Keep library:** gkeepapi 0.17.1 `NodeLabels._load`;
  [Google's label help](https://support.google.com/keep/answer/6191044).
- **Empty recipe after a rename:** reproduced separately by `cdx` with the installed bob and
  by `cld` with a prototype. It also follows from reading `main_group`.
- **Earlier work:** `plan:202612/keep_notes_launch_agents.md` and
  `research:202612/keep_notes_launch_agents/keep_notes_launch_agents__final.md`.

### How this report was made

The lead report is dated 2026-12-24 and was written for bead `bob-cli-15x`. It merges four
independent reports (`cdx`, `cld`, `grk`, `gem`, beside this file) with new checks of the
source, the vault, the Keep library and SASE's block analyzer. Read at bob-cli `88ffba244`.

It answered this question: what is the best way to replace `#sase` with `##` as the Google
Keep launch trigger, typed or as a label? Is it a good idea, and what should change?
