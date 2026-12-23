# Let `>` turn a task into a note

> **Research query:** What is the best way to extend the `>` capture syntax so it can
> target other note types besides area and project notes (`bob.md#^move-to-all-types`), as a
> feature that is intuitive, reliable, and beautiful? Is the plan a good idea in general, or
> would a different approach be better? Clearly call out any justified adjustments to the
> requirements, and end with a recommended solution.

![Infographic titled "Where does the task go?": > @dev moves the task, because areas and projects keep tasks intact, while > @question/disk_life adds a bullet under the record's Notes. For records, notebooks and prose sections, an ordinary task has its title and notes copied and the original cancelled with a link to its new home, while a reading task links the reference once and stays open with its notes in place. A warning says to fix the parser first, because today Bob can save the transfer command as record text.](transfer_tasks_into_notes_infographic.png)

## Bottom line

**Build it, but don't put live tasks in other note types.** One rule covers
[every destination](#destinations):

> A note that holds tasks receives the task. Any other note receives a note, in the same
> place plain capture with that address would write one.

So `> @dev` still moves. `> @question/disk_life` adds a bullet to that record's `## Notes`.

Two things matter more than the new syntax:

1. **Your screenshot shows [a bug that writes wrong data](#what-the-screenshot-shows).**
   [Ship that fix first](#phase-1-guard), on its own.
2. **A reading task should be [linked, not cancelled](#why-reading-tasks-are-different).**
   This is my biggest change to the request, and the main thing
   [to confirm](#open-questions).

This is the consolidated design for bob-cli-152 (`bob.md#^move-to-all-types`), 23 December
2026. It merges four independent reports with new checks of my own; see
[evidence and limits](#evidence-and-limits).

## Is this a good idea?

**Yes.** The gesture is natural, since you typed it without being taught. The menu already
offers notebooks and albums after `>`, and Bob then refuses or misfiles them. The task
blocked on this one, `^better-ctrl-shift-m`, asks for the same thing in Obsidian: turn a task
into a bullet under an H2, creating the H2 if needed.

**Keep it small, though.** The live vault holds 27 merges into tasks and none into a section,
which is the closest thing that exists today. (One report counted two; both came from an
archived copy of an old report.)

## What the screenshot shows

The draft was `@dev+ref-athena-root-disk-failure-forecast > @question/how_much_longer…`.
Bob read it as "add a note to this record", so the note text became
`@dev+ref-athena-root-disk-failure-forecast >`. The panel said Ready. Pressing Capture would
have written that junk and left the task untouched. A source that doesn't exist previews
just as happily.

The cause is order: both parsers check for a record before they check for `>`.
[The record-parser-order diagram](#figure-record-parser-order) contrasts the path that lets
the draft through as note text with the proposed check that would refuse it and still accept
comparisons.

<div id="figure-record-parser-order">

```mermaid
---
title: "Why can a transfer into a record look Ready?"
accDescr: "The record parser treats the transfer as text. The proposed guard would recognize and refuse the transfer before record support ships, while preserving comparisons in record text."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  subgraph GUARD["Proposed guard · Transfer first"]
    P1{{"`**Transfer?**`"}}
    P2["`**Refuse transfer**<br/>Unsupported`"]
    P3["`**No write**<br/>Record intact`"]
    P4["`**Comparison**<br/>Rating > 5`"]
    P1 -.->|Yes| P2
    P2 -.-> P3
    P1 -.->|No| P4
  end
  subgraph NOW["Today"]
    N1["`**Record first**<br/>Transfer as text`"]
    N2["`**Ready**<br/>Even if task is missing`"]
    N3["`**Wrong text**<br/>Task untouched`"]
    N1 -->|Preview| N2
    N2 -->|If captured| N3
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class N1,P1 focus
  class N2,N3 risk
  class P2,P3,P4 outcome
  class P1,P2,P3,P4 proposed
  style NOW fill:none,stroke:#C0392B
  style GUARD fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_The proposed guard would refuse record transfers before they write anything while keeping comparisons such as `Rating > 5` as record text._

</div>

No report had tested swapping them, so I did. With `>` checked first:

- The full library suite passed (11,082 tests, 0 failures).
- `> @eat/hanoi_house`, `> @eat/`, `> @eat/^stem`, two sources, and a trailing field line
  were all refused instead of misfiled.
- `Rating > 5 @eat/`, `called Bob > 3 times @eat/hanoi_house`, and field values containing
  `>` still parsed as records.

The change was about 50 lines. I have reverted it.

## Changes to the request

| # | Change | Why |
| --- | --- | --- |
| 1 | The task **becomes a note**. It never becomes a checkbox in a record, notebook, or prose note. | `bob records check` and `bob notebooks check` treat any checkbox as an error, and lanes and review don't look there. |
| 2 | "Other note types" means **records, notebooks, and prose sections**. | Those are the places plain capture already writes notes, so there is nothing new to learn. |
| 3 | **Reading tasks stay open**; the note links the reference. | See [the next section](#why-reading-tasks-are-different). |
| 4 | `> @album/` **picks an existing record** and never creates one. | A `>` line can't carry the required fields, and task titles make poor permanent names. |
| 5 | Checkboxes in copied notes **become plain bullets**, and the preview says how many. | Needed by change 1. By a rough count, 36 of 691 open tasks (5%) have them. |
| 6 | `bob task merge` gets the same destinations. | The Obsidian follow-up can then call it instead of building a second engine. |

### Why reading tasks are different

Merging normally cancels the source, which is right when the note replaces the task. For a
reading task, reference sync turns `[-]` into `abandoned`. Bob would record that you gave up
on the reading, when all you did was link it.

Your own example settles it. At 13:28, 18 minutes after the screenshot, you marked that task
**Done**. Cancelling it would have recorded the wrong outcome. Leaving it open and adding the
link would have been correct both before and after you finished.

The costs are uneven too. If a reading stays open by mistake, you close it with one key. If it
is cancelled by mistake, you have to notice and undo it.

Apply this to **every** note destination, including today's `> @dev#section`, which cancels a
reading without mentioning it. One rule is easier to trust than two.
[The reading-status diagram](#figure-reading-status) sets the two outcomes side by side:
today's section merge ends with the reading marked abandoned, while the proposed link would
leave it open.

<div id="figure-reading-status">

```mermaid
---
title: "What happens to a reading sent to @dev#section?"
accDescr: "Today the task is cancelled and reference sync marks the reading abandoned. A proposed link would leave the reading open."
config:
  flowchart:
    rankSpacing: 26
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  subgraph PLAN["Proposed"]
    P1["`**Section merge**<br/>Reading task`"]
    P2["`**Link only**<br/>One reference bullet`"]
    P3["`**Task stays open**<br/>Notes stay on task`"]
    P1 -.-> P2
    P2 -.->|Status unchanged| P3
  end
  subgraph NOW["Today"]
    N1["`**Section merge**<br/>Reading task`"]
    N2["`**Task cancelled**<br/>Without warning`"]
    N3["`**Reference**<br/>Marked abandoned`"]
    N1 --> N2
    N2 -->|Reference sync| N3
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class N1,P1 focus
  class N2,N3 risk
  class P2,P3 outcome
  class P1,P2,P3 proposed
  style NOW fill:none,stroke:#C0392B
  style PLAN fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_Adding a reference link would keep the reading open and prevent sync from marking it abandoned._

</div>

## The design

### Destinations

| You type after `@dev+idea >` | Result |
| --- | --- |
| `@work` | **Move** (unchanged) |
| `@work+id`, `@work+id#drawer`, `@work#section` | **Merge** (unchanged, except readings into a section) |
| `@question/disk_life` | **Merge** into the record's `## Notes`, dated and signed as that album requires |
| `@question/disk_life#evidence` | **Merge** under that H2, created if missing |
| `@question/` | Pick an existing record |
| `@lab` | **Merge** as a top-level notebook note, stamped `[created::…]` |
| `@lab#ideas` | **Merge** under that notebook H2, created if missing |
| `@lab+note` | **Merge** beneath that note bullet |
| `@essay#drafts` | **Merge** under that prose heading |

Everything else refuses and names the fix:

| You type | Bob says |
| --- | --- |
| `> @question` | `question is an album; pick a record: @question/…` |
| `> @question/^new` | `> adds to an existing record; create it first, then merge` |
| `> @essay` | `a prose note holds no tasks; name a section: @essay#…` |
| A reference, daily, bank, root, mail, archive, track, or untyped note | The note's type and the nearest valid home |

### What gets written

An ordinary task merges as it does today: title and notes are copied, the original is
cancelled in place with a link to its new home, and running it again changes nothing. Tasks
that others depend on, recurring tasks, and tasks with open subtasks still refuse.

A reading task adds one link and changes nothing else:

```markdown
- *2026-12-23 13:10* — [[ref/chat/athena_root_disk_failure_forecast|How long until athena's root disk fails?]]
```

Its notes stay on the task, so they aren't duplicated. It has no cancel log to mark a repeat,
so Bob should look for a bullet in that section that already links the reference, and report
`unchanged`. [The repeat-merge diagram](#figure-repeat-merge) follows both kinds of task
through a repeat: an ordinary merge leaves a cancel log, while a reading needs that check for
an existing link.

<div id="figure-repeat-merge">

```mermaid
---
title: "How would Bob prevent duplicate notes?"
accDescr: "An ordinary merge leaves a cancellation log. For readings, Bob would instead look for the reference in the destination section before adding a link."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  TYPE{{"`**Reading task?**<br/>Managed reference link`"}}
  MERGE["`**Ordinary merge**<br/>Copy title and notes`"]
  CANCEL["`**Cancel original**<br/>Link to new home`"]
  READING["`**Reading stays open**<br/>No cancellation log`"]
  EXISTS{{"`**Already linked**<br/>**in this section?**`"}}
  SAME["`**Unchanged**<br/>No second bullet`"]
  ADD["`**Add one link**<br/>Leave notes on task`"]
  TYPE -.->|No| MERGE
  TYPE -.->|Yes| READING
  MERGE -.-> CANCEL
  READING -.-> EXISTS
  CANCEL -.->|"Retry finds<br/>the cancel log"| SAME
  EXISTS -.->|Yes| SAME
  EXISTS -.->|No| ADD
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class MERGE,CANCEL,READING focus
  class TYPE,EXISTS decision
  class SAME,ADD outcome
  class TYPE,MERGE,CANCEL,READING,EXISTS,SAME,ADD proposed
```

_Either the ordinary task’s cancel log or an existing reference link in the target section tells Bob to leave the note unchanged._

</div>

Checkbox conversion: `- [ ] x` and `- [x] x` become `- x`, and a dropped `- [-] x` becomes
`- ~~x~~`. Code blocks are untouched, and the cancelled original keeps its exact text.

### What you see

Each menu row names the outcome before you choose it:

```text
> @
  🏠 home          ↪ move
  📓 lab           ⤵ becomes a note
  ❓ Questions     pick a record ›
```

The preview reuses the purple merge card, with the album's emoji:

```text
⤵ Merge 1 task into 📓 Lab › Ideas                                    lab.md
   Try the noodle place             dev.md:8 · Ready → Cancelled · 2 notes copied
   ℹ 1 checkbox becomes a plain bullet

⤵ Link 1 reading in ❓ How much longer do you predict… › Notes        question/how_much….md
   How long until athena's root disk fails?         dev.md:56 · stays Ready
```

In the `>` slot, album rows must stop saying "New question", stop adding a trailing space, and
stop starting the field walk.

## Build plan

### Phase 1 guard

In bob-cli; small, ship first. Let `>` claim the line before notebooks and records, in
`draft.rs` (two places) and `editor_parse.rs`. Give record and album destinations specific
refusals. Also handle `\>` before the record check: today the backslash ends up in the
record, though the docs say it is dropped. Bump the grammar revision and mark the commit `!`,
because a draft that used to succeed now refuses.

### Phase 2 feature

In bob-cli.

- **Engine.** Extend the section container in `task_merge/containers.rs`, which accepts only
  areas and projects today. Reuse each note type's existing placement, heading-match, and
  stamping code. The retry check in `retirement.rs` must resolve headings the same way.
- **Readings.** `task_merge` knows nothing about readings today. Detect them by their managed
  link to the reference, as `ref_residence.rs` does, not by a `ref-` prefix. Report
  `outcome: "linked"` with the status unchanged.
- **Contract.** Parse mode stays `task_merge`. A bare record reports `kind: "section"`,
  `section: "Notes"`. Only a notebook's top level and `+note` need new kinds.
- **Menu, `bob task merge`, docs**, and a decision record stating
  [the rule above](#bottom-line).

### Phase 3 Mac polish

In bob-mac-capture: album emoji and notebook icon in place of the dashed circle, the "Link"
label, and record rows that select instead of starting field entry. Bob supplies all the
wording and statuses.

### Phase 4 optional shortcuts

Make album and notebook shortcuts such as `@1q` work after `>`. They don't today. If the
feature needs trimming, cut `@lab+note` first.

### Done when

- The screenshot draft previews as a link. Return adds one bullet to the record, the reading
  task's line is byte-identical, and a second run reports `unchanged`.
- The same draft with an ordinary task cancels it with a link to the record.
- `bob records check`, `bob notebooks check`, `bob prose check`, and `bob task reconcile` stay
  clean afterwards, including for a source with checkboxes.
- A missing record, missing source, or trailing text writes nothing.
- Every record text containing `>` [listed above](#what-the-screenshot-shows) still parses as
  a record.
- `scripts/dev/bench_capture` shows no budget regression. [cdx](#evidence-and-limits) saw the
  record picker slow down with album size (25 ms with 200 extra records, 130 ms with 1,000).
  Your largest album has 107.

## Open questions

| Question | Default |
| --- | --- |
| Should readings stay open when linked, including for today's `> @dev#section`? | **Yes** |
| Convert checkboxes, or refuse those tasks? | **Convert** |
| Allow reference or untyped notes later? `^better-ctrl-shift-m` says "another file", which may be broader than this. | **Not here**; decide in that task |
| Create a new record from a task in one step? | **Not now**; create the record, then merge |

## Until this ships

Plain capture already files the link. That reading is Done now, and when I checked, the
question record still had no link to it. This adds one:

```text
[[ref/chat/athena_root_disk_failure_forecast|How long until athena's root disk fails?]] @question/how_much_longer_do_you_predict_i_have_until_my_root_disk_on_athena_fails
```

To finish a reading and file its link together, put `!dev:ref-…` and a blank line above it. I
checked both forms with dry runs in a scratch vault.

## Where the reports disagreed

The short names are [the four source reports](#evidence-and-limits).

| Question | Positions | Decision |
| --- | --- | --- |
| What happens to the source? | cld, gem: cancel (cld warns about readings). cdx: cancel, with a confirmation for readings. grk: never cancel. | **Cancel ordinary tasks, keep readings open.** Nothing needs confirming if nothing is abandoned. |
| Does a bare record or notebook work? | cdx: require `#section`. grk: bare records only. cld, gem: yes. | **Yes.** Plain capture already puts `text @question/x` in Notes. cdx worried that old drafts would change meaning, but those only ever wrote junk. |
| Checkboxes in copied notes? | cdx: refuse. cld, gem: convert. | **Convert and say so.** Nothing is lost, because the original keeps them. |
| References as destinations? | gem: yes, with a section. Others: no. | **No.** Plain capture can't write there, and sync manages parts of those files. |
| New JSON kinds? | cld, gem: a kind per note type. cdx: keep `section`. | **Keep `section`** and add an optional `note_kind`. The Mac app places section previews by matching `kind == "section"`. |
| Hide notebooks and albums from the menu until the feature lands? | cld: yes. | **No.** It is throwaway work, and a clear refusal is enough. |

## Evidence and limits

**Checked for this report**, on bob `0.10.0+210.g0ad02d1` (grammar 58):

- The screenshot bug, with your real question album copied into a scratch vault.
- The parser swap, against the library tests only. I did not run the CLI integration tests.
- Task, checkbox, and merge counts, from read-only scans of the live vault. Merge counts cover
  current notes, not git history.
- The Mac app's decoding, by reading its source at `76b4b681`.

**Taken from the reports:** picker timings and `@1q` behaviour (cdx), completion rows after `>`
(cdx, cld, gem), and junk record files from `> @album/` on albums without required fields
(cld).

**Not tested by anyone:** the merge into a record itself, the Mac card with new destinations,
and speed on the live vault.

**Governing decisions:** `decisions:notebook-routes-write-notes`,
`decisions:record-section-bullets-select-record-h2s`,
`decisions:prose-notes-are-owned-prose`, `decisions:questions-file-before-done`,
`decisions:reference-parent-is-projected-eagerly`,
`decisions:capture-sigils-say-where-what-how`,
`decisions:capture-keystrokes-have-latency-budgets`,
`decisions:mac-capture-is-a-thin-client`,
`decisions:bob-cli-releases-ride-a-daily-train`.

**Source reports**, in this directory: `__cdx` (interaction detail, edge cases, timings),
`__cld` (behaviour matrix, refusals), `__grk` (the case for leaving the source open), `__gem`
(per-type writing rules, Mac detail).
