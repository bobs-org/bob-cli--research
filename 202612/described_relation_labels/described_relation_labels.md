# Relation labels that explain themselves

> **Research query:** Start requiring that all task relation labels have a description, and display those descriptions in any UX that shows relation labels (Obsidian and the capture panel, for example). What is the best way to implement this so that it is intuitive, reliable and beautiful? Is it a good idea in general, would a different approach be better, which adjustments to the requirements are justified, and what is the recommended solution?

![Infographic of the design proposal: 460 of 527 labelled links, or 87%, use a label that closes the source task; a sample label list shows a one-sentence meaning under implemented by and verified by, which both complete the task; a new reusable label requires one short sentence, an existing visible label warns if the sentence is missing but stays usable, and a one-off label skips the question; descriptions sync in the label journal while effects stay in config.yml](described_relation_labels_infographic.png)

## Bottom line

**Build it.** Give each reusable label one short sentence. Show that sentence under the label wherever Bryan picks one, and on hover wherever he reads one. Ask for it once, when a new label is created.

- **Storage:** [the label journal](#storage) bob already syncs through the vault (`.bob/relations/<host>.jsonl`), as one new event type.
- **Rule:** [a new label needs a description before its first use](#the-rule-in-bob). One-off labels (`||`) never do. Labels already in the vault get a warning and keep working.
- **Value:** [the display is worth more than the requirement](#display-before-requirement).
- **Work for Bryan:** approve 11 sentences, [drafted below](#the-sentences). [Four questions](#questions-for-bryan) each have a default.
- **Build:** one small epic, [in five steps](#recommended-solution), with the refusal of undescribed labels turned on only after the sentences are filled in.

All four researchers independently chose to build it and to store it in the journal. They split on naming, exemptions and timing; [those calls are settled here](#where-the-reports-disagreed).

## Is it a good idea?

Yes, mainly because these labels do things. Six of the ten visible labels close the task they are written on, and those six carry 460 of the 527 labelled links (87%). `implemented by`, `verified by` and `extended by` all complete it. `superseded by` and `duplicate of` both cancel it. The coloured badges show the effect, but nothing shows which label fits.

The need is current. The new `obsoleted by` label also cancels, and the advice on when to use it instead of `superseded by` exists only in `docs/task-relations.md` and a chezmoi comment. Neither is visible while choosing.

### Display before requirement

**The display is worth more than the requirement.** I traced when each label first appeared in the vault's Git history:

| Period | New labels | What they were |
| --- | ---: | --- |
| 20–29 October | 21 | Early experiments, including `true` and `son of` |
| 1 November – 23 December | 6 | One written by bob, one a one-off, and at most four that would have asked for a sentence |

That has two consequences:

- **The question will be rare:** at most once every two weeks at the recent rate. It costs little, and most of the daily benefit comes from showing the sentences.
- **Typo-catching is a weak argument.** Two reports leaned on it, and bob does accept `implmented by` silently. But no misspelled label ever reached the committed history. The real mistakes were half-typed or backwards wording: `duplicate` a minute before `duplicate of`, `supersedes` a minute before `superseded by`, and `implements`, which later needed a vault-wide reversal.

### Would I take a different approach?

Not a different one, but a smaller one. I would skip label pages, a new manager screen, description search and a separate dictionary file. I also considered closing the vocabulary, as task types do. That would end one-offs and naming a label in the moment, which Bryan does use: `idea for` was coined and then renamed three times within three minutes.

## Changes to the requirements

| # | Asked for | Changed to | Why |
| --- | --- | --- | --- |
| 1 | All labels need a description | New reusable labels need one; existing ones warn | Refusing old labels would turn missing prose into lost work. Album fields already follow this rule |
| 2 | — | One-off labels are exempt | They are never suggested again, and most already read as a remark (`picks out good hard-drive`) |
| 3 | Show it in any UX | Always visible when choosing, on hover when reading, never written into notes | A sentence beside each of 527 links would bury the tasks |
| 4 | — | The sentence says what the label *means*; bob's badges say what it *does* | Effects are set in `config.yml` and can change, which would make the prose wrong |
| 5 | — | One sentence per label, not a second one for the inverse | On the other task, the hover shows the stored direction first |
| 6 | — | `recurred from` and `recurred to` ship with fixed text | Bob writes them; Bryan never picks them |

## The design

![Three proposed screens: a label list with a meaning under each label, a one-question step for a new label, and an Obsidian hover that shows the stored direction and the meaning.](relation_card_mockup.png)

_Proposed screens with invented tasks. Source: `relation_card_mockup.html`. This is a sketch, not the running app._

### Choosing a label

Applies to the Mac relation card and the Obsidian label stage.

- Each row has two lines: label, inverse, link count and effect badges first, then the meaning, one step quieter.
- Rows are a fixed 48 points, the height the Record Card already uses for described choices. The Mac list area grows from 156 to about 240 points, which fits five rows.
- Obsidian currently stacks effects as extra lines. Move them onto the first line so both apps match.
- Search still matches names only. Matching the prose could put a closing label under Tab by surprise.
- Picking a familiar label takes exactly the keys it takes today.

### Naming a new label

Return on a new label opens one question in the same card: **What does it mean when one task “builds on” another?**

- **Return** saves the sentence and inserts the label. **⌃D** makes it a one-off instead, which is what that key already does here. **Esc** goes back with the draft intact.
- If the text is the start of an existing label, its inverse, or a near spelling, offer that label first: `Did you mean “duplicate of”? ⇥ use it`. Bob already gives inverse hints for labels with effects, and has a near-spelling helper for tags.
- Saving calls bob immediately, as hiding a label does. If the draft is then dropped, the label stays defined and unused, which is harmless.
- Bob tells the app when to ask, through a `needs_description` flag. The app does not work it out.

### Reading a label

Hovering a chip in an Obsidian note shows the link in its stored direction, then the meaning. Chips keep their size. Screen readers get the same text. Phones have no hover, so there the meaning appears only in the label stage.

### Everywhere else

| Place | Change |
| --- | --- |
| `bob relations` | Meaning on a dim second line; `N undescribed` in the header |
| Shell completion | Meaning after the count and effects |
| Mac preview line, “already linked” badge | Meaning on hover |
| Obsidian's Relation labels manager | Shows the meaning, flags missing ones, adds a Describe action |
| JSON for apps and agents | `description` on label rows; `label_description` where the row is about a task |

### The rule in bob

| Label being written | Result |
| --- | --- |
| Described, or `recurred from` / `recurred to` | Goes through |
| One-off (`\|\|`) | Goes through |
| Undescribed, but already used, hidden or in `config.yml` | Goes through; warns unless hidden |
| New and undescribed | Refused with code `relation_label_undescribed`, naming both ways forward |

This covers `bob capture` and `bob task relate`; the two apps ask instead of failing. It never blocks hand-edited lines, `bob task reconcile`, recurring tasks or meeting notes. Obsidian on a phone cannot call bob, so it lets the label through and flags it. [The missing-description diagram](#figure-missing-description) shows the branch by entry point, from a desktop prompt that would save at once to a phone flag or a command refusal.

<div id="figure-missing-description">

```mermaid
---
title: "Who would ask for a label description?"
accTitle: "Proposed handling of a new reusable label with no description"
accDescr: "The two commands would refuse it, the phone would let it through with a flag, and the desktop apps would offer a prompt. Saving there would outlast the draft."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 16
    wrappingWidth: 230
---
flowchart TD
  NEW["`**New reusable label**<br/>No description yet`"]
  PLACE{{"`**Where is it entered?**`"}}
  STOP["`**Refuse the write**<br/>Describe or use once`"]
  ASK["`**Ask in the card**<br/>What does it mean?`"]
  PASS["`**Allow the label**<br/>Flag missing text`"]
  ONCE["`**Use once**<br/>Skip the sentence`"]
  SAVE["`**Save immediately**<br/>Insert the label`"]
  BACK["`**Go back**<br/>Keep the draft`"]
  KEEP["`**Label stays defined**<br/>Still unused`"]
  NEW -.-> PLACE
  PLACE -.->|"bob capture or<br/>bob task relate"| STOP
  PLACE -.->|"Mac capture or<br/>desktop Obsidian"| ASK
  PLACE -.->|"Obsidian<br/>on a phone"| PASS
  ASK -.->|"Ctrl+D"| ONCE
  ASK -.->|"Return with text"| SAVE
  ASK -.->|"Esc"| BACK
  SAVE -.->|"If draft is discarded"| KEEP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class NEW,ASK,PASS,ONCE,SAVE,BACK,KEEP focus
  class PLACE decision
  class STOP risk
  class NEW,PLACE,STOP,ASK,PASS,ONCE,SAVE,BACK,KEEP proposed
```

_Under the proposal, desktop apps would ask, Obsidian on a phone would flag the label, and the two commands would refuse it._

</div>

### The describe command

```text
bob relations describe LABEL DESCRIPTION [-b DIR] [-f human|json]
```

One line of plain text, at most 140 characters, aiming for 100 (the album limits). Running it again replaces the sentence. Describing a label before its first use is allowed.

## The sentences

“It” is the task the label is written on. The other one is always “the other task”. Each sentence says how the label differs from its nearest neighbour and leaves out what bob does. I adjusted the reports' drafts after reading real links for eight of these labels.

| Label | Links | Proposed description |
| --- | ---: | --- |
| `implemented by` | 321 | The other task does everything it asked for. |
| `superseded by` | 76 | The other task replaces it: same goal, different approach. |
| `inspired by` | 53 | The idea came from the other task; neither one waits on the other. |
| `merged into` | 26 | A piece of a bigger effort; its notes now live in the other task. |
| `verified by` | 20 | Its work is built; the other task checks that it really works. |
| `extended by` | 9 | Its own work is done; the other task takes it further. |
| `duplicate of` | 8 | The same work written down twice; the other task is the one to keep. |
| `starts after` | 4 | Best begun once the other task ends; a reminder, not a blocker. |
| `notes from` | 2 | Its notes were taken during the other task, usually a meeting. |
| `idea for` | 1 | A suggestion the other task could use, with no promise to do it. |
| `obsoleted by` | 0 | The other task made it unnecessary, so nobody needs to do it. |
| `recurred from` (fixed) | 1 | The other task is its previous occurrence. |
| `recurred to` (fixed) | 0 | The other task is its next occurrence. |

Some older `superseded by` links really mean “made unnecessary”. Leave them; `obsoleted by` covers that case from now on.

## Storage

```json
{"v":1,"ts":"…","host":"athena","kind":"relation_label.describe","key":"builds on","name":"builds on","description":"It starts from the other task's result.","via":"bob-mac-capture"}
```

The journal already syncs, has bob as its only writer, and is already read by the Obsidian plugin. `config.yml` is the tempting alternative because effects live there, but it fails twice. An unknown key makes today's parsers skip the whole entry, so an un-upgraded machine would stop completing `implemented by` tasks. Neither app can write to it, either. [The older-versions diagram](#figure-older-versions) compares the two places: an older bob would skip a whole config entry, but only the new event in the proposed journal.

<div id="figure-older-versions">

```mermaid
---
title: "What would older versions of bob skip?"
accTitle: "The risk of adding label descriptions before every machine is upgraded"
accDescr: "In config.yml an unknown key would cost the label its effect. In the proposed journal an older version would skip the event and report a malformed line."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 32
    wrappingWidth: 245
---
flowchart TD
  WHERE{{"`**Where is the description?**`"}}
  CONFIG["`**Unknown key**<br/>Skip the entire label entry`"]
  JOURNAL["`**Unknown event**<br/>Skip only that event`"]
  LOST["`**implemented by**<br/>Stops completing tasks`"]
  WARN["`**Malformed line reported**<br/>Configured effects still work`"]
  WHERE -.->|"If added to config.yml"| CONFIG
  WHERE -.->|"Proposed journal event"| JOURNAL
  CONFIG -.->|"Effect lost"| LOST
  JOURNAL -.->|"Effect kept"| WARN
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class WHERE decision
  class CONFIG,LOST risk
  class JOURNAL,WARN focus
  class JOURNAL,WARN proposed
```

_The proposed journal preserves label effects on older machines, though they would report the new event as a malformed line._

</div>

Older builds skip the new event safely but report it as a malformed line. Upgrade every machine before writing the first one.

### The traps

I confirmed these traps in the current code. Each needs a test in `tests/fixtures/relation_labels/vectors.json`, which the plugins share.

1. **A described but unused label looks like an existing one.** Rename would refuse it as a target with `label_exists` (`relation_labels/rename.rs:476`, `reverse.rs:410`). Treat a visible label with no links as free.
2. **Rename must always clear the old label's sentence.** Move it to the new label, unless that one already has its own. Today the old label's state stays behind when the new one already has state. With descriptions that becomes the normal case, so the old name would return as a suggestion and be misreported as “reappeared” (`pref_journal/mod.rs`, `rename.rs:1171`).
3. **Keep descriptions apart from hidden state.** Otherwise describing a label blocks a rename from moving its hidden flag (`has_explicit_state`).
4. **A reversed rename must not carry the sentence,** because its direction is now wrong. The journal does not record reversal, so add an optional `reversed` field. Ask for new text if the target has none.
5. **Describing `obsoleted by` before its first use changes its row.** It stops being listed as a configured, unused label. Keep that mark and its effect badges.
6. **Rust and JavaScript list unused labels differently.** Rust lists any label in the journal; JavaScript lists only hidden ones. Both should list described labels too.

[The rename-description diagram](#figure-rename-description) shows the order of checks: with no sentence on the new name, an ordinary rename would transfer the old one and a reversal would ask afresh.

<div id="figure-rename-description">

```mermaid
---
title: "Which description survives a rename?"
accTitle: "Proposed rename rules for a label that already has a description"
accDescr: "The new name keeps its own text if present. Otherwise a reversal needs fresh text and an ordinary rename transfers the sentence. In every case clear the old name's description."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 20
    wrappingWidth: 240
---
flowchart TD
  START["`**Proposed rename**<br/>Old label has a description`"]
  HAS{{"`**New name already described?**`"}}
  FLIP{{"`**Direction reversed?**`"}}
  RETAIN["`**Keep**<br/>New name’s own text`"]
  FRESH["`**Ask**<br/>Get a new sentence`"]
  MOVE["`**Transfer**<br/>Use the old sentence`"]
  CLEAR["`**In every case**<br/>Clear the old name’s text`"]
  START -.-> HAS
  HAS -.->|Yes| RETAIN
  HAS -.->|No| FLIP
  FLIP -.->|Yes| FRESH
  FLIP -.->|No| MOVE
  RETAIN -.-> CLEAR
  FRESH -.-> CLEAR
  MOVE -.-> CLEAR
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class START,CLEAR focus
  class HAS,FLIP decision
  class RETAIN,FRESH,MOVE outcome
  class START,HAS,FLIP,RETAIN,FRESH,MOVE,CLEAR proposed
```

_The proposed rename always clears the old name’s text and transfers it only if the direction stays the same and the destination lacks text._

</div>

## Recommended solution

Build it as one small epic, in this order:

1. **bob-cli, additive only.** The event, `bob relations describe`, descriptions in `list`, completion and JSON, the [rename fixes](#the-traps), and shared test vectors.
2. **Both apps, side by side.** [Two-line rows](#choosing-a-label), [hover text](#reading-a-label), [the naming question](#naming-a-new-label) and [the manager action](#everywhere-else). An older bob that sends no descriptions leaves one-line rows, as today.
3. **Fill in the sentences.** Upgrade every machine, then write the [11 approved descriptions](#the-sentences).
4. **Turn on [the refusal](#the-rule-in-bob)** in `bob capture` and `bob task relate`. This is the only breaking change, so its commit carries `!`.
5. **Record it.** Amend RV1, add the rule to `docs/task-relations.md`, and add a decision record and glossary update through `/sase_memory_write`.

Stopping after step 3 would deliver most of the value. I would still ship step 4: it is the only part that makes the description *required* for agents and typed drafts. If the question mostly gets dodged or filled with junk after a month, turn the refusal into a warning.

## Questions for Bryan

| Question | Default if unanswered |
| --- | --- |
| Are the 11 sentences right? `verified by` and `extended by` are the least certain | Use them as drafted; each can be replaced with one command |
| Refuse a new undescribed label, or only warn? | Refuse, with `\|\|` as the way past |
| Is “it / the other task” the right voice? | Yes. “This task” reads wrongly from the other end |
| Should task types get the same treatment? | Not here. `^theme-descs` already tracks it. Types are defined in `config.yml`, so their sentences belong there; reuse the two-line row |

## Where the reports disagreed

| Question | Positions | My call |
| --- | --- | --- |
| Field name | `description` (cld, gem), `definition` (cdx), `meaning` (grk) | **`description`.** The docs' ban on the word (rule RV1) predates its use for this exact purpose on record and tag rows, which the Mac app already reads. Amend RV1 |
| One-off labels | Exempt (cld, gem, grk), required (cdx) | **Exempt.** ⌃D is also what stops people typing junk to get past the question |
| Existing undescribed labels | Warn (cld, gem, grk), refuse (cdx) | **Warn.** Once [the 11](#the-sentences) are filled in, only hidden and hand-typed labels are affected |
| Unhiding an undescribed label | Refuse (gem) | **Allow and flag.** ⌃D uses unhide as its undo, so refusing would break undo |
| When to save | At once (cdx, cld, gem), after capture (grk) | **At once.** Waiting would need new draft syntax to carry the sentence |
| Skip key that leaves a label undescribed | ⌃M (grk) | **No.** ⌃D is already the way out |
| Meaning on every row, or only the selected one | Every row (cld, gem, grk), selected (cdx) | **Every row.** Telling neighbours apart means seeing both |
| Key for editing a sentence in the card | ⌃⇧D (gem) | **Leave out for now.** One slip of Shift hides the label. Edit from the manager or command line |

## What was and was not checked

- **Checked directly:** the live label catalog, journals and config; Git history of LINKS lines since 1 October; real tasks behind eight labels; dry runs of mistyped, partial and inverse labels; and the code behind [each trap](#the-traps). No vault file was changed.
- **History has a blind spot.** Labels typed and corrected before a vault commit do not appear, so the mistake count is a minimum.
- **Speed:** a label lookup takes about 20 ms on athena, and the sentences add under 1 KB. The Mac still needs before-and-after measurements, as `decisions:capture-keystrokes-have-latency-budgets` requires.
- **Not tested:** the design in either running app, VoiceOver, or phone behaviour, which I read from the plugin's desktop-only check.
- **Athena's applied config does not list `obsoleted by` yet;** chezmoi does.

### Governing decisions

`decisions:relation-label-prefs-live-in-per-host-journal` (gains an event), `decisions:relation-label-hide-is-suggestions-only`, `decisions:relation-label-rename-rewrites-history`, `decisions:relation-card-tab-accepts-ctrl-d-hides`, `decisions:relation-equals-alias-and-flips`, `decisions:album-choices-carry-descriptions`, `decisions:album-fields-carry-descriptions`, `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:pomodoro-names-are-configured-types` (the closed-vocabulary alternative) and `decisions:bob-cli-releases-ride-a-daily-train`.

### Source reports

All four are in this folder: [cdx](described_relation_labels__cdx.md) has the fullest file-by-file handoff, [cld](described_relation_labels__cld.md) the closest match to this design, [grk](described_relation_labels__grk.md) the journal and command detail, and [gem](described_relation_labels__gem.md) the storage comparison and per-screen notes. Where they differ from this report, this report wins.

_Consolidated report · 23 December 2026 · bead `bob-cli-15m` · bob-cli `ada0801c9`, bob-plugins `99a81b61`, bob-mac-capture `a9e58662`, chezmoi `c8173f12`_
