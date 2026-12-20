# Making Event Task Note Edits Effortless in `bob gcal`

> **Research target:** `^ez-event-task-note-edits` ("Make it way easier to edit event task notes with `bob gcal`!") and its superseded sibling `^edit-acked-events` ("Add support to the `bob gcal` command for editing notes on acked events!") in `~/bob/bob.md`.
> **Author:** researcher `gem` · **Date:** 2026-12-20 · **Repo baseline:** `bob-cli` @ `0425f5066`

---

## Bottom Line

**Build it — as a zero-dependency Interactive Event Notes Workbench inside `bob gcal note`, paired with surgical safety and feedback fixes in `bob gcal ack` and the shared note validator.**

Do **not** bolt already-acked events onto `bob gcal ack`'s linear triage queue, do **not** wire `bob gcal note -e` to the existing cooked-stdin numbered prompt, and do **not** pull in `ratatui`/`crossterm` or shell out to `fzf`. `bob-cli` already owns every low-level building block needed for an intuitive, reliable, and genuinely beautiful terminal experience: a Linux- and macOS-PTY-tested `libc::termios` raw-mode engine (`RawGuard`, `InterruptGuard`, `SessionInput` in `src/native/gcal/ack.rs`), 256-color area hues (`Styler`), `unicode-width`, Braille `Spinner`, live span highlighting (`color_spans`), proportional time rails (`time_rail`), and exact Event Task row previews (`preview`).

**The rule in one sentence (for docs and `--help`):**

> Run `bob gcal note` in a terminal to browse, filter, preview, edit, clear, or ack notes on any upcoming event — noted, acked, unacked, owned, or orphaned — in one session; pass `-l` or pipe stdout for the static list.

What makes this research especially high-leverage is **forensic evidence from the live vault** (`~/bob/.bob/gcal/kellys-macbook-pro-local.jsonl`, `~/bob/2026/20261220.md`, and the 2026-11-30 terminal clip). Both `^ez-event-task-note-edits` and `^edit-acked-events` trace back to two concrete, repeatable terminal failures — including an exact bare-route typo trap (`love` / `kelly` without `@`) that silently corrupted three notes in two minutes during `bob gcal ack` and then locked them out of the queue. Fixing **both** the interactive editing workbench **and** the input/feedback traps solves the entire problem end to end without changing the journal schema or breaking Bob Mac Capture's JSON contract.

---

## 1. Forensic Diagnosis: Why Editing Event Task Notes Hurts Today

Inspecting `~/bob/bob.md`, the attached clip `~/bob/file/clip-20261130-121104-bob-cli-on-master-is-v0-6-0-via-v1-95-0.md`, `~/bob/.bob/gcal/*.jsonl`, and `src/native/gcal/{note.rs,note/write.rs,ack.rs}` reveals **two real user incidents** and **six underlying code/UX defects**.

### Incident 1 — The 2026-11-30 Terminal Clip (`^ez-event-task-note-edits`)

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

Everything wrong with the current `bob gcal note` workflow is visible in those 10 lines:

1. **Zero-arg `--edit` hits a brick wall** (`src/native/gcal/note.rs:344-354`): `bob gcal note -e`, `-c`, `-A`, and `-d` all error out with `missing_event` unless you already typed a title query or 26-character `-i <event-id>`.
2. **Two commands (and two full Google fetches) to edit one event**: You have to list first, read the title off stdout, re-run `bob gcal note <word> -e`, and if multiple events match, deal with a flat cooked-stdin numbered menu (`Which? [1] ›`) with no filtering or preview.
3. **Hostile orphan cleanup**: Clearing those two stale orphans requires copy-pasting two 26-character Google event IDs (`-i dv7jr7mfgj2090v9prks60rhkc`, `-i ofiavucuih55fr2eds2khufmlc`) across two separate commands.

### Incident 2 — The 2026-12-20 Morning Trapdoor (`^edit-acked-events` → `^ez-event-task-note-edits`)

Timeline reconstructed from `~/bob/.bob/gcal/kellys-macbook-pro-local.jsonl`, `~/bob/2026/20261220.md`, and `~/bob/bob.md`:

- **07:03:45** — `gcal.note` appended for event `b5g9a2…`: text = `'love'` (missing `@`)
- **07:03:52** — `gcal.note` appended for event `tkbtcl…`: text = `'love'` (missing `@`)
- **07:05:10** — `gcal.note` appended for event `lggn8g…` (*Kelly eyebrows*): text = `'kelly'` (missing `@`)
- **07:05:14** — Immediate sync wrote *Kelly eyebrows* with `note: {"fields": ["bullets"]}` and `root: {"source": "default", "value": "meet_inbox"}` — turning `'kelly'` into a literal prose bullet (`- kelly`) instead of `[root:: kelly]`!
- **07:11** — Six minutes later, Bryan captured `^edit-acked-events`: *"Add support to the `bob gcal` command for editing notes on acked events!"*
- **09:36** — Bryan cancelled `^edit-acked-events` as `superseded by [[#^ez-event-task-note-edits]]` and at **09:37** pulled `^ez-event-task-note-edits` into today's BUILD Pomodoro.

Across all 12 `gcal.note` records in Bryan's live journal, **100% of intended notes set a `@route`** (9 started with `@job`, `@love`, or `@abby`; the other 3 were these exact forgotten-`@` mistakes!). Four compounding defects in `ack.rs` and `note/write.rs` caused this trapdoor:

1. **No bare-route safeguard** (`src/native/gcal/note/write.rs:1464-1505`): `warn_prose` warns on bare `@`, unknown `#word`, and `-30min`, but never checks whether a bare single-word note (like `love` or `kelly`) or a leading word before a buffer/clock directive (`love -30 Drive`) matches a valid vault route. (Worse: at `write.rs:1055-1058`, `normalize()` only enters directive parsing if the *first* token is a directive, so `love -30 Drive` silently turns the *entire* line — including `-30` — into plain prose!)
2. **Dropped warnings & misleading sync output in `ack`** (`src/native/gcal/note/write.rs:583-647`, `src/native/gcal/ack.rs:2456-2464`): `save_session_note` never forwards `note.warnings` into the returned `warnings` vector, and discards the `(status, status_detail, …)` tuple from `apply_if_possible` (`let (_, _, _, sync_warnings) = apply_if_possible(…)`). `ack.rs:2463` then prints the hardcoded message `run 'bob gcal sync' to apply the row change` even when immediate sync *already ran* — and prints zero summary of what root, buffer, or bullets the note actually produced!
3. **One-way queue ejection with no in-session back/undo** (`src/native/gcal/ack.rs:274-281, 2450-2455`): Saving any nonempty note immediately flips the event from `unacked` to `noted` and advances to the next card. There is no `b` (back) or `u` (undo) key in the session, and re-running `bob gcal ack` shows an empty queue.
4. **No interactive edit path in `bob gcal note`**: Falling back to `bob gcal note` immediately hits Incident 1 (`--edit` refuses; static list hides note text so you cannot even tell at a glance that `'love'` landed as a bullet while `[root:: meet_inbox]` stayed default).

### Additional Bugs & Performance Landmines Discovered in `src/native/gcal/note.rs`

Any interactive editing upgrade will feel slow or untrustworthy unless these four pre-existing issues are fixed alongside it:

| # | Location | Defect | Impact |
| --- | --- | --- | --- |
| **B1** | `note.rs:1152-1339` (`lookup_orphans`) | Manually re-parses raw `.bob/gcal/*.jsonl` instead of calling `NoteBook::iter()` (`journal.rs:230`), with a `seen.contains(…)` bug that **ignores later edits or re-creations after clear**; sorts **oldest-first** and runs up to **25 sequential `gog calendar event` HTTP calls** on every run — even for months-old past events! | Today Bryan's 9 past notes already trigger 9 serial HTTP calls per run. After ~25 historical notes (2–3 months), every `bob gcal note` call will block for 10–25s and permanently starve newer notes behind the 25-lookup cap. |
| **B2** | `note.rs:536-650` (`fetch_candidates`) | Fetches configured calendars sequentially (3 calendars = 3×RTT for primary + Birthdays + US Holidays) with no stderr `Spinner`. | Multi-second blank-screen stall before anything appears. |
| **B3** | `note.rs:2790-2805` (`print_list_human`) | Under `bob gcal note -a` (human mode), the header still says `✎ N private notes` and every unnoted event prints `this event` as its scope! | Misleading human output whenever listing all upcoming events. |
| **B4** | `note.rs:2357-2405` (`edit_text`) | The `$EDITOR` scissors block omits the chosen scope, the sibling scope's text on recurring events, Google's description, effective root/buffer/clock, and valid top-level `@routes`. | Forces editing blind without remembering route names or what Google/series already sets. |
| **B5** | `note/write.rs:1933-1992` (`preview`) | Does not report when today's already-synced daily note row has **local vault edits** (`kept_root` / `kept_edit` / `kept_description`). | After hand-fixing `[root:: kelly]` in Obsidian, editing the private note later can silently appear "applied" while sync preserves the hand edit (`decisions:private-event-notes-beat-google-per-field`). |

---

## 2. Critique of the Plan & Alternative Approaches

### Is this a good idea?

**Yes — emphatically.** Combining `^edit-acked-events` into `^ez-event-task-note-edits` was the right call.

One fair challenge to ask first: **Bob Mac Capture already ships a polished Command-E Event Notes UI (`docs/reference/mac-capture/event-notes.md`) — why invest in a rich terminal UI in `bob gcal`?**

Four concrete reasons make the CLI workbench earn its keep:

1. **Terminal workflow locality**: Bryan's morning GTD runs `bob gcal ack -n 7` and `bob gcal sync` in a terminal (`~/bob/gtd_daily.md:18, 28`). When an ack goes sideways or an event needs a note right after `gcal list` / `gcal sync`, context-switching out of the terminal is friction.
2. **Cross-host reach**: `athena` and `apollo` are Linux/SSH hosts where Bob Mac Capture does not exist. Any host with `bob-gcal` (or SSH to the Mac) gets the full experience.
3. **Orphans & `$VISUAL`/`nvim` power**: Mac Capture's Command-E reads `events[]` from `bob gcal note -l -a -f json` and does not surface `orphans[]` for cleanup; and multi-line notes are naturally faster in `$VISUAL` (`nvim`) with full context below the scissors.
4. **`bob-cli-l4` is still unshipped**: Mac Capture has no Ack action yet (`bob-cli-l4`), so all external-event review happens in the terminal.

### Critique of Scope Boundaries

- **Do NOT turn `bob gcal ack` into an all-events editor.** `bob gcal ack` is an **inbox-zero queue** ("walk unanswered external events until 0, then done"). Mixing already-acked events into a linear card walk forces pressing `s` (skip) past dozens of events to reach one you want to edit. Keep `ack` focused on unacked triage, fix its four safety/feedback bugs, add `b` (step back to the previous card in-session), and point its empty-queue output to `bob gcal note`.
- **Keep `^gcal-add-edit-from-cli` (Google Calendar writes) strictly out of scope.** Per `decisions:bob-gcal-is-read-only-and-proposes-once` and `decisions:private-event-notes-beat-google-per-field`, the Calendar OAuth grant stays read-only. Private notes already work on owned events too (and keep Bob-only `@route`, `#off`, buffers, and personal prep invisible to guests).
- **Keep v1 strictly inside `bob-cli`.** Following `bob-cli-l5`'s proven strategy, zero cross-repo release coupling with `bob-mac-capture` or `bob-plugins`, and zero breaking changes to `bob gcal note -f json` (schema 1).

### Comparing Four Implementation Approaches

| Approach | Summary | Intuitiveness & Beauty | Reliability & Maintenance | Verdict |
| --- | --- | --- | --- | --- |
| **A. Minimal patchwork** | Let `bob gcal note -e` call existing cooked `pick_group_owned` (`1..N`); add `bob gcal ack --include-acked` | Low — flat numbered wall across 90 days, no filtering, no live preview, 1 edit per `gog` round-trip, pollutes `ack` inbox | Low risk, but leaves `lookup_orphans`, bare-route trap, and multi-edit friction unsolved | **Reject** — fails the intuitive/beautiful bar |
| **B. Shell out to `fzf` / `gum`** | Pipe `bob gcal note -l -a` into `fzf --preview` | Medium — fast fuzzy search, but generic chrome; `--preview` would have to spawn `bob` per cursor move (or dump huge JSON) and can't inline-edit/toggle scope cleanly | **Poor** — `fzf` is not even installed on `athena`, breaks portability, breaks `BOB_GCAL_ASSUME_TTY` tests, external tool coupling | **Reject** |
| **C. Full TUI crate (`ratatui` + `crossterm`)** | Add TUI framework dependencies to `Cargo.toml` | High — flexible widgets and layouts | **Unnecessary bloat** — `bob-cli` currently has **zero** TUI crates in `Cargo.toml`; adds ~40+ transitive crates, slows release-train CI across Linux/macOS, duplicates `ack.rs`'s already-macOS-verified termios/PTY stack | **Reject** |
| **D. Zero-dependency Interactive Workbench in `bob gcal note` + surgical `ack` & grammar fixes** | Extract `ack.rs`'s `RawGuard`/`InterruptGuard`/`SessionInput` into `src/native/gcal/tty.rs`, add RAII `ScreenGuard` + ANSI split/stacked renderer + live inline `n` editor + enriched `$EDITOR` scissors + `ack` safety fixes | **Highest** — matches Bob's exact visual language (`✎`, `●`, `╱━━━╱`, `⚠`, `✓`, `⚑`, `◌`), instant `/` filter, live colored syntax & rail preview, 1-key scope toggle & orphan clear, stays in session | **Highest** — zero new crates, 100% pure-Rust testable state machine + renderer, reuses proven Linux/macOS PTY test harness, zero journal/JSON schema breaks | **Recommend** |

### One Genuine Trade-Off Worth Calling Out: Bare `bob gcal note` on a TTY

There is one defensible design fork on the CLI entry point:

- **Option 1 (Recommended): Bare `bob gcal note` on a TTY launches the Interactive Event Notes Workbench** — matching `bob gcal ack` identically (`bare` on TTY = interactive session; `bare` off TTY or `-f json` = static read-only list; `-l` = always static read-only list even on a TTY). `bob gcal note -e` (no query) launches the same workbench in **editor-on-Enter** mode.
  - *Why it wins*: Perfect symmetry across `bob gcal ack` and `bob gcal note`; gives `bob gcal note`'s already-existing `-l|--list` flag a real purpose; zero flags to remember for interactive browsing/editing; 100% backwards-compatible for every script, pipe, and Mac Capture JSON call.
  - *Cost*: Anyone with muscle memory for running bare `bob gcal note` in an interactive terminal purely to dump a static table into scrollback would instead run `bob gcal note -l` (or press `q` after glancing at the cleaner workbench view). Because it changes interactive TTY behavior of an existing command, the release commit should be checked against `decisions:bob-cli-releases-ride-a-daily-train` (likely worth noting clearly in release notes, though non-TTY/JSON contracts are byte-identical).
- **Option 2 (Conservative alternative): Keep bare `bob gcal note` as a static scrollback table** (adding a 1-line dim hint `tip: run 'bob gcal note -e' to edit interactively`), and enter the interactive workbench only on `bob gcal note -e` (and `-c`/`-A` with no query).
  - *Trade-off*: Preserves bare `bob gcal note` muscle memory, at the cost of making `note` asymmetric with `ack` and still returning a dead table when Bryan runs bare `bob gcal note`.

This report recommends **Option 1**, and surfaces Option 2 explicitly in [Open Decisions for Bryan](#open-decisions-for-bryan) so the choice is deliberate.

---

## 3. Requirement Adjustments (Called Out Explicitly)

Every adjustment to the literal tasks (`^ez-event-task-note-edits` + superseded `^edit-acked-events`) is listed below:

| # | As Implied / Written | Adjusted Requirement | Justification |
| --- | --- | --- | --- |
| **R1** | Make `bob gcal note --edit` work without args | **Make bare `bob gcal note` on a TTY open the Interactive Event Notes Workbench (all upcoming events + orphans); make `bob gcal note -e` (no query) open the same workbench with `Enter` launching `$VISUAL`/`$EDITOR` directly** | Mirrors `bob gcal ack`'s TTY/pipe/`-l` contract and fixes both bare `bob gcal note` and `bob gcal note -e` in one unified surface. |
| **R2** | `^edit-acked-events`: "edit notes on acked events" in `bob gcal` | **Show all upcoming events — noted (`✎`), acked (`✓`), unacked (`⚠`), and owned — inside the `bob gcal note` workbench, rather than adding acked events to `bob gcal ack`'s linear queue** | Preserves `bob gcal ack` as a fast 0-remaining inbox while making acked events 1 keypress away to browse, filter, and edit. |
| **R3** | (Unstated) Only improve event selection/editing | **Add a high-confidence bare-route typo guard (`love` → `Did you mean @love?`) to `note/write.rs`, `bob gcal ack`, and the workbench** | Prevents the exact 2026-12-20 07:03–07:05 bug where 3/3 notes (`love`, `love`, `kelly`) silently landed as bullets instead of `@route`. |
| **R4** | (Unstated) Leave `bob gcal ack` untouched | **Fix `bob gcal ack`'s post-save confirmation & recovery**: forward `note.warnings`, report actual `apply_if_possible` sync status, echo effective root/buffer/bullet summary after `n`/`e`/`A`, add `b` (back to previous card in-session), and add an empty-queue hint pointing to `bob gcal note` | Closes the trapdoor that created `^edit-acked-events` in the first place. |
| **R5** | Edit one event and exit | **Keep the interactive workbench open after save/clear/ack/adopt with a crisp status banner and in-session Undo (`u`), exiting on `q`/`Esc`/`Ctrl-[` with a normal-screen summary receipt** | Fixing 2–3 events (like Bryan's 3 notes on 2026-12-20 or clearing 2 orphans) takes 1 `gog` fetch instead of 3, matching Mac Capture Command-E's return-to-picker flow. Targeted one-shot commands (`bob gcal note deerwood -e`, `bob gcal note deerwood @family`) remain one-shot. |
| **R6** | Only handle `-e` without args | **Make `-c` (no query) open the workbench on the `Noted` (including orphans) tab, `-A` (no query) pre-filter to `⚑` fragile directives, ambiguous `bob gcal note <query>` on a TTY open pre-filtered to `<query>`, and add `-n|--next-n-days` (default 90) to `bob gcal note`** | Every zero-arg action flag works interactively; orphan cleanup drops from copy-pasting 26-char IDs to pressing `c` (or `C` for all orphans); `-n` brings window symmetry with `bob gcal ack`. |
| **R7** | (Unstated) Ignore existing latency & list bugs | **Fix `lookup_orphans` (`NoteBook::iter()`, newest-first, bounded parallel lookups, non-blocking background load in workbench), parallelize calendar fetches with `std::thread::scope`, add a Braille `Spinner`, fix `bob gcal note -a` human-list labeling, and warn on local vault edits in preview** | Guarantees sub-second interactive launch even after years of notes, fixes a real journal fold bug, and prevents silent `kept_edit` confusion. |
| **R8** | (Unstated) Cross-repo surfaces | **Keep v1 `bob-cli`-only with zero JSON schema changes** | Avoids macOS/plugin release coupling; Mac Capture (schema 1) continues working byte-identically. |

---

## 4. Recommended Solution

### 4.1 Command Surface & Mode Routing (`cli_rules.md` Compliant)

Every existing non-TTY, JSON, and one-shot invocation remains intact. One additive option (`-n|--next-n-days`, sorted alphabetically between `-l|--list` and `-s|--scope` per `cli_rules.md`) joins `bob gcal note`:

```text
bob gcal note [-A|--adopt] [-a|--all] [-b|--bob-dir DIR] [-C|--calendar ID] [-c|--clear]
              [-D|--day DAY] [-d|--dry-run] [-e|--edit] [-f|--format human|json] [-h|--help]
              [-i|--event-id ID] [-l|--list] [-n|--next-n-days N] [-s|--scope event|series]
              [QUERY...] [[--] TEXT...]
```

> **Pre-pass checklist (`src/native/gcal/note.rs`)**: Because `bob gcal note` runs a custom option pre-pass before `clap`, adding `-n|--next-n-days` (arity 1) requires registering `"--next-n-days"` and `'n'` in `match_note_option` (`note.rs:235-261`) and `'n'` in `short_has_attached_value` (`note.rs:206`), plus pre-pass tests for `-n 14`, `-n14`, and `--next-n-days=14` before and inside TEXT runs.

| Invocation | On a TTY (`human` format) | Off a TTY or `-f json` |
| --- | --- | --- |
| `bob gcal note` | Interactive Workbench (`All` tab, next 90 days; `Enter` = quick inline note / `$EDITOR` if multi-line prose) | Static read-only list of noted events + orphans (unchanged) |
| `bob gcal note -n 14` / `-D today` | Interactive Workbench bounded to next 14 days / single day (`-D` includes past days) | Static read-only list for that window |
| `bob gcal note -e` | Interactive Workbench (`All` tab; `Enter` opens `$VISUAL`/`$EDITOR` directly) | Exit 2 (`needs_tty`, unchanged) |
| `bob gcal note -c` | Interactive Workbench (`Noted` tab + orphans; `Enter`/`c` clears with confirm) | Exit 2 (`missing_event`, unchanged) |
| `bob gcal note -A` | Interactive Workbench pre-filtered to `⚑` fragile-directive events | Exit 2 (`missing_event`, unchanged) |
| `bob gcal note -l [-a] [QUERY]` | Static read-only list to stdout (with `-a` human header/scope bug fixed!) | Static read-only list / JSON (Mac Capture `-l -a -f json` byte-identical) |
| `bob gcal note <query>` (1 match) | One-shot `show` with colored note, time rail, row preview, and local-edit notice | Unchanged |
| `bob gcal note <query>` (2+ matches) | Interactive Workbench pre-filtered to `<query>` (choose event; inspect or edit!) | Exit 2 (`ambiguous` + candidates, unchanged) |
| `bob gcal note <query> -e` (1 match) | Direct one-shot `$VISUAL`/`$EDITOR` with enriched scissors template (unchanged flow) | Exit 2 (`needs_tty`, unchanged) |
| `bob gcal note <query> <TEXT…>` | Direct one-shot write (unchanged, plus bare-route typo guard on TTY!) | Direct one-shot write (unchanged, plus `bare_route` warning) |
| `bob gcal note -i <id> [-e\|-c\|-A\|-- TEXT]` | Direct one-shot action on exact event ID (unchanged) | Unchanged |

### 4.2 Interactive Event Notes Workbench: Layout & Visual Design

The workbench uses Bob's existing visual grammar — thin hairline dividers (`─`), 256-color area hue dots (`●`), hatched time rails (`╱━━━╱`), quiet status glyphs (`✎` noted, `⚠` unacked/orphan, `✓` acked, `⚑` fragile Google lines, `↻` recurring series, `◌` off-clock, `≡ N` bullets), `NO_COLOR` / `CLICOLOR_FORCE` compliance via `Styler::detect_stderr()`, and responsive layout from `TIOCGWINSZ` + `SIGWINCH`.

#### Wide Layout (`≥ 100` columns — split pane)

```text
✎ Event Notes · next 90 days   [1 All 14]   2 Noted 4   3 Unacked 1   / filter   ? help
────────────────────────────────────────────────────────────────────────────────────────────────────
 Today · Sun Dec 20                        │ Kelly eyebrows
▸  08:30-09:00  Kelly eyebrows   ✎ ● meet  │ Sun Dec 20 · 08:30-09:00 · from Kelly · ✓ Yes · ✓ noted
   19:00-20:00  YESTERcades      ● abby    │
                                           │ Scope: [This event]
 Tomorrow · Mon Dec 21                     │
   10:00-10:30  Weekly Sync  ↻   ⚠ ● meet  │ Private note (this event)
   14:00-15:00  Dentist          ● body    │   kelly
                                           │   ⚠ "kelly" matches route @kelly — saved as a bullet
 Wed Dec 23                                │
   11:00-12:00  PermitFlow Call  ✎ ● job   │ ● meet_inbox 08:30 ━━━━━━━━━━━━━━━━━━09:00 09:00
                                           │   root meet_inbox (default) · on-clock · ≡ 1 bullet
 Fri Dec 25                                │
   10:00-12:00  Deerwood Brkfst  ✎ ● fam   │ lands as
                                           │   - [x] #task **0830-0900** Kelly eyebrows [📅]…
                                           │     - kelly
                                           │
                                           │ ℹ 2026/20261220.md has local edits (root) — your
                                           │   vault edit wins over private-note updates.
───────────────────────────────────────────┴────────────────────────────────────────────────────────
 n note   e editor   c clear   a ack   s scope   u undo   o open   r refresh   / filter   q quit
```

#### Narrow Layout (`< 100` columns — stacked split for 80-col tmux panes)

```text
✎ Event Notes · 90d  [1 All 14]  2 Noted 4  3 Unacked 1  / filter
────────────────────────────────────────────────────────────────────────────────
 Today · Sun Dec 20
▸  08:30-09:00  Kelly eyebrows                      ✎ ● meet_inbox
   19:00-20:00  YESTERcades                           ● abby
 Tomorrow · Mon Dec 21
   10:00-10:30  Weekly Sync  ↻                      ⚠ ● meet_inbox
   14:00-15:00  Dentist                               ● body
────────────────────────────────────────────────────────────────────────────────
Kelly eyebrows · Sun Dec 20 08:30-09:00 · from Kelly · ✓ Yes · [This event]
  kelly   ⚠ matches route @kelly (saved as bullet)
  ● meet_inbox 08:30 ━━━━━━━━━━━━━━━━━━09:00 09:00  · on-clock · ≡ 1 bullet
  lands as: - [x] #task **0830-0900** Kelly eyebrows [📅]… [root:: meet_inbox]
────────────────────────────────────────────────────────────────────────────────
 n note  e editor  c clear  a ack  s scope  u undo  / filter  ? help  q quit
```

#### Live Inline Quick-Note Bar (`n`)

Pressing `n` opens a 2-line bottom composer right inside the workbench without leaving the screen. **Every keystroke** re-runs the pure in-memory `normalize()` + `validate()` + `rebuild_candidate()` + `time_rail()` + `preview()` pipeline (sub-millisecond, zero network calls!):

- **Live syntax coloring** via `color_spans`: `@route` in its 256-color area hue, `#off`/`#on` in bold magenta, `-30`/`+15` in bold cyan, buffer reasons in green, prose dim, invalid tokens underlined red.
- **Live `@route` Tab completion**: cached once at session startup from `parent_notes::parent_candidates(vault)` + `root::validate_root_candidate`; pressing `Tab` completes `@ke` → `@kelly` (or cycles matches) **and** accepts a bare-route fix (`kelly` → `@kelly`)!
- **Live right/bottom preview updates**: as you type `@kelly -15 Drive there`, the time rail sprouts dim hatched lead-in wings (`● kelly 08:15 ╱╱╱08:30 ━━━━━━━━━━09:00 09:00`) and the `lands as` Event Task row updates live before you press Enter!
- **Lossless multi-line safety**:
  - Empty or single-line notes pre-fill directly.
  - Directive + buffer-reason notes with 0 prose lines (e.g., `@job\n-30 Prepare for interview.` — which covers **100% of Bryan's 12 real notes**) flatten to `@job -30 Prepare for interview.` *only if* `normalize(&flattened).canonical == existing` (verified byte-exact round-trip!).
  - Notes with multi-line prose bullets transparently open `$VISUAL`/`$EDITOR` (`e`) with a brief toast (`multi-line note · opened in $EDITOR`) so inline editing can never squash or lose prose lines.

```text
───────────────────────────────────────────┴────────────────────────────────────────────────────────
 Note (This event) › kelly█
   ⚠ "kelly" matches route @kelly (will save as a bullet) · Tab → @kelly · ⏎ Save · ⎋ Cancel
```

After pressing `Tab` and adding `-15 Drive`:

```text
───────────────────────────────────────────┴────────────────────────────────────────────────────────
 Note (This event) › @kelly -15 Drive█
   ● kelly · −15m · on-clock · ⏎ Save · ⎋ Cancel · Ctrl-E open in $EDITOR
```

Notice `Ctrl-E` inside the inline bar: if a quick note turns into a multi-line thought mid-typing, `Ctrl-E` hands your exact unsaved draft straight into `$VISUAL`/`$EDITOR`!

#### Recurring Scope Toggle (`s`) — Zero Modal Prompts

For a recurring event (series collapsed to one row with `↻`, showing next occurrence date), the preview header renders a crisp inline pill:

```text
Scope: [This event · Mon Dec 21]   All events · every Weekly Sync   (s to switch)
```

Pressing `s` flips the active scope immediately in place — showing that scope's saved note (and dimly noting what the *other* scope sets, e.g. `inherited from All events: @job`), updating the effective preview, and scoping `n`, `e`, `c`, and `a` without ever interrupting with `Which? [1] ›`! (One-off events show `Scope: [This event]` and ignore `s` with a quiet status message.)

#### Orphan Handling — 1 Keystroke Instead of 26-Char IDs

When the `Noted` tab (`2`) is active (and whenever orphans are discovered by the non-blocking background check), orphaned notes appear in a dedicated `Orphans · no longer on your calendar` group at the bottom of `Noted`, with a subtle amber badge on the tab (`2 Noted 4 · ⚠ 2`). Highlighting an orphan shows its saved note text, scope, calendar, and reason (`cancelled`, `declined`, `not_found`, `out_of_scope`):

- `c` or `Enter` on an orphan: `Clear orphaned note "Interview with PermitFlow"? [Y/n]` → calls `clear_by_key` semantics and removes it from the list (with `u` undo armed!).
- `C` when orphans exist: `Clear all 2 orphaned notes? [y/N]` → clears every listed orphan in one sweep!

#### Complete Workbench Keymap

Aligned with `bob gcal ack` (`a`/`n`/`e`/`o`/`A`/`q`/`?`) and `decisions:q-and-ctrl-bracket-mirror-esc`:

| Key | Mode | Action |
| --- | --- | --- |
| `j` / `k`, `↓` / `↑`, `Ctrl-N` / `Ctrl-P` | Browse | Move selection (skips day headers, scrolls viewport smoothly) |
| `Ctrl-D` / `Ctrl-U`, `g` / `G` | Browse | Half-page down/up; jump to top/bottom |
| `1` / `2` / `3`, `Tab` / `Shift-Tab` | Browse | Switch tabs: `All`, `Noted` (+ orphans), `Unacked` |
| `/` | Browse | Live incremental filter (matches title, organizer, day/date, and root); `Enter` locks filter, `Esc`/`Ctrl-[` clears filter |
| `Enter` | Browse | Smart edit: opens `$EDITOR` if launched with `-e` or if multi-line prose; opens inline `n` otherwise; prompts clear on an orphan |
| `n` | Browse | Open live inline quick-note bar (falls through to `$EDITOR` for multi-line prose) |
| `e` | Browse | Edit active scope in `$VISUAL` / `$EDITOR` / `vi` with enriched scissors template |
| `s` | Browse | Toggle `This event` ↔ `All events` scope on recurring events |
| `c` | Browse | Clear note on active scope (or clear highlighted orphan) with 1-key confirm |
| `C` | Browse | Clear all orphaned notes (when on `Noted` tab with orphans present) with `[y/N]` confirm |
| `a` | Browse | Ack unacked external event (or refresh stale ack) using active scope |
| `A` | Browse | Adopt fragile Google description lines (`⚑`) into private note |
| `u` | Browse | Undo last mutation in this session (re-saves prior canonical text, clears newly created note, or clears newly written ack) |
| `o` | Browse | Open event in Google Calendar (`signin::spawn_opener`) |
| `r` | Browse | Refresh events and journal from Google Calendar |
| `?` | Browse | Toggle keymap & grammar cheat-sheet overlay |
| `q`, `Esc`, `Ctrl-[` | Browse | Exit cleanly (restores normal screen & prints compact receipt of session mutations) |
| `Ctrl-C` | Any | Exit with code `130` after restoring terminal and printing saved-changes receipt |
| `Tab` / `Ctrl-E` / `Ctrl-W` / `Ctrl-U` / `Ctrl-A` / `Ctrl-E` | Inline `n` | Complete `@route` or accept bare-route fix; hand draft to `$EDITOR` (`Ctrl-X` or `Ctrl-O` if `Ctrl-E` is end-of-line — use `Ctrl-O` for open-in-editor so `Ctrl-A`/`Ctrl-E` keep standard readline Home/End!); delete word; clear line |

> **Small keybinding refinement caught while specifying**: Keep `Ctrl-A` = start of line and `Ctrl-E` = end of line in the inline `n` bar (standard readline/macOS muscle memory!), and bind **`Ctrl-G`** or **`Ctrl-O`** (e.g., `Ctrl-O` = "open in `$EDITOR`") to escalate the in-progress inline draft into `$VISUAL`/`$EDITOR`!

#### Exit Receipt on Normal Scrollback

When leaving alt-screen on `q`/`Esc`/`Ctrl-C`, print a crisp permanent summary to stderr (nothing noisy if you only browsed):

```text
✓ 2 notes saved · 1 orphan cleared · ↻ applied to 2026/20261220.md
```

### 4.3 Enriched `$VISUAL`/`$EDITOR` Scissors Template (`edit_text`)

Upgrade `edit_text` (`src/native/gcal/note.rs:2357-2405`) for **both** the workbench and one-shot `bob gcal note <query> -e` / `bob gcal ack` (`e` key), keeping the exact `EDITOR_SCISSORS` delimiter so parsing and all existing scissors tests remain 100% compatible:

```text
@job
-30 Prepare for interview!
------------------------ >8 ------------------------
Do not modify or remove the line above; everything below it is ignored.

Event:   Mon Dec 21 15:00–16:15 · Interview with Acme (from hr@acme.com · Yes)
Scope:   This event  (All events note: none)
Effect:  ● job (via ✎ @job) · −30m · on-clock
Google:  Zoom link + agenda (2 lines in Google description)
Routes:  @abby @bob @body @cash @dev @gtd @job @kelly @love @meet_inbox

Syntax:
  @route  #off  #on  -30  +15        directives (root, clock, buffers)
  -30 Drive there   +15 Drive home   buffer reasons (become ↤/↦ bullets)
  anything else                      plain bullets on the Event Task
An empty note clears this scope.
```

- When editing a recurring event in `This event` scope and an `All events` note exists (or vice versa), print the sibling scope's canonical lines right under `Scope:` so layering precedence is unmistakable.
- Show top-level area routes (capped cleanly to 1–2 wrapped lines, sorted alphabetically) so you never have to guess a route spelling.
- When the user saves and quits `$EDITOR`, also run the **bare-route typo guard** before committing (offering `Did you mean @kelly? [Y]es / [n]o, keep as bullet / [e]dit again`)!

### 4.4 The Bare-Route Typo Guard (`bare_route`)

Implemented once in `src/native/gcal/note/write.rs` (`validate()`), shared across CLI one-shot, JSON, `bob gcal ack`, and the `bob gcal note` workbench:

**Exact trigger predicate (designed for zero false positives):**
Fire a `NoteIssue` warning with `kind: "bare_route"` on a prose line **if and only if**:
1. The note has **no** `@route` directive yet, **AND**
2. Either:
   - **Whole-line route**: The trimmed line is a **single token** `w` (not starting with `@`, `#`, `-`, `+`) where `parent_notes::resolve_parent(vault, w)` succeeds and `root::validate_root_candidate(vault, &daily, &parent.route)` succeeds; **OR**
   - **Leading-route + directive**: The first token `w` resolves to a valid root route **and** the second token is a valid directive token (`#off`, `#on`, deprecated clock alias, or `±N[m]`) — catching `love -30 Drive there` or `job #off` where `normalize()` currently drops the entire line to prose!

**Behavior by surface:**
- **Non-interactive / JSON (`bob gcal note … -- TEXT`, Mac Capture)**: Emits a structured warning in `warnings` (`"'love' matches route @love and will be saved as a plain bullet; write @love to route the event"`, `suggestions: ["love"]`). Never silently rewrites text.
- **Interactive workbench inline `n`**: Displays live warning while typing (`Tab → @love`) and pauses on Enter if unaccepted: `⚠ "love" matches route @love — use @love instead? [Y]es  [n]o, keep as bullet  [e]dit`.
- **Interactive `$EDITOR` (`-e`) and `bob gcal ack` (`n`/`e`)**: Pauses with the same `[Y/n/e]` guard before persisting.

Ordinary prose like `Bring the stroller`, `Call Kelly about dinner`, or `Work on budget` never triggers the guard.

### 4.5 Surgical `bob gcal ack` Upgrades

Keeping `bob gcal ack` focused on unacked external-event triage while eliminating its 2026-12-20 trapdoor:

1. **Fix `save_session_note` (`src/native/gcal/note/write.rs:583-647`)**:
   - Forward `note.warnings` into `SessionNoteSave.warnings`.
   - Return `status_detail: String` from `apply_if_possible`, plus structured effective summary (`root`, `root_hue`, `buffer`, `off_clock`, `bullet_count`).
2. **Rich, truthful post-save confirmation (`src/native/gcal/ack.rs:2456-2464`)**:
   - Print the actual effective outcome and real sync result instead of the hardcoded `run 'bob gcal sync'` lie:
     ```text
     ✓ Noted Kelly eyebrows · event scope · acked
       ● kelly · −15m · ↻ applied to 2026/20261220.md
     ```
   - When a note contributed only bullets (leaving root unchanged), that stands out visibly (`● meet_inbox (default) · ≡ 1 bullet`)!
3. **Add `b` (back to previous card in session)**:
   - Maintain a `history: Vec<usize>` stack of answered/skipped card indices in `Session`.
   - Pressing `b` jumps back to the previous card, re-renders it with its current saved note/ack state, and lets you press `n`/`e`/`a` to immediately fix a fat-fingered ack or mistyped note!
4. **Apply the `bare_route` `[Y/n/e]` guard on `ack`'s `n` and `e` paths**, plus a helpful inline prompt hint: `Note (@route #off -30 reason) › `.
5. **Empty-queue & session-end pointer**:
   - When `bob gcal ack` finds 0 unacked events, add one dim line:
     `  hint: run 'bob gcal note' to browse or edit notes on any event (including acked ones)`

### 4.6 Reliability, Performance & Shared Terminal Architecture

#### Shared `src/native/gcal/tty.rs`

Extract the battle-tested terminal primitives from `ack.rs` (`RawGuard`, `InterruptGuard`, `SessionInput`) into `src/native/gcal/tty.rs`, and add:

- **`ScreenGuard`** (RAII `Drop`): enters alternate screen (`\x1b[?1049h`) + hides cursor (`\x1b[?25l`) **only when `io::stderr().is_terminal()`**; `suspend()`/`resume()` cleanly toggle around `$VISUAL`/`$EDITOR`; `Drop` restores normal screen and cursor unconditionally on quit, error, Ctrl-C, or panic unwind.
- **Key decoder (`KeyEvent`)**: wraps `SessionInput::read_byte()`, using a 25ms `has_data(25)` `libc::poll` after `0x1b` to distinguish bare `Esc`/`Ctrl-[` from CSI escape sequences (`↑`/`↓`/`←`/`→`/`Home`/`End`/`Delete`/`PgUp`/`PgDn`/`Shift-Tab`), plus multi-byte UTF-8 character assembly.
- **Terminal size & `SIGWINCH`**: `libc::ioctl(stderr_fd, libc::TIOCGWINSZ, &mut ws)` with `SIGWINCH` atomic flag (falling back to `$COLUMNS` / `80×24` off a real TTY).
- **Double-buffered single-write frame painter**: builds the entire frame in one `String` (`\x1b[H` + each row padded/truncated by `unicode_width` + `\x1b[K`, clearing any remaining lines) and flushes via one `write_all` call — completely eliminating flicker over SSH and tmux.

#### Performance & Bug Fixes in `note.rs`

1. **Parallel calendar fetches**: In `fetch_candidates` (`note.rs:536`), fetch configured calendars concurrently via `std::thread::scope` (`Gog::events` is `&self` stateless and `Sync`), wrapped in a Braille `Spinner::start("Loading calendar events")`. Cuts 3-calendar fetch from ~3×RTT to ~1×RTT.
2. **Fix `lookup_orphans` (`note.rs:1152-1339`)**:
   - Replace the manual raw-journal scan (fixing the `seen.contains(…)` re-edit/re-create bug) with `book.iter()` from `journal::load_notes(vault)`.
   - Sort candidate keys **newest-first** (`record.ts` descending) so the 25-lookup cap never starves recent notes.
   - Run the bounded lookups (up to 25) concurrently across up to 4 worker threads via `std::thread::scope`.
   - **Non-blocking in the workbench**: Launch the workbench frame immediately after `fetch_candidates` returns; run `lookup_orphans` on a background thread that signals completion via an internal Unix `pipe` polled alongside stdin in `libc::poll`. Orphans pop into the `Noted` tab badge seamlessly without adding a millisecond to startup! (Static `bob gcal note -l` and JSON remain synchronous and preserve `orphans_check_gone_before_past` byte-for-byte.)
3. **Fix `print_list_human` (`note.rs:2790-2805`)**:
   - Under `-a`, header reads `📅 N upcoming events (M noted) · <window>` (instead of `✎ N private notes`), and unnoted rows show `—` instead of `this event`.
   - For noted rows in human list mode, append `≡ N` when the note has bullets so prose-only notes stand out cleanly.
4. **Local vault-edit detection in preview**:
   - When an event's daily note already exists on disk and has a live `gcal.row` journal entry, compare the note line's current `[root::]`, span/buffer hash, and description block hash against the journaled values (reusing `lifecycle::split_row_spans` and `journal::span_hash`). Surface a quiet `ℹ` line in the preview pane whenever local vault edits will take precedence over private-note updates.

---

## 5. Phased Implementation Plan & Verification Strategy

Each phase is self-contained, testable with fake `gog` (`BOB_GCAL_GOG`), and keeps `just all` + `just docs-check` green:

1. **Phase 1 — Shared TTY primitives, bare-route guard, and `bob gcal ack` fixes**
   - Extract `RawGuard`, `InterruptGuard`, `SessionInput` from `src/native/gcal/ack.rs` to `src/native/gcal/tty.rs`; keep all existing `tests/gcal_ack_tty.rs` green.
   - Implement `bare_route` warning in `note/write.rs` + `[Y/n/e]` interactive guard.
   - Fix `save_session_note` to forward `note.warnings` and `apply_if_possible` status + effective summary; update `ack.rs` post-save output, add `b` (back to previous card), and add empty-queue hint to `bob gcal note`.
   - Unit & integration tests: bare-route positive cases (`love`, `kelly`, `love -30 Drive`), false-positive resistance (`Call Kelly about dinner`, `Work on budget`), `ack` `b` back-step, and truthful sync confirmation.

2. **Phase 2 — `bob gcal note` performance, bugfixes, `-n` flag, and enriched `$EDITOR` scissors**
   - Refactor `lookup_orphans` to `NoteBook::iter()`, newest-first, bounded parallel lookups (preserving `orphans_check_gone_before_past`).
   - Parallelize `fetch_candidates` across calendars with `std::thread::scope` + `Spinner`.
   - Fix `bob gcal note -a` human-list header & unnoted scope cell.
   - Add `-n|--next-n-days` to `cli.rs` + `rewrite_note_tail` pre-pass + `match_note_option` + `short_has_attached_value`.
   - Upgrade `edit_text` scissors block (scope, sibling scope text, Google description summary, effective effect, top-level `@routes`) + local-edit preview check.
   - Add tests for re-created/re-edited notes in `lookup_orphans`, `-n` pre-pass edge cases, `-a` human formatting, and enriched scissors stripping.

3. **Phase 3 — Interactive Event Notes Workbench (`src/native/gcal/note/workbench.rs`)**
   - Implement `ScreenGuard`, `KeyEvent` decoder (Esc vs CSI + UTF-8), `TIOCGWINSZ`/`SIGWINCH`, and background orphan-pipe wakeup in `tty.rs`.
   - Implement pure, unit-testable workbench state machine + wide/narrow frame renderer (tabs `All`/`Noted`/`Unacked`, `/` live filter, `s` scope pill, lossless inline `n` editor with live `color_spans` + `@route` Tab completion + live rail/row preview + `Ctrl-O` handoff to `$EDITOR`, `e` editor round-trip, `c`/`C` clear + orphan sweep, `a` ack, `A` adopt, `u` session undo, `o` open, `r` refresh, `?` help, `q`/`Esc`/`Ctrl-[` exit receipt).
   - Wire entry routing in `note.rs` (bare `bob gcal note`, `-e`, `-c`, `-A`, and ambiguous `<query>` on TTY).
   - Add unit tests for UTF-8 inline editing, lossless flatten round-trip, split/stacked column wrapping, and undo stack; add scripted `BOB_GCAL_ASSUME_TTY` tests in `tests/gcal_note_cli.rs` and real PTY lifecycle tests in `tests/gcal_note_tty.rs` (reusing the macOS-portable `TIOCPTYGNAME` / `PENDIN` harness from `tests/gcal_ack_tty.rs`).

4. **Phase 4 — Docs & Reference Generation**
   - Update `docs/gcal-notes.md`, `docs/gcal-acks.md`, `docs/gcal.md`, and `docs/guides/plan-events-you-dont-own.md`.
   - Run `just docs-gen` and `just docs-check` (regenerating `docs/reference/cli/gcal.md`).
   - Run full `just all` on Linux + verify macOS CI (`tests/gcal_note_tty.rs` PTY restoration!).

---

## 6. Open Decisions for Bryan (Non-Blocking)

1. **Bare `bob gcal note` on a TTY**: Should bare `bob gcal note` on a TTY launch the Interactive Workbench (Option 1 — recommended, symmetric with `bob gcal ack`, with `-l` for static stdout), or should bare `bob gcal note` remain a static list and only `bob gcal note -e` (and `-c`/`-A`) enter the workbench (Option 2)?
2. **`Enter` default in bare `bob gcal note`**: Should `Enter` open the live inline quick-note bar (`n`) for empty/directive notes (falling through to `$EDITOR` for multi-line prose, while `bob gcal note -e` always opens `$EDITOR` on `Enter`), or should `Enter` always open `$VISUAL` (`nvim`)?
3. **v2 Cross-Repo Follow-Ups (defer to separate beads)**: Once v1 ships, would you like to extend `bob-cli-l4` (or file a sibling follow-up) to (a) surface `orphans[]` clearing in Mac Capture Command-E, and (b) add an Obsidian Ledger Tools keymap on an Event Task row to inspect/open its private event note?

---

## 7. Governing Decisions & Sources Verified

**Governing SASE decisions (read via `sase memory read`):**
- `decisions:bob-gcal-is-read-only-and-proposes-once` — Google stays read-only; vault owns local edits.
- `decisions:private-event-notes-beat-google-per-field` — Private notes layer over Google per field; one ownership rule.
- `decisions:gcal-root-follows-google-until-edited` — Unedited `[root::]` follows note/Google; vault edits win and report once.
- `decisions:buffer-reasons-ride-description-bullets` & `decisions:event-buffers-widen-the-span` — Buffer grammar and time-rail semantics.
- `decisions:q-and-ctrl-bracket-mirror-esc` — `q` and `Ctrl-[` mirror `Esc` in panel navigation; `q` types literally in text controls.
- `decisions:mac-capture-is-a-thin-client` — Mac Capture JSON contract (`bob gcal note -f json` schema 1) stays unbroken.
- `decisions:bob-cli-releases-ride-a-daily-train` & `cli_rules.md` — Sorted flags, short aliases, permanent aliases, daily release train.

**Code, tests, docs, and prior artifacts inspected:**
- `src/native/gcal/{mod.rs,cli.rs,note.rs,note/write.rs,ack.rs,list.rs,doctor.rs,journal.rs,gog.rs,ui.rs}`
- `src/native/{style.rs,spinner.rs}` and `Cargo.toml`
- `tests/{gcal_note_cli.rs,gcal_ack.rs,gcal_ack_tty.rs}`
- `docs/{gcal.md,gcal-notes.md,gcal-acks.md}`, `docs/guides/plan-events-you-dont-own.md`, `docs/reference/cli/gcal.md`, `docs/reference/mac-capture/event-notes.md`, `docs/reference/plugins/calendar-events.md`
- `research:202611/private_notes_for_unowned_gcal_events/private_notes_for_unowned_gcal_events.md`
- `research:202611/gcal_external_event_ack/gcal_external_event_ack.md`
- `plan:202611/gcal_external_event_ack.md` and beads `bob-cli-l5`, `bob-cli-l4`
- Live vault evidence: `~/bob/bob.md` (`^ez-event-task-note-edits`, `^edit-acked-events`, `^gcal-add-edit-from-cli`), `~/bob/file/clip-20261130-121104-bob-cli-on-master-is-v0-6-0-via-v1-95-0.md`, `~/bob/gtd_daily.md`, `~/bob/2026/20261220.md`, `~/bob/.bob/gcal/*.jsonl`, `~/.config/bob/config.yml`
