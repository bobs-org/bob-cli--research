# Make private event notes easy to edit from `bob gcal`, and hard to get wrong

*Research report · cld · 2026-12-20 · task `bob#^ez-event-task-note-edits`*

## TL;DR

- **The vault journal shows the real problem.** Since Nov 11, Bryan has saved 12
  private event notes. All 12 were meant to set a root, and none of them has ever
  been edited. Bob has no explicit ack receipt (`gcal.ack`) from any host, so the
  note *is* how he answers the ack queue. The three most recent notes, saved this
  morning at 07:03–07:05 during review, are `love`, `love`, and `kelly` with no `@`.
  Bob saved each one as a prose **bullet**, and the root fell through to the
  default. Saving them also counted as an ack, so all three events left the
  `bob gcal ack` queue. Six minutes later Bryan filed "Add support … for editing
  notes on acked events". On Nov 30 he had already hit `bob gcal note --edit` →
  `error: choose an event before writing a private note`.
- **Is this a good idea? Yes, but the task as written treats the symptom.** Editing
  is hard. The bigger problem is that Bob's most common write, "send this event to
  area X", fails silently when the `@` is missing. The ack session then hides both
  the result and any way back. I would fix the write path first and then make
  editing easy, all in the house style of the existing `bob gcal ack` cards. No
  full-screen TUI.
- **Recommendation: one event card, two walks.** It ships in two phases:
  1. **Catch the slip and show the effect** (small, ships first). A note line that is
     just a route name (`love`) gets a new `route_lookalike` warning. On a terminal,
     Bob asks `` `love` is a route · save it as @love? [Y/n] `` before saving. Every
     save prints an effect line such as `● love (was meet_inbox)` or
     `root stays meet_inbox`. `bob gcal note -e` with no event opens a picker instead
     of exiting 2. The ack session gains `b` (back), and arrow keys stop quitting it.
  2. **The note browser.** On a terminal, bare `bob gcal note` lists this week's
     events grouped by day, plus later notes. Type a number to open an event, or
     words to filter. The opened card is the **same card** `bob gcal ack` renders,
     with note keys `e n c s o u` and Esc to go back. Acked, noted, and un-noted
     events are all reachable, so "acked events" stop being a special case.
- **Do this today, separately from the feature:** two upcoming events still carry the
  bad notes and will land tomorrow and on Thursday with a stray `love` bullet and the
  wrong root (commands in [§ Immediate remediation](#immediate-remediation)).

---

## 1. What the task says, and how I read it

```text
- [*] #task Make it way easier to edit event task notes with `bob gcal`!  ^ez-event-task-note-edits
	- 🪢 LINKS: [[#^gcal-add-edit-from-cli]]
	- 🪢 LINKED FROM: [[#^edit-acked-events]] (superseded by)
	- [[file/clip-20261130-121104-…]]
```

- The superseded task (created 07:11 today, cancelled 09:36) reads: *"Add support to
  the `bob gcal` command for editing notes on acked events!"*
- The clip (Nov 30) shows:

  ```text
  ❯ bob gcal note --edit
  error: bob gcal note: choose an event before writing a private note
    hint: use a title query or `-i <event-id>`
  ❯ bob gcal note --list
  ✎ 1 private note · next 90 days
    Mon Nov 30 15:00-16:15  Bryan Bugyi and Colton Flowers    this event  ● job  −15m  on today's note
    ⚠  Interview with PermitFlow   this event  no longer on your calendar · bob gcal note -c -i dv7j…
  ```

- The linked task `^gcal-add-edit-from-cli` (create and edit *your own* Google events
  from the CLI, with refs) is a different feature. It would need a write-scoped
  Google grant, which reopens `decisions:bob-gcal-is-read-only-and-proposes-once`.
  It is a sibling, not a dependency, and I leave it out of scope.

"Event task notes" therefore means **private event notes**
(`decisions:private-event-notes-beat-google-per-field`): Bob-only description text
that shapes an Event Task's root, buffers, clock tag, and bullets. It does not mean the
hand-written child bullets under an Event Task row. Those are already easy to edit in
Obsidian. Yesterday's `Korean Donuts + Trader Joes` row has one.

## 2. Evidence: what actually went wrong

### 2.1 The note journal (`.bob/gcal/*.jsonl`)

All 12 `gcal.note` records live in the Mac's journal (`kellys-macbook-pro-local`).
The Mac is also the only host with Calendar credentials. On apollo,
`bob gcal note -l -a` reports that no OAuth client is stored.

| Measure | Count | Note |
| --- | --- | --- |
| Notes saved (Nov 11 → Dec 20) | 12 | all `scope: event` |
| …meant to set a root | **12 / 12** | 9 as `@job`/`@love`/`@abby`, **3 as a bare word** |
| …with a before-buffer reason (`-30 …`, `-15 …`) | 6 / 12 | always "prepare" / "walk home" logistics |
| …with an after-buffer, clock tag, or intended prose | 0 | |
| Series-scope notes | 0 | |
| Clears | 0 | |
| **Edits of an existing note** | **0** | every event has exactly one record |
| Explicit `gcal.ack` receipts, all hosts | **0** | the note *is* the ack for Bryan |

The three newest records:

```text
2026-12-20T07:03:45  event  'love'   Lenny’s Birthday               (Mon Dec 21 07:30)
2026-12-20T07:03:52  event  'love'   Christmas Eve party @ Jenny’s  (Thu Dec 24 15:00)
2026-12-20T07:05:10  event  'kelly'  Kelly eyebrows                 (Sun Dec 20 08:30)
```

Two saves on different events only seven seconds apart look like the one-key ack
session: `n`, type `love`, Return, next card. The journal does not record which
surface wrote a note (§ 7.3). Today's Kelly eyebrows `gcal.row` confirms the damage:
`note.fields: ["bullets"]` and `root: {source: "default", value: "meet_inbox"}`. The
note contributed a bullet, not a root. The vault row now reads `[root:: kelly]` with
no `kelly` bullet, so Bryan evidently fixed it by hand in Obsidian.

### 2.2 Why the slip was invisible, and why it stuck

Reading `src/native/gcal/ack.rs` and `src/native/gcal/note.rs` shows five gaps:

1. **No hint at the point of typing.** The `n` key prompts a bare `Note › `
   (`do_note_line`). Nothing on the prompt says that a route needs `@`.
2. **No warning for this lookalike.** `warn_prose` (`note/write.rs:1381`) warns about
   `#unknown`, a bare `@`, and `+30min`-style tokens, but not about a prose line that
   *is* a valid route name. Warnings also print only after the save.
3. **No visible effect.** After a save, `persist_note` prints
   `✓ Noted Lenny’s Birthday · event scope · acked` and the writer hint, but not the
   resulting root or bullets. By contrast, `bob gcal note … TEXT` does print the rail
   and the "lands as" row.
4. **No way back.** A nonempty note answers review (`noted`), so the card is marked
   `Done` and the queue moves on. `bob gcal ack` has no back or undo key. The
   November ack synthesis listed `u` as "undo-last if implemented", and it was never
   implemented.
5. **The editing path needs recall.** `bob gcal note -e` with no event exits 2
   (`note.rs:401`). Fixing a note means remembering a title fragment
   (`bob gcal note lenny -e`) or pasting a Calendar URL. The `-l` list prints rows
   but does not let you act on them. For orphans it prints a clear command. For live
   notes it prints no edit command.

There is also a latent key-handling bug. `SessionInput::read_byte` returns raw bytes,
and the loop treats `0x1b` (Esc) as quit. An arrow key sends `ESC [ A`, so pressing ↑
or ↓ in `bob gcal ack` should quit the session. I have not reproduced this in a PTY,
but it follows directly from the code. It has to be fixed before any arrow-key
navigation ships.

### 2.3 The Mac already solved most of this

Bob Mac Capture's **Event note mode** (Command-E,
`docs/reference/mac-capture/event-notes.md`) already has:

- a day-grouped picker over `gcal note -l -a`;
- live span highlighting with red underlines and suggestions;
- a live "lands as" preview and a time rail;
- a scope toggle, clear, and Command-Z undo.

The CLI is the surface Bryan actually uses at review time. The weekly
`gtd_daily.md` chore is `#terminal`: *"run `bob gcal ack -n 7` · a ack · n note ·
s skip"*. The CLI has none of the Mac's affordances. The goal is therefore **CLI
parity in the CLI's own idiom**, not a new concept.

```mermaid
---
title: "Where can a mistyped note be fixed?"
accTitle: "Today's dead end versus the proposed paths"
accDescr: "Today a bare route word saves as a bullet and the event leaves the ack queue, so fixing it needs a remembered title. The proposal catches the word before saving and adds a back key and a note browser."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 14
    wrappingWidth: 190
---
flowchart TB
  subgraph PROPOSED["Proposed"]
    direction TB
    P1["`**Ack card**<br/>n opens Note prompt`"]
    P2{{"`**Names a route?**`"}}
    P3["`**Saved as @love**<br/>effect line shows root`"]
    P4["`**Note browser**<br/>pick a row, edit`"]
    P1 -->|"types love"| P2
    P2 -->|"Enter: @love"| P3
    P3 -.->|"b: back"| P1
    P3 -.->|"later"| P4
  end
  subgraph TODAY["Today"]
    direction TB
    T1["`**Ack card**<br/>n opens Note prompt`"]
    T2["`**Saved as a bullet**<br/>root stays default`"]
    T3["`**Leaves the queue**<br/>a note counts as ack`"]
    T4["`**Fix needs a title**<br/>bare -e exits 2`"]
    T1 -->|"types love"| T2
    T2 -->|"prints Noted"| T3
    T3 -->|"later"| T4
  end
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class T2,T3,T4 risk
  class P2 decision
  class P3,P4 outcome
  class P2 proposed
  class P4 proposed
  style TODAY fill:none,stroke:#C0392B
  style PROPOSED fill:none,stroke:#2E7D4F
```

*Figure 1. Today, a missing `@` saves a bullet, the event leaves the ack queue, and
fixing it requires recalling the event's title. The proposal catches the slip before
saving, adds a back key, and adds a browser for later edits. Dashed shapes and lines
are new. Rendered with mermaid-cli 12.0.0 at 665 × 743 px (98% fit).*

## 3. Critique: is this a good idea?

**Yes. It is worth doing now, and it is cheap relative to its value:**

- Private notes are the *only* way to set a root or buffer on an event Bryan doesn't
  own. He uses them every week.
- The data says editing never happens. That is not because notes are always right:
  25% of them are wrong right now. Edits never happen because the path is hidden.
- Every piece already exists: the matcher, picker, scope prompt, editor with
  scissors, preview, card renderer, raw-key session, and PTY test harness
  (`tests/gcal_ack_tty.rs`). The work is mostly composition plus one refactor.

**Where I would push back on the task as written:**

1. **"Way easier to edit" is downstream of "easy to get wrong".** If the only change
   were a picker, Bryan would still type `love` at Monday's review, still see
   `✓ Noted`, and still find out at the event. Fixing the *write* removes most of
   the reasons to edit at all. Making edits easy then handles the rest: plans change,
   and a buffer gets added later.
2. **"Acked events" is the wrong boundary.** Acked, noted, unacked, and owned events
   all need the same edit path. One browser over upcoming events covers every case,
   so no ack-specific feature is needed.
3. **Don't fork the UI.** `bob gcal ack` already renders a well-designed card (title,
   meta, rail, root and source, buffer, clock, "lands as"). A second card for
   `note` would drift. Extract the card once and give it two walks: the ack walk
   advances after an answer, and the browse walk returns to the list.
4. **Don't build a full-screen TUI.** bob-cli has no TUI dependency. The ack session
   is a hand-rolled raw-key, scrolling "card log", and it is the house style. A
   redraw-based picker brings window-size handling, resize, tmux and SSH quirks,
   and harder PTY tests. All of that works against the goal of reliability. A
   numbered, day-grouped list with "number opens · words filter" input is less
   flashy, but it is robust and scriptable to test. Typography, hue, and alignment
   can still make it beautiful.
5. **Don't change the grammar.** It is tempting to make a bare route word *mean* a
   route. But notes share the description grammar with Google descriptions
   (`decisions:private-event-notes-beat-google-per-field`), where a lone `love`
   line is legitimate prose. Bob should **ask** on a terminal and **warn**
   elsewhere, never silently reinterpret.

## 4. Adjusted requirements (explicit changes)

| # | As asked / implied | Adjusted | Why |
| --- | --- | --- | --- |
| R1 | *(not asked)* | **Catch route lookalikes before saving.** A prose line that is exactly one valid route name, or a route name followed by a directive (`kelly -30 …`), raises `route_lookalike` with suggestion `@love`. On a terminal, Bob asks `[Y/n]` (default Yes) before saving. | 3 of 12 real notes, the most recent three, are this slip. Prevention beats editing. |
| R2 | *(not asked)* | **Every save states its effect in Bob terms:** the root, with its prior value when it changed, the buffers, the bullet count, and where and when the note lands. | The slip was invisible because `✓ Noted · acked` said nothing about the root. |
| R3 | "Easier to edit with `bob gcal`" | **`bob gcal note -e` with no event opens a picker** (phase 1). **Bare `bob gcal note` on a terminal opens the note browser** (phase 2). Off a TTY, and under `-l` or `-f json`, nothing changes. | This matches Bryan's instinct from the clip, and `bob gcal ack` already behaves this way (session on a TTY, list off it). |
| R4 | "…on acked events" | **Any upcoming event**: today (ended events dimmed), the next 6 days, every later note in the 90-day window, and orphans. | One path for every case. The ack status is shown as a chip, not used as a filter. |
| R5 | *(not asked)* | **The ack session gets `b` (back to the previous card) and `u` (undo the last answer).** | A slip should be fixable within seconds, in the place where it happened. |
| R6 | *(not asked)* | **Escape sequences never quit a session.** Arrow keys are parsed, and only a lone Esc backs out. | An existing latent bug, and a prerequisite for any navigation. |
| R7 | *(scope)* | **CLI only.** The Mac gets an additive warning kind that it *may* render as a fix-it. Obsidian is out of scope. `^gcal-add-edit-from-cli` stays separate. | `decisions:mac-capture-is-a-thin-client`; Google stays read-only. |

## 5. Options considered

| Option | What it is | Verdict |
| --- | --- | --- |
| **A. Picker for `-e` only** | Replace the exit-2 path with the existing numbered picker over upcoming events | **Do it, as phase 1.** About a day of work, and it fixes the clip. On its own it doesn't prevent the slip. |
| **B. Full-screen TUI** (ratatui/crossterm) | Cursor-driven list and editor pane | **No.** New dependency, redraw fragility, and it breaks the house style for little gain on a weekly chore. |
| **C. Shell out to `fzf`** | `bob gcal note -l -a` piped to fzf | **No.** It is an external dependency, loses hue and chips, and has no card. Fine as a personal alias, wrong as product. |
| **D. Make a bare route word a route** | Grammar change | **No.** It diverges from Google-description grammar and reinterprets text silently. Use R1's prompt instead. |
| **E. Obsidian "Edit event note" on an Event Task row** | A bob-plugins panel that calls `bob gcal note -f json` | **Later, maybe.** It would need its own editor panel and the Mac-style JSON protocol. Out of scope, and only worth it if the CLI browser still isn't enough. |
| **F. One card, two walks** | Extract the ack card and session. Ack walks the unacked queue; note browses everything | **Recommended** (phases 1 and 2 together). |

## 6. The design

### 6.1 Catch route lookalikes (R1)

**Rule.** After normalization, a **prose** line is a *route lookalike* when one of
these holds:

- it is exactly one token that `parent_notes::resolve_parent` resolves **exactly**
  (not fuzzily) to a route that `root::validate_root_candidate` accepts for that day;
  or
- its first token is such a route and its second token is a directive token (a
  buffer, `#off`, `#on`).

Case-insensitive matching and aliases come free from the resolver. `love you` and
`kelly's party` are **not** lookalikes.

**Surfaces:**

| Surface | Behavior |
| --- | --- |
| Ack session `n` / `e`, `note -e`, browser card `n` / `e`, `note … -- TEXT` on a TTY | Before saving: `` `love` is a route · save it as @love? [Y/n/e] ``. `Y` (the default) rewrites the line to `@love` and saves. `n` saves the bullet as typed. `e` reopens the editor with the draft. |
| `-f json`, off a TTY | Saves as typed, plus a warning `{kind: "route_lookalike", start, end, suggestions: ["love"]}` in the existing NoteIssue shape. Additive, so not a contract break. |
| Mac Capture | Unchanged until it chooses to render the warning as an underline with a fix-it. The Mac never computes it. |

Bob only ever rewrites a line after a keypress the user made. That keeps
reinterpretation explicit and keeps the grammar identical across Google descriptions
and notes.

**Teach at the prompt.** The `n` prompt gains one dim line above it, using the
existing glyphs:

```text
  @route sets the root · -30 reason sets a buffer · anything else is a bullet
Note › love
`love` is a route · save it as @love? [Y/n/e] ⏎
✓ Lenny’s Birthday · this event · ● love (was meet_inbox) · lands Mon Dec 21 · acked
```

### 6.2 Every save prints its effect (R2)

The effect line replaces `✓ Noted X · event scope · acked` in the ack session and
appears on every save the browser makes. It is built from the write path's existing
`effective` fields (root and source, buffers and reasons, contributed fields, status):

```text
✓ Lenny’s Birthday · this event · ● love (was meet_inbox) · −30m Leave early · lands Mon Dec 21
✓ Lenny’s Birthday · this event · ≡ 1 bullet · root stays ● meet_inbox (default) · lands Mon Dec 21
✓ Kelly eyebrows · this event · ● kelly · ↻ applied to 2026/20261220.md · your [root::] edit wins
```

The second form, "root stays … (default)", is the reliability backstop for slips R1
cannot catch. The third form reuses the sync report Bob already produces on the
writer host (`kept_root`).

### 6.3 `bob gcal note -e` with no event: the picker (R3, phase 1)

On a TTY, `-e` with no QUERY, `-i`, or URL fetches the browser's event set (§ 6.4)
and prints it as a numbered, day-grouped list. Picking a row then follows the
existing path: scope prompt (if recurring), the editor seeded with the current note,
validation, R1, save, and the R2 effect line. Off a TTY the command still exits 2,
with a better hint:

```text
error: bob gcal note: choose an event before writing a private note
  hint: on a terminal, `bob gcal note -e` opens a picker; here pass a title query or `-i <event-id>`
```

Recurring events get one quality-of-life default. When exactly one scope already has
a note, edit **that** scope by default instead of prompting. When neither or both do,
keep the current This event / All events prompt.

### 6.4 The note browser (R3, R4, phase 2)

Bare `bob gcal note` on a TTY becomes a browser. `-l` keeps the static list on a TTY,
and output off a TTY and under `-f json` is byte-identical to today.

**Event set:** today (events that have ended are dimmed), the next 6 local days
(matching the ack default `-n 7`), every **later note** in the existing 90-day window,
and **orphans** (`⚠ no longer on your calendar`). `-D DAY` narrows to one day, and a
QUERY pre-filters. Eligibility reuses note's rule: timed, busy, under 24 h, answered
Yes or Maybe, or still awaiting a reply.

**Illustrative screen** (today's real events; other times are placeholders):

```text
✎ Event notes · Sun Dec 20 – Sat Dec 26 · 3 need a look

Today · Sun Dec 20
   1  08:30–09:00  Kelly eyebrows                  ✎ ≡1 ⚠    ● kelly        ended
   2  19:00–20:00  YESTERcades                               ● abby

Tomorrow · Mon Dec 21
   3  07:30–…      Lenny’s Birthday                ✎ ≡1 ⚠    ● meet_inbox

Thu Dec 24
   4  15:00–…      Christmas Eve party @ Jenny’s   ✎ ≡1 ⚠    ● meet_inbox   🔔

Later notes
   5  Tue Jan 12 11:30  …                          ✎ −30m    ● job

⚠ 3 notes read a route name as a bullet · open one to fix it
open # · filter words · q quits ›
```

**Visual language.** It reuses glyphs Bob already uses, so the screen reads as part
of the same product:

- `✎` marks a note, followed by its summary: hue dot, buffers, and `≡N` bullets. Note
  text appears only on the card. This keeps today's rule that listings never show
  note words.
- `●` is the effective root, in its area hue.
- `↻` marks a recurring event. `🔔` marks one still unacked (external and
  unanswered). `⚑` marks Bob lines in the organizer's description that Bryan should
  adopt. `⚠` marks a route lookalike, or an orphan in the orphans group.
- Columns align by display width (`unicode-width` is already a dependency). Day
  headers are bold, ended rows are dim, and calendar marks prefix titles exactly as
  `bob gcal list` does.

**Input.** The prompt reads a cooked line, as the existing pickers do:

- A **number** opens that event's card.
- **Words** filter the list and reprint it, using note's matcher: every word must
  appear in the title, exact matches rank first.
- An empty line or `q` quits.

The prompt never uses incremental redraw. It works the same over SSH, in tmux, and in
tests.

### 6.5 The event card (shared with `bob gcal ack`)

Extract `render_card`, the key loop, and `persist_*` from `ack.rs` (3,100 lines)
into `gcal/session.rs`. Both walks then render the same card, which adds a **note
block** showing the current text with span colours. Those are the same span kinds
the JSON already returns: route in its hue, buffers in accent, prose plain, invalid
red.

```text
Lenny’s Birthday                                          3 of 5 · this event
Mon Dec 21 07:30–… · from … · Yes

  ✎ love                                    ⚠ a route name read as a bullet · f → @love

  ├─ rail ─┤
  root meet_inbox (default) · no buffer · on-clock · ≡ 1 bullet

lands as
  - [ ] #task **0730-…** Lenny’s Birthday [📅](…) [root:: meet_inbox] ^lennys-birthday
      - love

e edit   n line   f fix   c clear   S scope   o open   u undo   j/k next/prev   ⎋ back   ? more
```

| Key | Browse walk | Ack walk |
| --- | --- | --- |
| `e` | Edit this scope's note in `$VISUAL`/`$EDITOR` (scissors and cheat sheet as today) | same |
| `n` | One-line note. **Replaces** this scope's note. The prompt header says `replaces 2 lines` when relevant | same (the existing `n`) |
| `f` | Apply Bob's lookalike suggestion. Shown only when one exists | same |
| `c` | Clear this scope's note. Asks `[y/N]` and appends a deliberate clear | — |
| `S` | Toggle This event / All events. Recurring events only. Each scope keeps its own text, as on the Mac | — (scope is asked per answer) |
| `a` | Ack. Shown only on 🔔 cards | Ack (existing) |
| `A` | Adopt Google lines. Shown only on ⚑ cards | same |
| `o` | Open in Google Calendar | same |
| `u` | Undo the last mutation in this session | same; also restores the card to the queue |
| `b` | — | Back to the previous card, whether answered or skipped |
| `j` / `k`, ↓ / ↑ | Next / previous event in the filtered list | — |
| `s` | — | Skip (existing). Scope uses `S` so `s` means one thing everywhere |
| Esc, `q`, Ctrl-[ | Back to the list. On the list, they quit | Quit (existing) |
| `?` | Key help | same |

The layering follows `decisions:q-and-ctrl-bracket-mirror-esc`. That decision governs
Obsidian and Mac panels, but its rule fits the CLI too: Esc, `q`, and Ctrl-[ back
out one layer, then quit. Ctrl-[ is the Esc byte, so it comes free once escape
sequences are parsed.

**Undo semantics** match the Mac's. In-memory, last mutation only:

- A note save is undone by re-saving the prior canonical text. If the save created
  the scope's first note, undo appends a clear instead.
- An `a` ack is undone by appending an `acked: false` receipt.

One caveat should be stated honestly. A first note that is undone still leaves the
event **noted**, because note history counts toward review (`docs/gcal-acks.md`
§ Precedence). The ack walk therefore re-queues the card *in this session* without
pretending the persistent status changed. The status line says
`undone · this event stays reviewed (note history)`.

### 6.6 Ack session additions (R5, R6)

- `b` and `u`, as above. `b` is the single most useful key for a slip: "that wasn't
  right, show me again".
- **Escape-sequence parsing** in `SessionInput`. On `0x1b`, poll about 30 ms
  (`has_data` already exists) for `[`/`O` plus a final byte. Arrow keys become
  navigation, or are ignored in the ack walk. Only a lone Esc backs out. Add a PTY
  test that sends `ESC [ A` and asserts the session is still alive.
- **The end summary points to the fix path:**
  `✓ 0 acked · 3 noted · 1 skipped · change a note any time: bob gcal note`.
- Suggested wording for the vault chore: `… · a ack · n note · b back · s skip`.
  This is Bryan's own `gtd_daily.md` row, so he would change it, not an agent.

### 6.7 What stays exactly the same

- Note grammar, precedence, storage, account guard, the 2048-byte limit, the
  last-writer fold, and canonical text: `decisions:private-event-notes-beat-google-per-field`.
- Google stays read-only: `decisions:bob-gcal-is-read-only-and-proposes-once`.
- Listings and `list`/`sync` JSON never carry note text.
- Writes happen only through the existing `write_one` / `save_session_note`
  services. The once-resolved scope is still carried through seed, validation,
  preview, and save. Only the writer host applies.
- Non-TTY, `-l`, and `-f json` behavior, apart from the additive warning kind.

## 7. Reliability notes

1. **Stale preview never authorizes a write.** The card re-runs `preview` after every
   mutation, and the browser refetches its list after returning from a card. This is
   the same rule the Mac follows.
2. **Writer host honesty.** Off the writer host, the effect line ends with
   `saved · applies on the next sync on <writer>`. This is existing status text,
   moved into the effect line.
3. **Optional forensics:** the journal cannot say *which surface* wrote a note.
   Ack records carry `via`, and note records don't. Adding an optional
   `via: note|ack|mac` field would be additive (older folds ignore unknown keys) and
   would make the next investigation like § 2.1 conclusive. This is low priority.
4. **Held keys.** Keep `drain_repeats` at every card boundary in both walks, so a
   held `j` can't skate past the event you meant.
5. **Latency.** The browser reuses `-l -a`'s fetch (one range per calendar, all
   pages, at most 25 out-of-window id lookups) behind the existing spinner. Nothing
   per keystroke touches Google.

## 8. Contracts, decisions, and docs

- **CLI rules** (`cli_rules.md`): no new subcommand and no new option. `-e`, QUERY,
  and `-D` gain behavior. On a TTY, bare `bob gcal note` changes from a static list to
  a browser that prints the same list first. Scripts and JSON are unaffected. Under
  the release-train rule, I would conservatively mark that one commit
  `feat(gcal)!:` (Gotchas: mark CLI contract breaks with `!`). The other changes are
  additive.
- **Decisions cited:** `private-event-notes-beat-google-per-field`,
  `bob-gcal-is-read-only-and-proposes-once`, `mac-capture-is-a-thin-client`,
  `q-and-ctrl-bracket-mirror-esc`. **Proposed new decision record** at
  implementation time: *"Interactive note surfaces ask before a route name becomes
  prose"*. Rejected alternatives to record: grammar change (D), silent warning only,
  hard refusal.
- **Docs:**
  - `docs/gcal-notes.md` § Command: the browser, `-e` picker, `route_lookalike`, and
    the effect line.
  - `docs/gcal-acks.md` § Keys: `b`, `u`, arrow keys.
  - The *Plan an event you don't own* guide: one paragraph on "fix a note later".
  - The Mac reference only if bob-mac-capture adopts the fix-it.

## 9. Implementation sketch

**Phase 1: "can't get it wrong silently" (about 1–1.5 days, one PR).**

1. `note/write.rs`: compute `route_lookalike` inside `validate`, which already has the
   vault, the day, and the resolver. Emit it as a NoteIssue warning with
   suggestions, plus a pure helper `lookalike_fix(text) -> Option<String>`.
2. A shared TTY confirm in the ack `n`/`e` paths, `note -e`, and `note … TEXT` on a
   TTY.
3. An effect-line formatter from the write outcome's `effective`. Use it in
   `persist_note`, and extend `save_session_note`'s return value.
4. `note.rs`: in `inner`, `-e` with no event on a TTY goes to the picker over the
   browser's event set. Off a TTY, use the new hint. Default the scope to the one
   that already holds a note.
5. `SessionInput`: escape-sequence parsing. Add `b` (back) to the ack loop.
6. Tests:
   - Unit tests for the lookalike rule: single token, route plus directive, alias,
     case, non-route word, a route invalid for the day, and `love you`.
   - `tests/gcal_note_cli.rs`: JSON warning, `-e` off a TTY.
   - `tests/gcal_ack_tty.rs`: `n love ⏎ ⏎` saves `@love`; `n love ⏎ n` saves the
     bullet; `b` returns; `ESC [ A` does not quit.

**Phase 2: "one card, two walks" (about 2–3 days).**

1. Extract `gcal/session.rs` (card, keys, raw guard, persistence) from `ack.rs`, with
   no behavior change, verified by the existing PTY tests.
2. Browser list renderer (day groups, chips, alignment) and the cooked
   number-or-filter prompt.
3. Card note block with span colours. Keys `c S f u j k`, and Esc/`q` layering.
4. Bare `note` on a TTY opens the browser (marked `!`), plus docs and the decision
   record.
5. PTY tests: open a row, edit, undo, toggle scope on a recurring fixture, filter,
   and check that an orphan's `c` clears.

**Phase 3 (optional, cross-repo):** a bob-mac-capture fix-it underline for
`route_lookalike`, and the `via` journal field.

## Immediate remediation

These two events still carry this morning's bare-word notes. They will land with a
`love` bullet and the wrong root unless the notes are fixed first. Run on the Mac,
the gcal writer:

```sh
bob gcal note -i b5g9a277620821njvq7gmge2p0 -- @love   # Lenny’s Birthday · Mon Dec 21 07:30
bob gcal note -i tkbtcl86ce782ut6p7n0r0u914 -- @love   # Christmas Eve party @ Jenny’s · Thu Dec 24
```

Kelly eyebrows (today) was already corrected by hand on the row. Its note still reads
`kelly`. That is harmless now that the row is closed and edited, but
`bob gcal note -i lggn8g935qe50dcqrsh5rps3h0 -- @kelly` would make the record honest.

## Open questions for Bryan

1. Should `n` on a card that already has a multi-line note **replace** it (my
   recommendation, consistent with today's `n`, with a `replaces N lines` warning)
   or **append** a line?
2. The browser window: is "today + 6 days + all later notes" right, or do you want
   `-n N` like `ack`? I left it out to avoid a new option.
3. Are you comfortable with bare `bob gcal note` on a terminal becoming the browser
   (the `!` commit), or should only `-e` open it?

## Recommended solution

Build **"one card, two walks"** in two phases.

**Phase 1** fixes the failure that actually happened:

- a `route_lookalike` check that asks `` `love` is a route · save it as @love? ``
  on every terminal surface, and warns in JSON;
- an effect line after every save that shows the root Bob will use, and what it was
  before;
- `bob gcal note -e` with no event opens a picker instead of exiting 2;
- `b` (back) in `bob gcal ack`, and arrow keys that no longer quit the session.

**Phase 2** makes editing easy everywhere:

- bare `bob gcal note` on a terminal becomes a day-grouped, hue-coded note browser
  over this week's events and all later notes;
- opening an event shows the **same card** the ack session uses, with note keys
  (`e n f c S u`, `j/k`, Esc to go back);
- acked, noted, unacked, and orphaned events all live in one place.

Keep the grammar, storage, precedence, and read-only Google contract exactly as they
are. Keep the UI in the existing scrolling-card idiom rather than a full-screen TUI.
And fix the two upcoming `love` notes today.
