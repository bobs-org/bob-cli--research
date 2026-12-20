# Edit private event notes from `bob gcal`: consolidated design

*Lead consolidation · 2026-12-20 · task `bob.md#^ez-event-task-note-edits` ·
merges `__cdx`, `__cld`, `__grk`, `__gem` plus the lead's own verification.*

## Verdict: build

Build it, in two phases, inside `bob-cli` only:

1. **Phase 1 — stop the silent slip and open the door.** A route-lookalike guard that
   asks before saving `love` as a bullet, an effect line after every save that names
   the resulting root, and `bob gcal note -e` with no selector opening a numbered,
   day-grouped picker on a TTY instead of exiting 2. Plus `b` (back) in `bob gcal ack`
   and escape-sequence parsing so arrow keys stop quitting the session.
2. **Phase 2 — one card, two walks.** Extract the `bob gcal ack` card and raw-key
   session into a shared module; give `note` a browse walk over the same card with
   note keys (`e` edit, `n` add a line, `c` clear, `S` scope, `o` open, `u` undo,
   Esc/`q` back). Acked, noted, unacked, owned, and orphaned events all become
   reachable from one list.

No new crates, no alternate-screen TUI, no `fzf`, no Google writes, no storage or
JSON-schema changes. The journal, grammar, precedence, and Mac Capture contract stay
byte-identical (one additive JSON warning kind).

**Separate from the feature, today:** two upcoming events still carry this morning's
bad bare-word notes and will land wrong (see [Immediate remediation](#immediate-remediation)).

## What the task actually is

The task block (`bob.md:58`) says only *"Make it way easier to edit event task notes
with `bob gcal`!"*. Its evidence:

- **The Nov 30 clip** (`file/clip-20261130-121104-…`): `bob gcal note --edit` →
  `error: choose an event before writing a private note · hint: use a title query or
  -i <event-id>`. Bryan then ran `--list`, which numbered nothing, offered no edit
  command for the live note, and offered orphan cleanup only as commands built around
  26-character Google IDs. Verified: the error path is `missing_event` at
  `src/native/gcal/note.rs:403`.
- **The superseded task** `^edit-acked-events` (*"Add support … for editing notes on
  acked events!"*, filed 07:11 today, cancelled 09:36 as superseded). Acked events are
  therefore **in scope**, including acked events with no note yet.
- **The journal forensics** (cld/gem, independently re-verified by the lead against
  `~/bob/.bob/gcal/*.jsonl`): 12 `gcal.note` records since Nov 11, all scope `event`,
  all from the Mac (the only credentialed writer host). **All 12 were meant to set a
  root**; 9 begin with `@job`/`@love`/`@abby`, and the 3 newest — saved 07:03–07:05
  this morning during `bob gcal ack` review — are the bare words `love`, `love`,
  `kelly`. Each saved as a prose **bullet**, the root fell through to `meet_inbox`,
  the save counted as an ack so the events left the queue, and six minutes later
  Bryan filed `^edit-acked-events`. **Zero notes have ever been edited; zero explicit
  `gcal.ack` receipts exist on any host** — the note *is* how Bryan acks.

"Event task notes" means the **private event note**
(`decisions:private-event-notes-beat-google-per-field`): Bob-only, vault-journaled
description text keyed by the Google event, beating Google per field (this event →
series → Google). It does **not** mean the Event Task's projected bullets in the
daily note (a projection with one follow-until-edited ownership rule,
`decisions:gcal-root-follows-google-until-edited`), and not an ordinary Note Bullet
typed under a task. The linked `^gcal-add-edit-from-cli` (edit *Google's own* events,
attach refs) needs a write-scoped grant that reopens
`decisions:bob-gcal-is-read-only-and-proposes-once`; it stays a separate, blocked
sibling.

## Is this a good idea? (critique)

**Yes — and the task as written treats the symptom.** All four researchers say build;
the two that read the journal (cld, gem) found the deeper truth, which the lead
confirmed: editing never happens not because notes are always right (25% of them are
wrong right now) but because the write path fails silently and the fix path is
hidden. The single highest-value change is not the picker — it is catching the
missing `@` at the moment of typing and printing what the note actually did. The
picker and card then handle the honest remainder: plans change, buffers get added
later, orphans need clearing.

The feature is cheap relative to value: the matcher, scope prompt, `$EDITOR`
scissors flow, validation, span colors, time rail, card renderer, raw-key session,
PTY test harness (`tests/gcal_ack_tty.rs`, `BOB_GCAL_ASSUME_TTY`), and fake-gog
fixture all exist. The work is composition plus one extraction refactor.

## Defects verified by the lead

Every claim below was checked directly in the workspace at `746677ae1` (file:line
may drift a few lines from the reports' baselines).

| # | Claim (source) | Verified |
| --- | --- | --- |
| 1 | `-e`/`-c`/`-A` with no selector exit 2 `missing_event` (all) | `note.rs:403` ✅ |
| 2 | `warn_prose` warns on `#unknown`, bare `@`, buffer lookalikes — never on a prose line that *is* a valid route (cld, gem) | `note/write.rs:1381–1415` ✅ |
| 3 | `normalize()` enters directive parsing only when the **first** token is a directive, so `love -30 Drive` turns the *whole line* — including `-30` — into one prose bullet (gem) | `note/write.rs:997–1040` ✅ |
| 4 | `save_session_note` never forwards grammar warnings (`note.warnings`) and discards `apply_if_possible`'s status detail: `let (_, _, _, sync_warnings) = …` (gem) | `note/write.rs:424` ✅ |
| 5 | Ack session: `KeyRead::Byte(0x1b)` quits, so an arrow key (`ESC [ A`) quits the session (cld) | `ack.rs:2837` ✅ (code-level; cld did not PTY-reproduce) |
| 6 | Nine call sites read the note journal with `load_notes(vault).unwrap_or_default()`, so an unreadable journal presents an existing note as **empty** — an edit then overwrites or clears it (cdx) | `note.rs:602,816,1118,1602,1720,2446,2553`, `write.rs:104,1933` ✅ |
| 7 | `bob gcal note -a` human list: header counts every event as a "private note" and unnoted rows print scope `this event` (cdx observed, gem located) | `note.rs:2830` (`count = listed.len()`), `:2851` (`_ => "this event"`) ✅ |
| 8 | `lookup_orphans` re-parses raw journal lines; `seen.contains` makes the **first** record per key win (ignoring later edits/re-creates, despite a last-writer comment), capped at 25 lookups | `note.rs:1108–1280` ✅ (cap at `:1276`) |
| 9 | A selected occurrence routed back through series grouping opens the wrong instance (`note -e -s event special` opened Friday's Team Sync when only Saturday matched) (cdx) | Empirically reproduced by cdx against a fake-gog PTY rig; code path `show_from_query`/`select_from_group` (`note.rs:1870,2084`) matches. Treat as confirmed. |
| 10 | 12/12 journal notes set roots, 3/12 are bare-word slips, 0 edits, 0 `gcal.ack` receipts (cld, gem) | Vault journal ✅ (counts reproduced exactly) |

cdx additionally demonstrated, in a disposable-vault rig: an editor that writes
without changing its buffer can append stale text over a newer record; clearing the
event scope prints "Google's description decides again" even when a series note
still supplies values; and the post-save receipt is easy to mistake for the final
daily-note row when a hand edit was kept. These shape the reliability requirements
below.

## Where the reports split, and the rulings

### 1. What does bare `bob gcal note` do on a TTY?

cdx and grk: keep the static list; gem: open the workbench (symmetry with `ack`);
cld: browser in phase 2, flagged as a `!` question for Bryan.

**Ruling: keep bare `bob gcal note` as the static list**, plus one dim TTY-only
footer: `edit: bob gcal note -e`. The session lives on `-e` — the flag Bryan already
typed on purpose in the clip. The bare command is the documented glance
(`docs/guides/plan-events-you-dont-own.md` step 2), grk's CLI-rules reading (a bare
group defaults only to a flag-only read-only member) supports it, and it avoids a
`!` TTY-contract break. The ack-symmetry argument is weaker than it looks: `ack` is
a queue whose bare form *is* the action; `note` is a catalog whose bare form is a
glance. Flipping bare `note` later is a cheap, reversible follow-up if the picker
proves to be what Bryan always wants.

### 2. How ambitious is the interactive surface?

cdx: one-shot cooked-input numbered picker. cld and grk (convergent): raw-key card
session reusing the extracted ack card, scrolling-card house style. gem: full
alternate-screen workbench — double-buffered frame painter, SIGWINCH, tabs, live
per-keystroke preview and Tab completion, background orphan thread.

**Ruling: the middle path.** Phase 1 ships cdx's picker shape (cooked line input:
number opens, words filter, `q` quits — no raw mode needed to fix the clip). Phase 2
ships cld/grk's card session. gem's workbench is genuinely beautiful but buys its
beauty with the largest pile of new, hand-rolled terminal infrastructure in the
codebase for a weekly chore; redraw fragility over SSH/tmux works directly against
the "reliable" requirement, and the scrolling-card idiom *is* the house style.
Harvest gem's supporting material regardless: the enriched scissors template, the
parallel calendar fetch + spinner, the `lookup_orphans` and `-a` list fixes, and the
exact lookalike predicate. Unanimous across all four: no `ratatui`/`crossterm`, no
`fzf`, no new dependencies.

### 3. `n` on a card whose scope already has a note: replace or append?

cld: replace (consistent with ack's `n`), with a "replaces N lines" warning. grk:
append — the same letter on a return visit must not wipe `@job` and a buffer.

**Ruling: append in the browse walk**, footer reads `n add a line`; ack's `n` keeps
its first-write replace semantics (that card is almost always a first write — the
journal shows one record per event). Silently destroying a root+buffer because one
more line was typed is exactly the class of invisible loss this feature exists to
end. Validation should warn when an appended line introduces a second `@route`
(first route wins today). `e` remains the full-control path.

### 4. Who is on the list?

cdx: all eligible occurrences in the 90-day window (measured: 90 recurring repeats
→ a 97-line dump, so pagination required). grk: noted-only by default, `a` toggles
to all. cld: today + next 6 days (all eligible, noted or not) + later notes +
orphans. gem: tabs.

**Ruling: cld's window.** Today (ended events dimmed) + the next 6 local days with
*every* eligible event (noted or not — this is how an acked, un-noted event
surfaces without remembering `-a`), + every later note in the existing 90-day
window, + orphans in a final group. `-D DAY` narrows (past days included), typed
words filter locally, `-a` widens to all eligible 90 days. This covers both failure
buckets (fix a noted event; add a note to an event acked yesterday) while keeping
the common screen short enough to avoid pagination machinery. Eligibility reuses
`note::is_eligible` unchanged.

### 5. Scope handling on recurring events

**Ruling (cdx + cld combined):** pick a specific occurrence first; never send a
picked occurrence back through title search or series grouping (defect #9 — the
selection carries `(account, calendar_id, event_id[, series])` from the fetch to the
writer). Offer This event / All events only for a repeat; when exactly one scope
already holds a note, default to that scope without prompting (cld); otherwise
prompt with This event as the Return default (cdx). Explicit `-s` skips the prompt.

## Adjusted requirements (explicit changes to the task as written)

| # | Adjustment | Why |
| --- | --- | --- |
| R1 | **Route-lookalike guard** (not asked). A prose line that is exactly one token resolving to a valid route for that day — or such a token followed by a directive token (`love -30 Drive`, `job #off`) — raises a new additive `route_lookalike` warning with a suggestion. On a terminal (ack `n`/`e`, picker, card, one-shot TEXT): `` `love` is a route · save it as @love? [Y/n/e] `` before saving. In JSON / off-TTY: warn, never rewrite. The grammar itself never changes — a bare word stays legitimate prose in Google descriptions, so Bob asks rather than reinterprets. | 3 of Bryan's 12 real notes, the three newest, are this exact slip (verified). Prevention beats editing. |
| R2 | **Effect line after every save** (not asked): `✓ Lenny's Birthday · this event · ● love (was meet_inbox) · lands Mon Dec 21` / `… · ≡ 1 bullet · root stays ● meet_inbox (default) · …`. Requires forwarding grammar warnings and the real sync status out of `save_session_note` (defect #4). | The slip was invisible because `✓ Noted · acked` said nothing about the root. The "root stays (default)" form is the backstop for slips R1 cannot catch. |
| R3 | **"Acked events" becomes "any eligible event".** One browse path over acked, noted, unacked, owned, and orphaned events; ack status is a chip, never a filter. Do not re-queue answered events inside `bob gcal ack` (unanimous). | Ack answers "have I looked?"; this answers "change the logistics". Mixing them makes `a` mean two things. |
| R4 | **Edit the private note, never the projection.** The session never writes `## Events` rows; docs call the feature "edit a private event note". | `decisions:gcal-root-follows-google-until-edited`; hand-editing the projection freezes it. |
| R5 | **Ack-session repairs ride along** (not asked): `b` back to the previous card, escape-sequence parsing so arrows don't quit (defect #5), a teach line above the `Note ›` prompt, and an empty-queue hint pointing at `bob gcal note -e`. | The slip should be fixable within seconds, where it happened. |
| R6 | **Seed honesty and write guards** (not asked): journal read errors in any write path must propagate, not default to empty (defect #6); unchanged drafts write nothing; a changed draft recompares the winning scope record before appending and re-prompts on conflict; an emptied *existing* note in the new flow confirms `[y/N]`; cleared-scope receipts say what still applies. | cdx demonstrated stale-overwrite, phantom-clear, and misleading-receipt failures locally. Faster discovery would hit them more often. |
| R7 | **Scope: CLI only, contracts frozen.** JSON schema 1 byte-identical apart from the additive warning; Mac Capture unchanged (it may later render `route_lookalike` as a fix-it — separate bead); Obsidian out; `^gcal-add-edit-from-cli` stays blocked and separate; Google stays read-only. | `decisions:mac-capture-is-a-thin-client`, `decisions:bob-gcal-is-read-only-and-proposes-once`. |

## Recommended solution

### Phase 1 — catch the slip, open the door (~1–1.5 days, one PR)

1. **`route_lookalike`** in `note/write.rs::validate` (it already holds the vault,
   day, and resolver): exact-resolve via `parent_notes::resolve_parent` +
   `root::validate_root_candidate`; fire only when the note has no `@route` yet;
   whole-line-token or leading-token-plus-directive forms; `love you` and
   `Call Kelly about dinner` never trigger. Shared `[Y/n/e]` confirm on every TTY
   write surface; additive NoteIssue warning elsewhere.
2. **Effect line** built from the write outcome's effective fields; fix
   `save_session_note` to forward `note.warnings` and the real
   `apply_if_possible` status (defect #4); use it in ack's `persist_note` and all
   new flows. Off the writer host it ends `saved · applies on the next sync on
   <writer>`.
3. **The picker.** On a TTY, `-e` with no QUERY/`-i`/URL branches in `note.rs::inner`
   before `missing_event`: fetch via the existing `resolve_day_filter` /
   `window_range` / `fetch_candidates` (skip `run_list` and `lookup_orphans` — up to
   25 serial lookups don't belong in this path), print the day-grouped numbered list
   (membership per ruling 4), read a cooked line (number opens; words filter; `q`
   quits; EOF cancels — EOF must never mean "row 1"), resolve scope (ruling 5), then
   the existing `present_candidate` → `edit_text` → `write_one` path. Off a TTY:
   still exit 2, with the hint upgraded to name the TTY picker. Prompts on stderr
   (`Styler::detect_stderr()`), results on stdout; quit exits 0, no candidates 2,
   transport failures 1.
4. **Ack session:** escape-sequence parsing in `SessionInput` (on `0x1b`, poll
   ~30 ms via the existing `has_data` for CSI continuation; only a lone Esc quits),
   `b` back, teach line, empty-queue hint.
5. **Seed honesty:** replace `unwrap_or_default()` with propagated errors on the
   write-path call sites (defect #6).
6. **List truth:** fix the `-a` header and unnoted scope label (defect #7); add the
   dim `edit: bob gcal note -e` footer on TTY; correct hint text.

### Phase 2 — one card, two walks (~2–3 days)

1. Extract the card renderer, key loop, raw guards, and persistence from `ack.rs`
   (3,100 lines) into a shared `gcal/session.rs`, behavior-frozen under the existing
   PTY tests.
2. The picker's list becomes a browse walk: opening a row renders the shared card
   plus a **note block** (canonical text through the existing span colors), the time
   rail, and the `lands as` preview. Keys: Return/`e` edit in `$EDITOR`, `n` add a
   line (ruling 3), `c` clear with `[y/N]`, `S` scope toggle (so `s` keeps one
   meaning), `a` ack (only on unacked cards), `A` adopt (only on ⚑ cards, empty
   scope), `o` open, `u` undo (in-memory, single-step; a first-note undo appends a
   clear and honestly reports `this event stays reviewed (note history)`), `j`/`k`
   or arrows next/prev, Esc/`q`/Ctrl-[ back one layer then quit
   (`decisions:q-and-ctrl-bracket-mirror-esc`), `?` help. After a save: effect line,
   return to the refreshed list — no auto-advance (this is a catalog, not a queue).
3. Orphans: clear-only cards (no editor, no rail), existing by-key clear, `u` armed.
4. **Stale-write guard:** before an append, reload and compare the winning scope
   record against the seed snapshot; on conflict keep the draft (offer reopen with
   fresh text below the scissors) — per cdx, ideally inside the existing vault
   maintenance lock, released before any prompt/network/sync call. Local writers
   only; offline hosts still merge last-writer.
5. **Enriched scissors** (gem B4 + cdx seed rules): seed exactly the selected
   scope's canonical text; below the scissors show scope (`THIS EVENT` /
   `ALL EVENTS`), event identity, the sibling scope's text and inherited directives
   as *read-only context* (never editable seed), the effective result, Google's
   description summary, valid top-level routes, and the grammar cheat sheet. Keep
   the exact `EDITOR_SCISSORS` delimiter so parsing and tests hold.
6. Receipts that tell the truth (cdx): saved vs. daily-note outcome separated; "kept
   your edited bullets" from the keyed plan flag, never parsed from warning text;
   clear receipts name the cleared scope and what remains; sync failure after a
   successful save says the note is saved and names the retry command.

### Supporting fixes (either phase, independent commits)

- `lookup_orphans`: iterate via the journal book, latest-record-wins (defect #8),
  newest-first under the 25-lookup cap; keep it out of the picker path.
- Parallel calendar fetches behind the existing `Spinner` (gem B2) — measure cold
  start on the real calendar first (cdx).
- Optional additive `via: note|ack|mac` field on `gcal.note` records so the next
  forensic pass can tell which surface wrote a note (cld; lowest priority).

### Release and docs

No new subcommand, no new flag (gem's `-n` is dropped; `-D`/`-a` suffice). With
bare `note` unchanged, nothing here is a CLI contract break, so no `!` commit under
`decisions:bob-cli-releases-ride-a-daily-train`; the JSON warning kind is additive.
Docs: `docs/gcal-notes.md` (picker, browse walk, `route_lookalike`, effect line),
`docs/gcal-acks.md` (`b`, arrows, hint), one paragraph in
`docs/guides/plan-events-you-dont-own.md`, help examples in `gcal/cli.rs`, then
`just docs-gen` + `just docs-check`. Propose one new decision record at
implementation time: *"Interactive note surfaces ask before a route name becomes
prose"* (rejected alternatives: grammar change, silent warning, hard refusal).

### Test strategy (merged)

- Unit: lookalike predicate (positive: `love`, `kelly`, `love -30 Drive`, aliases,
  case; negative: `love you`, `Call Kelly about dinner`, a route invalid that day).
- `tests/gcal_note_cli.rs` under `BOB_GCAL_ASSUME_TTY` + fake gog: no-selector TTY
  picker lists and edits by **event id** not title; two same-title events stay
  distinct; renamed/moved series exception opens the right occurrence (defect #9
  regression); scope default when one scope holds a note; `n` appends; empty new
  note cancels; emptied existing note confirms; unchanged draft writes nothing; off
  TTY exits 2; `-f json -e` unchanged; bare `note` still prints the catalog;
  `-l -a -f json` byte-identical (Mac contract).
- PTY (`tests/gcal_ack_tty.rs` pattern): `n love ⏎ ⏎` saves `@love`; `n love ⏎ n`
  keeps the bullet; `b` returns to the previous card; `ESC [ A` does not quit;
  browse-walk edit/undo/scope-toggle/orphan-clear round trips.
- Failure injection: unreadable journal (a directory named `broken.jsonl`) blocks
  the edit instead of seeding empty; competing append between seed and save keeps
  the draft; validation refusal, editor failure, and dry run write nothing.
- Snapshot 48- and 80-column output, `NO_COLOR`, wide characters; sanitize control
  characters in external titles.

## Immediate remediation

Verified still present in the journal: the 07:03:45 and 07:03:52 records hold bare
`love` notes on events landing **Mon Dec 21** (Lenny's Birthday) and **Thu Dec 24**
(Christmas Eve party @ Jenny's); they will project a stray `love` bullet and leave
the root at `meet_inbox`. Run on the Mac (the writer host):

```sh
bob gcal note -i b5g9a277620821njvq7gmge2p0 -- @love   # Lenny's Birthday · Mon Dec 21
bob gcal note -i tkbtcl86ce782ut6p7n0r0u914 -- @love   # Christmas Eve party · Thu Dec 24
```

Kelly eyebrows (today) was already hand-fixed on the row;
`bob gcal note -i lggn8g935qe50dcqrsh5rps3h0 -- @kelly` would make the record honest
but is optional.

## Open questions, each with a recommended default

1. **Bare `bob gcal note` on a TTY** — default: stays the static list with a dim
   edit hint; the session lives on `-e`. Revisit only if Bryan finds himself always
   typing `-e`.
2. **`n` on an existing note in the browse card** — default: append
   (`n add a line`); `e` for rewrites; ack's first-write `n` unchanged.
3. **gem's live inline workbench (alt screen, Tab completion, live preview)** —
   default: no; re-evaluate only if the phase-2 card session proves insufficient in
   real use.
4. **Window flag parity (`-n` like `ack`)** — default: no new flag; `-D` and `-a`
   cover narrowing and widening.
5. **Additive `via` journal field** — default: yes, lowest priority, additive only.
6. **Mac Capture fix-it for `route_lookalike` + orphan clearing in Command-E** —
   default: separate follow-up bead(s), not this plan
   (`decisions:mac-capture-is-a-thin-client`; cross-repo coupling).
7. **Phase-1-only ship?** — default: no; phase 1 alone fixes the clip but leaves
   return visits (buffers added later, orphan sweeps) on the slow path. Ship both;
   they are separable PRs riding separate train days.

## Governing decisions

`decisions:private-event-notes-beat-google-per-field` (the object and its one
ownership rule), `decisions:bob-gcal-is-read-only-and-proposes-once` (no Google
writes), `decisions:gcal-root-follows-google-until-edited` (projection stays a
projection; kept-edit reporting), `decisions:calendar-events-are-daily-note-event-tasks`,
`decisions:buffer-reasons-ride-description-bullets`,
`decisions:event-buffers-widen-the-span` (why late note edits may not reach badges),
`decisions:gcal-force-resets-the-day` (never force-reset to make an edit appear),
`decisions:mac-capture-is-a-thin-client` (schema 1 frozen),
`decisions:q-and-ctrl-bracket-mirror-esc` (close-key layering),
`decisions:bob-cli-releases-ride-a-daily-train` (phasing and `!` marking).

## Source reports

- `gcal_private_note_editing__cdx.md` — disposable-vault reproduction rig; the
  wrong-occurrence, stale-write, unreadable-journal, and receipt findings; picker
  interaction spec; command contract table; acceptance tests.
- `gcal_private_note_editing__cld.md` — journal forensics; route-lookalike guard and
  effect line; "one card, two walks"; ack `b`/escape fix; remediation commands.
- `gcal_private_note_editing__grk.md` — the three-objects disambiguation; CLI-rules
  case for keeping bare `note` a list; append-not-replace `n`; orphans clear-only;
  identity-preservation rules.
- `gcal_private_note_editing__gem.md` — timeline reconstruction; `normalize()`
  first-token and `save_session_note` defects; `lookup_orphans`/fetch/list bugs
  (B1–B5); enriched scissors template; exact lookalike predicate; workbench design
  (declined) and its harvestable parts.
