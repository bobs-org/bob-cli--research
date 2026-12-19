# Today walk

Design for `^today-walk` in `bob.md`: a fifth bracket walk, `]t`, over the open tasks already on today's plan.

The walk should feel like `]w` and `]b`. Same keys, same footer slots, same toast, same repeat. A different list. It should be obvious which session a task belongs to, and it should never invent a second meaning of Today.

## Verdict

Build it. The four walks do not cover the day's actual work, and the set they leave out is already defined, ordered, and cached.

Keep the scope tight. `]t` is a tour of the ledger Today set, grouped by open Pomodoro. It is not a new review ritual, not a fifth attention doorbell, and not a new scanner.

## What the task asks

From `bob.md`, task `^today-walk` (in progress, created 2026-12-18):

- Add a glossary strand for the term.
- Give it the same first-class support as the other four walk types.
- A likely keymap is `]t`.
- The walk traverses every open task that has a task link in an open Pomodoro in today's daily file.

Those four lines are the whole spec. The rest of this report is how to satisfy them without fighting the walks that already exist.

## What already exists

The bracket families are `s`, `w`, `n`, and `b`.

| Family | Keys | What it walks | Group jump | Attention |
| --- | --- | --- | --- | --- |
| `s` | `]s` / `[s` | Freshness review, PRE through POST | `]S` occupied review group | On when `]s` has any row |
| `w` | `]w` / `[w` | Pending, Next, and Ready tasks **off** today's plan | `]W` lane | On when a lane is over its cap |
| `n` | `]n` / `[n` | Neighbouring notes | `]N` group head | Never |
| `b` | `]b` / `[b` | Bank rows, waiting first | `]B` occupied day | On when a row is waiting |

`[[` / `]]` repeat the selected family. `[{` / `]}` repeat its uppercase jump. The desktop status bar shows `[[ s w n b ]]`. One walker-footer panel follows the persisted family, never the cursor. `bob walks` reports attention for `s`, `w`, and `b` only. `n` is first-class and absent from that report. Bob Mac Capture mirrors those three marks and does not walk.

Today is already a read-time set (`decisions:today-is-read-from-the-ledger`, `docs/plan.md`):

- Today's daily note, `## Pomodoros`, column-0 entries that are still open (`x`, `X`, and `-` are history).
- A direct child bullet whose body, after the Pomodoro marker is stripped, is exactly one plain or embedded task-block link. Nested bullets, mixed text, struck links, and fenced lines do not count.
- The link resolves to an open `#task` (` `, `*`, `/`, or `?`). Done and cancelled tasks drop out.
- Duplicate `(path, block id)` keeps the first link in ledger order.
- Snoozed tasks never enter the set. Off-clock tasks stay in it. Exempt entries, including PLAN, stay in it. Blocked tasks stay in it.

`bob plan` already emits that list as `today_tasks`, each row carrying `entry_line`, `entry_name`, and `ledger_line`. Ledger Tools already caches the same links: `todayCache.keys` in ledger order, plus per-link details (`entryLine`, `ledgerLine`, `name`, `range`, `placeholder`, `running`). `running` is the single open timed Pomodoro. Two open timed entries clear it. That matches Rust `is_current`.

`todayCache.details` is the wrong group source if read naively. For one task linked under two entries, details are sorted with the running entry first. `keys` and `bob plan` keep the earlier entry. The walk must follow `keys`.

The cache is link resolution, not the open-task filter. Today marks apply the filter at paint time: a 🍅 appears only on an open `#task` whose key is in the cache (`docs/today-marks.md`). Mod+click on that mark, and the command "Go to today's Task Link", jump back to the link in the daily note, preferring the running entry when the task is linked twice.

`obsidian_vimrc.md` binds `]s`, `]w`, `]n`, and `]b` and does not bind `]t`. A 2025 experiment used `]t` for tabs. That mapping is gone. Vim's `:t` and tag stack are unrelated.

`Ctrl+Shift+J` / `Ctrl+Shift+K` is a different command (`jump-to-next-open-task`). It walks Ready, In Progress, and Next tasks vault-wide, skips Blocked, and **moves** a Pomodoro when the cursor is on an open entry. Leave it alone.

`^jump-to-current-first` asks for `]s` / `]w` / `]b` to land on the current element before stepping. Its own work log asks whether that is real. Do not block this walk on it, and do not invent a special first-press magnet that only `t` has.

## Is this a good idea?

Yes. `]w` is defined as the tasks that are **not** on today's plan. `]s` is the freshness queue, and a Today-linked lane keep is an early stamp, not the day's order. `]n` changes notes. `]b` is money. Nothing walks the plan in the order it was written.

During the day the daily note is a program: sessions in order, tasks under each session. The keyboard for that program today is scrolling and clicking, or `Ctrl+Shift+J`, which ignores session boundaries and will reorder a Pomodoro if the cursor is on its header. A bracket letter fixes that with a gesture the other four walks already taught.

The beautiful version is thin. Membership, order, session names, time ranges, and the "current session" flag are already computed. The walk is a projection of that cache plus the open-task check the marks already make. A third scanner, in the navigation plugin, would drift from `bob plan` the way a `#today` tag once drifted from the ledger.

The ugly version is the one that also becomes a review mode: auto-advance on close, a doorbell that stays lit all afternoon, a Mac mark, a new JSON family inside `bob walks`. That copies the shape of `]s` onto a list that is not a decision queue. The TODAY badge already shows the on-clock budget. A dot that means "you still have a plan" is noise, and it would teach the real dots (`s`, `w`, `b`) to be ignored.

## Adjustments to the task

These change the reading of the note. They are the design, not extras slipped in.

1. **First-class means the bracket machinery, not a fifth attention fact.** Keys, uppercase jump, `[[` / `]]` and `[{` / `]}`, a selector letter, a footer panel, a toast, empty states, vimrc, docs, and a glossary strand. `bob walks` stays `s`, `w`, `b`. Mac Capture stays as it is. `n` is the precedent: fully a walk, never a mark. The task says "to Obsidian."

2. **The membership sentence is the existing Today set.** "Task links in open Pomodoros" means dedicated task links, open tasks, first occurrence wins. Closed Pomodoros, struck and nested links, mixed-text bullets, done tasks, and snoozed-but-unlinked rows stay out. Do not build a looser scanner beside `computeTodayLinks` / `today_tasks`.

3. **Groups are open Pomodoros in ledger order.** `]T` jumps sessions. Today roots stay on the plan block. Status order and note order would fight the plan Bryan already arranged.

4. **The selector becomes `[[ s t w n b ]]`.** `t` sits between review and the lanes. Morning order is: decide (`s`), do today's plan (`t`), look at what is still off the plan (`w`), then notes and money. Appending `t` after `b` preserves old letter positions and puts the day's work next to the bank.

5. **A cold start prefers the single open timed Pomodoro** when that session still has a walked task. Otherwise the first task. `]t` with no origin should not replay the morning's finished placeholders before the session that is open now.

6. **The plan surface is a real origin.** The cursor on a dedicated link is the cursor on that task. The cursor on a Pomodoro header lands on that session's first walked task. From the daily note, `]t` should move through the plan you are looking at.

7. **Closing, stamping, snoozing, or moving a task does not auto-step this walk and does not move `]s`.** The next `]t` resumes at the neighbour. `]s` already auto-advances from its own landing. A second advance on the same close would fight it whenever a today task is also due for review.

8. **Do not add a "show this in the daily note" command.** Mod+click on 🍅 and "Go to today's Task Link" already do that, and they prefer the running entry when a task is linked twice. The walk visits the task once, in plan order. Those two behaviors answer different questions. Keep both.

## Recommended solution

`t` is the today walk. It lists Today's open tasks in ledger order and groups them by the Pomodoro of the link that won dedupe.

### Membership

Start from `todayCache.keys` once the cache is ready for today's date and daily path. Keep a key only when Tasks shows one open `#task` for that path and block id, status ` `, `*`, `/`, or `?`. Drop done and cancelled tasks with no comment. Drop keys that are not an open task. Duplicate ids in the host note are not a row, same as the mark.

The group of a kept task is the **first** detail in ledger order (lowest `entryLine`), never `details[0]` after the running sort.

If the cache is not ready, the walk is unavailable. Show the loading state. Do not guess a list from the note under the cursor.

That order must match `bob plan`'s `today_tasks`. One fixture can assert both.

### Keys and the selector

| Key | Command | Effect |
| --- | --- | --- |
| `]t` / `[t` | `jump-to-next-today-task` / `jump-to-prev-today-task` | Step one task, wrapping |
| `]T` / `[T` | `jump-to-next-today-session` / `jump-to-prev-today-session` | First task of the next / previous occupied session |
| `]]` / `[[` | existing repeat | Step while `t` is selected |
| `]}` / `[{` | existing uppercase repeat | Session jump while `t` is selected |

`N` is a vim count, one landing, same as lanes. Family commands and a click on `t` record the family. Repeats do not. The empty notice becomes: `Nothing to repeat yet — press ]s, ]t, ]w, ]n, or ]b first`.

`walkMode` goes to v8 because the family set grows. The footer and the indicator ship together. A consumer that does not know `t` ignores it.

The letter `t` has **no** attention dot, in any hue, on or off selection. When `t` is selected its ink is the current session's theme hue: the running session if it still has a walked task, otherwise the session under the cursor, otherwise the first session. No hue means the ordinary active letter. Theme hue follows the existing rule (configured type, pin, exempt mute, area, hash). PLAN and other exempt names wear the mute. An unnamed session wears the dim unnamed treatment the plan block already uses, labeled `(unnamed)`.

Clicking `t` selects the family, runs no walk, and writes nothing.

Vault vimrc, in the same shape as the `]w` and `]b` blocks:

```vim
" ]t / [t walk open tasks on today's plan; ]T / [T jump to the next / previous Pomodoro.
```

No default Obsidian hotkey. The other walks are bound in the vimrc, not in the command table.

### Where a press lands

Land on the task line in its home note. Reuse the note-switch save and disk check the review walk already runs before leaving a note. Record a jump so `Ctrl+O` returns. Replace the previous today toast. Do not stack notices. Do not add the review walk's 350 ms gesture lock. Counts already collapse into one landing, and a lock would swallow a fast second `]t`.

The toast is the lane card, retitled:

- Checkbox glyph of the task (` `, `*`, `/`, `?`), so status stays visible. Blocked keeps the existing block mark on the line itself.
- Session pill in the theme hue. A running session is prefixed `▶`.
- `2 of 3` inside the session, and `5/8` for the whole walk.
- A rail of dots, one per task, colored by session hue, with the current dot marked. Past 30 tasks, a split bar with a caret, flex by session size. Same threshold as lanes.
- A wrap draws `↻` on the receipt.
- Hint: `Alt+Z later`. That is how a task leaves the live plan. Do not hint `Ctrl+Shift+Enter today`. These tasks are already today.

`Alt+Z` is a hint, not an automatic action. The walk itself writes nothing.

### Origin

Resolve in this order.

1. **Cursor on a walked task line** (path and block id). Step from that index: `]t` goes to the next task, `[t` to the previous. Wrapping sets the wrap flag.
2. **Cursor on that task's first-occurrence link** in today's daily note (the `ledgerLine` of the detail that assigned the group). Same as standing on the task.
3. **Cursor on an open Pomodoro header, or in its body but not on a walked link.** This is not a member, so do not step past the session. `]t` lands on the first walked task of this session at or after the cursor. If this session has none, the next occupied session's first task. `[t` lands on the last walked task of this session before the cursor, else the previous occupied session's last. A header press opens the session you are looking at.
4. **Anchor still in the list.** Step from it. The anchor is the last today landing, and it dies at the next landing, same lifetime as the lane anchor. It is not a magnet that pulls you back from unrelated notes.
5. **Anchor key gone** (completed, cancelled, unlinked, snoozed). Land on the neighbour in the step direction. The row that now sits at the old index for `]t`, the previous row for `[t`.
6. **Cold start.** `]t` lands on the first walked task of the running session when `todayRunningEntryLine` is set and that session has one. Otherwise index 0. `[t` lands on the last task. A cold start is not a wrap.

`Ctrl+Shift+J` on a Pomodoro header still moves the entry. `]t` on that header walks. The two keys stay distinct, which is the point.

### Groups

An occupied session is an open Pomodoro that owns at least one walked task after dedupe. Empty placeholders, sessions whose links are all done, and sessions whose only links were deduped into an earlier session are skipped.

`]T` lands on the first task of the next occupied session. From the middle of a session, `[T` lands on the **previous** session's first task, not this session's first. Same rule as `[W`. With no origin, `]T` enters the first occupied session and `[T` the last. One occupied session: the jump lands on its first task and marks the wrap. `N]T` moves N occupied sessions and wraps at the ends.

### Footer

While `t` is the persisted family, the walker footer shows one today panel in the slots every family already uses. Words match the toast, so the bar and the card cannot drift. One view model, two painters.

| State | Position | Group | Detail | Hint | Meter |
| --- | --- | --- | --- | --- | --- |
| On a walked task | `Today 5/8` | `BUILD 2/3` | `▶ 0945-1015`, or the placeholder's dim label | `Alt+Z later` | session rail |
| Rows exist, cursor is not on one | `Today 8` | `]] next` | | | rail |
| Cache ready, Pomodoros section exists, zero open tasks | `Today clear` | | | | |
| Cache ready, no daily note or no Pomodoros section | `No plan yet` | | | | |
| Cache not ready | `Today loading` | | | | |

`Today clear` and `No plan yet` are different. Clear means the plan exists and nothing open is linked. No plan means there is nowhere to walk.

Remaining sessions appear as short pills after the hint and drop from the end as the bar narrows. The meter is the rail, not `7/10`. The plan block already owns the on-clock budget, and that fraction hides off-clock tasks that are genuinely in this walk. The tooltip can say `8 open tasks on today's plan` and point at `]} / [{ jump sessions`.

Glyph is 🍅, the same mark the task lines wear. It shows only in this panel. The selector letter stays `t`.

A selected family always paints, including the calm states. Mobile gets no footer item, same as the others. The commands still exist.

### What it must not do

- Write, stamp, create a daily note, or move a Pomodoro.
- Change the `]s` anchor, advance `]s`, or set review attention.
- Include snoozed identities, closed Pomodoros, or dependency targets that were not linked directly.
- Add `t` to the `bob walks` array, bump that schema, or light a Mac mark.
- Re-sort by root, priority, status, or title.
- Use `details[0]` as the session when a task is linked twice.
- Auto-advance when Ctrl+Enter, Alt+F, Alt+N, or Ctrl+Shift+M happens to be pressed on a today task.

After any of those writes, the list rebuilds from the cache. The next `]t` applies the origin rules above. A snooze or a close removes the row. The anchor-gap rule then lands on the neighbour. That is the resume, and it costs one key, on purpose.

### Worked example

Open Pomodoros, top to bottom. The morning PLAN entry is already closed and does not appear.

```text
- [ ] (**0945-1015** [t:: 30m]) — BUILD      ← the only open timed entry
    - [[bob#^parser]]
    - [[bob#^footer]]
- [ ] () — FIX
    - [[bob#^vimrc]]
- [ ] () — PLAN
    - a note, no task link
- [ ] () — READ
    - [[bob#^parser]]                        ← duplicate, dropped
    - [[bob#^paper]]
```

Walk, four tasks:

| # | Task | Session |
| --- | --- | --- |
| 1 | parser | BUILD |
| 2 | footer | BUILD |
| 3 | vimrc | FIX |
| 4 | paper | READ |

PLAN is empty and skipped. READ keeps `paper` because `parser` already belongs to BUILD.

- Cold `]t` lands on `parser`, because BUILD is the running session.
- `]t` goes to `footer`, then `vimrc`, then `paper`, then wraps to `parser` with `↻`.
- `]T` from `footer` lands on `vimrc` (first task of FIX).
- `[T` from `vimrc` lands on `parser` (first task of BUILD, not of FIX).
- Cursor on the BUILD header: `]t` lands on `parser` and does not skip to `footer`.
- Cursor on the `parser` link: `]t` steps to `footer`.
- Checking off `parser` removes it. The next `]t` from that stale anchor lands on `footer`.
- `]s` is wherever it was.

Toast on `footer`: checkbox, pill `BUILD`, `2 of 2`, receipt `2/4`, rail with the BUILD segment lit, hint `Alt+Z later`.

### Where the code goes

**bob-ledger-tools.** A `todayWalk` namespace beside `laneWalk`: the filtered list, the pure step planner, the pure session planner, and the footer view model. It reads the Today cache and Tasks. It does not reimplement link extraction.

**bob-navigation-hotkeys.** Four commands, the notice card, `BRACKET_MODE_FAMILIES` with `t` between `s` and `w`, repeat tables, and `walkMode` v8. The thumb positions come from the segment list. Do not hardcode four letters.

**Vault `obsidian_vimrc.md`.** The four `nnoremap` lines and the comment above them.

**Glossary.** A `Today Walk` strand, written through the memory-write path, not by editing the strand file directly. Suggested body:

> The `t` bracket walk over Today's open tasks. `[t` / `]t` step to the previous or next task. `[T` / `]T` jump to the first task of the previous or next open Pomodoro that still has one. `[[` / `]]` and `[{` / `]}` repeat those while `t` is selected. Membership is the ledger Today set: dedicated task links under today's open Pomodoros, open tasks only, first link wins, ledger order. The walker footer shows this panel while `t` is selected. The walk writes nothing and does not move the `]s` cursor. It is not the `]w` lane walk, which is Pending, Next, and Ready outside Today. It carries no attention mark. `bob walks` remains `s`, `w`, and `b`.

Aliases: `]t`, today bracket walk. Link `decisions:today-is-read-from-the-ledger`, `glossary:walker-footer`, `glossary:pomodoro`, `glossary:task-link`, and `glossary:link-walk` so the strand says what it is not.

**Docs.** The navigation-hotkeys page gains a Today walk section next to Lane walk. `docs/walks.md` gains one paragraph: `t` is a bracket family and is absent from the attention report, on purpose. No `Cargo.toml` or `CHANGELOG.md` edit.

**A decision record, when this is implemented.** Claim: the today walk is the ledger Today set, grouped by open Pomodoro, with no attention fact. Cite `decisions:today-is-read-from-the-ledger` and `decisions:review-attention-follows-the-walk`. The second one is why a mark means "this family has somewhere to land that needs you." Today's rows are the plan. They do not need a second signal.

### Tests worth writing first

- Walk order equals `today_tasks` for the same note, including a duplicate link whose later copy sits under the running session.
- A done task with a live link is absent. A `[?]` task is present. An off-clock task is present. A closed Pomodoro is absent.
- A nested link, a struck link, and a mixed-text bullet are absent because the existing extractor skipped them.
- An empty session is skipped by `]T`. A single occupied session wraps and says so.
- Cursor on the winning ledger line steps from that task. Cursor on the header of that session lands on its first task.
- A vanished anchor resumes at the neighbour and does not wrap unless the neighbour wrapped.
- Cache not ready yields loading, never the first heading under the cursor.
- A `]t` landing does not change the stored `]s` position.
- `bob walks` JSON is still three families.

## Rejected alternatives

**Fold it into `Ctrl+Shift+J`.** That chord already jumps a different set and moves Pomodoros. Adding a third meaning to it is how the current surprise happened.

**Stay inside the daily note and only move the cursor between links.** Enter already opens the link under the cursor. `]s` and `]w` land on the task because that is where the work is. The toast and the footer carry the session you would have seen by staying in the note. `Ctrl+O` and the 🍅 jump come back.

**Make `t` a filter inside `]w`.** `]w` means off today's plan. Mixing the complement into the same letter makes both lists harder and forces the footer to switch membership under one letter.

**Order by Today root, or by status with `[/]` first.** Roots are a summary on the plan block. Status order scatters a session. Ledger order is the plan.

**Auto-advance on Ctrl+Enter, the way `]s` does.** Review advance is landing-gated and already owns that key. Two cursors moving on one close is the unreliable version of this feature.

**An attention dot while any today task remains.** It would be on for the whole working day. The TODAY badge already counts the budget. If a later predicate is worth a mark, the honest candidates are narrow: unresolved links, or a running session with no open task. Those are plan lints. They are not this walk. Reopen the attention question only for a predicate that is off on an ordinary afternoon.

**A new `bob` subcommand for the list.** `bob plan` already prints it.

**Landing on Today roots, or offering `]T` as "next root."** A root can span several sessions, and one session can span roots. The group you can see on the daily note is the Pomodoro.

## What I would ship

One new letter, `t`, between `s` and `w`. `]t` steps Today's open tasks in plan order. `]T` jumps to the next session that still has one. The footer and the toast speak in session names and theme hues. The list is the Today cache filtered to open tasks, checked against `bob plan`. Nothing is written, `]s` is untouched, and no new dot lights up.

That is the whole feature. It is intuitive because it is the plan you already wrote, reliable because it does not define Today again, and beautiful because it uses the session pill, the rail, and the tomato the rest of the day view already taught.
