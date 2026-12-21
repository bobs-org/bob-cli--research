# Closed tasks behind ⌘X: one open/closed scope for every Bob task picker

*Research swarm report, `cld` researcher, 2026-12-21. Task: `^links-closed-tasks` in
`bob.md`.*

## TL;DR

- **Build it.** Closed tasks are **90%** of what Bob's task pickers search: 6,063 of
  6,731 `#task` lines are closed or archived, and only 668 are open. The Obsidian Links
  stage and the `((` pickers search all of them and rank by match score alone. A
  well-matching closed task therefore beats the open task you meant. Linking to a closed
  task is still a real workflow (at least 24 LINKS entries, mostly `inspired by`, were
  provably authored to an already-closed target), so the closed tasks have to stay one
  key away rather than disappear.
- **The capture panel is only half-way there.** `⌘X` switches open/closed scope in only
  two task pickers (`/` Go To and `((` Link to Task). The `&`, `~`, `~~` pickers, and
  `((` itself, still **silently merge closed history** into the list when a filter
  matches no open task.
- **One rule for both apps.** Every task picker lists open tasks. `⌘X` swaps the list for
  closed tasks (done, cancelled, and `done/` archives), and `⌘X` again swaps back. Only
  `⌘X` changes the scope. Every new picker session starts on Open. What the task already
  has (CURRENT and tie bands) always shows.
- **Seven adjustments to the requirements**, called out in §5. The most important:
  - Replace the silent fallback with a **"No open tasks match · ⌘X shows N closed"
    hint row**, so hiding closed tasks never becomes a dead end that breeds duplicate
    tasks.
  - Label the scope **"Closed"**, not "Completed": 15% of closed tasks are Cancelled.
  - Keep the Closed list's empty filter from being flooded by recurring chores and
    daily-note rows.
- **Ship order:** Obsidian first (this is the core ask, and it needs no bob change), then
  a small additive bob-cli change, then Mac Capture. Record the rule as a decision so
  future pickers inherit it, as `q-and-ctrl-bracket-mirror-esc` did for close keys.

---

## 1. The request, and how I read it

> `- [*] #task Make closed tasks only show when the <cmd+x> keymap is used!` `^links-closed-tasks`
>
> - [ ] Make sure that all UX surfaces like this (in Obsidian and the capture panel) are
>   consistent (i.e. use the same keymap, show a similar hint for the keymap, etc...).
> - Notes: *This is similar to how it already works in the capture panel, I believe.*
>   *This keymap should be able to be used to toggle between filtering for only open
>   tasks (the default) or only closed tasks.*

I read this as three requirements:

1. Task pickers list **open tasks only** by default.
2. `⌘X` **toggles** to a **closed-only** list and back. There is no "all" state.
3. **Every** such surface, in Obsidian and in the capture panel, uses the same key, the
   same hint, and the same behavior.

The anchor name (`links-closed-tasks`) suggests the trigger was the Obsidian Task Card
**Links** stage, which mixes closed and archived tasks into its RESULTS.

"Similar to how it already works in the capture panel" is **half true** (§2.1). The
capture panel has the toggle in only two task pickers, and three more pickers plus `((`
still show closed rows without being asked.

## 2. What exists today

### 2.1 Every task picker and how it treats closed tasks

I surveyed bob-plugins source, bob-mac-capture source, bob-cli, and their docs. "Closed"
means Done `[x]` or Cancelled `[-]` in a living note. "Archive" means a task in a `done/`
note.

**Obsidian (bob-plugins):**

| Surface (how it opens) | Closed tasks today | `done/` archive | Toggle | Evidence |
|---|---|---|---|---|
| Task Card **Links to** (`l`, `Ctrl+Shift+L`) | **Mixed in.** RESULTS ranks by score; closed rows sink only on exact ties. An empty filter puts them under a trailing CLOSED header. | Included, ranked below closed rows | none | `bob-navigation-hotkeys/src/304-relation-stage-view.js:566-654`, `410-picker-filter-and-render.js:346-367`; docs `reference/plugins/task-relations.md:117-127` |
| Task Card **Linked from** (`⇧L`, `Ctrl+Shift+Alt+L`) | **Mixed in.** An empty filter shows open rows first, then closed, under one RESULTS header. | Excluded (`304:771`) | none | `304-relation-stage-view.js:747-843` |
| `((` **Task Wikilink** picker (editor) | Empty filter: trailing "Completed history" section. Typed query: closed rows mixed in by score with no divider. | Included, with an archive icon. ID-less archived rows are disabled. | none | `block-id-prompt/src/088-*.js:27-34, 678-735`; docs `reference/plugins/block-id-prompt.md:125-132` |
| `((` **tasks mode** in prose prompts (LINK band) | Same as `((`; closed rows dimmed | Included | none | `block-id-prompt/src/132-plugin-task-links-api.js:185-191`; nav `189c`, `189d` |
| **Depends on** (`b`, `Ctrl+Shift+B`) | **Excluded** from the pool; still shown in CURRENT so they can be removed | Excluded | none | `290-local-task-items.js:253-274, 330` |
| **Blocks** (`⇧B`, `Ctrl+Shift+Alt+B`) | Excluded, even from CURRENT | Excluded | none | `302-blocks-stage-view.js:262-281` |
| `((` under an open Pomodoro, `^^` picker, successor picker | Excluded (closed targets are refused) | Excluded | none | `088:684-688`; `block-id-prompt/src/030:724-731`; `task-status-cycler/src/085-successor-plan.js:736-747` |

**Bob Mac Capture (capture panel):**

| Picker | Closed tasks today | Toggle | Evidence |
|---|---|---|---|
| `/` Go To · Tasks | Open only; `⌘X` shows closed only | **`⌘X Show Completed` / `Show Open`** | `docs/task-pickers.md:99-108`; commits `78df1c91`, `5960b31b` |
| `//` Go To · Notes | Living notes; `⌘X` shows archived notes | **`⌘X Show Archive` / `Show Notes`** | `docs/go-to-notes.md:29-53`; `0f430144` |
| `((` Link to Task | Open first. **On no open match, closed history is silently merged in.** `⌘X` shows closed only. | **`⌘X`** | `docs/wikilink-completion.md:96-137`; `ca8f86cf` |
| `&` Depends On | Open first. **Silent closed merge on no match.** | **none** (`⌘X` is native Cut) | `CapturePanelModel.swift:15090-15200` (`loadClosedTaskHistoryIfNeeded`) |
| `~` / `~~` Links To / Linked From | Open first. **Silent closed merge on no match.** | **none** | same, `CaptureKeyCommandRouter.swift:1785-1797` |
| `*`, `:`, `^`, `!`, `+` | Open only | none | `CapturePickerPresentation.swift:162-165` (`supportsClosedTaskScope` = `/` and `((` only) |

**Already-bound X chords that a toggle must avoid.**

- `Ctrl+X` (literal Control) means:
  - Done in the successor picker;
  - Met in requirement rows;
  - Merge in the Pomodoro picker.
- Bare `x` means Cancel on the Task Card.
- No Task Card stage, `((` picker, or `^^` picker binds `Ctrl+X` or `⌘X`. The nav keys
  reject Meta, so `⌘X` falls through to Cut today (`469:32-54`).

On the Mac these split cleanly: **`⌃X` acts** (done/met/merge), and **`⌘X` changes the
view** (scope).

### 2.2 bob already serves both scopes; there are two gaps

`bob capture-complete` already takes `-O/--open-first` (open rows only, plus
`omitted_closed_tasks`) and `--closed-tasks` (closed-only) for the `&`, `~`/`~~`, `((`,
and `/` contexts (`src/native/capture_complete/candidates.rs:2673-2693, 3061-3081`).

There are two gaps for the contexts that lack a Mac toggle today:

1. **Ordering.** The closed-only branch for `&` and `~` keeps canonical order, which is by
   note path and line. The `/` and `((` closed lists sort newest close first through
   `order_closed_for_picker` (`capture_dependency_tasks.rs:953-985`).
2. **Row fields.** Dependency and relation rows carry no `closed` / `closed_at` date, so
   the app cannot draw the `Done Dec 3` capsule that `((` and `/` rows show.

Both fixes are additive.

### 2.3 What the vault says

All numbers come from a read-only scan of `~/bob` on 2026-12-21 and from
`bob capture-complete --closed-tasks -- '/'`.

| Measure | Value | Why it matters |
|---|---|---|
| `#task` lines: open / closed in place / `done/` archive | **668 / 1,060 / 5,003** | Closed tasks are 90% of every pool that includes them |
| bob closed list: Done / Canceled | 5,161 / **903 (15%)** | "Completed" mislabels one row in seven |
| Top 100 of the newest-first closed list | 24 from `gtd_daily.md` (recurring chores), 24 from daily or period notes, 52 other | An unfiltered Closed list opens on noise unless ordering adapts |
| LINKS entries | 584 | — |
| …whose target closed **before** the source task was born | **≥ 24** (18 `inspired by`, 3 plain, 2 `notes from`) | Linking to closed tasks is real and recurring, so they cannot be removed |
| …whose target closed on or after the source's birth | 379 (ambiguous) | An upper bound; most are links that later closed |

### 2.4 Relevant history

- **Score beats status (2026-11-20).** bob-plugins `39563684`, from plan
  `202611/picker_score_beats_status.md`, made match score outrank status in every nav
  picker. Its trigger was a strong **Blocked** match buried below a BLOCKED fold. This
  proposal keeps that rule **inside each scope**: Blocked stays a peer of Ready in the
  Open scope. Closed rows stop competing because they move to a separate scope.
- **The Mac toggle grew one picker at a time.** It reached `/` on 2026-11-04 and `((` on
  2026-12-12. That commit also made a toggle cancel the automatic closed-history load,
  which is a hint that the fallback and the toggle already conflict.

## 3. Is this a good idea?

**Yes.** The reasons:

- **It fixes a ranking problem at its root.** Score-first ranking is right within one
  population. It is wrong across two populations where one is ten times larger and
  almost never the intent. Bryan's vault has many near-duplicate titles across time:
  recurring chores, "Fix capture …", "E2E test …". A fuzzy query therefore often matches
  an old closed twin as well as or better than the live task.
- **It makes the default list smaller and faster.** The Obsidian Links stage scores
  about 6.7k rows per keystroke today. An open-only pool is about 700.
- **It turns three behaviors into one.** Today there are three: "toggle" (`/`, `((`),
  "silent fallback" (`&`, `~`, `((`), and "mixed by score" (Obsidian Links, Linked
  from, `((`). One visible mode is easier to learn and to trust.
- **The backend and half the UI already exist.** bob serves both scopes. Mac Capture has
  a tested scope state machine (`CaptureClosedTaskScopeState.swift`) to reuse.

**Risks, and how the design handles each:**

| Risk | Severity | Handling |
|---|---|---|
| **Dead end.** A query that matches only a closed task shows "no results". Bryan concludes the task doesn't exist and captures a duplicate. | High | A3: a hint row naming how many closed tasks match, one key away |
| **Lost reach.** "Best match wins whatever its status" was deliberate | Medium | Reach is kept through `⌘X`, which restores score-first ranking within closed. Blocked keeps its score-first fix. |
| **`⌘X` stops being Cut** in the filter field | Low | Mac Capture already made this trade in three pickers. The filter is one line, and `⌘A` `⌫` or `Ctrl+U` still clear it. `⌘X` is taken only where the footer shows it. |
| **Linux Obsidian:** `Mod+X` = `Ctrl+X`, which means Done in the successor picker | Low | Different surface with no scope toggle, so no key conflict; only a meaning overlap on Linux |
| **Closed list opens on noise** (recurring chores, today's meetings) | Medium | A5: closed-scope empty-filter ordering rules |
| **Multi-select across scopes** (link two open tasks and one closed in one gesture) | Low | Tab marks survive the toggle (§6.9) |

## 4. Alternatives considered

| Option | Verdict | Why |
|---|---|---|
| **A. Open ⇄ Closed toggle** (requested) | **Recommend** | One visible state with two values; matches the shipped Mac picker scopes (`/`, `((`, `//`) |
| B. Three-state cycle Open → Closed → All | Reject | "All" brings the noise back. A third state you must read to trust doubles the cost of every glance. |
| C. Open list plus a folded "CLOSED · 1,832" section at the bottom | Reject | Still shows closed tasks without `⌘X` and still pays for scoring them. Folded rows also fall under the ~60-row cap. |
| D. Query operator (`is:closed`, `x:` prefix) | Reject | Invisible. It would also collide with capture grammar, which bob alone owns (`decisions:mac-capture-is-a-thin-client`). |
| E. Keep the Mac silent fallback and copy it to Obsidian | Reject | The list changes meaning mid-typing, rows flicker, and it contradicts the request. A3 keeps its discoverability without the surprise. |
| F. A different key (`⌘H`, `⌘D`, `Tab`, `⌘⇧X`) | Reject | `⌘H` hides the app on macOS. `Tab` already marks rows. `⌘X` is shipped in three Mac pickers, and X recalls `[x]`. |

## 5. Requirement adjustments

Each adjustment changes or sharpens the request as written.

- **A1. Say "Closed", never "Completed".** The list holds Done, Cancelled (15%), and
  archived tasks. Mac copy changes from `Show Completed` to `Show Closed`, and the
  capsules change from `· Completed` to `· Closed`. The bob wire value
  `group: "completed"` stays, so no contract break.
- **A2. Scope filters candidates, never what the task already has.** CURRENT (existing
  links or prerequisites), the empty-filter **TIED BY A DEPENDENCY** and **PLAIN LINKS**
  bands, and **Raised for …** pins show in both scopes. Without this, a closed
  prerequisite or link target could not be removed from the Open scope. Typed results
  obey scope.
- **A3. No silent fallback; show a hint row instead.** Delete the Mac no-match
  auto-merge for `((`, `&`, and `~`. When the current scope has no match but the other
  scope does, show one muted, non-selectable, clickable row:
  - Open scope: **`No open tasks match “cash” · ⌘X shows 3 closed`**
  - Closed scope: **`No closed tasks match “cash” · ⌘X shows 2 open`**

  This is the one addition that makes hiding closed tasks safe.
- **A4. `⌘X` exists only where a closed task is a valid pick. The footer is the
  contract.** If a footer shows `⌘X`, it toggles; otherwise `⌘X` stays Cut.
  - **Gains the toggle:** Obsidian Links to, Linked from, Depends on, `((`, `((` band;
    Mac `&`, `~`, `~~` (plus `/` and `((`, which already have it). Depends on is
    included because bob already accepts closed prerequisites as history ("never
    blocks"). That makes Obsidian's Depends on match Mac `&` instead of quietly
    differing.
  - **Stays open-only, with no hint:** Blocks / `*`, Pomodoro links (`:`, `((` under a
    Pomodoro, `^^`), `!` complete, `^`, `+`, the successor picker. A closed task cannot
    be made to wait, linked to a Pomodoro, or completed again.
- **A5. The Closed list must open on signal.** On an empty filter in the Closed scope:
  - Rows sort newest close first.
  - Daily-note **Event Tasks** appear only from the owner's own note, as the Links stage
    already does for its CLOSED section (LG28).
  - Closed **recurring occurrence records** show only the newest per chain. A second
    phase can add a `×N` capsule.

  Any typed query searches everything.
- **A6. Platform keycap.** Obsidian binds `Mod+X`, which is `⌘X` on macOS and `Ctrl+X` on
  Linux, and draws the matching keycap. The same pattern exists in
  `bob-ledger-tools/src/248k-plugin-bank-setup-card.js:207`.
- **A7. Not every list that shows closed tasks is a picker.** Capture's **Similar Tasks**
  band keeps its closed rows (spotting duplicates is its whole job). The `[[note#^`
  block completion is about block IDs, not tasks. Both are out of scope.

## 6. Recommended design

### 6.1 The rule

> **Every Bob task picker lists open tasks. `⌘X` swaps the list for closed tasks — done,
> cancelled, and archived — and `⌘X` again swaps back. Nothing else changes the scope,
> every new picker session starts on Open, and what the task already has is always
> shown. A picker offers `⌘X` only where a closed task is a valid pick, and says so in
> its footer.**

### 6.2 Scope states

```mermaid
---
title: "What moves a task picker between Open and Closed?"
accTitle: "Task picker scope states"
accDescr: "A new picker session starts on Open. Only Command-X moves between Open and Closed. Typing, flipping direction, clearing the filter, and the block ID prompt keep the current scope."
---
stateDiagram-v2
  direction LR
  state "Open scope<br/>default · open tasks only" as OPEN
  state "Closed scope<br/>done, cancelled, archived" as CLOSED
  [*] --> OPEN: new picker session
  OPEN --> CLOSED: ⌘X
  CLOSED --> OPEN: ⌘X
  OPEN --> OPEN: type · ~ flip · esc clears filter
  CLOSED --> CLOSED: type · ~ flip · esc clears filter
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class OPEN focus
  class CLOSED muted
```

*Figure 1. Only `⌘X` changes the scope. Every edit made inside the picker keeps it, and
each new picker starts on Open.*

### 6.3 Keys

- **`⌘X`** on the Mac and in macOS Obsidian; **`Ctrl+X`** in Linux Obsidian. Exact
  modifiers only: no Shift, Alt, or Control on the Mac.
- Key repeat is consumed and IME composition passes through. This matches the existing
  Mac router (`CaptureKeyCommandRouter.swift:1785-1797`).
- Live only while the picker list owns the keys. It never fires inside the relation-label
  field or the Add block ID prompt. Leaving either returns you to the same scope.
- No other key changes scope. **`↵` never toggles**, even on the hint row, so `↵` keeps
  its one meaning (link, insert, or apply marks).

### 6.4 One hint, written in each surface's house style

| Surface | Open scope footer item | Closed scope footer item | Position |
|---|---|---|---|
| Obsidian stages, `((` picker, `((` band | `⌘X show closed` | `⌘X show open` | Just before `esc` |
| Mac Capture pickers | `⌘X Show Closed` | `⌘X Show Open` | Just before `esc` (as `/` and `//` already do) |

The words match exactly and only the casing follows each surface's footer style. Linux
Obsidian renders `Ctrl+X show closed`.

### 6.5 Visual: quiet by default, loud only in Closed

The default state needs no decoration beyond the footer hint, so ordinary pickers look
unchanged. The exceptional state must be impossible to miss, so you never wonder why a
task "vanished".

**Obsidian Links stage, Open scope (default):**

```text
🪢 Links · Fix capture panel latency
Links to 2 · searching 668 open tasks · ⇥ to mark several
┌───────────────────────────────────────────────────────────────┐
│ capt▏                                                         │
└───────────────────────────────────────────────────────────────┘
 CURRENT
   ○ Capture panel latency budgets         bob.md ^lat-budgets   inspired by
 RESULTS
   ◐ Fix capture auto-comma                bob.md                🍅
   ○ Capture clip user guide               bob.md
 ↑↓ navigate · ⇥ mark · ↵ link · ⌃↵ with a relation · ~ flip direction · ⌘X show closed · esc dismiss
```

**After `⌘X`, Closed scope:**

```text
🪢 Links · Fix capture panel latency
Links to 2 · searching 6,063 closed tasks · newest first
┌──────────────────────────────────────────────────────┬────────┐
│ capt▏                                                │✓ Closed│   ← tinted scope chip
└──────────────────────────────────────────────────────┴────────┘
 CURRENT
   ○ Capture panel latency budgets         bob.md ^lat-budgets   inspired by
 CLOSED
   ✓ Fix capture auto-comma                done/bob_done          Done Dec 14
   ⊘ Capture panel v2 spike                bob.md                 Cancelled Nov 30
 ↑↓ navigate · ⇥ mark · ↵ link · ⌃↵ with a relation · ~ flip direction · ⌘X show open · esc dismiss
```

**Visual rules:**

- **The scope chip** sits in the input's right edge and appears **only in Closed**:
  `✓ Closed` on a quiet tinted fill. Use the theme's muted text with a
  `--background-modifier-hover`-style fill, not success green, because the list includes
  Cancelled.
- **Mac Capture** uses the existing scope capsule: `Links To · Closed`,
  `Depends On · Closed`, `Link to Task · Closed`, `Go To · Closed`.
- **Rows in Closed are not dimmed.** Every row is closed, so dimming them all only lowers
  contrast. State is carried by:
  - the status glyph: `✓` Done, `⊘` Cancelled, `🗄` / `archive` icon for `done/`;
  - a trailing quiet capsule: `Done Dec 14` / `Cancelled Nov 30`, or bare `Done` when
    undated, the same copy Mac `((` already uses.
- CURRENT rows keep today's styling in both scopes. A closed link target there stays
  dimmed (never struck) as it is now (`reference/plugins/task-relations.md:30-31`).
- **Headers:**
  - Open scope keeps today's `RESULTS` / `BLOCKED`.
  - Closed scope uses one `CLOSED` header for the list (the string already exists in
    `410-picker-filter-and-render.js:358`).
  - The `Completed history` group label in `((` goes away.
- **The subtitle names the scope and its size:** `searching 668 open tasks` or
  `searching 6,063 closed tasks · newest first`.

### 6.6 Empty states (A3)

| State | Row (muted, not selectable, clickable = `⌘X`) |
|---|---|
| Open has no match; Closed has N | `No open tasks match “cash” · ⌘X shows N closed` |
| Closed has no match; Open has N | `No closed tasks match “cash” · ⌘X shows N open` |
| No match in either scope | `No tasks match “cash”` |
| Closed count still loading (Mac only) | `No open tasks match “cash” · ⌘X searches closed tasks` |
| Vault has no closed tasks yet | `No closed tasks yet` |

Styling reuses the existing muted, non-interactive `stage-more` row ("type to search N
more") in Obsidian, and the picker's empty-state line on the Mac.

### 6.7 Ordering

- **Open scope:** unchanged, so the score-first and Blocked-as-peer rules (LG17) stay as
  they are.
- **Closed scope:**
  - **Typed query:** score first, then `#hide` last, then newest close first, then path
    and line. This is bob's `order_closed_for_picker`, which Obsidian should mirror.
  - **Empty filter:** newest close first, with A5's filters (owner-note Event Tasks
    only; newest recurring record per chain).
  - The ~60-row cap and its "type to search N more" row stay.

### 6.8 Which pool feeds each scope

| Surface | Open scope | Closed scope |
|---|---|---|
| Links to, `((`, `((` band, Mac `((`, `/`, `~`, `&` | open tasks outside `done/` | closed in place + `done/` archive |
| Linked from (Obsidian), Mac `~~` | open tasks | closed in place only. Archives stay excluded, as today in Obsidian, because the source must be writable to carry LINKS. **Parity check:** bob's `relation_from` closed-only branch currently keeps archives (`is_closed_or_archived`); align it or guard those rows. |
| Depends on (Obsidian), Mac `&` | open tasks | closed in place + archive, with the consequence strip `✓ closed · records history, never blocks` |

### 6.9 Interaction details that make it reliable

- **Filter text and caret survive** the toggle. **Selection resets** to the first row,
  because the two lists never overlap.
- **Tab marks survive** the toggle (mark keys are stable `path#line`). The footer verb
  counts all of them (`↵ apply 3`), and the subtitle says `1 marked out of view`. This
  is the only way to link a mix of open and closed tasks in one gesture.
- **Scope survives:**
  - the `~` direction flip, which keeps the filter, so it should keep the scope too;
  - `esc` clearing the filter;
  - the Add block ID round trip;
  - the relation-label field;
  - Mac's reopen chip.

  A new `l`, `b`, `((`, `&`, or `~` session starts on Open.
- **`esc` layering is unchanged:** clear the filter, then dismiss
  (`decisions:q-and-ctrl-bracket-mirror-esc` applies as is). Scope is not an `esc`
  layer, because Mac already treats it as preserved state.
- **Mac latency:**
  - The toggle sends one `capture-complete --closed-tasks` request per press. It is
    latest-wins and holds the old rows until the answer lands (the existing
    `CaptureClosedTaskScopeState` behavior).
  - The A3 count reuses the existing one-shot background closed-history fetch, now
    counting matches instead of merging rows. Per-keystroke work stays a local filter
    (≤16 ms budget, `decisions:capture-keystrokes-have-latency-budgets`).
- **Obsidian cost:** split the stage pool into open and closed partitions once, at stage
  build. Score only the active partition. Score the other partition only when the
  active list is empty, to fill in the A3 count. The default path gets faster.
- **An older bob on the Mac** keeps today's `Update bob to show closed tasks` message.

## 7. Implementation plan

**Phase 0: decision record.** Through `/sase_memory_write`, record **"Task Pickers Show
Open Tasks; ⌘X Shows Closed"**. It applies to bob-plugins and Bob Mac Capture task
pickers and to bob-cli `capture-complete`. It holds the §6.1 claim, alternatives B–F,
the cost (Cut loses `⌘X` in scope pickers), and what would reopen it. Like the close-key
decision, it stops future pickers from drifting.

**Phase 1: Obsidian (bob-plugins), the core of the ask.**

- **Shared scope helper.** Add it to bob-navigation-hotkeys next to
  `290-local-task-items.js`; that file is about 700 lines, and fragments are capped at
  1000. It holds:
  - scope state;
  - a `Mod+X` matcher (platform-aware, repeat/IME-safe);
  - the footer hint;
  - the hint row and the scope chip.
- **Stage planners.** Add a `scope` argument to `planRelationStageView`,
  `planLinkedFromStageView`, and `planDependencyStageView`, and partition each pool.
  Depends on needs a closed pool; reuse the Links stage's all-task pool
  (`304:75-168`).
- **Keys.** Wire them in `450-picker-keydown.js`. Add the footer hint in
  `426b-relation-stage-view.js` and the Depends-on footer (`400:171-176`).
- **block-id-prompt `((` and the prose band.** Give `buildTaskWikilinkPickerPlan` a
  scope, drop the `completed` group, and add key and footer handling in `087`/`088` and
  `189c–e`. block-id-prompt is a separate plugin, so either take a small `*-twin.js`
  copy of the helper (precedent: `011-shared-config-snapshot-twin.js`) or expose the
  helper through nav's `api`.
- **Tests:**
  - pure planner vectors (§8);
  - key tests: macOS Meta vs Linux Ctrl, repeat, IME, inert inside the label field and
    the ID prompt.
- **Docs:** update `reference/plugins/task-relations.md` (rewrite §117-127),
  `block-id-prompt.md:125-132`, `task-card.md`, and `docs/task-relations.md` (LG
  vectors).
- **Build and deploy:** `npm run build`, `npm test`, then `bob plugins sync`.

**Phase 2: bob-cli (small and additive, rides the daily train).**

- In the `&` and `~`/`~~` closed-only branches (`candidates.rs:2689`, `:3077`), order
  rows with `order_closed_for_picker` and add optional `closed` / `closed_at` fields.
- Apply A5's empty-filter rules inside the shared closed ordering, so `/`, `((`, `&`, and
  `~` all benefit.
- Resolve the `relation_from` archive parity check from §6.8.
- Update `docs/capture.md`, plus a compatibility row in `docs/reference/compatibility.md`.
- No `Cargo.toml` or `CHANGELOG.md` edits. No `!`, because the change is additive.

**Phase 3: Bob Mac Capture.**

- Extend `supportsClosedTaskScope` (`CapturePickerPresentation.swift:162`) to
  `.dependency`, `.linksTo`, and `.linkedFrom`, and route `⌘X` for them in
  `CaptureKeyCommandRouter.swift:1785-1797`.
- Turn `loadClosedTaskHistoryIfNeeded` into count-only, which drives the A3 row.
- Copy: `Completed` → `Closed` (A1). Add footer hints for the three sources.
- Docs: `task-pickers.md`, `wikilink-completion.md`, `relationship-pickers.md`,
  `keyboard.md`.
- Gate on exact-SHA macOS CI with `/sase_monitor` and record the bench before and after
  for the picker lanes.

**Phase 4: polish (optional).** Collapse recurring chains in the Closed list into one row
with a `×N · last Dec 21` capsule.

## 8. Acceptance vectors

| # | Setup | Expect |
|---|---|---|
| CS1 | Obsidian `l`, empty filter | No closed or archived rows and no CLOSED header. Footer shows `⌘X show closed`. |
| CS2 | CS1, then `⌘X` | Only closed and archived rows, under `CLOSED`, newest first. `✓ Closed` chip shown. Footer shows `⌘X show open`. |
| CS3 | Owner links to a closed task; Open scope | That link still appears in CURRENT and `↵` on it unlinks |
| CS4 | Open scope, query matches only 3 closed tasks | Hint row `No open tasks match “q” · ⌘X shows 3 closed`; `↵` does nothing |
| CS5 | Closed scope, type `~` | Flips to Linked from; scope stays Closed; filter kept |
| CS6 | Mark 2 open rows, `⌘X`, mark 1 closed row, `↵` | One write links all 3; subtitle showed `1 marked out of view` before the second `⌘X` |
| CS7 | Closed scope, `↵` on an ID-less closed row, then `esc` in the ID prompt | Back on the Closed list with the filter intact |
| CS8 | Dismiss the stage, reopen with `l` | Open scope |
| CS9 | Linux Obsidian | `Ctrl+X` toggles; footer reads `Ctrl+X show closed`. `Ctrl+X` in the successor picker still stages Done. |
| CS10 | Obsidian Blocks stage or `^^` | No `⌘X` hint; `⌘X` cuts selected filter text |
| CS11 | Mac `&cash` matching only closed tasks | No silent merge; hint row with the count; `⌘X` shows closed rows with `Done Dec 3` capsules |
| CS12 | Mac `~` Closed scope, `~` flip | `~~` stays Closed and keeps the filter |
| CS13 | Mac `((` with an older bob | `Update bob to show closed tasks`; picker stays Open |
| CS14 | Closed scope, empty filter, day with 12 meetings and daily chores | No foreign-note Event Tasks. One row per recurring chain. |
| CS15 | `⌘X` held down | One toggle; repeats consumed |

## 9. Open questions for Bryan

1. **Depends on (A4):** should Obsidian's Depends on gain the Closed scope? I recommend
   yes, to match Mac `&`. The alternative is making Mac `&` open-only with no toggle.
2. **Recurring chores in the Closed list (A5):** show only the newest record per chain
   (recommended), or just rank recurring records below one-off tasks?
3. **Linux Obsidian:** is `Ctrl+X` acceptable as the scope key there? The alternative is
   binding `Meta+X` literally on Linux, which nobody types.

## 10. Recommended solution

Adopt the requested **Open ⇄ Closed `⌘X` toggle** as one cross-app rule (§6.1), with
seven adjustments:

1. Name the scope **Closed**, not Completed (A1).
2. Never hide what the task already has: CURRENT and the tie bands (A2).
3. Replace every silent closed fallback with a **counted hint row** that points at `⌘X`
   (A3).
4. Offer `⌘X` only where a closed task is a valid pick, and let the **footer be the
   contract** (A4). Add Depends on / `&` to the toggle set.
5. Make the Closed list **open on signal**: newest first, without other notes' meetings,
   one row per recurring chain (A5).
6. Use **`Mod+X`** in Obsidian with a platform keycap (A6).
7. Leave the Similar Tasks band and `[[note#^` alone (A7).

Visually: quiet by default, with only the footer hint. The Closed state is loud: a tinted
`✓ Closed` chip, a `CLOSED` header, full-contrast rows with `Done Dec 14` /
`Cancelled Nov 30` capsules, and a subtitle that names the scope and its size.

Ship it in this order:

1. Obsidian first. It covers the ask and needs no bob change.
2. bob-cli's additive ordering and field change.
3. Mac Capture.
4. Record the rule as a decision so every future picker inherits it.

---

### Sources

- **Code:**
  - bob-plugins `master` at `b524bc36`: `bob-navigation-hotkeys/src/{290,300,302,304,400,410,426b,450}`,
    `block-id-prompt/src/{030,087,088,132}`.
  - bob-mac-capture at `e706c641`: `CaptureClosedTaskScopeState.swift`,
    `CapturePickerPresentation.swift`, `CaptureKeyCommandRouter.swift`,
    `CapturePanelModel.swift`.
  - bob-cli at `caaddf0b7`: `src/native/capture_complete/{engine,candidates,model}.rs`,
    `src/native/capture_dependency_tasks.rs`.
- **Docs:**
  - bob-cli: `docs/reference/plugins/{task-relations,block-id-prompt}.md`,
    `docs/task-dependencies.md` §12.22, `docs/capture.md`.
  - bob-mac-capture: `docs/{task-pickers,wikilink-completion,relationship-pickers,go-to-notes,protocol}.md`.
- **History:**
  - bob-plugins `39563684` and `plan:202611/picker_score_beats_status.md`;
  - bob-mac-capture `78df1c91`, `5960b31b`, `0f430144`, `ca8f86cf`.
- **Decisions:** `mac-capture-is-a-thin-client`,
  `capture-keystrokes-have-latency-budgets`, `q-and-ctrl-bracket-mirror-esc`,
  `relation-equals-alias-and-flips`.
- **Vault measurements:** read-only scripts over `~/bob` and
  `bob capture-complete --closed-tasks --cursor 1 -f json -- '/'` (bob
  `0.10.0+116.g12682e3`), 2026-12-21.
