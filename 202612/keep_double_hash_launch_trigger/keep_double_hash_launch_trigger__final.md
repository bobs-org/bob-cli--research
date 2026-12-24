# Using `##` to launch agents from Google Keep

> **Question.** What is the best way to replace `#sase` with `##` as the Google Keep
> launch trigger, typed or as a label? Is it a good idea, and what should change?
>
> Lead report, 2026-12-24, for bead `bob-cli-15x`. It merges four independent reports
> (`cdx`, `cld`, `grk`, `gem`, beside this file) with new checks of the source, the vault,
> the Keep library and SASE's block analyzer. Read at bob-cli `88ffba244`.

## Verdict: build it, but not as a rename

All four researchers and I agree on this. `##` is quicker to type than `#sase`, it does not
look like `#+sase`, and SASE gives a bare `##` no meaning. The work is one medium change in
bob-cli. `sase` and `sase-bob` need no code.

Four facts shape the design:

1. **Swapping the token alone breaks your first screenshot.** Macros sit between `#+sase`
   and `##`, so Bob no longer sees one tag group. Because all the tags are also labels, he
   then treats the whole note as the task and sends an **empty recipe**. You would ask for
   a plan and get an agent that goes straight to work.
2. **The label is named `#`, not `##`.** Keep's chip is the hashtag without its first `#`.
   Both screenshots show the chips `#`, `+sase`, `grill` and `plan`.
3. **A launch has already lost its macros.** Today at 11:45 athena handed over your note
   "Rename Tailnet project to Fleet". Its labels were named `#grill` and `#plan`, so Keep
   typed `##grill ##plan`. SASE finds no macros in that text, and `bob-cli-15w` started in
   **direct** mode instead of planning. Your screenshots show the labels already renamed.
4. **Keep launches are live.** Chezmoi turned `gkeep.sync` on at 09:39 today. This change
   therefore needs a careful rollout.

## Recommended rules

**1. A note asks for an agent when it has the label `#` (or `##`), or a typed `##` that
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

**2. The first typed `#+name` splits the note.** Text before it is the task. Text after it
is the recipe, copied exactly except for Bob's own tags. If `#+name` is only a label, all
the text is the task.

**3. `##` and `#@machine` are taken out wherever they count.** Both follow the position
rule above, so `#+tailnet #plan #@apollo ##` works. A `##` left in the recipe would become
part of the prompt, and `#research_swarm:: look into this ##` would pass it to the swarm.

**4. A label counts like its hashtag, macros included.** On a note that asks for an agent,
a label shaped like a macro name (`plan`) is added to the recipe as `#plan`, unless the
recipe already has it. It goes at the front, but behind a leading `+project`. Other labels,
such as `Work` or `to do`, stay on the `🏷` line. Labels already in the recipe leave it.

**5. A word like `##grill` in the recipe makes Bob ask.** It is never a macro today, and it
is the one mistake that has already cost you a plan.

**6. `#sase` stops being a trigger.** It becomes ordinary text, with no alias.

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
| Macros expand, label or not | Typed macros are copied. A macro that is only a label is added | See question 1 |
| _(not covered)_ | Ask about `##name` | It already happened once |
| `##` instead of `#sase` | Exactly that, with no transition period | You said "instead". Two triggers need twice the rules, and notes about SASE could still launch |

One false alarm remains. `Explain ##` with `to people using #+bob` on the next line would
launch. That is the price of "anywhere".

## Is it a good idea?

Yes, with three reservations:

- **It reverses a rule accepted yesterday.** `decisions:keep-notes-launch-one-agent` says
  tags must sit together. It rejected launching from tags "anywhere", because a note about
  the tags would launch. It also rejected starting the recipe right after `#+name`, because
  `#sase` could end up inside. Rules 1 and 3 answer both objections.
- **Your notes can become public.** A launched note's text and pictures go to the project's
  bead, and some bead repos are public. A shorter trigger makes that easier to forget.
- **`##foo` may become recipe syntax.** Your open task `sase_bob.md#^sase-recipes` suggests
  it. Bare `##` does not clash. Bob should still ask about `##grill` rather than rewrite it
  to `#grill`, and rule 5 goes away when recipes ship.

I would not choose another trigger. `#go` or `#run` avoid the heading problem, but they are
longer, and rule 1 already solves it. A label-only trigger is the safest option and a good
fallback if typed `##` causes trouble.

## Where the reports disagreed

| Question | Positions | Decision |
| --- | --- | --- |
| Is `gkeep.sync` on? | `cld`: off, so nothing depends on `#sase`. `gem`: on | **On.** `cld` read apollo's deployed config, which is out of date. Chezmoi commit `793ce5b0` turned it on |
| Which typed `##` counts? | `cdx`: any outside headings and code. `grk`: on the tag line. `gem`: after `#+name`, or alone. `cld`: ends a line or touches a tag | **`cld`'s rule**, because Bob asks when unsure. Under the others, some notes launch by surprise or are silently ignored |
| Does a heading with `#+bob` ask? | `cld`: yes. The rest: no | **No**, unless `#+name` is on the same line. An ordinary note should not get stuck in Keep |
| Does a label-only macro run? | `cld`: yes. The rest: no | **Yes.** See below |
| Keep `#sase` as an alias? | `grk`: yes. The rest: no | **No.** Only one note was ever handed over, and its receipt protects it |
| Rewrite or question `##grill`? | `gem`: ask. The rest did not see it | **Ask**, for any `##name` in the recipe |

**Why a label-only macro should run, against three of four reports.** Their concern is that
an ordinary label such as `errands` or `file` would end up in the prompt.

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

## Two gaps in the Keep connection

Making a label the trigger exposes both. The fixes are small and belong in this change.

- **The two-minute wait may miss label changes.** Bob waits on Keep's `userEdited` time.
  Nobody could confirm that adding a label moves it. If it does not, a sync could take the
  note after you add `#` and before you add `plan`. *Fix:* the adapter also reports
  `updated`, and Bob waits on the later of the two.
- **A removed label may still count.** gkeepapi 0.17.1 drops the `deleted` time when it
  loads a note's labels (`node.py`, `NodeLabels._load`). Whether Google sends such rows is
  unknown. *Fix:* the adapter skips labels with a real `deleted` time.

**A phone test for Bryan**, after the upgrade. No agent may do this. Use a private note and
the label `+nosuch`. No project has that name, so nothing can launch. Preview with
`bob gkeep sync -d -i REF` on athena.

1. Leave the untagged note alone for three minutes. Add the labels `#` and `+nosuch`, and
   preview at once. It should say `edited in the last 2 minutes`. If it says
   `No project "nosuch"`, the wait missed the label change.
2. Remove the `#` label and preview. It should say that the note has no `##`.
3. Type a hashtag from Keep's suggestions, then delete the text. See whether the chip stays.
   Google's help does not say. If it stays, you cancel a macro by removing its chip.

If step 1 fails even with `updated`, launch a note armed by a label only after two runs in a
row have seen the same labels. That adds about five minutes.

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
| Tests | Both screenshots word for word, with and without labels, and every row above. Also `gkeep_list`, `gkeep_pull_routes`, `gkeep_sync`, `gkeep_drill` and `gkeep_queue` |
| Docs | `docs/gkeep.md`, the phone and drain guides, `docs/agents.md`, the configuration and JSON references, and the CLI help followed by `just docs-gen` |
| chezmoi | The comment above `gkeep.sync` that names `#sase #+project` |
| Decision record | A new record that partly supersedes `decisions:keep-notes-launch-one-agent`: claim 1, and the `#sase` wording in claim 2. This changes SASE memory, so the plan needs Bryan's approval for it |

Notes for the workers:

- `main_group` returns no group when every separated tag is also a label. That is the
  empty-recipe bug, so test it first.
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
5. Run the phone test above.

## Questions for Bryan

1. **Should a macro that is only a label run?** *Default: yes.* The other choice is that
   macros must be typed after `#+name`, and a lone `plan` label only shows on the `🏷` line.
2. **Should an unclear `##` ask on the title?** *Default: yes.* The other choice is to file
   the note as an ordinary task without telling you.
3. **Should Bob ask about `##grill`?** *Default: yes*, until recipes give it a meaning.
4. **Should `#sase` stop working at once?** *Default: yes.*

## Recommended solution

**Build the six rules in `tags.rs`, with the two adapter fixes, as one bob-cli change.** `##`
or the `#` label says *whether* an agent runs. The first `#+name` says *where* the recipe
starts. Keeping those two questions apart is what makes both screenshots work.

It is done when both screenshots give exactly `#grill #plan`, a pasted heading starts
nothing, and changing a label after the handoff never starts a second agent.

## Not checked

- Live Keep, including the three phone-test points. No agent may use your account.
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
