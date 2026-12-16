# Bob should own recurring spawn, pin by species, and chain last time

**Researcher:** grk · **Date:** 2026-12-16 · **Swarm suffix:** `__grk`
**Question:** What is the best way to implement `^better-recur` ("Add much better support for recurring tasks!") so it is intuitive, reliable, and beautiful? Is the plan a good idea? What should change?
**Peer reports:** not consulted (per swarm instructions).
**Input material:** `~/bob/bob.md` `^better-recur` and merged `^recur-task-anatomy`; Keep note `1a27ba56796.a9ecb62767793f89`; live vault `recur.md`, `gtd_daily.md`, `done/recur_done.md`; bob-cli complete/refuse paths; bob-plugins `completeTaskAtCursor` / Tasks-command follow-up; Obsidian Tasks `Task.createNextOccurrence` and Recurring Tasks docs; decisions `recurring-occurrences-walk-when-due`, `task-block-anatomy`, `task-reqs-are-met-with-their-task`, `task-lines-carry-birth-and-close-minutes`, `unblocked-tasks-are-offered`, `mac-capture-is-a-thin-client`; prior research `research:202611/task_reqs_design`, `research:202611/explicit_micro_tasks`; glossary Task Requirement, Note Bullet, Successor Offer, Task Drawer.

Figures rendered with mermaid-cli 12.0.0 under the Highlights PDF config (DejaVu Sans, `securityLevel: strict`).

## Bottom line

**Yes — finish the clone-instance model Bob already lives in, and take the write away from Obsidian Tasks.** The plan in `^better-recur` is the right product: keep a history of sittings, carry the procedure forward, and jump to last time. The plan as two bullets is too thin to implement, and the current engine cannot deliver either bullet.

Today recurrence is a line cloner owned by Obsidian Tasks. Ctrl+Enter in Obsidian calls `obsidian-tasks-plugin:set-status-symbol-to-x` so the plugin can insert the next line. Capture, CLI, Mac, complete-labels, cancel, and merge all refuse with "complete it in Obsidian so Tasks writes the next one." Tasks copies the **line**, strips `^id` / `[id::]` / `[dependsOn::]`, and does not copy children ([issue #2519](https://github.com/obsidian-tasks-group/obsidian-tasks/issues/2519), closed as not planned). A 2026-12-16 vault census found **26 open recurring `#task` rows, 0 with children, 0 with block ids**. Procedure, templates, and last-email links live in the **title**.

**Recommended solution:** one Bob spawn writer, used by every managed Done. Keep the authored `[repeat::]` grammar. Insert the next occurrence above the closed one (Tasks' default, already assumed by freshness CL10). Copy children **by species** (requirements, copy/run chips, standing Depends-On; notes/logs/wires stay with this sitting unless a note is `#pin`). Mint block ids and write one managed `🔁 **LAST TIME:**` line, rendered as a quiet chip on the recurrence mark. Stamp `created_at` on the **new** occurrence and `closed_at` on the **closed** one. Do not merge this with `^forever-tasks`.

## Critique of the plan

The plan as written in `bob.md`:

- Auto-link to previously completed task.
- Preserve task anatomy for recurring tasks (Keep: "Preserve task anatomy for recurring tasks!"; merged from `^recur-task-anatomy`).
- A note that "pinned sub-bullets" was delegated out and merged back.

**The idea is good.** Bryan already chose clone-and-archive over in-place reschedule: `done/recur_done.md` and `done/gtd_daily_done.md` hold 1,579 closed recurring rows. Things 3's repeating to-do plus Logbook is the same shape. Todoist-style "the same task reschedules" would erase the sitting Bob already files.

**The framing should grow in one place and shrink in another.**

Grow: "better support" has to name the **writer**. Anatomy and last-time links are consequences of who writes the next occurrence. As long as Tasks owns spawn, Bob can only patch after the fact, and capture/CLI/Mac stay mute. `decisions:mac-capture-is-a-thin-client` already says Mac never parses or writes the vault; the spawn plan has to come from bob.

Shrink: "pinned sub-bullets" should not become a new container, a new checkbox species, or a required `#pin` on every child. Bob already has a closed anatomy (`decisions:task-block-anatomy`). Pin **by species**, with `#pin` only as an opt-in on a note. That is the Keep request (preserve anatomy) without a new outline dialect.

I would take this approach rather than wrapping Tasks forever, waiting for upstream children (not planned), switching to in-place reschedule, or inventing a hidden series master.

### Adjustments to the requirements

Call these out as changes to the request as written.

**ADJ-1 — Bob owns spawn; keep `[repeat::]` as the rule.** Do not invent a Bob-only recurrence field. Do not keep "complete it in Obsidian" as a product surface. One Rust planner returns the next line, the pinned children, the LAST TIME line, and the closed-occurrence edits. Obsidian Ctrl+Enter, capture `!`, CLI complete, and Mac all apply that plan. Raw Tasks checkbox remains a known degraded path (line clone only); intercept it in the cycler when the click is in Bob's editor.

**ADJ-2 — Pin by species, not a Pinned drawer.** Default pin: requirements (copy, reset to `[ ]`), copy chips and run chips (copy as notes), standing `⛓️ DEPENDS ON:`. Default occurrence-local: note bullets, Work/Schedule/Rotten/Cancel/Reopen logs, Gmail wires, `🪢 LINKS:` / `LINKED FROM:`. Opt-in: `#pin` on a note that should travel. This is the Keep "preserve anatomy" request with a rule instead of a marker zoo.

**ADJ-3 — Last-time is a managed link, not a successor offer.** `decisions:unblocked-tasks-are-offered` forbids auto-linking recovered dependents. An occurrence chain is history, not a pull-in. Store `🔁 **LAST TIME:** [[note#^id]]` as one managed line; render it as a "last time" chip on the existing recurrence mark (`docs/date-marks.md`). `collect-done` already rewrites wiki links when the closed block moves to `done/`.

**ADJ-4 — Reopen `created_at` on the new occurrence.** `decisions:task-lines-carry-birth-and-close-minutes` refuses `created_at` on `[repeat::]` lines because Tasks would clone it. Once Bob writes spawn, that reason dies. New occurrence: `created_at` = the close gesture's clock. Closed occurrence: `closed_at` as today (already the 199f follow-up). Never copy `[fresh::]` / `[keeps::]` onto the next line (`decisions:recurring-occurrences-walk-when-due`).

**ADJ-5 — Recurring close still skips the requirements audit card.** `research:202611/task_reqs_design` deferred per-occurrence reqs to this task and skipped the card on recurring owners. Keep the skip. Reqs are met with the closed owner (`decisions:task-reqs-are-met-with-their-task`) and pin-copy open onto the next sitting. Opening the successor/req card on every PRE checkbox would punish the 21 daily GTD rows.

**ADJ-6 — Keep `^forever-tasks` separate.** Forever tasks are intra-day routines with counts and `::` capture pull-in (water, pushups, GTD cleanup badges). Recurring tasks are calendar-cadence next actions with one open occurrence. Sharing a writer would mix a counter with a date rule.

**ADJ-7 — Skip and end-series are two gestures.** Completing or cancelling **this sitting** still spawns the next (Tasks already spawns on a completed status). Ending the series is explicit: strip `repeat` and do not spawn (the cancelled cash-balance row in `done/recur_done.md` already did this by hand). Do not make Alt+[ on a recurring row silently kill the series.

**ADJ-8 — Do not vault-rewrite titles in v1.** Unpack `copy[…]` and procedure-in-title into pinned children with a gated doctor after the writer exists. v1 spawn must copy those chips once they are children; it must not parse titles.

**ADJ-9 — Checklist PRE/POST keep `when done` and stay in PRE/POST.** `decisions:recurring-occurrences-walk-when-due` already walks due non-checklist rows in RECURRING and leaves `#gtd #pre/#post` in PRE/POST. Spawn must not stamp them. The morning-review copy "recurring: Ctrl+Enter done … never Alt+F" stays.

## What exists today

### The live corpus

Census of vault Markdown, excluding `.bob` / `.git` / `.obsidian`, on 2026-12-16:

| | Count |
| --- | --- |
| Open recurring `#task` | 26 |
| Open with any child | **0** |
| Open with a block id | **0** |
| Closed recurring `#task` | 1,579 |
| Unique `[repeat::]` rules | 12 |

Open homes: 21 in `gtd_daily.md`, 2 in `recur.md` (Kelly salary, Jenika meds), 1 yearly dust in `dev.md` (plus two `_conflicts/` copies). 22 of 26 use `when done`. 1,554 of the 1,607 total hits are `every day when done`.

The whole vault speaks twelve English rules. A Bob next-date engine that matches Tasks on those rules is tractable. Golden tests against Tasks `Recurrence.next()` matter more than a general RFC 5545 parser.

### Title stuffing is the current anatomy

Because children do not survive spawn, procedure lives on the line:

```markdown
- [?] #task Email #person/jenika for new meds ([thread](https://mail.google.com/…),
  `copy[template]: Hey Jenika. I should be due for a refill next week. …`)!
  [repeat:: every 28 days] [created:: 2026-11-20] [scheduled:: 2026-12-18]
```

The Gmail thread is **this sitting**. The copy chip is **the procedure**. Both are jammed into the title so Tasks will clone them. The Bank PRE row and "Summarize yesterday" row do the same with a whole runbook and `copy[summary prompt]:`.

`done/recur_done.md` is an unlinked stack of clones. November's salary sitting cannot jump to October's. That is the auto-link bullet, unmet.

The Keep note imported as `^recur-task-anatomy` is the title "Preserve task anatomy for recurring tasks!" with no extra body. The product ask is the anatomy classifier, applied at spawn.

### Who writes today

Obsidian Tasks `Task.handleNewStatus` builds `[nextTask, toggledTask]`. `createNextOccurrence` spreads the Task object, advances dates, and **clears** `blockLink`, `id`, and `dependsOn` (documented: "Next recurrence has any dependency fields removed"). It does not copy `children`. The plugin inserts **one line** above the closed one by default.

Bob-plugins `completeTaskAtCursor` exists so recurrence can fire: it never writes `[x]` itself. After Tasks returns, mixin `199f-tasks-command-instants.js` places `closed_at` on the closed occurrence and strips a cloned `closed_at` from the spawn. Freshness stamping is already refused on recurring lines.

Rust `is_recurring_task_line` is `[repeat::]`, `(repeat::)`, or `🔁`. `complete_task_tree`, capture complete, complete-labels, cancel, and merge all refuse before writing. Direct `[x]` would **not** spawn (that is why CLI refuses). Direct `[x]` is therefore the safe primitive for a Bob-owned spawn: Tasks will not double-insert.

### Decisions already on the books

- `decisions:recurring-occurrences-walk-when-due` — due non-checklist rows walk in RECURRING, never stamped; Alt+F writes nothing; undated recurring is a lint.
- `decisions:task-block-anatomy` — one classifier, six writer zones, notes wear the disc.
- `decisions:task-reqs-are-met-with-their-task` — reqs stay `[ ]` under a closed owner; met is derived.
- `decisions:task-lines-carry-birth-and-close-minutes` — no `created_at` on recurring **while Tasks clones the line**.
- `decisions:unblocked-tasks-are-offered` — no auto successor links from Done.
- `decisions:mac-capture-is-a-thin-client` — spawn bytes come from bob.

Prior research already parked this work here: reqs v1 "persist on the template"; micro-task reset "explicitly follow-up (`^better-recur`'s pinned sub-bullets)."

## Product patterns

| System | Model | Children on repeat | History |
| --- | --- | --- | --- |
| Todoist | Same task reschedules | Optional checklist reset | No sitting archive |
| Apple Reminders | Same reminder reschedules | Checklist reset | No |
| Things 3 | Template + Logbook instance | Template | Yes |
| Taskwarrior | Recurring template / mask | — | Yes, new tasks |
| Org-mode | Repeater in place, or clone-with-time-shift | Subtree clone | Yes if clone |
| Google Calendar | Series master + instances | — | Yes |
| Obsidian Tasks | Line clone, strip id/deps | **No** (issue 2519 not planned) | Yes, clutter |
| Bob today | Tasks clone + CLI refuse | **None in the live vault** | Yes, unlinked |
| Bob proposed | Bob clone-forward | Pin by species | Yes, LAST TIME chain |

Things 3 is the beauty target. Bob already has the Logbook (`done/`). The open occurrence **is** the template (clone-forward). A hidden series master would let "edit the series" land on future sittings only; with three real chores and 21 GTD checklists, that extra object is not earned. Editing the open row **is** editing the series.

## Recommended solution

### One spawn writer

On managed Done of a recurring `#task`:

1. Snapshot the block through the anatomy classifier.
2. Mint a block id on the current row if it has none.
3. Compute the next reference date from `[repeat::]` and the same date priority Tasks uses (due, then scheduled, then start), including `when done` vs schedule-relative and the documented month-31st clamp vs skip.
4. Write the next occurrence **above** the closed row (checklist rows stay in `gtd_daily.md`; chores stay in `recur.md`).
5. Copy pinned children onto the new block; leave occurrence-local children on the closed block.
6. Write `🔁 **LAST TIME:** [[this-note#^closed-id]]` as the first managed link on the new block (Depends-On still first among dependency links; LAST TIME is its own kind).
7. Set the new row's `created` / `created_at` from the gesture clock; advance `scheduled`/`due`/`start`; copy `repeat`, tags, `#gtd #pre/#post`, `#task`, description; drop `fresh`, `keeps`, `unblocked`, `completion`, `closed_at`, old `id` / `dependsOn` (Depends-On **line** is what copies).
8. Close the old row with `[x]` / `[completion::]` / `closed_at` through the existing close pair. Do not send it through Tasks.
9. Run the existing post-Done settle (Gmail, embeds) **without** the requirements audit card.

Capture `!`, CLI complete, complete-labels, and Mac inherit this because they already call bob. Obsidian Ctrl+Enter stops calling `set-status-symbol-to-x` for recurring lines and applies the same plan.

![Who writes the next occurrence on close?](better_recur__grk_assets/close_path.png)

*Figure 1. Today only Obsidian Ctrl+Enter reaches Tasks, which clones the line and drops children and ids; capture, CLI, and Mac refuse. Every managed Done should hit one Bob spawn writer. Rendered size: 500.9 × 828 px; fit 100%.*

### Pin-by-species

![Which children travel to the next occurrence?](better_recur__grk_assets/pin_policy.png)

*Figure 2. Pin by species so a Keep-style anatomy survives spawn without a new container: requirements, copy/run chips, and standing Depends-On copy; notes, logs, and wires stay with this sitting unless a note is `#pin`. Rendered size: 755.3 × 934 px; fit 86.4%.*

Worked specimen (Jenika, after a later doctor unpack — v1 spawn already does the right thing once these are children):

```markdown
- [?] #task Email #person/jenika for new meds!
  [created_at:: 2026-12-16T09:08] [repeat:: every 28 days]
  [created:: 2026-12-16] [scheduled:: 2027-01-13] ^jenika-meds-20270113
  - 🔁 **LAST TIME:** [[recur#^jenika-meds-20261218]]
  - `copy[template]: Hey Jenika. I should be due for a refill next week. …`
- [x] #task Email #person/jenika for new meds!
  [closed_at:: 2026-12-16T09:08] [repeat:: every 28 days]
  [created:: 2026-11-20] [scheduled:: 2026-12-18]
  [completion:: 2026-12-16] ^jenika-meds-20261218
  - [thread](https://mail.google.com/…)
```

The chip travels. The thread stays. Last time is one click.

A quiet pin glyph on pinned children (display-only, like the log-row tick) makes the rule visible. The disc remains "this is a note of this sitting."

### Last-time chain

![How does last-time survive collect-done?](better_recur__grk_assets/last_link.png)

*Figure 3. Each occurrence mints its own block id. The new row's LAST TIME line points at the closed sitting, and collect-done rewrites that wiki link when the closed block moves to `done/`. Rendered size: 386.2 × 542 px; fit 100%.*

No `[series::]` field in v1. Walking LAST TIME is the chain. Stats that want "how often did I pay Kelly" can grep `repeat` + title later.

Fold the line into the recurrence mark as a "last time" chip so the outline stays lean. Source remains the managed line (caret reveal, plugins-off, GitHub). Same pattern as minute companions folding into date marks.

PRE/POST checklists may omit the chip in **display** (they already refuse the recurrence mark via the checklist guard) while still storing LAST TIME for Go To. Daily brush-teeth history is not a jump people need; salary is.

### Next-date parity

Implement next-date in Rust next to the existing `normalize_recurrence` parser (`src/native/dataview/tasks/task.rs`). Cover the live twelve rules and Tasks' documented edges:

- `when done` bases the next date on completion day.
- Bare `every month` clamps to the last valid day and then sticks (31 → 30 → 28).
- `every month on the 31st` skips short months.
- A missing scheduled/due/start is `recurring_undated` (already a lint); do not walk it daily.

Fixture the engine against Tasks `Recurrence.next()` on those rules. Do not call Tasks at runtime. Do not take a JS `rrule` dependency in the CLI.

### Beauty

A recurring task should look like a normal Bob task with a loop.

- The loop mark already exists (`daily`, `Mondays`, `monthly · 1st`). Add "last time" as a sibling chip, same quiet ink.
- Titles get short again once copy chips are children.
- Completing is Ctrl+Enter everywhere, including capture and Mac.
- The next sitting appears where the eyes already are (above), with the procedure reset and last time one click behind.
- Plugins-off is still Markdown: a loop field, a LAST TIME line, ordinary children.

### Reliability

- One planner, one classifier, one close pair.
- Tasks does not double-spawn because Bob writes `[x]` itself.
- Collect-done already repairs wiki links.
- Recurring still never enters NEW or ROTTEN.
- Cancel of **this sitting** spawns; end-series is an explicit strip of `repeat`.
- Mobile / Tasks modal / raw checkbox: degraded line clone; cycler intercepts the editor checkbox. Accept the rest until `^mobile-app-sucks`.

## Implementation sketch

1. **Next-date.** Rust function + Tasks-parity fixtures for the twelve live rules and the month-end edges.
2. **Spawn planner.** Extend `complete_task_tree` / the close engine: recurring roots become a spawn plan (new block + pinned children + LAST TIME + close edits), not `LeftOpenReason::Recurring`.
3. **LAST TIME kind.** Registry entry in the anatomy classifier, tidy zone, glyph, date-mark chip. New managed row needs that triad (`decisions:task-block-anatomy`).
4. **Surfaces.** Cycler Ctrl+Enter uses the plan instead of the Tasks command when `is_recurring_task_line`. Capture `!`, complete-labels, CLI, Mac follow. Cancel of this sitting uses the same planner with `[cancelled::]`.
5. **Instants.** Place `created_at` on the new line; keep `closed_at` on the closed line; tidy drops `created_at` on open recurring only until this ships, then the lint `task_time_on_recurring` retires.
6. **Docs + decision.** One new strand `bob-owns-recurring-spawn` (claim, pin table, LAST TIME, skip vs end-series). Reopen `task-lines-carry-birth-and-close-minutes` with `superseded_by` for the recurring `created_at` clause. Freshness copy stays. User-facing: `docs/getting-started.md` "complete it in Obsidian" goes away; `docs/date-marks.md` gains the last-time chip.
7. **Follow-up doctor** (not v1): unpack title `copy[…]` / thread links into pinned notes vs occurrence-local notes.

`bob task …` is the right noun (`sase/memory/cli_rules.md`): this rewrites task lines. Prefer extending complete over a new `bob task recur` verb unless the plan JSON needs its own CLI for tests.

## Out of v1

- `^forever-tasks` (counts, `::` pull-in, daily badges).
- Series master object / `[series::]` / "edit future only."
- Recurring requirements audit card.
- Vault-wide title unpack.
- Ending-series Task Card chrome beyond "cancel and strip repeat."
- Walking LAST TIME as a `]s` family.
- Teaching Tasks to copy children.

## Decisions to write or reopen

| Decision | Action |
| --- | --- |
| `bob-owns-recurring-spawn` (new) | Bob writes next occurrence; pin-by-species; LAST TIME managed line; skip vs end-series |
| `task-lines-carry-birth-and-close-minutes` | Reopen recurring `created_at` clause; new occurrence is witnessed |
| `recurring-occurrences-walk-when-due` | Keep; spawn must not stamp |
| `task-block-anatomy` | Add LAST TIME as a managed link kind |
| `task-reqs-are-met-with-their-task` | Keep; pin-copy open reqs; still no close card on recurring |
| `unblocked-tasks-are-offered` | Keep; LAST TIME is not a successor offer |
| `mac-capture-is-a-thin-client` | Keep; Mac applies bob's spawn plan |

## Sources

- `~/bob/bob.md` `^better-recur`, merged `^recur-task-anatomy`, `^forever-tasks`
- `~/bob/recur.md`, `~/bob/gtd_daily.md`, `~/bob/done/recur_done.md`, `~/bob/.bob/gkeep/imports/2935b383db66dca1.json`
- `src/native/task_complete/mod.rs` `is_recurring_task_line`; `src/native/task_complete/tree.rs` `LeftOpenReason::Recurring`
- `docs/getting-started.md`, `docs/task-instants.md`, `docs/date-marks.md`, `docs/freshness.md` CL10, `docs/task-relations.md` verdict `recurring`
- bob-plugins `plugins/task-status-cycler/src/160-plugin-completion.js`, `199f-tasks-command-instants.js`
- Obsidian Tasks `src/Task/Task.ts` `createNextOccurrence`; `docs/Getting Started/Recurring Tasks.md`; [issue #2519](https://github.com/obsidian-tasks-group/obsidian-tasks/issues/2519)
- `decisions:recurring-occurrences-walk-when-due`, `task-block-anatomy`, `task-reqs-are-met-with-their-task`, `task-lines-carry-birth-and-close-minutes`, `unblocked-tasks-are-offered`, `mac-capture-is-a-thin-client`
- `research:202611/task_reqs_design/task_reqs_design.md` A13; `research:202611/explicit_micro_tasks/explicit_micro_tasks__final.md` §7.3
