# Using `##` to launch agents from Google Keep

> **Question.** What is the best way to replace `#sase` with `##` as the Google Keep
> launch trigger, typed or as a label, and is it a good idea?
>
> Researcher `cld`, 2026-12-24, for bead `bob-cli-15x`. Read at bob-cli `88ffba244`.
> Nobody touched live Keep. The proposed rules were run as a throwaway prototype built
> on Bob's real `tags.rs`, outside the repository.

## Verdict: build it, but not as a rename

`##` is a better trigger than `#sase`. It is two characters, it cannot be confused with
`#+sase`, and SASE gives it no meaning of its own. Now is also the cheapest time to
change it: `gkeep.sync` is still `off`, so no note depends on `#sase` yet.

**A plain rename would break your first screenshot in the worst way.** I renamed the tag
in the current parser and ran both screenshot notes through it:

| Note | Task | Recipe | Result |
| --- | --- | --- | --- |
| Screenshot 1, `#+sase #grill #plan ##` with four labels | The whole note, tags included | _empty_ | An agent starts **without** `#grill #plan` |
| The same text with no labels picked | – | – | Nothing starts: `Put ## and #+sase together` |
| Screenshot 2, `#+sase #grill #plan` with four labels | `foobar`, `- Some note..` | `#grill #plan` | Correct |

The first row is the one to worry about. You asked for a plan and would get an agent that
goes straight to work, and Bob never takes a launch back.

The change belongs in one file of bob-cli, `src/native/gkeep/tags.rs`, plus two small
checks in the Keep adapter. The `sase` and `sase-bob` repos need no code.

## What happens today

- **Tags must touch.** `#sase`, `#+name` and `#@machine` form a group only when nothing
  but whitespace is between them. Text before the group is the task, and text after it is
  the recipe. Macros between `#+sase` and `##` split the group.
- **Labels count anywhere, but they turn the split off.** When the typed tags are apart
  and all of them are also labels, `main_group` returns no group, so the whole note
  becomes the task. That is what happens to screenshot 1.
- **The label is not recognized.** Your chip is named `#`. `Tag::from_label` knows `sase`,
  `+name` and `@machine` only.
- **Macro labels are treated as categories.** `grill` and `plan` go on the task's
  `🏷 grill, plan` line, even when they are already in the recipe.
- **SASE is already fine with it.** Its own block analyzer resolves both macros in
  `#grill #plan ##` and reads `##` as plain text. `#sase` gives an `unknown_macro` warning.

The label in screenshot 2 was there at 12:13, before you typed `##` at 12:14, and Keep did
not turn the typed `##` into a link. So expect the label and the text to disagree often.

## Is it a good idea?

Yes, with three reservations.

1. **`##` is also a Markdown heading.** A note with pasted text such as `## Goals` and a
   `#+bob` must not start an agent.
2. **"Anywhere" undoes a rule from yesterday.** `decisions:keep-notes-launch-one-agent`
   rejected launching when both tags are anywhere, because a note *about* the tags would
   launch. This very task is such a note: "Use `##` instead of `#sase` …". Your note
   defines "anywhere" as *label or text*, which leaves room for a rule that is still safe.
3. **Notes become public.** A launched note's text and pictures go to the project's bead,
   and some bead repos are public. A two-character trigger makes that easier to do by
   accident.

## Recommended rules

**1. `##` counts as a label, or typed where it ends a line or touches another `#word`.**

| Typed | Counts? |
| --- | --- |
| `#+sase #grill #plan ##` | Yes, it ends the line |
| `#+sase ## Check the logs` | Yes, it touches `#+sase` |
| `##` alone on a line | Yes |
| `## Goals`, `## Goals ##` | No, that is a heading |
| `Use ## instead of the old tag` | No, that is prose |

**2. When it is unclear, ask.** A note with `#+name` and only a `##` that does not count
gets the existing title mark `⚠️ Put ## and #+bob together`. Nothing starts. The mark's
pattern already accepts `##`.

**3. The recipe is everything after `#+name`.** Each `##` that counts is taken out of it.
Headings in the recipe stay as typed.

**4. Macros work typed or as labels.**

- Macros right before `#+name` on its line also belong to the recipe, so
  `Fix the pager #plan #+sase ##` keeps its `#plan`.
- When all of Bob's tags are labels, a last line made only of macros is the recipe.
- A label that is typed nowhere in the note, such as `plan`, is added to the front of the
  recipe as `#plan`. This applies only to notes that launch an agent, and only to labels
  shaped like a macro name: lowercase, no spaces. All 116 macros installed here have that
  shape. `Work` and `to do` stay on the `🏷` line.
- Macros that Bob moves go **behind** a leading `+project`. SASE rejects `#plan +sase go`
  with `misplaced_project_override`. The prototype does not do this yet.

### What the prototype did

| Note | Labels | Result |
| --- | --- | --- |
| `foobar … #+sase #grill #plan ##` | four, or none | Recipe `#grill #plan` |
| `foobar … #+sase #grill #plan` | `#` `+sase` `grill` `plan` | Recipe `#grill #plan` |
| `foobar … #grill #plan` | all four | Recipe `#grill #plan` |
| `foobar #+sase` | all four | Recipe `#grill #plan` |
| `Fix the pager #plan #+sase ##` | none | Recipe `#plan` |
| `… #+sase #research_swarm(plan=true, grok=true):: Is this a good idea? ##` | `#` `+sase` | The recipe without its `##` |
| `Design` / `## Goals` / `Ship it` / `#+bob` | none, or `+bob` | Asks. The rename launched it when `+bob` was a label |
| `Use ## instead of the old tag` / `#+sase` | none | Asks |
| `## Fix the pager #+sase` | none | Asks |

I also ran Bob's 11 existing tag tests with the tag renamed. Six pass unchanged. Five fail,
each because of a rule above:

- `##` is also removed when a second tag group is repeated inside the recipe.
- `Explain ##` / `to people using #+bob` now launches. This is the remaining false alarm,
  and it is the price of "anywhere".
- An unused label `home` becomes `#home` in the recipe.
- `Tell ## to hurry` is now plain prose, with no hint.
- The "nothing is lost" property test assumes the recipe is the unbroken end of the note.
  It needs restating: every word is in the task, in the recipe, or is one of Bob's tags.

## Changes to your requirements

| You asked for | I recommend | Why |
| --- | --- | --- |
| `##` anywhere | Anywhere as a label. Typed, it must end a line or touch a `#word` | Headings and notes about `##` must not launch |
| All text after `#+<project>` is the block | The same, without Bob's own tags | Otherwise a stray `##` or `#@apollo` reaches the agent |
| _(not covered)_ | Macros right before `#+<project>` count too | Losing `#plan` starts the wrong kind of agent |
| Macros may or may not be labels | A macro that is **only** a label is added to the recipe | My reading of your note. See question 1 |
| `##` instead of `#sase` | Drop `#sase` completely, with no alias | Sync was never on, and two spellings need twice the tests |
| _(not covered)_ | `#@machine` still has to touch `#+name`, or be a label | It is rare, and the title already asks when it is wrong |

## Two risks in the Keep connection

Both come from making a label the trigger, and a unit test cannot settle either one.

**Adding labels may skip the two-minute wait.** Bob waits two minutes after the note's
`userEdited` time. I could not confirm that Keep moves that time when you add a label. If
it does not, you could add `#` and `+sase`, and a sync could launch the note before you
add `plan`. Fix: have the adapter also report Keep's `updated` time, and wait on the later
of the two. Bob's own title edits move `updated` as well, which does no harm.

**Removing the label may not cancel the launch.** gkeepapi 0.17.1 ignores the `deleted`
time on a note's label. In an offline test, a label marked as deleted was still listed.
Whether Google's server sends such rows is unknown. Fix: have the adapter skip labels
whose `deleted` time is later than 1970. It already patches gkeepapi in one other place.

**A phone test for you**, with the new build on athena, sync still off, and a private note:

1. Write the note without tags and leave it alone for three minutes. Then add the labels
   `#` and `+sase`, and run `bob gkeep sync -d -i REF` on athena at once. It should say
   `edited in the last 2 minutes`.
2. Remove the `#` label and run it again. It should say that the note has no `##`.

If step 1 fails even with `updated`, launch a label-triggered note only after two runs in a
row have seen the same labels. That costs about five more minutes.

## Alternatives

| Option | Verdict |
| --- | --- |
| **Rename only** | No. It launches screenshot 1 with an empty recipe |
| **Any `##` counts, and the recipe starts after `#+name`** | Simplest version of your request, and both screenshots work. But a pasted `## Goals` launches an agent |
| **Only the `#` label counts** | Safest, and headings cannot matter. But typing is faster, and you asked for both. A good fallback if typed `##` causes trouble |
| **No trigger: `#+name` plus a macro launches** | No. Bob does not know SASE's macros, so `#+dev #errands` would launch |
| **Keep `#sase` as an alias** | No. Nothing uses it |
| **The rules above** | **Recommended** |

## Recommended solution

One medium-sized change in bob-cli, committed as `feat(gkeep)!` because command output and
the JSON hints change.

1. **`src/native/gkeep/tags.rs`**: the four rules above. Keep `Tag::Sase` out of
   `main_group`, so only `#+name` and `#@machine` have to touch. When `##` is alone on its
   line, remove the whole line. Handle checklist items like lines, as today.
2. **`scripts/gkeep_adapter.py`**: report `updated`, and skip deleted labels. Cover both
   in `--self-test`.
3. **`sync.rs`**: wait on the later time, and change `#sase needs #+project` and
   `no #sase tag`.
4. **Tests**: both screenshots word for word, with and without labels; every row of the
   tables above; the five changed tests; and `gkeep_sync`, `gkeep_list`,
   `gkeep_pull_routes`, `gkeep_drill` and `gkeep_queue`, which all use `#sase`.
5. **Docs**: `docs/gkeep.md`, the phone guide, `docs/agents.md`, the configuration and
   JSON references, and the CLI help followed by `just docs-gen`. In the guide, end the
   example with `##`: typed last, it works like a send button.
6. **chezmoi**: the comment above `gkeep.sync` in Bob's config names `#sase #+project`.
7. **Decision record**: a new record that partly supersedes
   `decisions:keep-notes-launch-one-agent`, claims 1 and 2. Its other claims stand: one
   agent per note, only the `agents.writer` host, and receipts decide. The plan needs your
   approval for this, because it changes SASE memory.

**Rollout.** Install the new build on athena, apollo and the Mac before you set
`gkeep.sync: on`. An older `bob gkeep pull` does not know `##`. It would file the note as
an ordinary task and archive it before an agent gets it.

## Questions for you

1. **Should a macro that is only a label run?** *Default: yes.* Ignoring a `plan` label
   starts the wrong kind of agent. A stray label such as `home` only adds the word `#home`
   to the prompt.
2. **Should an unclear `##` ask on the title?** *Default: yes.* The cost is that an
   ordinary note with a heading and `#+bob` waits in Keep until you reword it or import it
   with `bob gkeep pull -i REF`. The other choice is to treat the note as ordinary without
   telling you.

## Not checked

- Live Keep. No agent may run Keep commands on your account.
- How often your notes contain a typed `##`. I could search only the titles of 237 vault
  tasks that link to Keep, not their notes.
- What Keep on Android suggests when you type `##`. Your screenshots look like the web app.

## Evidence

- Parser and rules: `src/native/gkeep/tags.rs` (`Tag::from_label`, `main_group`, `read`),
  `marks.rs` (`SHAPES`), `sync.rs` (`QUIET`, `standing`), `docs/gkeep.md` § Tags.
- Governing decisions: `decisions:keep-notes-launch-one-agent`,
  `decisions:task-owned-sase-blocks`, `decisions:machine-owns-agent-request`.
- Earlier work: `plan:202612/keep_notes_launch_agents.md` and
  `research:202612/keep_notes_launch_agents/keep_notes_launch_agents__final.md`.
- SASE: `analyze_sase_block` run on `#grill #plan ##` and ten other blocks; sase-bob
  `src/bob_sase/sase_block.py`, which passes the block's text to that analyzer.
- gkeepapi 0.17.1: `node.py` `NodeLabels._load`, `__init__.py` `_parseNodes`.
- Setting: `gkeep.sync: off` in `~/.config/bob/config.yml`, which matches chezmoi.
