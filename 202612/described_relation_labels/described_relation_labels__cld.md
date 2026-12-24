# Relation labels that say what they mean

_Researcher `cld` · 2026-12-23 · bob-cli `ada0801c9`, bob-plugins `99a81b61`,
bob-mac-capture `a9e58662`, chezmoi `c8173f12`, vault `695ba60ce` · bead `bob-cli-15m`_

> **Research query:** What is the best way to start requiring a description on every task
> relation label, and to show those descriptions wherever relation labels appear
> (Obsidian and the capture panel, for example)? Is it a good idea, which requirements
> should change, and what is the recommended solution?

## Summary

**Build it, but narrow what "all" and "any" mean.**

- **It is worth doing because labels act.** Six of the eight labels Bryan really uses
  close the task they are written on. They account for 460 of the 527 labelled links
  (87%). Picking the wrong one cancels or completes the wrong way, and nothing at the
  point of choice explains the difference.
- **Require a description when a label is born.** A new *reusable* label needs one
  sentence before it can be used. A one-off label (`||`) never does. Labels already in
  the vault are flagged, never broken.
- **Store the sentence in the label journal bob already keeps**
  (`.bob/relations/<host>.jsonl`), not in `config.yml`. Adding a `description:` key to the
  config today would make bob and the Obsidian plugin drop the whole label, including its
  cancel or complete effect.
- **Show it in two ways.** Menus always show it, as a second line under the label. Chips
  in notes show it on hover. It is never written into the LINKS lines.
- **There is a bonus.** The same check catches typos. Today `|"implmented by"` is
  accepted without a word, and the task silently does not complete.

Only 11 sentences are needed to cover every visible label. [Drafts are below](#the-sentences).

## Is this a good idea?

Yes. The case for it is stronger than "nice documentation", and the case against it is
mostly about size.

### Why it is worth it

**The labels are few, similar and consequential.** I read the live catalog
(`bob relations list -a -f json`):

| Label | Links | What committing it does to the task |
| --- | ---: | --- |
| `implemented by` | 321 | completes it, moves dependents |
| `superseded by` | 76 | cancels it, moves dependents |
| `inspired by` | 53 | nothing |
| `merged into` | 26 | merges it into the other task, then cancels it |
| `verified by` | 20 | completes it, moves dependents |
| `extended by` | 9 | completes it, moves dependents |
| `duplicate of` | 8 | cancels it, moves dependents |
| `starts after` | 4 | offers it later |
| `notes from`, `idea for` | 3 | nothing |
| 7 others: 6 hidden, 1 bob-owned | 7 | nothing |

The first eight labels cover 98% of labelled links. Three of them complete the task and
three cancel it, and `obsoleted by` now makes a fourth that cancels. Names alone do not
separate `superseded by`, `duplicate of`, `merged into` and `obsoleted by`.

**The need showed up today.** Commit `52637604c` added `obsoleted by`. Its author had to
explain when to use it instead of `superseded by`, and the only places to write that were
`docs/task-relations.md` ("Choosing a label") and a YAML comment in chezmoi. Neither is
visible when choosing. This task's own vault entry depends on that one.

**Typos are silent and costly.** I dry-ran a task with `|"implmented by"`. Bob returned
`ok: true`, no warnings, and a plain link. The real label would have completed the task.
The Mac card shows a small `new` badge; typed text and the command line show nothing. A
rule that new labels need a sentence stops this mistake.

**Agents choose labels too**, through `bob task relate -l` and `bob capture`. A definition
in the JSON gives them something better than a name to go on.

**Others do this.** The web's own registry of link relations requires a name, a
description and a reference for each entry, and says the description should be stated in
terms of the relationship between the two ends
([RFC 8288 §2.1.1.1](https://www.rfc-editor.org/rfc/rfc8288#section-2.1.1.1)). It also
has an escape hatch for types nobody wants to register
([§2.1.2](https://www.rfc-editor.org/rfc/rfc8288#section-2.1.2)). That is the same split
I recommend. Wikidata's
[`replaced by`](https://www.wikidata.org/wiki/Property:P1366) even names its nearest
neighbour: use "followed by" if the item is not replaced. Jira, by contrast, calls the two
link names "descriptions" and
[asks for nothing that says what the link means](https://confluence.atlassian.com/adminjiraserver105/configuring-issue-linking-1561364628.html).

### Where I would push back

- **The vocabulary is small and stable.** Ten labels are visible. Bryan will know them by
  heart in a week, so the lasting value is in the rare labels, new labels, typo-catching
  and agents. Keep the build small: no label pages, no registry note, no new card.
- **"All labels" would punish the wrong ones.** Four of the six hidden labels are remarks
  about a single link, such as `picks out good hard-drive` and
  `Verify by setting theme to WRITE`. They already *are* descriptions. Asking for a
  description of one is noise.
- **"Any UX" would clutter notes.** A sentence beside each of 527 links would bury the
  tasks. The chip contract also says chips never change line height.
- **A hard rule can break capture.** Refusing old labels, or refusing hand-edited LINKS
  lines, would turn missing prose into lost work.

## Changes to the requirements

Each one is a deliberate change to what the task asked for.

| # | Asked for | Changed to | Why |
| --- | --- | --- | --- |
| **A1** | All labels must have a description | New *reusable* labels must. Existing ones warn until filled in | Same rule as album choices and fields (`decisions:album-choices-carry-descriptions`, `decisions:album-fields-carry-descriptions`) |
| **A2** | (not mentioned) | One-off labels (`\|\|`, ⌃D) are exempt | They are never suggested again, and most already read as a remark |
| **A3** | Show in any UX | Always visible where you *choose* a label; on hover where you *read* one; never stored in Markdown | Keeps notes readable and LINKS lines plain English |
| **A4** | (not mentioned) | The sentence says what the label *means*. Bob adds what it *does* | Effects come from `config.yml` and can change. Typed prose would go stale and lie |
| **A5** | (not mentioned) | The sentence must read correctly from both ends | The same label shows on both tasks, as `superseded by` on one and `supersedes` on the other |
| **A6** | (not mentioned) | A likely typo is offered the real label first | Cheapest moment to catch it |
| **A7** | "Description" | JSON key `description`; the UI asks what the label *means* | RV1 in the docs bans "description" for label text. Albums have since made it the standard key for this exact idea, so RV1 needs a one-line amendment |

## Where the sentence should live

**In the relation-label journal, as one new event.**

```json
{"v":1,"ts":"…","host":"athena","kind":"relation_label.describe","key":"builds on","name":"builds on","description":"Starts from the other task's result.","via":"bob-mac-capture"}
```

It already syncs through Git, has bob as its only writer, is read by both bob and the
Obsidian plugin, and follows renames. It works for any label, configured or not, from any
client.

Alternatives I rejected:

| Option | Why not |
| --- | --- |
| `description:` on the `config.yml` entry | **Unsafe with today's parsers.** Rust (`config/relations.rs`, "unknown mapping key") and JavaScript (`022-relations-close-labels.js`, `unknown key`) both skip the entire entry. On any machine not yet upgraded, `implemented by` would stop completing tasks. The file is also chezmoi-managed, so the Mac and Obsidian cannot write to it, and three visible labels are not in it at all |
| A separate `descriptions:` map in config | Parsers ignore it safely, but it drifts on rename and clients still cannot write it |
| Both, with one winning | Two homes and a precedence rule for 11 sentences |
| Close the vocabulary, like `types:` | Covers 98% of links, but ends ad-hoc labels and one-offs |
| A note or album per label | Heavy for ten labels |
| Inside each LINKS entry | Repeats one sentence hundreds of times and changes the line grammar |

The cost: config holds what a label does and the journal holds what it means. To keep them
together, `bob relations list` warns when a configured label has no description. A missing
sentence never switches off an effect.

### Four traps for the implementer

1. **Keep descriptions out of the hide state.** `has_explicit_state` decides whether a
   rename moves the hidden flag. If a description counted as state, describing the target
   label would block that move. Fold descriptions into their own map.
2. **A reversed rename must not carry the sentence.** `rename -r` flips who the subject
   is, so the old text becomes wrong. The rename event does not record that it was
   reversed. Require a new sentence when the target has none, and write it as a second
   event in the same commit.
3. **List described labels that have no links yet.** Rust already lists every journal
   name; the JavaScript mirror lists only hidden ones. Pin both with the shared vectors.
4. **Upgrade every host before writing the first event.** Older builds skip an unknown
   event safely, but report it as a malformed journal line. Eleven events mean eight
   warnings and a summary on each read.

## The rule

| Label being written | Result |
| --- | --- |
| Has a description, or is bob's own `recurred from` / `recurred to` | Goes through |
| One-off (`\|\|`) | Goes through, no question |
| Already used in the vault but has no description | Goes through, with a warning unless it is hidden |
| New, and no description | Refused, with the two ways forward |

- **It covers labels a person or agent types:** `bob capture`, `bob task relate`, the Mac
  card and the Obsidian stage.
- **It never blocks** hand-edited LINKS lines, `bob task reconcile`, recurring-task links
  or Highlights imports. Those are only flagged. This matches how Pomodoro names already
  work (`decisions:pomodoro-names-are-configured-types`).
- **Refusing is safe in the panel** because the draft stays put and Return opens the
  question instead of failing.
- **It is cheap.** Bob reads the small journal first and scans the vault only for a label
  with no description. After the first 11 are filled in, that is almost never.

Command-line refusal, code `relation_label_undescribed`:

```text
“builds on” is a new relation label. Say what it means, then try again:
  bob relations describe "builds on" "Starts from the other task's result."
Or write ||"builds on" for wording you won't reuse.
```

With a close match, the first line becomes `Did you mean “implemented by”?`

### The new command

```text
bob relations describe LABEL DESCRIPTION [-b DIR] [-f human|json]
```

One plain-text line, at most 140 characters (the album limit). Aim for 100. It refuses
blank text, line breaks, and text that only repeats the label. Running it again replaces
the sentence and prints how to undo. Describing a label nobody has used yet is allowed:
that is how you define one ahead of time.

Albums only warn past 140. Here the limit is firm, so the text should fit two lines
without being cut off.

## The design

One layout everywhere: **label first, meaning under it, one step quieter.** Effects stay
as the coloured badges bob already draws.

### Mac capture panel: the relation card

```text
╭─ 🪢 Relation ─────────────────────────────── ~ flips   ◌ 6 hidden ⌃H ─╮
│  Add new cabinet ───( superseded by )──▶ Rework cabinet defaults      │
│ ┌───────────────────────────────────────────────────────────────────┐ │
│ │ Search or name a relation                                         │ │
│ └───────────────────────────────────────────────────────────────────┘ │
│   implemented by  ⇄ implements       321 links  ✓ completes  ↳ moves  │
│   The other task does everything it asked for or proposed.            │
│                                                                       │
│ ▌ superseded by  ⇄ supersedes         76 links  ⊘ cancels  ↳ moves  ⇥ │
│ ▌ The other task replaces it: same goal, different plan.              │
│                                                                       │
│   obsoleted by  ⇄ obsoletes             unused  ⊘ cancels             │
│   The other task made it unnecessary, so nobody needs to do it.       │
│                                                                       │
│  ↩ inserts |"superseded by"   ⌃D hide   ⌃R rename   esc back          │
╰───────────────────────────────────────────────────────────────────────╯
```

- Rows become two lines at one fixed height, so nothing jumps while moving. The Record
  Card's choice list already does this at 48 pt with five rows showing
  (`RecordCardChoiceWell`). Copy its style.
- The list area is capped at 156 pt now. Five two-line rows need roughly 230–240 pt, so
  the card grows by about 80 pt. This is the one real layout change.
- With an older bob that sends no descriptions, rows stay one line, as today.
- The Mac model already decodes `description` on completion rows.

### Naming a new label

Return on a new label opens a second field in the same card:

```text
│ │ builds on                                                    new  │ │
│                                                                       │
│  What does it mean when one task “builds on” another?                 │
│ ┌───────────────────────────────────────────────────────────────────┐ │
│ │ Starts from the other task's result.▏                             │ │
│ └───────────────────────────────────────────────────────────────────┘ │
│  ↩ save and use    ⌃D one-off instead    esc back                     │
```

- **Two Returns for a label you will keep, ⌃D for one you won't.** ⌃D already means
  one-off here, so there is no new key.
- **The label list stays visible below**, because the hard part is saying how this one
  differs from the others.
- **A likely typo** replaces the question with `Close to “implemented by” · ⇥ use it`.
- **Saving calls `bob relations describe` straight away**, as ⌃D hide does today. If the
  draft is then abandoned, the label stays defined with no links. That is harmless, and
  simpler than new draft syntax. If bob is busy, the card stays open and Return retries.
- **An undescribed older label** shows a quiet `＋ Say what this means` on its second
  line, which opens the same field.

### Obsidian

**The label stage** (Task Card `l`) gets the same two lines and the same question. Today
its effects are extra text lines under each label. Move them to badges on the first line,
so rows stay at two lines and both apps look alike.

**Chips in notes** do not change shape. Hovering the label shows:

```text
Add new cabinet — superseded by → Rework cabinet defaults
The other task replaces it: same goal, different plan.
⊘ cancels · moves dependents
```

The first line is always the stored direction, even on the other task, where the chip
reads `supersedes`. That is what makes "it" and "the other task" clear from both ends. The
label has no hover text of its own today; it shows the row's generic "Related tasks"
tooltip. Keyboard users get the same text
in the label stage.

On mobile the plugin cannot call bob. Let a new label through there and flag it for later.

### Everywhere else

| Place | Change |
| --- | --- |
| `bob relations list` | Meaning on a dim second line; header adds `· N undescribed` |
| `bob relations list -f json`, `capture-complete` label rows | Add `description` when present |
| zsh completion | Add the meaning after the link count and effects |
| Mac preview line (`🪢 … · superseded by`) | Meaning on hover and for VoiceOver |
| `capture-parse` | No change. It runs on every keystroke |
| Stored LINKS / LINKED FROM lines | Never |
| Label search | Still matches names only. A meaning match on Tab could insert a closing label by surprise |

## The sentences

**Writing rule.** "It" is the task the label is written on. Call the other one "the other
task". Never write "this task" or "here", because the sentence appears on both. Say how the
label differs from its nearest neighbour. Leave out what bob does.

Drafts for Bryan to edit, based on how each label is used now:

| Label | Meaning |
| --- | --- |
| `implemented by` | The other task does everything it asked for or proposed. |
| `verified by` | The other task tests it or proves that it works. |
| `extended by` | Its own work is done; the other task takes it further. |
| `superseded by` | The other task replaces it: same goal, different plan. |
| `obsoleted by` | The other task made it unnecessary, so nobody needs to do it. |
| `duplicate of` | The same work written down twice; the other task is the one to keep. |
| `merged into` | Two parts of one effort; its notes now live in the other task. |
| `starts after` | Best begun once the other task ends; a reminder, not a blocker. |
| `inspired by` | The idea came from the other task or reading; neither depends on the other. |
| `notes from` | Its notes were taken during the other task, usually a meeting. |
| `idea for` | A suggestion the other task could use, with no promise to do so. |
| `recurred from` (ships with bob) | The previous occurrence of the same repeating task. |

## Risks

| Risk | Answer |
| --- | --- |
| The question slows capture | It appears only for a new label. There are 18 names in total so far, counting `obsoleted by` |
| People type junk to get past it | ⌃D is quicker than junk. If junk still shows up, turn the refusal into a warning |
| Descriptions slow the menu | The label lookup takes about 18 ms on athena and returns 4 KB. The text adds under 1 KB. Mac timing still has to be measured, as `decisions:capture-keystrokes-have-latency-budgets` requires |
| Two hosts describe one label at once | Last write wins, like hides. Both versions stay in the journal |
| The refusal arrives before the apps can answer it | Ship it last |

## Recommended solution

Build it as one small epic, in this order:

1. **bob-cli foundation.** The `describe` event and command, descriptions in `list`,
   `capture-complete` and zsh, the rename rules, and shared test vectors. Purely additive.
2. **Fill in the 11 sentences.** Bryan approves the text. Upgrade bob and the plugins on
   every host first, then run `bob relations describe` 11 times.
3. **Mac card** and **Obsidian stage and chips**, side by side. Two-line rows, hover text
   and the naming question.
4. **Turn on the refusal** in `bob capture`, `bob task relate` and both apps. This is the
   only contract break, so it carries the `!`.
5. **Records.** Amend RV1 and add a section to `docs/task-relations.md`. Replace its
   "Choosing a label" advice with a pointer to `bob relations`. Add one decision record
   and update the Task Relation glossary entry through `/sase_memory_write`.

**Steps 1–3 stand on their own.** If the refusal feels like too much, stop there: every
visible label will have a meaning, and undescribed ones will be flagged. I would still
ship step 4, because it is the only part that meets "start requiring" and the only part
that stops typos.

**Leave out for now:** editing the meaning from inside ⌃R, searching meanings, adding them
to the agent request snapshot, and descriptions for task types (`^theme-descs`, already a
separate P3 task).

### Decisions for Bryan

1. **Refuse or only warn on a new undescribed label?** I recommend refusing, with ⌃D or
   `||` as the way past.
2. **Are the 11 sentences right?** The wording is most of the value. `extended by` and
   `verified by` are the two I am least sure of.
3. **Is "it / the other task" the right voice?** It reads correctly from both ends. "This
   task" is friendlier but wrong half the time.

## What I checked, and what I did not

**Checked directly:** the live label catalog and journals; a sample of real links for each
label; both config parsers; the journal readers in Rust and JavaScript; the Mac card and
Record Card views; the Obsidian stage and chip code; and dry runs of mistyped and new
labels. Nothing in the vault was changed.

**Not checked:**

- I did not render any design. The mockups and height figures come from reading code.
- Timing is from athena only, over seven runs of one lookup.
- Mobile behaviour is inferred from the plugin's desktop-only write check.
- The live config on athena did not yet include `obsoleted by`; chezmoi does.

**Governing decisions:** `decisions:album-choices-carry-descriptions`,
`decisions:album-fields-carry-descriptions`,
`decisions:relation-label-hide-is-suggestions-only`,
`decisions:relation-label-prefs-live-in-per-host-journal` (gains an event kind),
`decisions:relation-label-rename-rewrites-history`,
`decisions:relation-card-tab-accepts-ctrl-d-hides`,
`decisions:relation-equals-alias-and-flips`,
`decisions:mac-capture-is-a-thin-client`,
`decisions:capture-keystrokes-have-latency-budgets` and
`decisions:pomodoro-names-are-configured-types`.

**Prior research:**
`research:202612/described_album_choices/described_album_choices.md` and
`research:202610/relation_card_label_vocabulary/relation_card_label_vocabulary.md`.
