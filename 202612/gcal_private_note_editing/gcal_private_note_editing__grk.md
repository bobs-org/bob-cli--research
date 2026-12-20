# Edit private event notes from `bob gcal note -e`

**Question.** `^ez-event-task-note-edits` asks to make event-task notes easy to edit with `bob gcal`. What should ship, what should stay out, and is the task even the right shape?

**Recommendation.** Keep the private-note model exactly as it is. Teach `bob gcal note -e` with no event selector, on a TTY, to open a numbered note session: the same rows as `bob gcal note`, then a card that reuses the ack review card, the colored note lines, and the time rail. Return edits in `$EDITOR`. `a` widens the list to every eligible event, which is how an already-acked event with no note comes back. Do not edit the daily-note bullets, do not write to Google, and do not fold in `^gcal-add-edit-from-cli`.

The precise session is specified under [Recommended solution](#recommended-solution).

## What Bryan actually hit

The task has almost no spec of its own. The evidence is the block, the clip it links, and a task cancelled this morning as superseded by it.

```text
- [*] #task Make it way easier to edit event task notes with `bob gcal`! ^ez-event-task-note-edits
    - LINKS: [[#^gcal-add-edit-from-cli]]
    - LINKED FROM: [[#^edit-acked-events]] (superseded by)
    - [[file/clip-20261130-121104-bob-cli-on-master-is-v0-6-0-via-v1-95-0]]
```

The clip, from the day the task was created (`bob` 0.6.0):

```text
❯ bob gcal note --edit
error: bob gcal note: choose an event before writing a private note
  hint: use a title query or `-i <event-id>`

❯ bob gcal note --list
✎ 1 private note · next 90 days
  Mon Nov 30 15:00-16:15  Bryan Bugyi and Colton Flowers    this event  ● job  −15m  on today's note
  ⚠  Interview with PermitFlow         this event  no longer on your calendar · bob gcal note -c -i dv7jr7mfgj2090v9prks60rhkc
  ⚠  Coppers Birthday Party            this event  no longer on your calendar · bob gcal note -c -i ofiavucuih55fr2eds2khufmlc
```

He asked to edit, and the command told him to already know the title or the Google id. The list he ran next is a catalog. Live rows are not numbered and print no edit command. Orphan rows print a clear command whose useful part is a 26-character id.

This morning he filed `^edit-acked-events` ("Add support to the `bob gcal` command for editing notes on acked events") and cancelled it an hour later as superseded by this older task. That sharper wording is in scope. It is not a different feature.

`^gcal-add-edit-from-cli` is linked the other way: "Figure out how to add/edit your own gcal events from the command-line," plus a checkbox for attaching refs. That is a different feature. The link is kinship, not a combined deliverable.

## The object to edit

Three different "notes" sit near an Event Task. Only one of them is this task.

| Object | Where it lives | Who should edit it |
| --- | --- | --- |
| Private event note | `.bob/gcal/<host>.jsonl` record `gcal.note`, keyed by `{calendar_id, event_id}` or `{calendar_id, series}` | This task, through `bob gcal note` |
| Description bullets on the Event Task | The daily note's `## Events` row, a projection of the layered description | Nobody, on purpose. A hand edit freezes them |
| Note bullet | A task-anatomy child (`glossary:note-bullet`): prose under a task, a req, or a drawer | Ordinary vault editing. Not a gcal object |

`decisions:private-event-notes-beat-google-per-field` is the rule. A private event note is vault-stored, Bob-only description text. It beats Google per field: this event, then the series, then Google. A reason travels with the side that won. The Event Task keeps one ownership rule: it follows the layered description while untouched, your edit wins, and that edit is reported once. The note never changes inclusion, never RSVPs, and never creates a row. Google stays read-only (`decisions:bob-gcal-is-read-only-and-proposes-once`).

The same decision already rejected the approaches that would make "edit the event task" sound simpler: writing the lines to Google, using the RSVP comment, seed-once, a second ownership block, shadow events, pre-created daily notes, a markdown file per event, and a capture sigil. Event note mode is a dedicated surface that calls `bob gcal note`.

So "event task notes" in the task title means the private note whose projection becomes that row's route, clock, buffer, reasons, and prose bullets. It does not mean the checkbox line, and it does not mean a `glossary:note-bullet` typed under the task in Obsidian.

## What already works

The write path is in good shape. `docs/gcal-notes.md` and `src/native/gcal/note.rs` already do all of the following.

- Grammar is the description grammar: `@route`, `#off` / `#on`, `-30`, `+15`, reason lines, and prose. Canonical text is what gets stored.
- `bob gcal note deerwood @family -30 Drive there` selects, previews, and saves.
- A recurring match asks This event or All events on a TTY. This event is the default for notes.
- An ambiguous title opens a numbered picker on a TTY (`pick_group_owned`) and exits 2 off a TTY.
- `-e` opens `$VISUAL`, then `$EDITOR`, then `vi`, with a git-style scissors cheat sheet. Empty text clears. Validation errors ask `Edit again? [Y/n]`.
- Show and save already render the colored note lines, the hue time rail (`╱` wings, `━` meeting, clipped at midnight), and a dim "lands as" row.
- Saving a nonempty note acknowledges the event. Clearing later does not un-ack it. A series note covers future instances (`glossary:event-ack`). The save path reports `newly_acked` only the first time.
- Orphans (cancelled, declined, or gone) already have a by-key clear that does not need the event to still exist.
- Bob Mac Capture already has the beautiful sibling: Command-E, a day-grouped picker, opaque calendar/event identity, per-scope drafts, the rail, Return to save, Command-Delete to clear, Command-Z to undo the last save. The Mac is a thin client (`decisions:mac-capture-is-a-thin-client`). It must not grow a second parser for this task.

`bob gcal ack` is the other finished session. On a TTY it walks unanswered external Event Tasks. `n` writes one line, `e` opens the same editor, `A` adopts fragile organizer directives, and the card already shows the rail, the root hue, and the landing row. The queue drops any row whose ack state is not `unacked`. Press `a`, or save a note, and the event is gone from that session forever.

That last sentence is the hole behind this morning's cancelled task.

## The gap

Selection is query-first. `src/native/gcal/note.rs` treats `-e` as a write, then refuses a write with no id, no pasted `eid=` URL, and no query:

```text
choose an event before writing a private note
hint: use a title query or `-i <event-id>`
```

The picker exists only after a query matches more than one series group. There is no "show me the notes and let me pick." Bare `bob gcal note` is the 90-day catalog and then exits, on a TTY and off it.

Return visits fall into two buckets.

1. **Acked, and the note exists.** The row is in `bob gcal note`. Editing it means retyping a title that every-word-matches, or pasting an id the list does not print. `--edit` does not offer the row he is looking at.
2. **Acked, and there is no note.** He pressed `a` because Bob's handling looked right, and later the logistics changed. The event is in neither the ack queue nor the default note list. Recovery is `bob gcal note -a`, then a title he has to remember. Nothing in the default list suggests `-a`.

Orphan repair is the third bucket, and the list already admits it is the ugly one: the only action it offers is a command built around the raw id.

A hand edit of the Event Task's bullets is the trap to keep people out of. `decisions:gcal-root-follows-google-until-edited` and the description-bullet half of `decisions:bob-gcal-is-read-only-and-proposes-once` say an untouched row follows the layered description, and a touched row stays yours. A note saved after that touch still stores, and sync then says the edited bullets were kept. `decisions:event-buffers-widen-the-span` adds a sharper cost: the badge span is one hash, so a note changed after birth reaches the buffer and the clock tag only while the time, the title, and the badges are all untouched. Editing the projection feels like editing the note, and then the next real edit silently does not land.

## Is this a good idea?

Yes. The idea worth doing is a return visit to a private note. The idea not worth doing is a new place to store event logistics.

The model, the grammar, the journal, the precedence, the ack-via-note-history rule, and the Mac surface are already the design. What failed in the clip is the last step: `--edit` required an identifier the human list does not help you hold. That is a small product hole with a large daily cost, because the events you cannot edit in Google are exactly the ones whose Bob note you will want to fix on the way out the door.

I would not take a different data approach. I would take a different interaction than the error hint. "Use a title query or `-i`" is a fair hint for a script and a bad hint for the command he typed on purpose with no arguments.

I would also refuse to widen the task into Google. `decisions:bob-gcal-is-read-only-and-proposes-once` reopens when Bob needs to RSVP or create events. That reopen is `^gcal-add-edit-from-cli`, and it wants a write grant, a conflict UI, and a story for guests seeing Bob's private logistics. Attaching refs to a Google event belongs there too. A private-note prose line can already become a bullet, so a `[[ref/...]]` line does not need a new attachment model in this task.

## Requirement adjustments

These are deliberate changes to a reading of the task title. They are not hidden scope cuts.

1. **Edit the private note, not the Event Task line.** The vault row stays a projection. The session never writes `## Events`. Call the feature "edit a private event note" in help and docs so the next agent does not add a markdown rewriter.
2. **Acked events are in scope, including ones with no note yet.** That is the cancelled `^edit-acked-events` task. Reach them by widening this session to every eligible event. Do not put answered events back on the ack queue. Ack answers "have I looked at this?". This session answers "change the logistics". Mixing them would make `a` mean two things.
3. **Leave `^gcal-add-edit-from-cli` blocked and separate.** No RSVP, no creating events, no editing titles or times, no ref-attachment flow.
4. **Bare `bob gcal note` stays a list and exits.** CLI rules allow a bare group to default only to a flag-only read-only member, and this bare command is already the glanceable catalog (`docs/guides/plan-events-you-dont-own.md` step 2). Turning it into a prompt would trap every status check. The session belongs on the flag he already typed: `-e` / `--edit` with no selector.
5. **In this session, `n` appends one line. It does not replace the note.** Ack's `n` replaces, because that card is usually a first write (`persist_note` saves the line as the whole text). The same letter on a return visit must not wipe `@job` and a buffer because a second line was typed. The footer has to say `n add a line`, not `n note`.
6. **No new subcommand, no JSON schema change, no Mac protocol change.** `bob gcal note` is the noun. The session is human-only and calls the existing save, clear, and editor functions. Mac Command-E already picks by opaque id. A new `events` field or action would be a contract break for a client that does not need it.
7. **Orphans are clear-only.** There is no live event to preview, so there is no editor and no rail. Clear uses the existing by-key path.
8. **Undo is one step, in memory, for this session.** Same rule as Mac Command-Z: undo re-saves the previous canonical text, or clears a note this session created. It is consumed on success. It is not a new journal kind.

## Alternatives

**Only rewrite the error hint.** Rejected. He can already read the hint. The title and the id are the hard part, and an acked event with no note is not in the list the hint points at.

**Number the static list and stop.** A footer of `edit 1: bob gcal note -e -i …` still makes him copy an id, and it does nothing for the unnoted acked event. Numbering plus an immediate prompt also turns the glance command into a session, which adjustment 4 refuses. A TTY-only footer line under the existing list is worth adding. A new list format is not.

**Reopen acked events inside `bob gcal ack`.** Rejected. The queue is unanswered review, soonest first, today through six days. Notes look 90 days out and include events you organized. Pushing answered cards back would either re-ask `a` or grow a second mode inside the first session.

**Fuzzy finder.** Rejected. A finder selects a display string. This picker has to keep `{calendar_id, event_id}` from the fetch and never resolve by title again. The Mac picker is explicit about that, and so is the decision ("Never key by title, date, path, or block id"). A finder also cannot show the rail, the landing row, or the scope prompt without becoming the card we already have.

**A full-screen TUI, or editing in Obsidian.** Rejected. Ack already proved a one-key card on stderr, with wrap, a progress rule, raw-mode drain, and terminal restore. A second visual language would be the ugly outcome. An Obsidian keymap would edit the projection or invent a capture sigil, both already rejected, and Event Tasks are kept out of the review walk on purpose (`decisions:calendar-events-are-daily-note-event-tasks`).

**Seed-once, or "edit the bullets, sync copies them back."** Rejected by the decision. The note has to stay correctable after the row exists, and the row has to keep one follow-until-edited rule. Copying vault bullets back into the journal would create the second ownership block the decision refused.

## Recommended solution

`bob gcal note -e` with no query, no `-i`, and no `eid=` URL, on a TTY, opens the note session. Off a TTY it still exits 2. The hint becomes: pass a title, `-i`, or an `eid=` URL; a TTY with no selector opens the note session. `-f json -e` with no selector stays an error. The session prints human text on stderr for prompts and on stdout for the saved-note confirmation the writer already prints. It does not emit a new JSON document.

`-e` with a query, an id, or a URL is unchanged, including the ambiguous-title picker and the This event / All events prompt. `-e` still cannot combine with note text or with `-c`.

### Who is on the list

Default membership is the current `bob gcal note` list: noted events in the 90-day window, plus orphans. `-a -e` starts on the current `-l -a` membership: every eligible upcoming event, noted or not. Eligible means what note selection already means: timed, busy, under 24 hours, type `default` or `fromGmail`, answered Yes, Maybe, or awaiting a reply. `-D DAY -e` uses that one day, past days included, exactly as list does.

Inside the session, `a` toggles between those two memberships and rebuilds from a fresh fetch. The toggle is how an acked event with no note appears, without a new flag and without teaching `-a` in the error hint alone.

Rows keep the opaque key from that fetch. Later edit, append, and clear calls pass that key into the existing writer. They do not search by title again. Two events with the same title stay two rows.

Day groups use Today, Tomorrow, then `Mon Nov 30`. Soonest first within the day. Orphans sit in a final Gone group, yellow `⚠`, seen title, scope, no invented time. The default cursor is the soonest live note, or the first orphan when that is all there is.

Numbers are 1-based for the current filter. `/` opens a one-line filter over the displayed title. An empty filter line clears it. The filter never selects, matching the Mac picker. `q` from the list quits. Return or a number opens the card.

```text
✎ Notes · next 90 days · 1 live · 2 gone

Today
  1  15:00–16:15  Bryan Bugyi and Colton Flowers
       ✎ this event · ● job · −15m · on today's note

Gone
  2  ⚠  Interview with PermitFlow
       this event · no longer on your calendar
  3  ⚠  Coppers Birthday Party
       this event · no longer on your calendar

1–3 open   / filter   a all events   q quit
```

The live list's fixed columns can stay. Tests that snapshot non-TTY list text should not have to change. When stdout is a TTY, print one dim footer after the catalog: `edit: bob gcal note -e`. That is the whole list-format change.

### The card

Reuse the ack card, and add the one thing that card hides: the note itself.

- Progress rule, bold title, meta line: day, time, organizer, answer chip, landing status. Same wrap width as ack.
- Scope header: `Only in Bob · This event` or `Only in Bob · All events`.
- Canonical note lines through the existing span colors: route in the root hue, buffer and reason sign in cyan, clock in magenta, reason in green, prose dim. Directives that do not render stay out, as they do today.
- The existing time rail, root hue on the dot and the solid meeting bar, dim wings, midnight-clip label.
- Dim `lands as` row and bullets, or the existing "(no Event Task row would be written)" when the event is still waiting on Yes or Maybe.
- When the planner would report a kept description edit for that day, print the sentence sync already uses: `kept your edited description bullets`. Print it before the editor opens, not only after sync. Saving still saves. The warning is so a touched row is not a surprise. Reuse the planner's predicate. Do not invent a second detector, and do not add an ownership rule.
- Fragile organizer directives (the ack `⚑` case) offer `A` adopt only when this scope has no note yet. Adopt already refuses to overwrite.

```text
─ 1 of 3 ────────────────────────────────────────
Bryan Bugyi and Colton Flowers
Mon Nov 30 · 15:00–16:15 · from Colton · Yes · on today's note
Only in Bob · This event

  @job
  −15m Drive to the office

  ● job  14:45 ╱╱╱15:00 ━━━━16:15 ╱16:30

  lands as
  - [ ] **1500-1615** Bryan Bugyi and Colton Flowers …

⏎ edit · n add a line · c clear · s scope · o open · u undo · q back
```

Keys:

| Key | Action |
| --- | --- |
| Return, `e` | Open the editor seeded with this scope's current canonical text. Ack leaves Return as a no-op because its job is a decision. This session's job is the edit, so Return does the edit. |
| `n` | Append one line to the current canonical text, then validate. Empty line stays. Invalid text offers the editor with the draft, as ack does. Never replace. |
| `c` | Clear this scope. Confirm `Clear this note? [y/N]`. Default is no. Orphans offer only this and `q`. |
| `s` | This event / All events, the existing prompt, This event default. One-off events have no `s`. Switching shows that scope's saved text. The editor saves immediately, so there is no unsaved draft to protect across the switch. |
| `o` | Open the Calendar link. Does not write. Same as ack. |
| `A` | Adopt, only on the fragile hint, only when this scope is empty. |
| `u` | Undo the last successful save or clear in this session. Consumed on success. |
| `q`, Esc | Back to the list. Ctrl-C quits the process with 130 after restoring the terminal. Saves already made stay saved. |
| `?` | The key list. |

After a successful save or clear, print the confirmation the writer already prints (`✓ Noted · only in Bob · …`, `✓ Unchanged · …`, `✓ Cleared · Google's description decides again`, including the sync warning when the writer host could not apply the row). Then return to the list with that row refreshed. Do not advance to the next card. Ack advances because it is a queue. This is a catalog you came to fix.

Empty editor text still clears, with no extra confirm. That is the scissors contract, shared with ack's `e`. The confirm belongs on the single key `c`, where a slip is cheap and silent. Do not "improve" the editor into a second prompt.

Scope is resolved once per edit and carried through seed, validation, and save. `present_candidate` already does this so a second prompt cannot seed one scope and save the other. The session must keep that property.

Terminal restore, repeat-key drain, and the panic hook come from the ack session. Do not fork a second input stack.

### What the session must not change

- Journal shape, fold order, 2048-byte cap, account guard, and `text: ""` as a clear.
- Per-field precedence, including "a note that sets a side without a reason drops Google's reason for that side."
- Ack history. A first nonempty note still acks by history and does not need a new `gcal.ack` record. A later edit does not ack again. A clear does not un-ack.
- Writer-host sync of an existing rendered day. A sync failure still leaves the note saved and prints `bob gcal sync` as recovery. The session does not sync a second time.
- Inclusion, RSVP, and row creation. A waiting invitation still previews as no row.
- Identity. `seen` stays display and repair data. A note never moves to another event because the titles matched.

### Help, docs, tests

Help for `bob gcal note` gains one example and one sentence: on a TTY, `bob gcal note -e` with no event opens the note session; `-a -e` starts from every upcoming event. Options stay alphabetical. No new flag, so no new short alias. The long help should say that `n` adds a line and that Google is not written.

Docs to touch when this ships, not in this research pass: `docs/gcal-notes.md` (the command modes), `docs/reference/cli/gcal.md` via the docs generator, and one paragraph in `docs/guides/plan-events-you-dont-own.md` under "Check what you noted". `docs/gcal-acks.md` only needs a pointer: after you answer, edit the note with `bob gcal note -e`, not by waiting for the queue.

Tests belong in `tests/gcal_note_cli.rs`, under `BOB_GCAL_ASSUME_TTY`:

- No selector on a TTY lists noted rows and edits the chosen event id, not the title.
- Two events with one title stay distinct.
- An orphan offers clear and refuses the editor.
- `-a -e` includes an eligible event that has no note, including one that already has an ack receipt.
- `n` appends and leaves the existing lines in place.
- Empty editor text clears. `c` with the default answer does not.
- Off a TTY, `-e` with no selector still exits 2 and does not write.
- `-f json -e` with no selector exits 2.
- Bare `bob gcal note` still prints the catalog and exits 0, with no prompt.
- A touched description warns with the existing kept-edit sentence and still appends the note.
- Undo restores the previous text by a normal save, then a second undo does nothing.

## What I would not spend the week on

The rail, the hue, the scissors cheat sheet, and the Mac picker are already the beautiful parts. The work is letting the CLI command he typed reach them without an id, including after ack has forgotten the event. A new visual system, a Google write path, or a vault-row editor would make the feature larger and less reliable than the hole it is fixing.
