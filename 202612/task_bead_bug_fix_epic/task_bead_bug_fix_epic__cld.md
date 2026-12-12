# Ten task beads worth fixing: a ranked bug list for one sequential epic

> **Research query:** Review the task beads for this project, identify the ones that are
> real bugs, and rank at most 10 for an epic whose phases run one after the other.

Researcher `cld`, 2026-12-12.

## Bottom line

- **Fix these ten, in this rank order:** `x3`, `v8`, `ri`, `qs`, `rx`, `sv`, `oy`, `ws`,
  `pe`, `vx` (all `bob-cli-*`). I reproduced every one of them by running it, not only by
  reading code.
- **Nine are product bugs. `x3` is not.** It is three stale tests. It is on the list
  because master CI is red on exactly those tests, so no phase can pass `just check` and
  nothing has been released since v0.8.0 on Dec 7. It has to go first.
- **Start with `v8` after that.** It is the only one of the ten that deletes text the user
  wrote, and it does so without saying so.
- **Two beads need rescoping before they are planned.** Half of `sv` no longer
  reproduces. `qs` is filed as large, but I found the cause and it looks medium.
- **At least eight other open beads look already fixed** and should be closed, not
  planned ([list](#beads-to-close-not-plan)).

## Ranked list

Ranked by harm: lost or wrong data first, then features that break in daily use, then
narrower cases. `x3` is first only because it blocks the rest. "Size" is my estimate, with
the filed size in brackets where it differs.

| Rank | Bead | What goes wrong | Repo | Size |
| --- | --- | --- | --- | --- |
| 1 | `bob-cli-x3` | Three stale book-birth tests keep CI and every release red | bob-cli | S |
| 2 | `bob-cli-v8` | `bob task reconcile` deletes your notes under a canceled task's link | bob-cli | M |
| 3 | `bob-cli-ri` | Every note switch in Obsidian starts 7 `bob` processes | bob-plugins | M |
| 4 | `bob-cli-qs` | Today's 🍅 never shows on tasks in Reading view | bob-plugins | M (L) |
| 5 | `bob-cli-rx` | `bob periods brief` reports wrong keep counts and the oldest reason as the latest | bob-cli | S |
| 6 | `bob-cli-sv` | LINKS and LINKED FROM rows stay raw text in Reading view | bob-plugins | M (L) |
| 7 | `bob-cli-oy` | Esc in two Task Card sub-stages closes the whole card | bob-plugins | M |
| 8 | `bob-cli-ws` | A lone `@notebook` header is reported as an error | bob-cli | M |
| 9 | `bob-cli-pe` | Child lines in a task-list capture get no picker and no "needs" | bob-cli | M |
| 10 | `bob-cli-vx` | Subscription suggestions match only one payment, so later charges are missed | bob-cli | M |

If the epic has to shrink, cut from the bottom.

## Recommended phase order

Phase order differs from rank so that work in one repo stays together, and each phase
starts from a green tree.

1. `x3`: turn master green.
2. `v8`
3. `rx`
4. `ws`
5. `pe`: straight after `ws`, because both change how capture parses a draft.
6. `vx`
7. `qs`: first of the bob-plugins phases.
8. `sv`: straight after `qs`, because the fix may be the same kind.
9. `ri`
10. `oy`

Each phase should reproduce the bug first, add a test that fails before the fix, pass that
repo's gates, and close its bead with the evidence. bob-plugins phases must edit `src/`
fragments and rebuild, then deploy with `bob plugins sync`, never with `--force`. For
`qs`, `sv`, and `oy`, the test must run in real Obsidian, because the fake-DOM unit tests
did not catch any of them.

## The ten beads in detail

### 1. `bob-cli-x3`: stale tests block everything

- **Evidence:** CI run 48870604167 and Release run 48926996429 both fail on the same three
  tests, on Ubuntu and macOS:
  - `book_birth::missing_books_note_births_a_project_and_is_byte_stable`
  - `book_state::progress_moves_state_and_the_current_chapter`
  - `scan_integration::v2_two_births_share_one_parent_and_settle`
- **Cause:** `e567457e` deliberately changed the generated `^prj` line to a titled form,
  and these tests still expect the old one.
- **Fix:** update the tests, not the product.
- **Done when:** CI is green on the exact SHA. See
  `decisions:bob-cli-releases-ride-a-daily-train`.

### 2. `bob-cli-v8`: reconcile deletes authored notes

- **Evidence:** in a scratch vault, a Pomodoro bullet linking to a canceled task had a
  child note, "my authored note about t". Reconcile removed both. Its output mentioned
  only the canceled reference.
- **Cause:** `src/native/task_status_hooks/structure.rs:208-240` deletes the bullet's full
  range of lines.
- **Fix:** keep the notes, as two existing paths already do
  (`task_cancel::prune::prune_daily`, and the `keep_notes` option used for Blocked links).
- **Watch out:** the deletion is documented behavior, in `docs/task-status-hooks.md` and
  in `bob task reconcile --help`. The plan should call this an intended behavior change
  and update both. `decisions:consumption-keeps-notes-and-recorded-time` rejects removing
  a link-only bullet with its full subtree, although its wording names Blocked and
  completed links rather than canceled ones.
- **Done when:** the child note survives, the link becomes plain text, and a bullet with no
  notes is still removed.

### 3. `bob-cli-ri`: seven processes per note switch

- **Evidence:** I put a logging wrapper around `bob` and switched between plain notes that
  show no catalogs, in real Obsidian. Seven real switches started **49 processes**, and 20
  idle seconds started none. Each switch ran `notebooks`, `albums`, `projects`, and `areas`
  `list`, plus `bank report`, `bank config`, and `bank subscriptions`.
- **Cost:** on the live vault on athena, one round uses about 1.6 s of CPU. I did not
  measure the Mac.
- **Cause:** each data service forces a refresh on `file-open` and `active-leaf-change`
  while it has a subscriber, and some painters stay subscribed permanently. In
  `bob-ledger-tools/src`, see `241a:855`, `241ab:710`, `241ag:328`, `241m:663`, and
  `241j:589-590`.
- **Fix:** refresh when a relevant file changes or a visible surface needs the data, not on
  every switch. The bead's +1 adds that any unrelated note write also triggers the albums
  refresh; include that.
- **Done when:** the same wrapper logs zero processes when switching between plain notes,
  and an open catalog still updates after a relevant edit.
- **Not included:** `bob-cli-p2` (no backoff when `bob` fails) touches the same code. Keep
  it separate unless the fix covers it at no extra cost.

### 4. `bob-cli-qs`: no 🍅 in Reading view

- **Evidence:** the repo's own `obsidian-snooze-marks-e2e.cjs` fails its
  `reading-tomato-regression` check in real Obsidian, with zero marks found.
- **Cause (new finding):** the Tasks plugin (8.6.0) replaces each task's list item after
  Bob has painted it, and the copy drops Bob's 🍅. Nothing paints it again, and
  `todayMarkRowSkipped` skips rows that Tasks has rendered. Calling Bob's own paint
  function by hand afterwards showed the mark on all three expected rows.
- **Fix:** repaint after Tasks renders, in
  `bob-ledger-tools/src/276-plugin-today-marks-reading.js`. `267-plugin-date-marks-tasks.js`
  and `279-plugin-task-theme-tasks.js` already handle Tasks-rendered rows.
- **Done when:** that e2e check passes without weakening it.

### 5. `bob-cli-rx`: wrong Rotten Log facts in period briefs

- **Evidence:** a task kept once, followed by a Schedule Log with two entries, was reported
  as "kept 3×" with the oldest schedule reason.
- **Live exposure:** of 133 Rotten Logs in the vault, 77 have more than one entry, so they
  can show the wrong "latest" reason. 37 are followed by another log, so they can be
  miscounted. These briefs feed the AI-drafted period reviews.
- **Cause:** in `src/native/periods/brief.rs`, `rotten_entries_as_of` (~2009) and
  `rotten_log_reason` (~2157) do not stop at the next log, and they treat the last line as
  the newest entry.
- **Done when:** that fixture reports "kept 1×" with the right reason, and a log with
  several entries reports the newest by date.

### 6. `bob-cli-sv`: raw relation rows in Reading view

- **Rescope first:** BLOCKS and DEPENDS ON rows now render correctly. Only **LINKS** and
  **LINKED FROM** rows still fail.
- **Evidence:** in real Obsidian both rows stayed raw. Calling `renderRelationChipsIn`
  again by hand fixed both.
- **Live exposure:** about 50 notes contain a LINKS row and about 100 contain a
  LINKED FROM row.
- **Cause:** not pinned down. The manual call working suggests a timing problem like
  `qs`. Start the phase by finding out why the first pass misses.
- **Where:** `bob-ledger-tools/src/282-plugin-relation-render.js`.
- **Done when:** both rows render on first open, with a real-Obsidian check.

### 7. `bob-cli-oy`: Esc closes the whole Task Card

- **Evidence:** the bead says this "may" happen. It does. With real key events in real
  Obsidian, one Esc closed the card from both the Type stage and the "Link with a relation"
  stage.
- **Cause:** Obsidian's own modal Esc handler runs first, so the code meant to go back one
  step is never reached. That code is at `450-picker-keydown.js:143` and
  `352-picker-task-card-theme-stage.js:967`, in `bob-navigation-hotkeys/src`.
- **Fix:** route both stages through `onEscapeKey` (`340-picker-core.js:133`), as the prose
  fields already do. `decisions:q-and-ctrl-bracket-mirror-esc` applies, so check `q` and
  `Ctrl+[` as well.
- **Open question:** Esc also closed the card from the schedule stage and the Links list. A
  code comment suggests that may be intended, so the plan should say which stages go back.
- **Done when:** a real-Obsidian test shows one Esc returning to the previous stage.

### 8. `bob-cli-ws`: lone notebook header rejected

- **Evidence:** `capture-parse '@python'`, where `python` is a notebook, returns the error
  `notebook_holds_no_tasks` and no needs.
- **Cause:** the header is parsed as an empty task list. The error is raised in
  `src/native/capture_language/notebook.rs:919`.
- **Fix:** treat it as an unfinished note capture that still needs text. See
  `decisions:notebook-routes-write-notes`.
- **Done when:** the draft reports a text need, and a real checkbox aimed at a notebook is
  still refused.

### 9. `bob-cli-pe`: no picker on task-list child lines

- **Evidence:** `&wo` on a child line returns no context, no candidates, and no needs, yet
  capture accepts the finished form `&work:wo` on the same line.
- **Fix:** give child lines the same completion and parse feedback as top-level lines, for
  `&`, `*`, `~`, and `@`.
- **Watch out:** Obsidian and Bob Mac Capture both read this JSON. If its shape changes,
  the Mac app needs a matching change and a green macOS CI run.
- **Done when:** completion and needs on a child line match what capture accepts.

### 10. `bob-cli-vx`: subscription suggestions tied to one payment

- **Evidence:** I imported four monthly Google Cloud charges into a scratch bank. `bob bank
  check` suggested **four** subscriptions, each with a ready-to-paste match such as `Google
  Cloud 4l2t4 …`. Pasting one creates a record that misses the charges from all the other
  months.
- **Cause:** `candidate_needle` (`src/native/bank/check_subscriptions.rs:673`) returns the
  full payee, including the payment code. Grouping by `merchant_key` splits on the same
  code.
- **Watch out:** this is the least certain fix of the ten. Codes like `KLCW` contain no
  digits, so removing digits is not enough. Prefer no suggestion over a match that is too
  broad.
- **Done when:** those four charges give one suggestion that matches all four, and two
  different merchants never merge.

## Near misses

These are real bugs too, unless noted. They lost out on harm or frequency, or cannot be
bounded well enough for a sequential epic.

| Bead | Status | Why it is not in the ten |
| --- | --- | --- |
| `bob-cli-ic` | Reproduced: one deleted Gmail thread blanks the whole `bob gmail list -r` | Fails loudly and only on demand. Small; the **first substitute** if a slot opens. |
| `bob-cli-x7` | Reproduced: code inside a callout prints with `> ` in front | Filed today. No live vault note has a quoted code block. |
| `bob-cli-wn` | Reproduced: a PDF with a damaged index is refused, though `pdfinfo` reads it | Rare, and `mutool clean` works around it. |
| `bob-cli-wl` | Real: two daily notes were renamed to `k.md` and `j.md` on Dec 9 and 10, then restored | **The most worrying exclusion.** The trigger is unknown, so it needs its own investigation first. |
| `bob-cli-cd` | Reproduced: four `bob-emoji` files are still tracked in the live vault | Needs coordinated vault changes on three machines, not a code phase. |
| `bob-cli-u7`, `ua`, `rr` | Cause confirmed in code, not run | Narrow: overwritten snapshots, a day-old cache, and very narrow windows. |
| `bob-cli-m9`, `hw`, `jp`, `t3`, `p7`, `o7`, `o8` | Reproduced | Small and rare; a good batch for a later cleanup. |
| `bob-cli-qz` | Did **not** reproduce in real Obsidian | Needs a fresh repro. My prose fixture did not hide its title as the bead describes. |

## Beads to close, not plan

A triage pass should confirm and close these.

- **Fixed at current HEAD, checked by me:** `tp`, `pu`, `j7`, `vh`, `l6`.
- **Their own notes say fixed:** `tf`, `ss`, `rq`.
- **Probably fixed, not checked:** `t0` and `np` (bob-plugins `2b335af0`), `mv`
  (`dbdc7d24`).
- **Worked around on athena:** `ul`, because a newer pandoc is installed there.

## How I checked

- **Scope:** 419 open task beads in my first snapshot: 108 bug, 40 CI, 33 flake, and the
  rest features, memory, or untyped. Two more bugs, `x7` and `x8`, were filed while I
  worked. I read `x8` but did not test it.
- **Not every bug bead was tested.** I shortlisted from the descriptions, then ran or read
  the strongest candidates. A serious bug with a vague description could have been missed.
- **Versions:** bob-cli `9ce4b7f3`, bob-plugins `27ad994a`, bob-mac-capture `b2e9b35e`.
  bob-cli master has since moved to `f28ff13b`. That commit changes only PDF code-block
  rendering and docs, so it touches none of the ten.
- **Method:** a debug `bob` built from HEAD, scratch vaults, and real Obsidian under a
  virtual display. The live vault was only read, for counts and timings. No repo source was
  changed.
- **Line numbers** are from those versions and will drift.
- **No conflicts seen:** all ten beads are still `ready`, and I saw no agent
  implementing any of them.
