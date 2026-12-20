# Pick an event, edit its private note

Independent design research by cdx · 20 December 2026 · `bob.md#^ez-event-task-note-edits`

**Start with the command Bryan already tried.** In a terminal, `bob gcal note --edit` should show the events he can annotate. Choose a number, edit the private note in the usual editor, save, and return to the shell. The common case should take one command and one choice before typing. Someone who knows the title can keep going straight to `bob gcal note -e design`.

The feature is worth doing. The most important design choice is **what fills the picker**. A list of saved notes hides the very meeting that was acknowledged yesterday without a note. The review queue hides it too. Start from eligible calendar occurrences, show which already have notes, and let the user narrow the view without a second command.

## What the request establishes

I read the task and its linked terminal clip (`file/clip-20261130-121104-bob-cli-on-master-is-v0-6-0-via-v1-95-0.md`) through Bob. The November 30 transcript shows `bob gcal note --edit` failing with “choose an event before writing a private note”. Bryan next ran `--list`. It showed one private note and two events no longer on the calendar. The clearest executable actions on that screen were commands to **clear** the two missing events. There was no equivalent invitation to edit the live one.

The task supersedes `^edit-acked-events`, which explicitly asks for notes on events already acknowledged. It links to `^gcal-add-edit-from-cli`, a separate request about changing Google events and attaching references. The task itself prescribes no picker, key bindings or storage change. I infer a discovery and targeting problem from the transcript. I cannot tell which event Bryan meant to change.

**Available today.** `bob gcal note -a -D today` finds candidates, including those with no note. For a unique title on that day, `bob gcal note -e -D today design` opens the editor. For a duplicate or repeat, use `bob gcal note -l -a -f json` and then `bob gcal note -e -C CALENDAR_ID -i EVENT_ID -s event` with the values from the chosen row. There is no reason to undo an acknowledgement.

## What I reproduced

I exercised the installed `bob 0.10.0+101.gad825ff` with a disposable vault, the repository's `tests/gcal_support/fake_gog.py`, a recording `VISUAL` script, and fixed New York time on October 30 at noon. The gcal source and relevant harness match checkout `746677ae1dd6` by Git diff. I repeated the key selection cases with pseudoterminal stdin and the test TTY override removed. No live calendar or real daily note was changed. These probes establish current behavior. User testing and live-network timings remain open.

The four eligible rows were a noted Design check, an explicitly acknowledged Bike fitting without a note, and two instances sharing a series ID, Friday’s Team Sync and Saturday’s renamed Team Sync Special.

| Probe | Observed result | Consequence |
| --- | --- | --- |
| `note --edit` and `note -e -D today` | Both exited 2 after setup, before fetching events. | A date alone cannot get you into the editor. |
| `note -l` and `ack -l` | The first showed only Design check. The second showed only the two Team Sync occurrences. | Neither can start the Bike fitting edit. |
| `note -a` | Human heading said “4 private notes”. Each blank event was labeled “this event”. JSON had one non-null note and three nulls. | Give empty rows an honest label. Count events separately from events with notes. |
| `note -e bike` | Empty editable area. Saving `@family` and one prose line appended one note, kept the existing receipt, and updated the task on the test writer. | The core operation already works. |
| `note -e -s event special` | Opened **Friday's Team Sync** even though only Saturday matched. `-D tomorrow` or the pinned ID opened Saturday. | Never send a selected occurrence back through series grouping or title search. |
| Add two missing journal keys and list | Five fake gog invocations for `note -l` versus three for the direct title path. Adding 90 recurring rows made `note -a` print 97 lines including the header and warnings. | Avoid orphan checks in the picker and paginate from the start. |

Three more checks changed my requirements for a safe editor.

1. **An unchanged editor can write.** I made the editor stub append a different valid same-key note while leaving its buffer untouched. The command appended the old text over the newer record. With a blank seed and a concurrently added note, closing unchanged appended a clear. A separate unreadable journal probe (a directory named `broken.jsonl`) presented an existing note as empty. These are local, reproducible failures.
2. **A successful sync can preserve different words.** After sync I hand-edited the description bullet in the test daily note. Editing the private note printed the proposed new bullet and “applied”, plus a warning. The hand-edited bullet correctly remained. The receipt made it easy to mistake the preview for the final row.
3. **An event clear can expose the series note.** With both scopes populated, clearing the event left the series root, buffer and prose in the preview. The receipt said “Google's description decides again”. It should say which scope was cleared and what remains.

The relevant code is in `src/native/gcal/note.rs` at `inner`, `run_list`, `print_list_human`, `show_from_query` and `present_candidate`. The behavior contracts are `docs/gcal-notes.md`, `docs/gcal-acks.md` and the ownership table in `docs/gcal.md`.

## Requirements I would change or make explicit

| Decision | Reason |
| --- | --- |
| Call this **Private event note** and say **Only in Bob**. | Bob stores a private description against the Google event’s identity. The Event Task is one possible projection. Handwritten task children, organizer text and meeting minutes have different owners. |
| Include acknowledged, previously noted, cleared, unreviewed and owned events. Keep eligible Maybe and awaiting-reply events with a waiting label. | Review evidence, note presence and whether a task will appear answer three different questions. None alone is a selection rule. |
| Choose a specific occurrence first. Offer **This event** and **All events** only for a repeat. | A weekly meeting can have a one-day exception. A series note can affect and acknowledge future instances. |
| Add protection against stale edits, accidental clears and misleading receipts. | Faster discovery would expose the failures above more often. |
| Keep one edit per invocation, the existing editor, calendar permissions, note grammar, JSON and journal format. | The clip calls for an easier entry point. A persistent inbox, new terminal text editor, Google mutations, reference attachments, new plugin and new Mac mode each add an independent product decision. |

The boundaries follow `decisions:private-event-notes-beat-google-per-field`, `decisions:bob-gcal-is-read-only-and-proposes-once`, `decisions:calendar-events-are-daily-note-event-tasks` and `decisions:buffer-reasons-ride-description-bullets`. A private note can precede the daily note. Saving it never RSVPs or changes eligibility. Use ordinary sync on the configured writer to project it onto an eligible row. Never use a forced day reset to make an edit appear (`decisions:gcal-force-resets-the-day`).

## The interaction I would ship

### Find the meeting

In this mockup the first row edits an existing note. The second adds a first note after review.

```text
$ bob gcal note -e

  Private event note                                  Only in Bob
  Next 90 days  ·  4 events  ·  1 with a note

  Today  ·  Fri Oct 30
    1   15:00–15:45   Design check          ✎ This event   ● job  −15m
    2   17:00–17:45   Bike fitting          No note        Reviewed
    3   18:00–18:45   Team Sync ↻           No note        Review due

  Tomorrow  ·  Sat Oct 31
    4   18:00–18:45   Team Sync Special ↻   No note        Review due

  Number to edit  ·  / search  ·  * noted only  ·  q quit
  › 2
```

Typing `2` and pressing Return opens the editor immediately. Do not ask “New or edit?”, require another acknowledgement, or auto-open the only row on a quiet day. The number is a choice inside this view, never a persistent identifier.

- **One chronological list.** Use the existing 90-day note window, configured time zone and `note::is_eligible` filter. It keeps busy, timed `default` or `fromGmail` events lasting less than 24 hours and excludes declines and cancellations. Keep today’s earlier meetings reachable, including ones already over. Group by local date, retain calendar marks, and use the actual meeting time. Keep the occupied interval for the detailed view. Put the calendar name or organizer on a continuation line when two rows look alike. If still identical, show a short distinguishing ID fragment and the full identity on selection.
- **A short first screen.** Show up to eight events, fewer when wrapping or screen height requires it. Show `1–8 of 43 · n next` and `p previous` when useful. Accept only displayed numbers, numbered across the filtered result. Reset to page one and redraw after a filter change. A number typed at the shell still belongs to the normal query grammar.
- **Local narrowing.** `/design` then Return filters the fetched rows. Split into words, require every word, ignore case, and match title, organizer, calendar or displayed date. `/` alone resets search. `*` toggles rows with a live event or series note. Neither filtering nor an empty Return selects anything. An empty filter result keeps the prompt and offers reset. A genuinely empty day names it and suggests dropping `-D`.
- **Visual hierarchy.** Use bold day headings, quiet times, bright numerals and one root-colored dot in the existing hue. Retain text for every distinction with `NO_COLOR`. Only live notes get a pencil. Use `This event`, `All events` or `Both` for note coverage. `Reviewed` can include a cleared historical note. Only show review labels where review applies. Waiting for a reply takes priority over secondary metadata. Never put private prose, reasons or orphan-clear commands in the picker.
- **Small terminals.** At 48 columns, prefer two short lines over squeezing away the meeting identity. Measure uncolored text by terminal cells, sanitize control characters in external titles and organizer names, and truncate before styling. Never hide the distinguishing part of two otherwise identical choices.

```text
  Today · Fri Oct 30
  2  17:00–17:45  Bike fitting
     Primary · No note · Reviewed

  Number · / search · * noted · q quit
  ›
```

### Make scope visible all the way through

Suppose a series note already exists when you pick Saturday’s meeting. Show the choice once. Pressing Return on the scope prompt chooses **This event**. Explicit `-s` skips it. A blank event note can be meaningful.

```text
  Team Sync Special · Sat Oct 31 · 18:00–18:45 · Work
    1   This event   New note · inherits the series settings
    2   All events   Edit series note · affects other dates
  Scope [1]  ·  q back
  ›
```

Use `$VISUAL`, then `$EDITOR`, then `vi`. Provide a blank first line for a new note. For an existing note, seed exactly the selected scope’s canonical text. Keep context **below** Bob’s existing scissors line. Here the user has just typed an exception.

```text
-15 Pick up the key
------------------------ >8 ------------------------
Only in Bob · THIS EVENT · Sat Oct 31 · 18:00–18:45
Team Sync Special · Work
Before this edit    @family · 30 min before · from series
Use -0 to remove the inherited lead time for this date.
Everything below the cut is ignored. Empty new note cancels.
```

For a series edit the first context line says `ALL EVENTS`. If an occurrence overrides a series field, explain that this date can still differ. Show inherited directives as read-only context, never as editable seed. A series note’s prose and the event’s prose both appear, while root, clock and each buffer side resolve independently. A reason follows its winning side. An explicit zero cancels that side. This preserves normal grammar and avoids copying inherited text into a permanent override. The [Git scissors convention](https://git-scm.com/docs/git-commit) is a useful precedent for separating context from authored text.

**Save once.** No extra confirmation for an ordinary nonempty edit. Validation failure keeps the whole draft and offers `Edit again? [Y/n]`. A blank new note or unchanged seed writes nothing. For the new picker flow only, an emptied existing note asks `Clear the note for all events in Team Sync? [y/N]` or the dated event equivalent. Default to keep. An empty `-d` edit on an existing note previews the clear without confirming or writing. Keep explicit `-c` and the documented direct editor clear behavior. Treat a damaged separator with leftover helper text as a recoverable editor error. Keep support for editors that replace the whole file with just authored text.

### Tell the truth on return

Show the title, date and scope, then a concise result. Keep the time rail when buffers matter. Reserve the full proposed Markdown for show and preview, or label it **Preview** when retaining existing direct command output. Examples of alternative outcomes follow.

```text
  ✓ Saved · Bike fitting · This event · Only in Bob
    16:45 ╱╱╱ 17:00 ━━━━━━━━━━━ 17:45   ● family
    Synced 2026/20261030.md

  ✓ Saved · Design check · This event
    Kept your edited daily-note bullets. The private note changed.

  ✓ Cleared · This event · The series still supplies the 30 min buffer

  ✓ Saved · Waiting for your reply

  ✓ Saved · Daily note update failed
    Retry on the writer with bob gcal sync -D 2026-10-30
```

Report a new acknowledgement only on a real transition. When on another host, name the writer. When a day is absent, explain when it will land. If sync only reports day-level success, say “Day synced” and retain all warnings. Avoid claiming every field landed. If additional series days failed, name the affected dates. A saved note survives sync failure. Retry sync only. A clear keeps historical acknowledgement and may reveal another note, a learned root or Google defaults.

## Command contract and implementation

| Invocation after `bob gcal` | Proposed behavior |
| --- | --- |
| `note`, `note -l`, `note -a` | Read-only. Add one human hint, `Edit or add a private note · bob gcal note -e`, above a separate unavailable-events section. Correct the `-a` count and blank scope labels. Keep orphan repair in the listing. |
| `note -e` or `note --edit` | Human terminal only. Pick from all eligible occurrences, even when zero private notes exist. `-D DAY` narrows to that local day, including past days. `-C CAL` restricts to that configured calendar, with no fallback on a miss. `-s series` offers repeats only. `-d` previews. |
| `note -e WORDS` | Reuse title matching and ranking. Open a single matching occurrence directly. For multiple possible dates or events in interactive editing, offer the matching occurrences. Do not substitute an earlier nonmatch from the same series. |
| `note -e -i ID -C CAL` or a resolved `eid=` URL | Keep the exact fast path. Preserve calendar ambiguity and scope safeguards. A picker choice is already exact and never falls back to title search. |
| Selectors absent with `-c`, TEXT, `-A` including `-A -e`, or `-d` alone | Keep requiring a target. Avoid inventing implicit overwrite, adopt or clear flows. List flags combined with edit must never start a write. Preserve existing read-only or error behavior and suggest dropping the list flags. |
| Selector-free `-e` with JSON or redirected streams | No new prompts. Exit 2 with the existing structured error where applicable and guidance for listing then specifying an identity. Keep existing selected JSON, noninteractive TEXT, show and acknowledgement behavior. |

For the new flow, require a terminal on stdin, stdout and stderr. Allow the existing test override. Send prompts to stderr with `Styler::detect_stderr()` and results to stdout. Use ordinary line input and Return. `q` cancels or returns one layer, EOF cancels the entire pending edit, and interrupt exits 130. Invalid choices reprompt locally. A deliberate quit exits 0, no candidates exits 2, and data or transport failures exit 1. In particular, never let EOF mean row 1 or a scope in this write path. This follows the [Command Line Interface Guidelines on interactivity](https://clig.dev/#interactivity) and largely reuses Bob’s existing numbered prompt idiom.

**Compatibility detail.** I tested `note -e -f json design` on a simulated TTY. It already launches the editor for a resolved target. Also, `note -l -e bike` currently lists. Avoid widening the picker into these cases. Preserve schema 1, especially `note -l -a -f json` and the summary-only list. Bob Mac Capture calls that command, then passes `-i`, `-C` and `-s` separately (`Sources/CaptureCore/BobProcessClient.swift:614–690,800–814` at `44d257aae3c8`). Its `docs/event-notes.md` already describes local filtering, date groups, scoped drafts and honest save status. Reuse those ideas. This keeps `decisions:mac-capture-is-a-thin-client` intact. No Swift or plugin change is required.

### A small picker with a guarded write

1. **Dispatch narrowly.** In `src/native/gcal/note.rs`, keep the argv pre-pass intact. Branch in `inner` before `missing_event` for the new edit shape. Use `resolve_day_filter`, `window_range` and `fetch_candidates`. Require a complete snapshot. `gog.rs:85–134` already requests all pages and refuses an outstanding token. Skip `run_list` and `lookup_orphans`, which can add up to 25 lookups. Show a quiet loading line if slow. Measure cold start on a real calendar before adding caches.
2. **Retain identity.** Put view and input handling in `note/picker.rs`. Keep the full candidate vector and project filtered indices onto it. Use the original `NoteCandidate`, its Google-only copy and the resolved account. The event key is account + configured calendar + event ID. The series key substitutes `recurringEventId`. Never key by row number outside the view, title, block ID, date or shared `iCalUID`. [Google’s event resource](https://developers.google.com/workspace/calendar/api/v3/reference/events) distinguishes occurrence IDs from the shared UID. [Its recurrence guide](https://developers.google.com/workspace/calendar/api/guides/recurringevents) explains why a moved instance can start at a different time.
3. **Separate list state from write state.** Derive live scope from uncleared records. Use the review rules in `list.rs:162–181` and the separate `journal.rs::AckBook::status_for` lookup. Filter only for display. `show_from_query` currently finds matching rows, groups the entire vector, then `select_from_group` returns the earliest entry. Keep that grouping out of the editor selection path. Compute `series_days` from the full fetched window for the chosen calendar and series, including dates hidden by search. `-D` bounds immediate inspection. The stored series note still applies beyond that day.
4. **Reuse the writer.** Pass the chosen candidate and resolved scope once through `present_candidate`, `current_scope_text`, `edit_text` and `write_one` in `note/write.rs`. Separate the edit session’s seed from the draft and pass its expected record to the write service. Preserve `rebuild_candidate`, validation, dry run, canonical no-op, journal append and `apply_if_possible`. Do not route through `ack.rs::fetch_queue`, `save_session_note` or another `bob` subprocess. The queue discards answered, owned and ended events. The session writer has different clear and receipt needs.
5. **Compare before appending.** A seed read must distinguish missing, cleared, live and unreadable. Propagate I/O errors instead of `load_notes(...).unwrap_or_default()`. Keep malformed-line diagnostics and the existing hold policy. For ordinary edits, an unchanged draft relative to the seed must produce no write, even if another writer has since edited it. Keep `-A -e` separate because its initial text comes from Google. For a changed draft, recheck the exact calendar/event and membership before a real write. If cancelled, missing, moved or materially changed, keep the draft, explain the change and require a fresh decision. A lookup failure cannot justify a clear.
6. **Close the local race.** Hold Bob’s exclusive vault maintenance lock briefly around reloading the winning scope record, comparing it with the captured record and appending once. Compare the full folded record including text, host, timestamp and clear state. Two different edits can share a second-resolution timestamp. If the proposed value already won, return unchanged. Otherwise on conflict, offer to reopen with the draft above the scissors and fresh saved text below, or cancel. Retry against the new base only after explicit review. Enroll all local note appenders, including the ack session and by-key clears, in the same critical section. Release before any prompt, network operation or `sync::apply_note_day`, which can take the lock itself. See `journal.rs:895–954,1011–1048`, `pref_journal/mod.rs:106–165`, `ob.rs:800` and `gcal/sync.rs:639`. This protects cooperating local writers. Independently offline hosts still merge by the established last-writer order. The local check cannot see a remote edit that has yet to sync.
7. **Preserve outcome evidence.** `preview` in `note/write.rs` renders a proposed occurrence. `apply_one_if_possible` treats both written and unchanged days as applied. `sync.rs:805,862–893` reduces kept edits to warnings and returns day status. For a specific “kept your bullets” message, carry the keyed `plan.kept` flag internally before formatting. Never parse warning text or assume no warning means exact agreement. Replace the unconditional Google fallback in `print_result` on clear. Keep the current JSON status vocabulary.

### Alternatives and costs

| Approach | What it buys | Why I would choose or decline it |
| --- | --- | --- |
| Improve hints only, or number the printed list for a later command | Small patch | Still requires a second lookup. A new invitation can renumber rows between commands. |
| Add “show reviewed” to `ack` | Reuses the review cards | Mixes “I agree” with “change my note”, misses owned meetings and invites confusion between the two recurring defaults. |
| Launch an external fuzzy finder or build a live full-screen browser | Better for sustained browsing across hundreds of rows | Adds a runtime dependency or terminal lifecycle work. Start with local line filtering. Revisit if representative users routinely need repeated searches or multiple edits per session. |
| Make `note -e` the picker and keep the ordinary editor | Solves the observed failure and works over SSH | One extra Return compared with a live picker. A 90-day fetch can be slow. `-D` provides a bounded path. |

### What would convince me to ship

- Recreate the clip with one live note and two unavailable records. Assert one choice before editing, no orphan lookup, no cleanup action, no private prose in the picker. Repeat with **zero** notes and one acknowledged event. Saving adds one `gcal.note`, no new `gcal.ack`.
- Test two calendars with the same title, renamed and moved exceptions, two same-day occurrences, both scopes, series-only inheritance and `-0`. Assert exact editor seed, exact appended key, correct full-window series days and unchanged neighboring records.
- Exercise filtering and pagination on 90 repeats. Assert no network requests while navigating, no event selection on bad input, blank, EOF or quit, and no write on validation refusal, editor failure, dry run, stale seed, unreadable journal or incomplete fetch. Simulate the competing editor append in the test harness.
- Cover waiting, non-writer, kept edits, partial series failure and successful save with failed sync. Check the actual journal and daily bytes alongside the receipt. Snapshot 48- and 80-column output, marked calendars, wide characters and plain mode. Use `tests/gcal_note_cli.rs`, `tests/gcal_notes.rs`, the PTY pattern in `tests/gcal_ack_tty.rs` and existing JSON fixtures.
- Put `bob gcal note -e` near the top of both help examples (`src/native/gcal/cli.rs`), the note list and the empty ack queue. Update `docs/gcal-notes.md` and `docs/guides/plan-events-you-dont-own.md`. Run `just docs-gen` and `just docs-check`. Validate with the person who filed the task using “add a note to a meeting you reviewed yesterday” and “change only next Friday”. Success means no ID copying and correct scope on the first try.

## Recommended solution

**Ship `bob gcal note --edit` as a one-shot, date-grouped picker for private event notes.** Let people recognize the meeting, choose its actual date and edit only the intended scope in their familiar editor. Put the occurrence-selection tests and stale-write guard in the same release. Pair it with an accurate `--list` hint and a receipt that distinguishes saved text from the daily note’s outcome. Keep acknowledgement review, Google event editing and attachment handling separate.
