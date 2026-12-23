# Let `>` send a task to any note Bob can capture into

> **Question.** Bob task `bob.md#^move-to-all-types` (bead `bob-cli-152`): "Add support to
> `>` capture syntax for specifying other note types besides just area/project notes!"
> What is the best way to do this, is it a good idea, and what should change in the
> request?

## Bottom line

**Build it, but don't move tasks into those notes. Turn them into notes there.**

One rule covers every destination: **a task goes where tasks live; anywhere else it
becomes a note.** Areas and projects hold tasks, so `> @dev` still moves. Notebooks,
records, and prose sections hold notes, so `>` merges the task in as a note and cancels
the original with a link. That is what `> @dev#section` already does today.

**Fix a bug first.** The screenshot is not only a missing feature. `> @album/record` is
misread as "add a note to this record", and Return reports success while it:

- writes the literal text `@dev+… >` into the record, and
- leaves the task open where it was.

On an album with no required fields, `> @album/` is worse. It creates a new record *file*
titled `@dev+noodle >`. This guard is small and should ship alone, before the feature.

I found no such leftovers in the live vault, so nothing needs repair.

## What happens today

I ran each form with bob `0.10.0+210.g0ad02d1` (this checkout's HEAD) against a throwaway
vault with one note of each type. "Offered" means `capture-complete` lists it after `> @`.

| Destination after `@dev+noodle >` | Offered? | Result today |
| --- | --- | --- |
| `@proj` (area, project, inbox) | yes | Moves |
| `@dev#future-work` | yes | Merges into the section |
| `@nb`, `@nb#ideas`, `@nb+existing` (notebook) | **yes** | Refused: `notebook_holds_no_tasks` |
| `@eat/hanoi_house` (record) | **yes** | **Reports success, files junk, task stays open** |
| `@eat/` (album, no required fields) | **yes** | **Reports success, creates a junk record file** |
| `@eat/` (album with required fields) | **yes** | Refused for the missing fields. Filling them in should create the junk record |
| `@eat` (bare album) | no | Refused, and teaches `@eat/` |
| `@essay`, `@essay#drafts` (prose) | no | Refused: "not an area or project note" |
| Reference, daily, bank, root, untyped notes | no | Refused with the same generic message |

Two conclusions:

1. **The menu already promises this feature.** It lists notebooks and albums after `>`,
   then the parser refuses or misfiles them.
2. **The misfiling breaks an existing promise.** `docs/capture.md` says that once `>` is
   claimed, a bad right-hand side "never becomes note text".

### Why it misfiles

Both parsers ask "is this a record item?" before "is this a transfer?":

- strict: `parse_capture_item_members_inner` (and the legacy loop near line 1438) in `src/native/capture_language/draft.rs`
- editor: `parse_editor_item_top_core` in `src/native/capture_language/editor_parse.rs`

The comment there gives the reason: a record *field value* may contain `>`. But fields sit
on child lines, and the transfer scanner reads only the parent line. It also claims a line
only when everything before a standalone `>` looks like a `@route+id` source. So asking
the transfer scanner first should not take any real record text. I did not prototype the
swap.

## Is this a good idea?

Yes, with one correction to the literal request.

**For it**

- The gesture is natural. The screenshot shows Bryan typing it unprompted.
- Ideas and leads often stop being commitments and become knowledge: a restaurant to
  remember, a fact for a notebook, a source for an answered question. Today that takes a
  retype plus a cancel.
- The hard parts exist: merge payloads, tombstones, dependent checks, notebook and record
  writers.
- It adds about 400 useful destinations (358 records, 40 notebooks, 3 prose notes) to
  today's 131 area and project notes (closed projects included).

**Against it**

- Demand is unproven. The nearest existing form, `> @note#section`, has been used twice in
  the live vault. This argues for a small build, not for skipping it.
- `> @dev` keeps a task alive and `> @nb` retires it, though they look alike. The menu and
  preview must say which one you are about to get.

### Why not literally move the task

A `#task` line inside a notebook or record would break rules that other features rely on:

- A notebook never holds a checkbox (`decisions:notebook-routes-write-notes`), and
  `bob notebooks check` reports one as an error.
- Records and albums are not task homes. Project, type, and clock lookups pass through them.
- A reference's `parent:` follows its reading task
  (`decisions:reference-parent-is-projected-eagerly`), and its valid homes are areas,
  projects, and inboxes. No reference in the live vault has a record as its parent.

A task there would be missing from lanes and review, or every reader would need a new
special case.

## Changes to the requirements

| # | Requested | I recommend | Why |
| --- | --- | --- | --- |
| R1 | Support other note types | **Merge as a note**, never relocate the task line | See above |
| R2 | "Other note types" | **Notebooks, records, and prose sections**: the places plain capture already writes notes | One rule to learn. Every other type gets a specific refusal |
| R3 | (unstated) | **Ship the misfile guard first** | It writes wrong data and reports success |
| R4 | (unstated) | **`> @album/` picks an existing record.** It never creates one | A task title such as "Try the noodle place" makes a poor permanent record name |
| R5 | (unstated) | **Say so when a reading task leaves the queue** | Merging one cancels it, and Bob then lists the reference as `dropped` |
| R6 | Capture syntax only | **Add the same targets to `bob task merge`** | Both share one engine; separate rules would drift |

**R5 matters for the screenshot.** Its source, `^ref-athena-root-disk-failure-forecast`, is a
reading task. After the merge, the question record links to the reference, and the
reference leaves the reading queue as `dropped`. `> @dev#section` already does this without
saying so. Bryan has two other choices, and the preview can name them:

- **Still want to read it:** add the link as an ordinary note on the record.
- **Already read it:** finish it with `!dev:ref-…`.

## The design

### Destinations

| You type | What happens | Where it lands |
| --- | --- | --- |
| `> @dev` | Move (unchanged) | `## Tasks` |
| `> @dev+id`, `> @dev+id#drawer`, `> @dev#section` | Merge (unchanged) | Task, drawer, section |
| `> @nb` | **Merge as a note** | Notebook's top region |
| `> @nb#section` | **Merge as a note** | That section, created if missing |
| `> @nb+note` | **Merge as a note** | Beneath that note bullet |
| `> @eat/hanoi_house` | **Merge as a note** | The record's `## Notes` |
| `> @eat/hanoi_house#visits` | **Merge as a note** | That H2, created if missing |
| `> @essay#drafts` | **Merge as a note** | That prose section |

Each place keeps **its own** section matching, note stamp, and indentation. `>` calls the
existing resolver and never adds a second one.

### What it writes

For the screenshot's draft, the record gains:

```markdown
- *2026-12-23 13:10* — [[ref/chat/athena_root_disk_failure_forecast|How long until athena's root disk fails?]]
```

`dev.md` keeps the task as history, using today's section-merge format:

```markdown
- [-] #task #ref [[ref/chat/athena_root_disk_failure_forecast|How long until …]] … ^ref-athena-root-disk-failure-forecast
	- ❌ **CANCEL LOG**
		- *2026-12-23 13:10* — 📥 merged into [[question/how_much_longer_…|How much longer do you predict …]]
```

Rules:

- **Everything else follows section merges.** Notes are copied and the original keeps
  them. Open dependents, open subtasks, and recurring sources refuse. Today's links are
  pruned. A repeat run changes nothing.
- **Copied text is inert.** `+name`, `key:: value`, and `@route` inside a task's notes are
  not read as record grammar.
- **Checkboxes become plain bullets** in notebooks and records. Section merges copy
  `- [ ] book a table` as is, which a notebook forbids and which would look like live work
  in a record.
- **Agents sign** notes added to dated records, as they do now.
- **A question task may merge into a record.** That suits a duplicate question. Answering
  one still goes through `!note:id` (`decisions:questions-file-before-done`).

### Menu and preview

The menu should say what will happen before Return does:

An illustration:

```text
> @ho
  🏠 home            area              ↪ move
  📓 home_ideas      notebook · home   ⤵ becomes a note
  🍽️ Eat             107 records       pick a record
```

The preview reuses the existing purple merge card and the **Merge** button:

```text
⤵ Would merge 1 task into “How much longer do you predict…” · question/how_much….md › Notes
  ⊘ How long until athena's root disk fails?   dev.md:56 · Ready → Cancelled · title only
  📖 Leaves your reading queue as dropped · already read it? finish it with !dev:ref-…
```

- Keep two verbs, Move and Merge. A third ("File") would name the same operation twice.
- Keep the record's emoji chip in the editor, so the destination still reads as a record.
- In the `>` menu, an album row currently reads "New restaurant". It should lead to its
  records. The `@eat/` record picker already opens at that position.

### Refusals that teach

| Destination | Message |
| --- | --- |
| `> @eat` | `eat is an album; pick a record: @eat/…` |
| `> @eat/` | `pick a record in eat, or create it first and merge into it` |
| `> @essay` | `a prose note holds no tasks; name a section: @essay#…` |
| `> @20261223` | `a daily note links to tasks; plan it with @dev:noodle` |
| `> @some_ref` | `Bob writes reference notes; file it under its parent, @dev` |
| Mail, bank, root, archives, untyped | Name the note type and the nearest valid home |

### Contracts

- **Parse:** mode stays `task_merge`. `transfer.destination.kind` gains `notebook`,
  `notebook_section`, `notebook_note`, `record`, `record_section`, and `prose_section`.
  Grammar goes from 58 to 59.
- **Results:** `merges[].target.kind` gains the same values. The Mac app decodes that field
  as an optional string, so an older app should still show the card.
- **Engine:** add these as `MergeContainer` cases in `src/native/task_merge/types.rs`. Most
  of the change is resolving an insertion point in `containers.rs`, because payload copy
  and retirement already exist.
- **Speed:** parsing `> @eat/hanoi_house` took a median 19 ms, against 18 ms for a section
  merge, on athena in the small test vault. The parser already loads the album and notebook
  rules, so I expect little change. `decisions:capture-keystrokes-have-latency-budgets`
  still requires a before-and-after bench on the live vault.

## Alternatives considered

| Option | Verdict |
| --- | --- |
| **A. Only refuse these destinations** | Necessary first step, but it leaves the menu promising something Bob won't do |
| **B. Allow tasks in any note** | Rejected. Breaks notebooks, lanes, review, and reference parents |
| **C. Merge as a note where notes live** | **Recommended** |
| **D. A new operator such as `>>`** | Rejected. No destination accepts both verbs, so there is nothing to disambiguate |
| **E. Only add a link and keep the task** | Rejected for `>`, which means "put it there". A plain note with a link already does this |

Other tools do not settle this. Org mode
[refiles](https://orgmode.org/manual/Refile-and-Copy.html) an entry under any heading,
where a task and a note are the same kind of thing. In Bob they are not, so the
destination has to pick the verb. Obsidian's
[Note composer](https://obsidian.md/help/plugins/note-composer) leaves a link behind by
default when it extracts text, which matches keeping a linked original. (I read both
through search summaries, not in full.)

## Risks

| Risk | Mitigation |
| --- | --- |
| Expecting `> @nb` to keep the task alive | Verb on each menu row, purple card, "becomes a note" |
| Existing record notes parsed differently | Claim only `@route+id … >` at the line start. `\>` keeps literal text; today it also leaves the backslash in the record, so fix that too |
| A record edit skips its album's index or walk line | Send the write through the same staging step as record updates |
| Obsidian and capture disagree | `Ctrl+Shift+M` still offers only task homes. That stays correct, because it only moves |

## Open questions for Bryan

1. **Should merging a reading task drop it from the queue?** I assume yes, with the warning
   line. The alternative is to refuse and suggest the two choices under R5.
2. **Do you want to create a record from a task in one draft?** I would add it later, on the
   `<` side: `Hanoi House @eat/ < @dev+noodle`, with fields as bullets. You type the name,
   and `<` already means "fold into what this line creates". Today it is refused with
   "this line creates no task".

## Recommended solution

Build option C in three steps, and treat a fourth as optional.

1. **Guard (bob-cli, small, ship at once).** Let the transfer scanner claim a line before
   the record parser, in both the strict and editor paths. Record destinations then refuse
   instead of misfiling. Hide notebook and album rows after `>` until step 2. Test both
   junk cases above, and test that record text containing `>` still works.
2. **Feature (bob-cli).** Add the notebook, record, and prose destinations to the merge
   engine, parser, menu, `bob task merge`, and docs. Bump the grammar to 59. Record the rule
   as a decision that extends `decisions:notebook-routes-write-notes`.
3. **Polish (bob-mac-capture).** Show the record or notebook icon and section on the merge
   card, keep the emoji chip, and show the reading-queue line. Bob supplies all the text
   (`decisions:mac-capture-is-a-thin-client`).
4. **Optional.** Create a record with `<`, if question 2 is a yes.

**It is done when** the screenshot's exact draft previews as a merge, Return adds one linked
note to the question record, the `dev.md` task is cancelled with a link to that record, and
running it again changes nothing.

## Evidence

- **Reproduction:** `capture-parse` on `@dev+zzz > @question/foo` returns mode
  `record_update` with body `@dev+zzz >`. Real runs in scratch copies wrote
  `- @dev+noodle >` to a record and created `ideas/dev_noodle.md`.
- **Live vault (read-only, 2026-12-23), notes by type:** ref 1687, day 1325, record 358,
  project 112, done 60, mail 53, notebook 40, area 19, album 10, prose 3, bank month 2.
- **Code:** `capture_language/transfer.rs` (scanner), `capture/transfer.rs` (planner),
  `task_merge/containers.rs` (`section_container` allows only areas and projects),
  `capture/record_note.rs` and `capture/notebook_note.rs` (writers).
- **Docs:** `docs/capture.md` "Moving and merging tasks with `>`", `docs/task-merge.md` §§2–5,
  `docs/notebooks.md`, `docs/records.md`, `docs/questions.md`, `docs/ref.md`.
- **Earlier design:** `research:202611/task_move_merge_split_design/task_move_merge_split_design.md`
  set the rule "the destination decides the shape" that this extends.
- **Not tested:** the parser reorder, the Mac app's rendering of new kinds, and live-vault
  latency of a merge into a record.
