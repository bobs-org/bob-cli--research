# `>` should name any note, and only move a task when that note can hold one

Research for bob-cli-152 (`^move-to-all-types`). The request is to let capture's `>` name note types other than areas and projects. The screenshot on that task is the case to design for.

**Recommendation.** Keep `>` as "send these tasks to that note." Areas and open projects still receive the task. A record, including a question record, receives one stamped note that links the task, and the task stays where it is. Notebooks, prose, albums, and the other task-free types keep the refusal they already teach. Do not add a new sigil, and do not make those types task homes.

The screenshot's Ready preview is a bug, not a sketch of the write. Claiming the record before the transfer turns the command itself into the note.

## What the screenshot is

The draft that reproduces the circled row is:

```text
@dev+ref-athena-root-disk-failure-forecast > @question/how_much_longer_do_you_predict_i_have_until_my_root_disk_on_athena_fails
```

`bob capture-parse` on today's bob (`0.10.0+210`) classifies that line as `record_update` on route `question`, with body `@dev+ref-athena-root-disk-failure-forecast >`. `bob capture --dry-run` plans a successful update of the existing question record and appends a stamped note whose text is that body. The panel then draws the Question card — path, Topic Fleet, Area dev, Ask, Answer, `+1 note` — and the new row is the command. That is the line in the red box (`2026-12-23 13:10 — @dev+ref-athena-root-disk-failure-forecast >`). The dry-run was not committed.

The small red mark in front of `question/` is a badge about four pixels wide, shorter than the letters, sitting inside the blue token highlight. It is the question glyph, not a typed comma and not a `?` sigil. A draft that actually starts the destination with `?question/…` does not produce this card. Current bob rejects it with `transfer_destination_marker` and writes nothing.

So the address Bryan used is the address capture already has for that note: `@<album>/<stem>`. The arrow never got a chance to mean "send."

## Why the arrow loses

In `parse_capture_item_members_inner`, a parent line is claimed in this order: notebook, then record, then question-answer, then transfer, then merge-in. A record route is recognized at either edge of the line. `@question/<stem>` is the last token, so the record claim wins, and everything before it — source marker, spaces, and `>` — becomes the note.

Transfer's own destination parser would have refused that token. It only accepts `@route`, `@route+id`, `@route+id#drawer`, and `@route#section`, and a route token cannot contain `/`. The refusal never runs, because the record claim returns first.

Notebooks already avoid this hole. A notebook route used as a `>` or `<` destination is `notebook_holds_no_tasks`, with teaching that points at the owner area or project. Records have no equivalent guard. The same ordering will keep eating any future `@album/stem` destination.

The move engine agrees with the notebook refusal. `classify_dest` accepts only an area, or a project whose status is wip or waiting. Notebooks, albums, and every other type fail `move_dest_kind`. Prose capture fails `prose_holds_no_tasks`. Record checkboxes are refused, and track pages turn checkbox markers into symbols, so a task that landed on a record would not stay a task in the projections.

## Is this a good idea?

The gesture is a good idea. `>` is already "these tasks go there," and the destination Bryan reached for is a note he can already name. The Question card in the screenshot is the right confirmation: type, path, and the fields that prove it is the record he meant. That card should stay.

Making every note type a task home is a bad idea. It fights rules that were chosen because those notes are not lanes:

- Notebooks hold only note bullets. Tasks in a notebook reopen `decisions:notebook-routes-write-notes`.
- A question becomes Done only after its answer links a record in the question album. The task stays on an area or project, where lanes, review, and `#agent` can see it. An open question kept in the album was rejected in `decisions:questions-file-before-done`.
- A reference lives where its reading task lives, and that residence is an area or project (`decisions:reference-parent-is-projected-eagerly`). The source id in the screenshot, `ref-athena-root-disk-failure-forecast`, is a reading-task id. Moving it onto `question/<stem>.md` would make the reference's parent a record.
- Prose is authored writing (`decisions:prose-notes-are-owned-prose`), and a `#task` there is not a task.
- Albums hold no tasks. Bare `@question` already teaches `@question/` for a record and an area or project for a task.
- Root, day notes, the bank hub, tracks, and done-archives are path-canonical or generated. Archive and restore already have their own commands.
- `@` already says where, `#` says place or type, `%` says how (`decisions:capture-sigils-say-where-what-how`). A new type introducer would be a second way to spell `@question/<stem>`.
- Mac Capture renders what bob returns (`decisions:mac-capture-is-a-thin-client`). The card, the verb, and the refusal have to come from bob.
- A real task move still must not advance the walk (`decisions:task-move-never-advances-the-walk`). A link note is not a move, so the walk stays put. That is the right split.

The accidental success in the screenshot is the behavior to remove. A green Ready state and an enabled Capture button, on a note that contains the draft, will file garbage the moment someone presses Return. Refusal is safer than that success. A link note is more useful than refusal, and it is what the card was already trying to show.

## Requirement adjustments

These replace a literal reading of "move tasks onto every note type."

1. **Task residence does not grow.** Areas and open projects remain the only notes a `>` move writes a checkbox into. Inbox files stay in that set because they are areas. Done archives, the bank, day notes, root, tracks, prose, albums, notebooks, and records do not become task homes.
2. **No new sigil.** Do not adopt `,type/`, `?type/`, or a type name in front of the path. The red badge is the question glyph on the existing `@question/<stem>` token. Completion and the card already say which type the note is.
3. **The verb follows the note.** `>` on an area or open project still moves. `>` on a task, drawer, or section still merges. `>` on a record writes a link note and leaves the task. `>` on a notebook, prose note, bare album, or other task-free note refuses with the teaching that type already has. It does not write the draft into the note.
4. **Transfer claims first when the line is a transfer.** A parent whose tokens before a standalone `>` are `@route+id` sources is a transfer even if the destination is `@album/stem`. Ordinary record lines (`Title @eat/ramen`, `@question/<stem>` followed by a sentence, field bullets) stay record updates. This is the reliability fix, and it is worth shipping even if the link-note verb is rejected.
5. **The link note is the record support, not a silent reinterpretation of Move.** The preview and the CLI name the verb. `↪ Moved` stays reserved for a residence change. The record line reads as a note: the task is linked, and it stays on its current note. Return may commit that note, because the preview is true. Return must not commit the raw draft.
6. **One link per source, no extra prose on the arrow line.** Child bullets and trailing text stay `transfer_children` / `transfer_extra_text`. A sentence belongs on a normal `@album/stem` note line. Someone who wants the task itself to move uses an area or project destination, as today.
7. **Question records are not a special album.** The same link-note rule applies to every record album. The question card stays as special as it already is: it is how that album's record renders. If the source task is already the target of that record's `Answers [[…]]` link, or any note on the record already links that task, the write is unchanged rather than a second link.
8. **Reading tasks are not reparented by this.** A link note does not call the residence rule. `bob ref reparent` and a move onto an area or project remain the way a reference changes parent.

If the real goal is "the checkbox now lives on the question note," that is a different project. It reopens the question, notebook, prose, album, and reference-residence decisions, and it breaks track rendering. I would not do it. The block id `move-to-all-types` should mean "every type's own address, and that type's own write."

## Recommended behavior

### Addresses

The right-hand side keeps today's four task-home forms, and gains the record form capture already parses:

| Destination | Resolved note | Write |
| --- | --- | --- |
| `@dev` | area, or open project | Move into that note's Tasks. Unchanged. |
| `@dev+id` | task | Merge into that task. Unchanged. |
| `@dev+id#drawer` | drawer | Merge into that drawer. Unchanged. |
| `@dev#section` | section on an area or project | Merge into that section. Unchanged. |
| `@question/<stem>` | existing record | One stamped note per source. Body is `[[<note>#^<id>\|<title>]]`. Task bytes do not change. |
| `@question/` or `@question/^stem` | create a record | Refuse. A transfer names tasks that already exist; it does not invent a record. Teach `@question/^stem` with a title, on its own line. |
| `@notebook` | notebook | `notebook_holds_no_tasks`, pointing at the owner. Unchanged policy. |
| a prose stem | prose | `prose_holds_no_tasks`, teaching `@<stem>#<section>`. |
| bare `@album` | album | `album_holds_no_tasks`, teaching `@album/` and the owner route. |
| anything else | — | The existing `transfer_destination_marker` teaching, now actually reached. |

`@album/stem` is not a `TransferDestinationKind::Note`. That kind means "move into Tasks." The new kind is a record link, so JSON cannot report a move that did not happen.

### The question card

For the screenshot draft, the panel still shows the Question card, the path, and the green field checks. Those checks mean "this record exists and these fields are untouched."

The added row is not the draft. It is the note that will be written, in the record's own stamp:

```text
2026-12-23 13:10 — [[dev#^ref-athena-root-disk-failure-forecast|Athena root disk failure forecast]]
```

The title is the task's title, not the block id. The header says note, not move: `✎ 1 link on question/how_much_longer_….md · task stays on dev.md`. Capture is enabled only for that write. A second press that finds the same link reports unchanged and adds nothing.

Human CLI uses the same sentence, with `Would note` under `--dry-run`. It never prints `Would move` for a record. JSON uses a mode other than `task_move` / `task_merge` — `record_link` is enough — with the source locators, the record path, and the exact note line. `capture-parse` spans keep `transfer_source` and `transfer_arrow`, and the destination span stays `record_route` so the blue highlight Bryan already sees does not change. Mac Capture decodes those fields and draws the card. It does not invent the verb.

### Claiming the line

A transfer-shaped parent is claimed before notebook, record, and question-answer claims. Transfer-shaped means: one or more complete `@route+id` sources, a standalone `>` with spaces around it, and nothing on the line that the transfer scanner already treats as extra. Escaped `\>` still drops the slash and leaves a literal arrow, so a record note that should contain `>` keeps working.

After the claim, resolution decides the verb. An unknown `@album/stem` is the record updater's existing missing-record error, not a new task file. A destination the move engine would reject as a notebook, album, or prose note is that type's existing teaching error, not `move_dest_kind` after a half-written plan.

Completion after `>` keeps today's area and project rows (Move) and adds record rows when the typed query matches an album or a stem (Note). Accepting a record row inserts `@album/stem` and nothing else. The row detail is `✎ link · task stays put`, parallel to the merge row's `⤵ merge in`. `> +` remains the task picker for a merge. It does not become a record picker; `@` is how a record is named.

### What stays literal

`Remember the forecast @question/<stem>` is still a record update whose note is "Remember the forecast." `called Bob > 3 times @question/<stem>` stays a record note too, because the left side is not a source run. `<` merge-in is unchanged. A record note's `+stem` sibling ref is unchanged (`decisions:record-plus-names-a-sibling`).

### Contract

This changes a draft that today exits 0 and writes a note. That is a capture-language break: bump the grammar revision, and mark the commit `!`. Do not edit `Cargo.toml` or `CHANGELOG.md`; the release train owns those (`decisions:bob-cli-releases-ride-a-daily-train`). Docs in `docs/capture.md` and `docs/reference/capture-syntax.md` describe the new destination row and the claim order. The Mac app only changes if the new JSON fields need a label it does not already render.

### Checks

- The screenshot draft dry-runs as a link note. The planned note does not contain `>` or `@dev+`.
- The same draft a second time changes nothing.
- `Title @question/<stem>` still updates the record with that title as the note.
- `@inbox+bench > @dev` still moves.
- `@dev+id > @notebook` still teaches `notebook_holds_no_tasks` and writes nothing.
- `@dev+id > @prose` and `@dev+id > @question` (the album) write nothing and teach.
- A missing stem writes nothing.
- Two sources produce two notes, one clock minute, one guarded commit.
- A source that does not resolve fails the batch.
- The question task that the record already answers does not gain a duplicate link.
- A reading-task source keeps its note and its reference `parent:`.
- `--dry-run` and commit plan the same bytes.

## What I would not build

- A type prefix in the draft. The card and the glyph already say "question."
- Moving the checkbox onto the record, the notebook, or the prose note, with or without a new Tasks section.
- A Mac-only interpretation of `>`. The panel in the screenshot is only as honest as bob's plan.
- Reusing `TransferDestinationKind::Note` for records. The preview would keep saying Move, which is how this bug hides.
- Filing the link as a task-child note on the source. The screenshot is about the question record, and the source task is not where Bryan was looking.

## Decision record

Governing decisions: `decisions:capture-sigils-say-where-what-how`, `decisions:notebook-routes-write-notes`, `decisions:questions-file-before-done`, `decisions:prose-notes-are-owned-prose`, `decisions:record-plus-names-a-sibling`, `decisions:reference-parent-is-projected-eagerly`, `decisions:mac-capture-is-a-thin-client`, `decisions:task-move-never-advances-the-walk`, `decisions:bob-cli-releases-ride-a-daily-train`. Route scopes stay filters over task homes (`decisions:route-scopes-cover-task-homes`); they do not need a record digit for this.

Evidence in this tree: `src/native/capture_language/draft.rs` (claim order), `src/native/capture_language/record.rs` (`find_record_route_token`), `src/native/capture_language/transfer.rs` (destination grammar), `src/native/capture_language/notebook.rs` (`notebook_holds_no_tasks` on a claimed `>`), `src/native/task_move/plan.rs` (`classify_dest`). The reproducing commands are `bob capture-parse` and `bob capture --dry-run` on the draft above.
