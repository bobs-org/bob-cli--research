# Prose albums and snapshots: a short guide

> **Request:** Write a useful, concise guide that teaches any user how to use the recently
> added support for prose albums and prose snapshots, with great visuals.

A **prose album** holds the plan for a post. A **prose snapshot** keeps a version of it. In
between is the post itself, an ordinary prose note that only you write.

![Three cards in a row. The plan is a prose album, opened with gb. The writing is your prose note. The past is a prose snapshot, kept with gs. An arrow leads back from snapshots to the note: compare, then revise.](overview.png)

*Figure 1. Plan in the album, write in the note, keep versions as snapshots.*

You can use either one without the other. Both show on the card at the top of the note, in
Obsidian on a desktop. The keys below assume Vim normal mode. Without it, run **Open beats**
and **Snapshot this prose note** from the command palette.

## Part 1: Prose albums

### Read the card

![The card of a sample post with its Beats cabinet open and six numbered callouts, explained in the table below](prose_card.png)

*Figure 2. Everything the album knows about the post, in story order.*

| | Part | Meaning |
| --- | --- | --- |
| 1 | **Placed count** | How many beats the post already covers. Click it to open the Beats sheet. |
| 2 | **Section** | Matches a heading in your post. Click the name to jump there. |
| 3 | **Anchor** | A beat that earns its own passage. |
| 4 | **Fold** | A beat worth a sentence or three inside an anchor's passage. The text after the dash is its **cue**: the job it does there. |
| 5 | **Actions** | Place, keep for later, cut, or open the record. |
| 6 | **Parked** | Ideas that aren't in this draft. |

### Set it up once

1. **Make the post a prose note.** Skip this if it already is one.

   ```bash
   bob prose adopt bread_post -S "Three lessons from a year of bad loaves." -w
   ```

2. **Create an album** for its ideas.

   ```bash
   bob albums create blog bread_beats -n beat -s "Ideas that feed the bread post."
   ```

3. **Add a Section field.** Open the album note, press `=`, and add a Choices field named
   `Section` with one choice per heading in your post.
4. **Bind them.** Still in that editor, press `b`, pick the post, and press Enter.

![The Bind to a prose note panel. The note is What Bread Taught Me, sections come from Section, and Opening is matched by hand to the text before the first heading. It says 3 of 4 sections match a heading by name.](bind.png)

*Figure 3. Sections match headings by name. Set the rest by hand, such as the opening.*

Bob adds the status, role, host, cue, and order fields for you.

### Use it every day

**Capture ideas as seeds.** Only the title and status are needed. `claim` is a field this
sample album added for itself.

```text
Steam Is the Trick @bread_beats/
- status:: seed
- claim:: Crust is a steam problem, not a heat problem.
```

**Triage, write, and place.** Press `gb` in the post to open the Beats sheet. For each seed,
press `m` to pick its section, then `a` to make it an anchor or `h` to fold it into one. Then
type its cue. Once you've written the passage, press `p`.

![The Beats sheet just after a seed became an anchor in the Opening section. A box at the bottom asks for its one-line cue.](beats_sheet.png)

*Figure 4. Making a seed an anchor or a fold opens the cue box straight away.*

```mermaid
---
title: "Which key moves a beat?"
accTitle: "Beat status keys in the Beats sheet"
accDescr: "m then a or h turns a seed into a beat to write. p toggles Placed, l toggles Later, and x toggles Cut."
config:
  flowchart:
    rankSpacing: 60
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart LR
  SEED["`**Seed**<br/>just an idea`"]
  WRITE["`**To write**<br/>wanted in the post`"]
  PLACED["`**Placed**<br/>the post covers it`"]
  LATER["`**Later**<br/>for another post`"]
  CUT["`**Cut**<br/>dropped, still on file`"]
  SEED ==>|"m, then<br/>a or h"| WRITE
  WRITE <-->|"p"| PLACED
  WRITE <-->|"l"| LATER
  WRITE <-->|"x"| CUT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class SEED,WRITE focus
  class PLACED outcome
  class LATER,CUT muted
```

*Figure 5. Press the same key again to bring a beat back. `u` undoes your last change.*

Other keys worth knowing: `J`/`K` move a beat down or up, `c` edits its cue, `P` places an
anchor with its folds, Enter jumps to the section, and `?` lists them all.

## Part 2: Prose snapshots

### Keep a version

Press `gs` in the post, type a label if you like, and choose how to keep it.

![The Snapshot sheet for version 3, labelled ready for feedback. It shows 120 words, 15 more than version 2, and two buttons: Snapshot plus reading task, and Markdown only.](snapshot_sheet.png)

*Figure 6. The sheet shows the next version, how much changed, and where the task will go.*

| Choose | Key | Good for |
| --- | --- | --- |
| **Snapshot + reading task** | Enter | Proofreading. You also get a PDF to mark up and a task to read it. |
| **Markdown only** | Shift+Enter | A safety copy before a big cut or rewrite. |

The text is safe as soon as the sheet closes. The PDF follows, and it is printed from the
kept text, so you can go on typing.

### Look back

Open the **Snapshots** cabinet on the card, then click a version to read it.

![The Snapshots cabinet with two versions. Version 2, before the cut, is marked to read. Version 1, first rough draft, is marked md only and offers Create reading task.](snapshots_cabinet.png)

*Figure 7. "+15 words" is how far the post has moved since v2. "md only" means there is no PDF.*

Press Tab for **Changes since**, which compares that version with your post as it is now.

![Version 1 in the Changes since view. New words are bold and underlined, removed words are struck through, and the unchanged Feeding section is folded into one line.](changes_since.png)

*Figure 8. New words are underlined, removed words are struck through, and unchanged sections
fold away.*

`[` and `]` step to older and newer versions. **Copy Markdown** copies a version's text.

## Command line

`NOTE` is the note's file name, such as `bread_post`.

| To do this | Run |
| --- | --- |
| See the plan for a post | `bob prose cues NOTE` |
| See one section of it | `bob prose cues NOTE -s "the oven"` |
| Preview a snapshot | `bob prose snapshot NOTE` |
| Keep one and print it | `bob prose snapshot NOTE -l "before the cut" -w` |
| Keep the text only | `bob prose snapshot NOTE -m -w` |
| List the versions | `bob prose snapshots NOTE` |
| Compare the latest version with the post | `bob prose diff NOTE` |
| Compare two versions | `bob prose diff NOTE v1 v3` |
| Save an old version to a file | `bob prose snapshots NOTE --print v1 > old.md` |

Without `-w`, `bob prose snapshot` only previews.

## If something surprises you

| You see | Why, and what to do |
| --- | --- |
| A capture is refused for a missing field | `status` is required. Use the stored name: `to_write`, not `To write`. |
| `p` is refused on a seed | It has no role yet. Press `m`, then `a` or `h`. |
| "Needs a fix: … has no section" | You chose a role before a section. Press `m`. |
| Cutting an anchor opens another sheet | It still carries folds. Say what happens to them, and Bob saves it all together. |
| You wrote a passage but the count didn't move | Bob never guesses. Press `p` yourself. |
| A heading was renamed and a section no longer matches | Rename the section choice too, or rematch it with `b` in the album editor. |
| "Unchanged since v2" | The text is the same, so there is nothing new to keep. |
| "Reading copy failed" | The text is still kept. Click **Retry**, or run `bob prose snapshot NOTE -s v3 -w`. |
| You want to restore an old version | There is no restore button. Copy the old text and paste in what you need. |
| `gb` or `gs` does nothing | Those keys come from the vault's `obsidian_vimrc.md`. Use the command palette instead. If the commands are missing too, run `bob plugins sync`. |

Two more limits: a label can't be changed later, and Bob never deletes old snapshots.

## Practice safely

[`try_it.sh`](try_it.sh) builds this bread example in a throwaway vault, so you can try every
command above without touching your own notes.

---

**How this was checked (2026-12-14).** The commands ran against `bob` built from bob-cli
`2f5437d2`. The screenshots are real Obsidian running bob-plugins `22e43ec8` (Bob Ledger Tools
1.187.32) on that sample vault. Binding, triage, placing, undo, the refusals, and a failed print
with its retry were all tried there or from the command line. For every rule and option, see
bob-cli's `docs/records.md` ("Prose albums") and `docs/prose.md` ("Snapshots"), and
bob-plugins' `docs/beats-sheet.md` and `docs/prose-card.md`.
