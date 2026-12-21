# Closed tasks in the Links list, behind Command-X

Research for `^links-closed-tasks` in `~/bob/bob.md` (created 2026-12-20). The question is how to make completed tasks appear only when Command-X is pressed, on every links-shaped picker in Obsidian and in the Mac capture panel, and whether that request is the right product.

**Recommendation.** Do it, as two exclusive list modes that reuse the Go To picker, not as a new ranking rule and not as a new `bob` flag. A new Links stage, a new `~` / `~~`, and a new `((` start on open tasks. Command-X (Meta+X, drawn `⌘X`) swaps the results to completed tasks only, keeps the typed filter, and swaps back. The links already on the task stay visible in both modes. Drop the capture panel's silent "no open match, so append history" fallback on `~` and `((`. Leave complete, blocks, pomodoro task-link, parent, and dependency stages open-only.

## The request, read plainly

The task line is:

> Make closed tasks only show when the `<cmd+x>` keymap is used!

The notes under it add three constraints:

1. Obsidian and the capture panel use the same keymap and a similar hint.
2. The author believes the capture panel already works this way.
3. The key toggles **only open tasks** (the default) and **only closed tasks**.

"Closed" in the vault is the capture completed set: checkbox `x` or `X` (done), `-` (cancelled), and every task under `done/`, including an archived row whose checkbox is still open. Open is the checkbox set ` `, `/`, `*`, `?` on a note outside `done/`. That split is already what `bob capture-complete -O` and `-C` return, and what the navigation plugin calls `OPEN_OBSIDIAN_TASK_STATUSES`.

The block id points at task relations (the `🪢 LINKS` / `LINKED FROM` stage and the capture `~` picker). The first note widens the work to every picker that offers tasks the same way. This report treats that widening as real, then cuts it back where a completed row cannot be written.

## What the surfaces do today

| Surface | Default list | Completed tasks | Command-X today |
| --- | --- | --- | --- |
| Obsidian Links and Linked-from results | Score order. On a tie, in progress, then next, then ready and blocked together, then closed, then archives. An empty filter trails closed rows under a `CLOSED` header. | Mixed in. A better score outranks every open task (`LG24`). | None. Footer is navigate, mark, link, relation, flip, dismiss. |
| Obsidian `((` task-wikilink picker | Same score rule. Completed history interleaves and can lead. | Mixed in, except the Pomodoro-link variant, which keeps `row.open` only. | None. |
| Mac capture `~` / `~~` Links To | `--open-first`: open rows, plus `omitted_closed_tasks`. | Loaded and appended when the open filter matches nothing. Done and Archived capsules when those rows are present. | None. `~` and `=` flip direction. |
| Mac capture `((` | Opens on open tasks. | Command-X switches to completed only, **and** a filter with no open match still loads history into the open list. | `⌘X Show Completed` / `⌘X Show Open`. Title becomes `Link to Task · Completed`. |
| Mac capture `/` Go To · Tasks | Open tasks, same order as `:`. | Command-X switches to completed only for that `/` session. No silent append. | Same hint words. A new `/` starts open. Escape and the reopen chip keep the mode. |
| Mac capture `//` Go To Notes | Living notes. | Not tasks. | Same chord toggles Notes and Archive via `--archived-notes`. |
| Obsidian Depends-on and Blocks | Open cache rows only (`if (!record.open) continue`). | Absent. | None. Should stay absent. |
| Mac `&` dependency picker | Open-first, with the same no-match history load as `~`. | A completed row is selectable and "never blocks". | None. |
| `!`, `*`, `:`, `+`, Pomodoro link card | Open tasks by contract. | Refused or omitted. | None. |

The capture panel really does have the gesture the note remembers. It is the Go To and task-wikilink contract in `docs/reference/mac-capture/task-pickers.md` and `wikilink-completion.md`: one session, one population, filter kept, title and footer announce the mode, rows stay up until `bob` answers, a second Command-X overrides a load still in flight, and an older `bob` stays on open tasks with **Update bob to show completed tasks**. Command-X replaces Cut only while that picker is open.

Two facts make the Links stage the actual defect, beyond "there is no keymap yet":

- An empty Links filter shows closed tasks and `done/` archives, and hides Ready tasks in other notes until you type (`planRelationStageView`). History is easier to see than the rest of the open vault.
- A typed query ranks by score first. `LG24` says a closed task that matches best sits inside `RESULTS`, and the `CLOSED` header appears only when every score ties. The best historical match steals the row you will press Return on.

The plugin comment that says closed tasks are "ranked last" is the empty-filter tie case. The code path for a real query is `LG24`.

## Is this a good idea?

Yes. Linking is usually about live work. A completed target is a deliberate historical act: `implemented by`, `superseded by`, `merged into`, a mention of something already done. Those writes are already legal (`LG6`: a closed or archived target may be linked; an archive writes no mirror). They should be a mode you can see, because the title says so, rather than a ranking accident.

Three other shapes lose.

| Shape | Why it loses |
| --- | --- |
| Keep mixing, and sort open tasks first | This is today's Links stage on an empty filter, and today's `((` ranker on a tie. The moment a completed task matches better, it is the highlighted row again. |
| Never list completed tasks | Breaks the relations that exist to point at finished work. `LG6` would become unreachable from the stage that is supposed to perform it. |
| When the open filter misses, silently append history | This is what `--open-first` means for `&`, `~`, and `((` in the Mac protocol, and what `((` still does on top of Command-X. Any weak open fuzzy match hides the completed task you named. When the fallback does fire, two populations share one list, so Return can link a finished task with no mode change on screen. |

The Go To picker is the shape to copy because it already answers the note's three constraints: one keymap, one hint, and a true toggle between only-open and only-completed. The Links stage should feel like that card, in the relation palette (knot accent, dimmed `✓` / `✕`, never a strikethrough, which `LC3` already forbids).

## Adjustments to the requirement

These are deliberate changes to the note as written. Each one is called out so the lead can keep or drop it.

1. **Say "Completed", and mean the capture set.** The note says "closed tasks". The capture footer already says **Show Completed** / **Show Open**, and a row capsule says `Done Oct 3` or `Cancelled Oct 3`. Use those words on Obsidian too. One vocabulary. The set itself stays wider than the word: done, cancelled, and everything under `done/`.

2. **Stop the silent history fallback on `~` and `((`.** The note asks for only-open or only-closed. The fallback violates that the first time a filter misses. Go To already omits it. Removing it is a capture-panel behavior change relative to the latency plan's "request `-C` when the open filter has no match". The wire flags stay. The client stops making that second request by itself.

3. **Do not put the toggle on lists that cannot write a completed row.** `!` completes open tasks. `*` blocks open tasks. `:` and the Pomodoro link card plan open tasks, and a closed task link is refused. `+` picks a parent among open tasks. Obsidian Depends-on and Blocks already skip closed cache rows. Adding Command-X there would offer a row the write then refuses. Mac `&` is the tempting extra: it looks like a links picker and its docs show a Completed history section, but choosing a row there never blocks. Leave `&` open-only and stop its no-match `-C` load. Seeing a finished task while choosing a dependency is a Go To or a relation, not a prerequisite.

4. **Filter results. Keep the current links.** `CURRENT` is the owner's existing `LINKS` entries, in authored order, including closed, archived, hidden, and missing targets, so they stay removable. Hiding them behind Command-X would hide `implemented by` on the task you opened, and would make unlink require a mode change. Mention rows already on `LINKED FROM` stay with `CURRENT`. The `✓×N` chip collapse on the note itself is a different surface. Leave it.

5. **Completed mode uses the capture history order.** Newest `closed` date, then `closed_at` minute, undated last, `#hide` last. A query ranks by score first, then that order. The open-mode lanes (this note, In Progress, Next) do not apply once you have asked for history. This is already specified for `-C` on `/` and `((`.

6. **Past meetings belong in completed mode.** `LG28` keeps closed Event Tasks outside the owner's note out of the empty open filter so they do not flood `CLOSED`. That flood goes away when the default list is open-only. Completed mode should list them, newest day first. `LG29` stays: Linked-from never offers a daily-note source, in either mode, because a meeting does not author `LINKS`.

7. **The chord is Meta+X, drawn `⌘X`.** It is not Ctrl+X. On the successor card, Ctrl+X stages Done and Ctrl+Shift+X opens a cancel reason, and the dependency docs keep Cmd+X as Cut. Inside the filter, a non-collapsed text selection still Cuts. Key repeat is consumed. The chord does not fire in the relation-label field or the Add block ID prompt, the same boundary the tie chords already use. On a machine with no Meta key, the footer keycap is a button that performs the same toggle. The hint and the control are the same object.

8. **A new gesture starts open. Do not journal the mode.** Relation-label hide and rename persist per host because they are vocabulary. This mode is a glance at history. Persisting it would show completed tasks tomorrow without a keypress, which breaks the task sentence. Match Go To for the in-flight session: Escape and the capture reopen chip keep the mode; typing a new `~` or opening Links again starts open.

9. **No new CLI flag, and no change to the default completion payload.** `-O` / `--open-first` and `-C` / `--closed-tasks` already exist, they are mutually exclusive, and a response with neither flag is frozen byte-for-byte. Old clients keep today's mixed catalog. The Mac app opts in, which is the thin-client rule. This is not a `!` contract break.

## Recommended behavior

### Modes

```mermaid
---
title: "What does Command-X change in the Links list?"
accTitle: "Links list open and completed modes"
accDescr: "Command-X swaps the results between open tasks and completed tasks. Current links stay listed in both modes."
config:
  flowchart:
    rankSpacing: 28
    nodeSpacing: 28
    wrappingWidth: 220
---
flowchart LR
  subgraph OPEN["Open mode"]
    direction TB
    OC["`**Current links**<br/>Already on this task`"]
    OR["`**Open results**<br/>Same note, active lanes`"]
  end
  subgraph DONE["Completed mode"]
    direction TB
    DC["`**Current links**<br/>Already on this task`"]
    DR["`**Completed results**<br/>Newest close date first`"]
  end
  OR -.->|"Command-X"| DR
  DR -.->|"Command-X"| OR
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class OC,OR focus
  class DC,DR outcome
  style OPEN fill:none,stroke:#3B78C2
  style DONE fill:none,stroke:#2E7D4F
```

**Command-X swaps the results and leaves the current links in place.** Open mode is the list you get by opening the stage. Completed mode is the same stage after the key.

Open mode, empty filter, Links results: same-note open tasks, then In Progress, then Next. Ready tasks in other notes still need typing. That rule is unrelated to history and should stay. There is no `CLOSED` header.

Completed mode, empty filter: one list. No second header. The title already says Completed. Rows use the existing dimmed done and cancelled treatment, plus the capture date capsule (`Done Oct 3`, `Cancelled Oct 3`, or `Done` / `Cancelled` when the line has no date). An archived row keeps its archive suffix and stays disabled when it has no block id (`archived tasks can't get an id`).

A query in either mode is one ranked list over that mode's population. The other population contributes zero rows.

`~` or `=` still flips Links To and Linked From, keeps the filter, and keeps the mode. The refetched request carries the same `-O` or `-C`. Tab marks on rows that just left the list are dropped and are not applied. Marks on `CURRENT` stay, because those rows stay.

The toggle writes nothing, stamps nothing, and does not advance the `]s` walk (`LG13`). Accepting a completed row is still `LG6`.

### How it looks

The mode has to be obvious in the title. Footers get skipped.

| | Open mode | Completed mode |
| --- | --- | --- |
| Obsidian title | `🪢 Links · <task>` | `🪢 Links · Completed · <task>` |
| Mac title | `🪢 “Owner” links to…` | same, with the Go To capsule pattern: `Links To · Completed` |
| Footer key | `⌘X Show Completed` | `⌘X Show Open` |
| Empty results | `No open tasks match · ⌘X Show Completed` | `No completed tasks match · ⌘X Show Open` |
| Subtitle | `Links to 3 · searching 120 open · 1,840 completed · ⇥ to mark several` | `Links to 3 · searching 1,840 completed · ⇥ to mark several` |

The `1,840 completed` figure is the catalog size `omitted_closed_tasks` already returns with `-O`. It does not depend on the query, so the copy must not call those rows "matches". It exists so history is discoverable while its rows are absent. When that count is zero, omit the key. There is nothing to show.

Obsidian already holds the full relation pool in memory, so its keycap can tell the truth about the query: `⌘X · 4` while a filter matches four completed tasks, and the full hidden count when the filter is empty. That count is a local filter of rows the stage already built. It is not a vault walk.

Mac capture must not grow a per-keystroke closed scan to get the same match count. `decisions:capture-keystrokes-have-latency-budgets` freezes picker filter at 16 ms, picker open at 100 ms, and keeps the default payload under 300 KB only through open-first. The open lane stays one `-O` request. Completed rows arrive on the Command-X `-C` request, once. Until that reply, the previous rows stay (hold, never blank). A second Command-X supersedes the in-flight request (latest-wins, one process per lane). After the reply, filtering is local. A `closed_match_count` field would be a later additive extra, and only if the warm `vault_cache` can answer it without opening `done/` bodies on the open lane. It is not part of this slice.

The keycap is the hint and the control. Clicking it toggles, the same way the successor card offers hover buttons beside its chords. One extra chip at the end of the existing footer, in front of dismiss. No banner, no third list state, no settings row.

### Who implements what

`decisions:mac-capture-is-a-thin-client` puts the candidate list, the order, the replacement, and the disabled reason in `bob`. The Mac app already speaks `-O` and `-C`. This slice changes when it asks:

- `~` and `~~` request `-O` while open and `-C` after Command-X. They stop requesting `-C` just because the open filter missed.
- `((` keeps the Command-X toggle it has, and stops appending history into the open list.
- `/` is already the reference behavior. Leave its flag use. Keep its hint words so the new pickers match it.
- `//` stays `--archived-notes`. Same chord, different flag, different noun. Do not fold it into the task toggle.
- An older `bob` that rejects `-C` on `~` stays on open results and shows the existing update sentence.

Obsidian does not ask `bob` for this list. `planRelationStageView` and `orderForWikilinkPicker` already classify every row. Add a stage field `history: "open" | "completed"`, default `open`, and filter before the score sort:

- Open results: `open === true` and `archived !== true`.
- Completed results: `closed === true` or `archived === true`.
- `CURRENT` bypasses the filter.

Completed-mode order needs `closed` and `closed_at` off the task line. The relation candidate already carries `rawLine`. Parse those two fields when the mode becomes completed, once per entry to the mode, and sort with the capture comparator. Do not build a second vault index.

The `((` picker in `block-id-prompt` gets the same field. Its Pomodoro variant stays open-only and does not grow the key. Linking a closed task to a Pomodoro is already refused.

Depends-on, Blocks, and the Mac `&` picker do not gain a mode. The Mac `&` client stops the no-match `-C` append so a missed dependency filter stays an empty open list with the calm hint it already has, rather than a history section that cannot block anyone.

### Tests that lock it

- A query whose best score is a completed task shows no completed row in open mode, and shows that row first in completed mode. This revises `LG24`.
- An empty open Links filter has no `CLOSED` header and no `done/` row. Same-note, In Progress, and Next are unchanged.
- An empty completed filter is one list, newest close date first, undated last.
- A closed target already on `LINKS` remains in `CURRENT` during open mode, and Return still unlinks it.
- Command-X with a filter selection cuts. Command-X with a caret toggles and keeps the query text.
- A direction flip refetches the same mode.
- An id-less archived row stays disabled. An identified completed row still links (`LG6`).
- The Pomodoro `((` card and the dependency stage do not show the key and do not list history.
- `capture-complete` with neither `-O` nor `-C` stays byte-identical. The two flags stay mutually exclusive.
- Mac signpost: the open `~` lane does not gain a `-C` request when the filter misses. The Command-X lane is one `-C`, then a local filter.

### Lane cost

Open keystrokes: unchanged `-O` (or, in Obsidian, a filter of the pool already in memory). Command-X: one `-C` on the Mac, zero vault reads in Obsidian. No spinner in place of the list. No `done/` reads on the open lane. State that cost in the implementation plan and bench the `~` lane before and after, per `decisions:capture-keystrokes-have-latency-budgets`. A budget miss blocks the Mac half.

## What this refuses to become

- A third "show both" state.
- A host journal, a config key, or a default that follows the owner's checkbox. A closed task you are editing still starts on open results. The historical targets are one key away, and the links it already has are on screen.
- A change to chip collapse, mention projection, or the generated `LINKED FROM` line.
- A new completion context or a grammar change. `~` still means a relation. Command-X is presentation state, the way it already is for `/`.

## Decisions this follows

- `decisions:mac-capture-is-a-thin-client` — Mac renders `bob` rows and chooses `-O` or `-C`. It does not decide which tasks are completed.
- `decisions:capture-keystrokes-have-latency-budgets` — the open lane stays open-first; history is one request on the key; the list holds still while that request runs.
- `decisions:relation-equals-alias-and-flips` — `~` / `=` keep flipping direction. The new chord must not steal those keys or clear the filter they preserve.
- `decisions:relation-label-hide-is-suggestions-only` — hiding a label and hiding completed tasks are different. This mode does not touch label suggestions, chips, or stored `LINKS` text.
- `decisions:relation-card-tab-accepts-ctrl-d-hides` — the label card's keys stay. Command-X does not fire on that card.

## Sources

- Vault task `^links-closed-tasks` and its two notes, `~/bob/bob.md`.
- `docs/task-relations.md` `LG6`, `LG17`, `LG23`–`LG29`, `LC3`.
- `docs/capture.md` on `-O` / `-C` for `&`, `~`, `((`, and `/`.
- `docs/reference/mac-capture/protocol.md` compatibility rows for `--open-first`, `--closed-tasks`, and `--archived-notes`.
- `docs/reference/mac-capture/task-pickers.md`, `wikilink-completion.md`, `relationship-pickers.md`, `keyboard.md`.
- `docs/reference/plugins/task-relations.md` Links stage.
- Plugin: `bob-navigation-hotkeys` `304-relation-stage-view.js` (`planRelationStageView`, pool comment "closed tasks and `done/` archives"), `305-relation-stage-copy.js`, `426b-relation-stage-view.js` (`getRelationStageFooterHints`), `300-dependency-stage.js` (closed cache rows skipped), `010-requires-and-config.js` (`OPEN_OBSIDIAN_TASK_STATUSES`).
- Plugin: `block-id-prompt` `032-task-wikilink-rank.js` and `088-task-wikilink-picker-view.js` (completed history interleaves; Pomodoro mode filters to open).
- `src/native/capture_complete/tests/relations.rs` (`open_first_and_closed_history_modes_cover_dependency_relation_and_task_link_pickers`).
- `plan:202612/capture_panel_latency.md` task-facts phase, for the existing `-O` / `-C` split and the lazy `-C` this design stops invoking on a miss.
