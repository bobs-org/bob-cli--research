# Today Walk (`]t`) in Obsidian — Consolidated Design Research & Architecture

> **Research query:** How should the `^today-walk` task in `~/bob/bob.md` be designed and implemented so the feature is intuitive, reliable, and beautiful? Critique whether the plan is a good idea or warrants a different approach, explicitly call out any justified requirement adjustments, and conclude with a recommended solution.

![Infographic summarizing the Today Walk proposal in Obsidian: keyboard shortcuts for stepping through planned tasks and occupied Pomodoros, pure ledger-order traversal, running-session cold start, command-only movement, and read-only navigation](today_walk_infographic.png)

## Bottom line

**Verdict: BUILD.**

Bob's four existing bracket walks — `s` (freshness review), `w` (Pending, Next, and Ready lanes **off** today's plan), `n` (neighboring note links), and `b` (bank rows) — deliberately exclude the open tasks planned under today's open Pomodoros (`docs/walks.md`, save `#gtd` PRE/POST chores in `]s`). As a result, the highest-value working set of the day — typically 5–15 committed tasks spanning 3–8 area and project notes — is the **only active task set in Obsidian with no keyboard walk**. Reaching the next planned task currently forces hub-and-spoke round-trips through `YYYY/YYYYMMDD.md` or `dash.md`, or `Ctrl+Shift+J`, which walks vault-wide across off-plan tasks and reorders Pomodoros when pressed on an entry header.

Adding **[Today Walk (`t`)](#recommended-solution)** as a fifth bracket-walk family completes the daily keyboard loop (`s` decide → `t` execute today's plan → `w` pull off-plan lanes → `n` notes → `b` bank) with zero new vault syntax, zero `bob` subprocess spawns, and zero `bob-cli` Rust or `bob-mac-capture` contract changes.

### Resolved disagreements and recommended defaults

Three independent investigations (`cdx`, `grk`, `gem`) plus a direct codebase audit converged on the verdict and core boundaries while disagreeing on seven design details. Every open question below carries a recommended default for planning (`research.9u.plan`):

| # | Design Question | Competing Proposals | Recommended Default & Rationale |
| --- | --- | --- | --- |
| **D1** | **Ring & group ordering** | Pure ledger order (`cdx`, `grk`) vs. running-first Pomodoro hoist (`gem`) | **Pure first-occurrence ledger order** (`docs/plan.md#today`, `today.rs` `today_tasks`). Hoisting a running Pomodoro ahead of earlier placeholders diverges from `bob plan -f json`, permutes `r/N` ranks mid-walk whenever a timer starts or stops, and can [reassign a multi-linked task to a different group](#figure-first-link-ownership). |
| **D2** | **[Cold-start entry](#origin-resolution-and-anchor-gap-recovery) (`]t` / `]T` with no cursor or anchor)** | Always index `0` (`cdx`) vs. running Pomodoro head when active (`grk`) | **First walked task of the unique running occupied Pomodoro when one is open; otherwise index `0`** (`[t` / `[T` enter from the end). Gives immediate entry into live timed work without permuting the ledger ring. |
| **D3** | **[Selector order](#keymaps-and-walk-selector) & active letter ink** | `[[ s t w n b ]]` (`grk`, `gem`) vs. `[[ s w n b t ]]` (`cdx`); session-hue ink (`grk`) vs. calm active ink (`cdx`, `gem`) | **`[[ s t w n b ]]` with calm active ink** (no attention dot, no `has-attention-ink`). `547-bracket-mode-indicator.js` computes indices dynamically from `BRACKET_MODE_FAMILIES`, so placing `t` between `s` and `w` matches workflow and `dash.md` order (`TODAY → PENDING → NEXT → READY`). Per `547a-bracket-mode-view.js` (`attentionInk: present && selected`) and `glossary:walker-footer`, colored letter ink in the selector strictly signals active attention; Pomodoro `--bob-hue-*` colors belong in the [`t` walker footer](#walker-footer-design) and `]t` [toast](#landing-toast-design). |
| **D4** | **Attention dot, `bob walks`, and Mac Capture** | Unanimous across `cdx`, `grk`, `gem` | **No attention dot on `t`; `bob walks` schema 1 stays `s, w, b`; Mac Capture marks stay `s, w, b`.** Having planned tasks is normal daytime state, `n` already sets the attention-free walk precedent, and Mac Capture's idle agenda already displays Today's full Pomodoro lineup and `TODAY N/C` badge. |
| **D5** | **Cursor inside today's `## Pomodoros`** | Ignore daily-note links/headers (`cdx`) vs. skip past the cursor's link (`grk`) vs. dive into the cursor's link/Pomodoro (`gem`) | **[Dive-into-plan Tier-2 origin](#origin-resolution-and-anchor-gap-recovery) (`gem`, refined for duplicate links).** Standing on a `#task` definition line (Tier 1, e.g., `^gtd` or Event Tasks) steps to the *next* task. Standing in `## Pomodoros` on any open dedicated Task Link opens **that linked task's definition** (`N]t` steps `N - 1` further); standing on an open Pomodoro header (or non-link child) enters its first walked task (`[t` its last). `]T` / `[T` inside `## Pomodoros` always steps from the **enclosing open Pomodoro** (`entrySpanByLine`), even on a duplicate link. |
| **D6** | **Queue data source & [duplicate-`^id` safety](#figure-duplicate-block-id)** | Synchronous `todayCache` + Tasks memo (`grk`, `gem`) vs. async file-reader index (`cdx`) | **Synchronous memoized [`api.todayWalk.queue()`](#cross-plugin-ownership-and-apis) over `todayCache` + Tasks memo, hardened with metadata-cache/live-editor duplicate-`^id` rejection and a strict `findUniqueLinkPickerTargetLine` landing resolver.** Unlike Bank rows, Today Walk targets are `#task` lines already in Tasks; keeping `queue()` synchronous matches `api.laneWalk` and the 50 ms cursor-context footer lane without disk I/O, while `findUniqueLinkPickerTargetLine` guarantees landing never hits a closed or non-task duplicate `^id`. |
| **D7** | **[`t` walker footer](#walker-footer-design) `meter` slot & unavailable state** | Bare `10/13` budget fraction (`gem`) vs. session count / no budget fraction (`cdx`, `grk`); `"Today · loading…"` (`cdx`) vs. hidden while loading (`gem`, `123-lane-walker-footer.js`) | **Contextual unit-labeled meter (`14/13 links` in red when `linksOver` → `⏰ N snoozed` when snoozed rows wait → `M sessions` otherwise), and `freshnessFooterHiddenView()` while caches warm.** On the live 2026-12-18 plan (`10` walked tasks vs. `9/13` on-clock links because `PLAN` is exempt), pairing `Today 6/10` with a bare `9/13` puts two conflicting fractions on one bar. Hiding the panel until `Tasks` and `todayCache` are ready matches `s` and `w` (`glossary:walker-footer`). |

## Plan critique and why alternatives lose

### Scope and governing decisions

**Target:** `~/bob/bob.md#^today-walk`  
**Repositories:** `bob-plugins` (`bob-ledger-tools`, `bob-navigation-hotkeys`), `bob-cli` (`docs/`, `sase/memory/`), and `~/bob/obsidian_vimrc.md`  
**Governing decisions:** `decisions:today-is-read-from-the-ledger`, `decisions:review-attention-follows-the-walk`, `decisions:w-count-reads-lane-excess`, `decisions:idle-capture-mirrors-walk-attention`, `decisions:answering-advances-the-walk`, `decisions:task-move-never-advances-the-walk`, `decisions:successor-jump-parks-the-walk`, `decisions:closing-a-planned-task-asks-how-long-it-took`, `decisions:consumption-keeps-notes-and-recorded-time`, `decisions:open-pomodoro-names-follow-task-links`, `decisions:task-lanes-are-sticky`, `decisions:tree-notes-walk-sibling-rings`

### Live vault evidence

Inspecting `~/bob/bob.md#^today-walk` (`bob capture-tasks -r bob -f json` and `bob query`) confirms four terse requirements:
1. Add a new `glossary` memory strand for "today walk".
2. Give it the same first-class support as the other four walk types.
3. Likely triggered by `]t`.
4. Traverse all open tasks that have task links associated with them in open Pomodoros in today's daily file.

A read-only snapshot of `bob plan -f json` on `2026-12-18` (`~/bob/2026/20261218.md`) illustrates why this feature earns its letter:
- **5 open planned Pomodoros** (`FIX`, exempt `PLAN`, `BUILD`, `WRITE`, `READ`) held **10 distinct open tasks** across **4 notes**, plus **2 Snoozed tasks** in `## Snoozed`.
- The on-clock link budget read **`9/13`** (because the exempt `PLAN` entry contributed 1 walked task and 0 budget links).
- All 5 open Pomodoros were queued `()` placeholders (`0` running), proving a running-only walk would be empty between timers, while `]T` across 5 occupied sessions cuts cross-session jumps from 4–5 presses to 1.
- Meanwhile, `^today-walk` itself was `[/]` (`In Progress`) in `bob.md` yet absent from `today_tasks` because it had no open Pomodoro link — confirming checkbox status never substitutes for ledger Today membership.

Also inspected in `bob.md` (line 405): `^jump-to-current-first` (`[?]` Blocked: *"Fix `]s/w/b` so we always jump to the current element first!"*, Work Log: *"Is this really an issue?"*). Today Walk should **not** block on `^jump-to-current-first` or invent an anchor magnet that traps the user in an old task; standard [cursor-then-anchor stepping plus cold-start running-session entry](#origin-resolution-and-anchor-gap-recovery) is predictable and consistent with `]w` and `]b`.

### Evaluation of alternative approaches

| Alternative | Why it was considered | Why it loses to a dedicated `t` family |
| --- | --- | --- |
| **Fold `TODAY` ahead of `WIP` inside `]w`** | Keeps a 4-letter selector `[[ s w n b ]]`. | Breaks `]w`'s defining contract ("off today's plan", `docs/walks.md` W3); pressing `]]` past the last Today task spills into 40–100 backlog items instead of wrapping today's plan; and `]W` groups by status (`WIP`/`NEXT`/`READY`), forfeiting Pomodoro session jumps (`]T`). |
| **Extend `Ctrl+Shift+J` / `Ctrl+Shift+K`** | Already jumps open tasks. | Walks Ready, In Progress, and Next vault-wide (skipping Blocked `[?]`) and **reorders Pomodoros** when the cursor sits on an open Pomodoro header (`docs/reference/plugins/bob-navigation-hotkeys.md`). Mixing Today navigation into a mutating chord creates accidental edits. |
| **Stay inside `YYYY/YYYYMMDD.md` or open a modal picker** | Avoids adding status-bar UI. | Real task work (requirements, drawers, dependencies, relations, logs, `Alt+Z`, `Ctrl+Enter`) happens on the task definition in its home note, not on a bare wikilink; a modal costs two interactions per switch and gives no persistent status-bar orientation while editing project notes. |
| **Auto-advance `]t` on `Ctrl+Enter` / `Alt+Z` (like `]s`)** | Saves one `]]` press after closing a task. | Daytime closes trigger the Took card (`decisions:closing-a-planned-task-asks-how-long-it-took`), Successor offers (`decisions:unblocked-tasks-are-offered`), `Ctrl+J` successor jump pins (`decisions:successor-jump-parks-the-walk`), and `Ctrl+Shift+M` moves (`decisions:task-move-never-advances-the-walk`) — and a Today-linked `#gtd` PRE/POST chore can simultaneously sit on a `]s` landing (`docs/walks.md` SP5). Two walks fighting for cursor movement on one close is fragile; `]]` [resuming via anchor-gap](#origin-resolution-and-anchor-gap-recovery) is one effortless keystroke and never yanks focus. |

### Six codebase traps caught during research

**`todayLinkDetails` Running-First Sort Trap (`060-today.js:415–479`):** `todayCache.details.get(key)` sorts `running` entries ahead of earlier queued entries so the 🍅 mark's Mod+click prefers the running session. Reading `details[0]` for walk grouping (`cdx` synthetic test) silently moves a task out of its first Pomodoro and splits queued groups! `todayWalk` **must** assign group ownership from pre-sort first ledger occurrence (`resolvedLinks` / `todayCache.keys`), matching `today.rs` (`T4`). [The first-link ownership diagram](#figure-first-link-ownership) contrasts the proposed walk's first-valid-link grouping in ledger order with Mod+click's running-first preference for the return jump.

<div id="figure-first-link-ownership">

```mermaid
---
title: "Which Pomodoro gets a task linked twice?"
accTitle: "Grouping a task and jumping back to its link"
accDescr: "An earlier queued link gives the task its only place in the proposed walk. Mod+click on the task mark still prefers the later running link."
config:
  flowchart:
    rankSpacing: 31
    nodeSpacing: 34
    wrappingWidth: 260
---
flowchart TD
  PAIR["`**One task, two links**<br/>Queued link above running link`"]
  ORDER["`**Ledger order**<br/>Use the first valid link`"]
  SORT["`**Running first**<br/>Prefer the active session`"]
  OWNER["`**Earlier queued Pomodoro**<br/>Owns the only walk stop`"]
  RETURN["`**Later running Pomodoro**<br/>Opens at its Task Link`"]
  PAIR -.->|"Proposed Today Walk"| ORDER
  PAIR -->|"Existing Mod+click"| SORT
  ORDER -.->|"Groups the task"| OWNER
  SORT -->|"Jumps back"| RETURN
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class PAIR focus
  class SORT,RETURN muted
  class ORDER,OWNER outcome
  class ORDER,OWNER proposed
```

_The earlier queued Pomodoro would own the task’s single walk stop, even when Mod+click opens its later running link._

</div>

**`rebuildTodayCache` Stale-Footer Trap (`290-plugin-today-and-location.js:123–143`):** `rebuildTodayCache` currently calls `scheduleFreshnessStatusBar()` only on `changed || becameReady` (key-set changes), *not* on `detailsChanged || dateOrPathChanged`. Starting a placeholder (`() → (**1400-1425**)`), renaming a Pomodoro, or moving a link between two open Pomodoros leaves `todayCache.keys` unchanged and would leave the `t` walker footer stale unless `scheduleFreshnessStatusBar()` also runs on `detailsChanged || dateOrPathChanged` (and theme-catalog updates).

**Walker Footer Click Fallthrough Trap (`240-plugin-freshness-status.js:763–795`):** `freshnessStatusClicked()` only routes `n`, `w`, and `b` to `repeat-next-bracket-walk`, falling through to `jump-to-next-due-task` (`]s`) or opening `rotten` for any other mode. Mode `"t"` must be added explicitly to `walkerFooterWalkMode`, `freshnessFooterPaint`, and `freshnessStatusClicked`.

**Non-Task Duplicate-`^blockId` Trap (`today.rs:146–163` vs. Tasks index):** In `bob plan`, if a plain note bullet in `a.md` also ends in `^foo`, `note_tasks::scan` returns `BlockIdLookup::Duplicate` and skips `^foo` (`today_link_unresolved`). A naive lookup over `obsidian-tasks-plugin` alone misses non-task lines ending in `^foo`. Checking `dependencyTasksDuplicateKeys()`, open editor buffers / `metadataCache.getCache(path)?.blocks` line mismatch at queue build, and `findUniqueLinkPickerTargetLine` (`220-property-targets.js:327`) at landing closes this gap without async queue scans.

**Ledger-Order Anchor-Gap Trap (`542-lane-walk-model.js:230–245`):** `laneWalk` recovers from a removed anchor by comparing `(lane, path, line)` tuples. Today tasks are ordered by the daily ledger, not `(path, line)`. `todayWalkAnchor` must snapshot `afterKeys`, `beforeKeys`, `afterGroupIds`, and `beforeGroupIds` on each landing so `]]` / `]}` after a close, unlink, or snooze lands on the exact next surviving ledger neighbor.

**Raw Red Contrast Trap (`cdx` WCAG audit):** Raw red accents on light (`#f6f6f6`) and dark (`#262626`) status-bar grounds measure `3.89:1` and `4.38:1`, missing WCAG AA `4.5:1`. Routing `--bob-hue-*` tokens through `.bob-freshness`'s existing OKLCH lightness normalizer (`oklch(from var(--bob-review-hue) var(--bob-review-ink-l) min(c, 0.16) h)` with `--bob-review-ink-l: 0.52` light / `0.80` dark in `bob-ledger-tools/styles.css:680–736`) guarantees legible contrast across all 8 configured type hues in both themes.

## Justified adjustments to the task requirements

The following refinements to `bob.md#^today-walk` are explicitly called out:

- **R1 — "First-class support" means full Obsidian bracket-walk parity, with quiet attention (`n` precedent):** `t` gets `]t`/`[t`, `]T`/`[T`, `]]`/`[[`, `]}`/`[{`, Vim counts, `[[ s t w n b ]]` persistence, a [dedicated `t` walker footer panel](#walker-footer-design), an [in-place landing toast](#landing-toast-design), `obsidian_vimrc.md` bindings, reference docs, a [`Today Walk` glossary strand](#draft-glossary-strand), and an accepted decision record — **without** a permanent attention dot, a 4th `bob walks` family, or a Mac Capture title-row mark. Over-cap link pressure (`links.count > plan.max_links`) renders in red inside the `t` walker footer's meter slot (`14/13 links`).
- **R2 — Canonical ledger Today membership & first-link deduplication:** "All open tasks that have task links in open Pomodoros" adopts `docs/plan.md#today` (`T1`–`T9`) verbatim — dedicated first-child plain or embedded block links (with or without leading `🍅` or alias, never struck, trailing-`#`, mixed-text, nested, or fenced) under open (`c ∉ {x, X, -}`) Pomodoros (including exempt `PLAN`, off-clock, merged, and unnamed entries), resolving to a unique open `#task` (` `, `*`, `/`, `?`), deduplicated by `(path, blockId)` in **[first ledger occurrence](#membership-and-edge-case-truth-table)** order.
- **R3 — Uppercase `]T` / `[T` jumps occupied open Pomodoros:** Groups are physical open Pomodoro entries (`entryLine` in today's daily note) that own at least one walked task after deduplication. Repeated Pomodoro names remain distinct groups; empty placeholders and entries holding only duplicate links are skipped.
- **R4 — Strictly navigation-only (explicit `]]` advance):** Walking never writes the vault, never creates a daily note, never stamps freshness, never mutates or clears the `]s` review landing/anchor, and never auto-advances when a task is completed, unlinked, released, moved, or snoozed.
- **R5 — [Dive-into-plan origin](#origin-resolution-and-anchor-gap-recovery) inside today's `## Pomodoros` + running-session cold start:** Pressing `]t` on a Task Link or open Pomodoro header in today's daily note enters that task or Pomodoro directly; pressing `]t` cold from outside the plan enters the unique running Pomodoro when occupied, else the top of the plan.
- **R6 — Snoozed tasks stay out until woken, but inform calm/meter states:** Per `decisions:today-is-read-from-the-ledger`, `## Snoozed` rows are not Today while waiting; they enter `]t` automatically once `bob snooze wake` restores their live Pomodoro link, and waiting counts (`⏰ N snoozed · next HH:MM`) appear in the `t` footer and clear toast so a snoozed afternoon never masquerades as an empty day.

## Recommended solution

### Keymaps and walk selector

`[t`, `]t`, `[T`, and `]T` are unbound across all Bob plugins and `~/bob/obsidian_vimrc.md` (stock Vim uses `:tnext`/`:tprevious` for ctags, unused in Obsidian — the same precedent as reclaiming `]b` from `:bnext`). Register **no** default Obsidian hotkeys (matching `w`, `n`, `b`); bind all four in `~/bob/obsidian_vimrc.md`:

| Vim Key | Command ID (`bob-navigation-hotkeys`) | Command Palette Title | Effect |
| --- | --- | --- | --- |
| `]t` | `jump-to-next-today-task` | Today walk: Jump to next task on today's plan | Select `t`, step forward `N` tasks (default `1`), wrapping |
| `[t` | `jump-to-prev-today-task` | Today walk: Jump to previous task on today's plan | Select `t`, step backward `N` tasks, wrapping |
| `]T` | `jump-to-next-today-pomodoro` | Today walk: Jump to first task of next open Pomodoro | Select `t`, jump forward `N` occupied open Pomodoros, cycling |
| `[T` | `jump-to-prev-today-pomodoro` | Today walk: Jump to first task of previous open Pomodoro | Select `t`, jump backward `N` occupied open Pomodoros, cycling |
| `]]` / `[[` | `repeat-next/prev-bracket-walk` | *(update label to list `]s, ]t, ]w, ]n, or ]b`)* | Repeat active `t` step with Vim count |
| `]}` / `[{` | `repeat-next/prev-uppercase-bracket-walk` | *(update label to list `]S, ]T, ]W, ]N, or ]B`)* | Repeat active `t` Pomodoro jump with Vim count |

**Selector (`[[ s t w n b ]]` in `547-bracket-mode-indicator.js`, `547a-bracket-mode-view.js`, `482-walk-mode-nav-api.js`):**
- `BRACKET_MODE_FAMILIES` becomes `["s", "t", "w", "n", "b"]` (`[[ s t w n b ]]`), widening `.bob-bracket-mode` by one `1.3em` segment (~15.6 px at 12 px UI font).
- Update `BRACKET_REPEAT_EMPTY_NOTICE`, `BRACKET_MODE_ACTIVE_HINT`, and `BRACKET_MODE_NONE_HINT` (`s review · t today · w lanes · n links · b bank — click a letter to switch`).
- Clicking `t` selects and persists `"t"` via `rememberBracketRepeatType("t")` and fires `bob-navigation-hotkeys:walk-mode` without moving the cursor.
- Existing `🍅` Mod+click and *Go to today's Task Link* retain their reverse-direction jump back to the daily note (preferring the running entry on duplicates).

[The daily-note route diagram](#figure-daily-note-route) contrasts the current round-trip through today's daily note with the proposed direct task-to-task path while Mod+click preserves the return jump.

<div id="figure-daily-note-route">

```mermaid
---
title: "How would Today Walk connect tasks?"
accTitle: "The daily note route and the proposed Today Walk"
accDescr: "The current route goes through the daily note. The proposed keys move directly between planned tasks. Mod+click still returns to the plan."
config:
  flowchart:
    rankSpacing: 26
    nodeSpacing: 52
    wrappingWidth: 235
---
flowchart TD
  subgraph WALK["Proposed Today Walk"]
    direction TB
    D["`**Current task**<br/>In its home note`"]
    E["`**Next planned task**<br/>In its home note`"]
    F["`**Daily note**<br/>Today's Pomodoros`"]
    D -.->|"]t<br/>next"| E
    E -.->|"[t<br/>back"| D
    E -.->|"Optional Mod+click"| F
  end
  subgraph NOW["Current daily note route"]
    direction TB
    A["`**Current task**<br/>In its home note`"]
    B["`**Daily note**<br/>Today's Pomodoros`"]
    C["`**Next planned task**<br/>In its home note`"]
    A -->|"Mod+click the mark"| B
    B -->|"Open next task link"| C
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class A,D focus
  class C,E outcome
  class B,F muted
  class D,E,F proposed
  style NOW fill:none,stroke:#6B7280
  style WALK fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```

_With Today Walk, `]t` and `[t` would step between planned tasks, and Mod+click on the tomato mark would still open the daily note._

</div>

### Origin resolution and anchor-gap recovery

**Reader question:** How does `]t` or `]T` pick its landing target from any cursor position or after an edit?

```mermaid
---
title: "How does ]t or ]T pick its landing target?"
accTitle: "Today walk origin and anchor-gap resolution"
accDescr: "Four ordered checks pick the target: cursor on a live Today task definition, cursor inside today's open Pomodoros, a live same-day anchor, or anchor-gap fallback versus cold start."
config:
  flowchart:
    rankSpacing: 10
    nodeSpacing: 10
    wrappingWidth: 220
---
flowchart TD
  Q1{{"`**On Today task?**`"}}
  Q2{{"`**In Pomodoros?**`"}}
  Q3{{"`**Anchor still live?**`"}}
  Q4{{"`**Anchor vanished?**`"}}
  A1["`**Step from task**<br/>Next task or Pomodoro`"]
  A2["`**Enter from plan**<br/>Link target or head`"]
  A3["`**Step from anchor**<br/>Current ledger slot`"]
  A4["`**Resume neighbour**<br/>Next surviving item`"]
  A5["`**Cold start**<br/>Running, else top`"]

  Q1 -->|Yes| A1
  Q1 -->|No| Q2
  Q2 -->|Yes| A2
  Q2 -->|No| Q3
  Q3 -->|Yes| A3
  Q3 -->|No| Q4
  Q4 -->|Yes| A4
  Q4 -->|No| A5

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52

  class Q1,Q2,Q3,Q4 decision
  class A1,A2,A3,A5 outcome
  class A4 focus
```

*Caption: Every `]t` and `]T` press evaluates four origin tiers in order so task definitions step forward, daily-note Pomodoro lines dive directly into their work, vanished anchors resume at the next surviving ledger neighbor, and cold forward starts enter the running Pomodoro when active.* *(Rendered with `@mermaid-js/mermaid-cli@12.0.0` PDF config: `833.1 × 934 px`, fit `78.4%`.)*

Exact rules per tier (`repeat = normalizeVimRepeat(count)`, `direction ∈ {+1, -1}`):

1. **Tier 1 — Cursor on a live Today `#task` definition line (`findReviewCursorIndex` match by `path` + verified line/key, including daily-note `^gtd` and `## Events` rows):**
   - `]t` / `[t`: target `mod(i + direction * repeat, entries.length)`; `wrapped = (i + direction * repeat < 0 || i + direction * repeat >= entries.length)`. If `entries.length === 1`, lands on `0` with `wrapped: true` (avoiding duplicate `<C-o>` history if already on that line).
   - `]T` / `[T`: target `groups[mod(g + direction * repeat, groups.length)].first`. From mid-group (e.g., `BUILD 2/4`), `[T` lands on the **previous** occupied Pomodoro's first task (matching `[S`, `[W`, `[B`). With `groups.length === 1`, lands on `groups[0].first` with `wrapped: true`.
2. **Tier 2 — Cursor inside today's daily note `## Pomodoros` (checked when Tier 1 did not match):**
   - **On any open dedicated Task Link line (`ledgerMap.linksByLine[cursorLine1] -> entryIndex`):** `]t` and `[t` land on `entries[entryIndex]` as step 1, applying `(repeat - 1) * direction` modular steps when `repeat > 1`. Once landed on the task definition, the next `]]` hits Tier 1 and advances normally. For `]T` / `[T`, step `repeat` occupied groups from the **enclosing open Pomodoro** (`ledgerMap.entrySpanByLine`), so even a duplicate link in a later Pomodoro steps relative to the Pomodoro under the cursor.
   - **On an open Pomodoro header or non-link child line (`ledgerMap.entrySpanByLine`):** if that Pomodoro is occupied (`groupIndex >= 0`), `]t` enters its **first** walked task (`[t` its **last**), plus `(repeat - 1) * direction` steps; if that Pomodoro is empty (no open walked tasks), `]t` enters the first task of the next occupied Pomodoro below it (`[t` the last task of the previous occupied Pomodoro above it), wrapping if needed. `]T` / `[T` jumps to the first task of the next / previous occupied Pomodoro relative to that header's ledger position.
3. **Tier 3 — Same-day anchor still live (`todayWalkAnchor.day === todayText` and `entries` contains `anchor.key`):**
   - Resolve `anchor.key`'s **current** `index` and `groupIndex` in `entries` (tracking seamlessly across Pomodoro reorders or bullet moves) and step identically to Tier 1.
4. **Tier 4 — Anchor-gap (`todayWalkAnchor.day === todayText`, `anchor.key` left Today via close, cancel, unlink, or snooze):**
   - Each successful landing records `{ day, key, groupId, afterKeys, beforeKeys, afterGroupIds, beforeGroupIds }`, where `afterKeys` lists all keys strictly after the landed index (`i + 1 .. len - 1`) and `beforeKeys` lists `0 .. i - 1` (similarly for occupied `groupId`s).
   - Forward `]t` / `]]` picks the **first key in `afterKeys` still present in `entries`** (`wrapped: false`), or `entries[0]` (`wrapped: true`) if none survive, then applies `(repeat - 1)` forward steps. Backward `[t` / `[[` picks the **last surviving key in `beforeKeys`**, or `entries[last]` (`wrapped: true`), plus `(repeat - 1)` backward steps.
   - `]T` / `[T` picks the head of the **first surviving group in `afterGroupIds`** / **last in `beforeGroupIds`** (wrapping to `groups[0]` / `groups[last]` if none survive), plus `(repeat - 1)` group steps.
5. **Tier 5 — Cold start (no cursor match, no same-day anchor):**
   - Forward `]t` and `]T`: if `counts.runningGroupIndex >= 0`, enter `groups[counts.runningGroupIndex].first` (`wrapped: false`); otherwise `entries[0]` (`wrapped: false`), plus `(repeat - 1)` steps.
   - Backward `[t`: `entries[entries.length - 1]` (`wrapped: false`); backward `[T`: `groups[groups.length - 1].first` (`wrapped: false`), plus `(repeat - 1)` backward steps.

### Membership and edge-case truth table

| Case | In `]t`? | Required Behavior |
| --- | --- | --- |
| Dedicated child `[[note#^id]]`, `[[note#^id\|Alias]]`, `![[note#^id]]`, or `🍅 [[note#^id]]` under open Pomodoro | **Yes** | Exact `computeTodayLinks` / `list_queued_links` rule (`docs/plan.md#today`). |
| Closed (`[x]`, `[X]`) or cancelled (`[-]`) Pomodoro; struck `~~…~~`, trailing `#`, mixed prose, deeper child, or fenced link | **No** | Excluded by `computeTodayLinks`. |
| Exempt (`PLAN`), off-clock (`#off` / note `offclock`), merged (`BUILD + FIX`), or unnamed `()` open Pomodoro | **Yes** | All open Pomodoros participate. Exempt/unnamed wear neutral muted ink; off-clock tasks wear a `◌ off-clock` chip and stay out of `linksCount`; merged entries stay one group keyed by `entryLine` (base-type hue on rail/footer, per-component swatches in toast). |
| Two open Pomodoros with the same name (e.g., two `BUILD` entries) | **Yes** | Separate groups keyed by `entryLine`. Disambiguated in remaining-group pills and tooltips when duplicate labels occur (`BUILD #1`, `BUILD #2`). |
| Task linked under multiple open Pomodoros | **Once** | Owned by its **first** valid open-Pomodoro link in ledger order (`extraGroups: N - 1`). If a later duplicate sits in the running Pomodoro, record `alsoRunningRange` so the toast/footer tooltip notes `Also in ▶ <NAME> <range>`. |
| Open `#task` statuses ` `, `*`, `/`, `?` (including `#hide`, future-scheduled, recurring, `#ref`, `#gtd`, daily `^gtd`, and `## Events` Event Tasks) | **Yes** | Matches `today.rs` (`T1`, `T7`). Event Tasks omit `Alt+Z snooze` hints; Blocked `[?]` rows show `Ctrl+Shift+B deps`. |
| Done `[x]` or Cancelled `[-]` `#task` with a still-live Pomodoro link | **No** | Filtered out; next `]]` resumes via [Tier-4 anchor-gap](#origin-resolution-and-anchor-gap-recovery). |
| Snoozed row in `## Snoozed` without a live open-Pomodoro link | **No** | Out of Today until `bob snooze wake` restores its Pomodoro link; tallied in `counts.snoozed` + `counts.nextWakeAt`. |
| Duplicate `^blockId` in target note (two `#task` lines or `#task` + plain line) or missing/non-task target | **No** | Skipped and tallied in `counts.unresolved`; never guessed or landed on. |
| Open Pomodoro with 0 walked tasks (empty `()` or only done/duplicate/unresolved links) | **Skipped** | Omitted from `groups`; `]T` / `[T` cycles occupied open Pomodoros only. |
| Local midnight rollover | **Resets** | `todayCache` rolls to the new daily path; prior-day `todayWalkAnchor` expires (`anchor.day !== todayText`). |

### Walker footer design

The `t` walker footer (`bob-ledger-tools`) reuses `freshnessFooterEnsureDom` (`121-freshness-footer-paint.js`) with **zero** new persistent DOM slots and `data-walker-panel="t"` (triggering the `120ms ease-out` family-switch crossfade, suppressed under `prefers-reduced-motion: reduce`):

`[🍅 + dueText] · [contextText] · [detailText] · [hintText] · [groups (wrap order)] · [meterText]`

| State | Rendered Status Bar Example |
| --- | --- |
| On task in running Pomodoro (`BUILD 2/2`, `4/10` overall) | `🍅 Today 4/10 · ▶ BUILD 2/2 · 1400–1425 · Ctrl+Enter done · WRITE 4  READ 2  FIX 1  PLAN 1 · 5 sessions` |
| On task in queued Pomodoro, Snoozed rows waiting | `🍅 Today 5/10 · WRITE 1/4 · worked today · Ctrl+Enter done · READ 2  FIX 1  PLAN 1  ▶ BUILD 2 · ⏰ 2 snoozed` |
| On task when on-clock links exceed `plan.max_links` | `🍅 Today 5/14 · WRITE 1/4 · worked today · Ctrl+Enter done · READ 4  FIX 3  ▶ BUILD 3 · 14/13 links` *(meter in red)* |
| Off-task (browsing any other note while `t` is active) | `🍅 Today 10 · ]] next · FIX 1  PLAN 1  ▶ BUILD 2  WRITE 4  READ 2 · 5 sessions` |
| Cursor on Task Link in today's `## Pomodoros` | `🍅 Today 10 · WRITE 2/4 · ]] open task · READ 2  FIX 1  PLAN 1  ▶ BUILD 2 · 5 sessions` |
| Calm: `## Pomodoros` exists, 0 open tasks, Snoozed waiting | `🍅 Today clear · ⏰ 2 snoozed · next 22:00` |
| Calm: `## Pomodoros` exists, 0 open tasks, 0 Snoozed | `🍅 Today clear · ]w pulls from lanes` *(or `1 link unresolved` when `counts.unresolved > 0`)* |
| Calm: no daily note or no `## Pomodoros` section | `🍅 No plan yet` |
| Loading: `todayCache` or `Tasks` not yet warm | *(Hidden via `freshnessFooterHiddenView()`, matching `s` and `w`)* |

**Typography, Hue, and Shedding Rules:**
- **Icon (`🍅`):** Sized at `0.92em`, `line-height: 1`, `vertical-align: -0.06em` so `.bob-freshness` never exceeds its `1.6em` status-bar height; tabular numerals (`font-variant-numeric: tabular-nums`) prevent horizontal jitter as ranks change.
- **OKLCH Type Hues:** `parts.context` and each group token in `parts.groups` carry `data-theme-hue="<hue>"` (for the Pomodoro's base type when non-exempt), styled via `--bob-hue-<hue>` through `.bob-freshness`'s `--bob-review-ink-l` (`0.52` light / `0.80` dark) OKLCH rule so every type passes 4.5:1 AA contrast. Exempt (`PLAN`) and unnamed groups stay neutral ink.
- **Wrap-Ordered Remaining Groups:** When on a task in group `g`, `parts.groups` lists the *other* occupied Pomodoros in wrap order `(g + 1) … (G - 1), 0 … (g - 1)` so the leftmost group pill is always where `]T` / `]}` lands next!
- **Detail Priority:** Running span (`1400–1425`) → `◌ off-clock` → `+N more` (or `Also ▶ …`) → `worked today` / `created Dec 18` (`laneWalkerFooterAgeLabel`). Off-Today prioritized task lines fold `quickRoll.compact` (`Alt+P`) into `hintText` just like `s` and `w`.
- **End-First Width Shedding (`freshnessFooterFit`):** Sheds trailing group pills right-to-left (showing `…`) → `detail` → `hint` → `meter`, preserving `🍅 Today r/N` and the current Pomodoro longest. Clicking the main button invokes `bob-navigation-hotkeys:repeat-next-bracket-walk`.

### Landing toast design

The `]t` / `]T` landing toast (`bob-navigation-hotkeys`) reuses `.bob-nh-notice.bob-nh-today-walk` (`this.todayWalkNotice`, replacing in place so rapid `]]` presses never stack):

```text
╭───────────────────────────────────────────────────────────────────╮
│ ┃ ▶  BUILD   2 of 2                                    4/10       │
│ ┃                                                                 │
│ ┃ ●   ●   ● ◉   ● ● ● ●   ● ●                                     │
│ ┃ Fix stopwatch timer drift on background refresh                 │
│ ┃ [sase]  [◐ In Progress]  [1400–1425]  [🛠️ Dec 18 21:03 — …]     │
│ ┃ [Ctrl+Enter] done · [Alt+Z] snooze · [Ctrl+Shift+Enter] unlink  │
╰───────────────────────────────────────────────────────────────────╯
```

- **Header & Accent:** Left accent border uses `var(--bob-hue-<groupHue>, var(--interactive-accent))` (`--text-muted` when exempt/unnamed). Merged Pomodoros (`BUILD + FIX`) render per-component type swatches in the header; a running Pomodoro prefixes a crisp `▶` badge. Unnamed Pomodoros use their derived Pomodoro home label (`bob · sase` via `todayHomeLabelsForCache`), else time range, else `Unnamed Pomodoro`.
- **Pomodoro-Hue Grouped Walk Rail:**
  - **`≤ 30` tasks:** One dot per walked task in pure ledger order, separated by `6px` inter-Pomodoro gaps. Each dot wears its own Pomodoro's `--bob-hue-*` color (30% opacity in other Pomodoros, 55% in the current Pomodoro, 100% `8px` dot + `2px` soft halo ring on the landed task).
  - **`> 30` tasks:** Proportional segmented bar (`flex-grow: group.count` per occupied Pomodoro in its hue, with a `2px` position caret inside the active segment, matching `543-lane-walk-notice.js`).
- **Metadata Chips & Contextual Hints:** Note stem (`Today` when resident in `dailyPath`), lane status chip (`◐ In Progress`, `★ Next`, `○ Ready`, `🔒 Blocked`), running range (`1400–1425`), latest Work Log (`readLatestWorkLog`) or `created` date, plus optional `◌ off-clock`, `+N more`, and `↻ wrapped`. Hint row adapts to task kind: `[Ctrl+Enter] done · [Alt+Z] snooze · [Ctrl+Shift+Enter] unlink` by default; omits `[Alt+Z] snooze` on Event Tasks; substitutes `[Ctrl+Shift+B] deps` on Blocked `[?]` tasks.

## Engineering blueprint and implementation map

### Cross-plugin ownership and APIs

| Layer | Contract |
| --- | --- |
| **`bob-ledger-tools` (`api.todayWalk` v1)** | Additive frozen namespace on root `api` v3: `{ version: 1, queue() }`. Synchronous, never throws, memoized on `(tasksRef, dateText, todayCacheRef, snoozedStamp, themesRev, capsKey)`. Returns `{ available: false, reason: "tasks" \| "today" \| "error" }` until `tasksCacheState() === "Warm"` and `isTodayCacheReady(now)`, else frozen `{ available: true, date, dailyPath, entries, groups, ledgerMap, counts }`. |
| **`bob-navigation-hotkeys` (`api.walkMode` v8)** | Bumps `walkMode.version` from `7` to `8`. `current()` returns `"s" \| "t" \| "w" \| "n" \| "b" \| null`; `select(type)` accepts `"t"`; `setAttention(type, value)` remains restricted to `"s" \| "w" \| "b"`. Serializes presses on `this.todayWalkChain` (no 350 ms review gesture lock), consumes pending Vim counts synchronously, lands via `landOnWalkEntry(entry, { jumpOrigin, resolveLine })` using `resolveReviewQueueLine` verified by `findUniqueLinkPickerTargetLine(content, entry.blockId)`, retries once on `landed.stale`, awaits `landed.settled`, and updates `this.todayWalkAnchor`. |

### Concrete file change map

| Repository & File | Planned Changes |
| --- | --- |
| `bob-plugins/plugins/bob-ledger-tools/src/060-today.js` | Record open-entry end line (`endLine`) on `todayOpenEntries` so `ledgerMap.entrySpanByLine` covers headers and non-link children cleanly. |
| `bob-plugins/plugins/bob-ledger-tools/src/290-plugin-today-and-location.js` | Retain pre-sort `resolvedLinks`, `openEntries`, `unresolvedCount` (`links.length - resolved.length` + missing/ambiguous targets), and synchronous `budgetSummary` on `this.todayCache`; call `scheduleFreshnessStatusBar()` on `detailsChanged \|\| dateOrPathChanged`. |
| `bob-plugins/plugins/bob-ledger-tools/src/072-today-walk-model.js` *(new)* | Pure `todayWalkQueueFromTasks(...)` builder: pure first-occurrence ledger order, duplicate-`^id` exclusion (`dependencyTasksDuplicateKeys` + metadata-cache/editor block-line check), occupied Pomodoro `groups`, `ledgerMap` (`linksByLine`, `entrySpanByLine`), off-clock/event/type-hue enrichment, and `counts` (`total`, `groups`, `runningGroupIndex`, `linksCount`, `linksCap`, `linksOver`, `offClockLinks`, `hasSection`, `unresolved`, `snoozed`, `nextWakeAt`). Register in `fragments.json`. |
| `bob-plugins/plugins/bob-ledger-tools/src/123a-today-walker-footer.js` *(new)* | Pure `todayWalkerFooterView(queue, options)`: task/ledger cursor matching, wrap-ordered remaining Pomodoro groups, unit-labeled meter (`links` / `snoozed` / `sessions`), calm states (`No plan yet`, `Today clear`), `Alt+P` off-Today `quickRoll` fold, and rich tooltip. Register in `fragments.json`. |
| `bob-plugins/plugins/bob-ledger-tools/src/180-plugin-plan-and-ready.js`, `170-plugin-lifecycle.js` | Memoized `apiTodayWalkQueue()` and `api.todayWalk` v1 exposure; repaint status bar on theme-catalog updates. |
| `bob-plugins/plugins/bob-ledger-tools/src/122-walker-footer-host.js`, `121-freshness-footer-paint.js`, `240-plugin-freshness-status.js`, `styles.css` | Admit `"t"` in `walkerFooterWalkMode`; paint `data-walker-panel="t"`, `data-theme-hue`, and `.bob-freshness-meter-over`; route `"t"` clicks in `freshnessStatusClicked()` to `repeat-next-bracket-walk`; add OKLCH `[data-theme-hue]`, `bob-walker-panel-in-t`, reduced-motion, and forced-colors CSS. |
| `bob-plugins/plugins/bob-navigation-hotkeys/src/544a-today-walk-model.js` *(new)* | Pure 5-tier origin resolver (`resolveTodayWalkOrigin`), `planTodayWalkJump`, `planTodayWalkGroupJump`, `buildTodayWalkAnchor` (`afterKeys`/`beforeKeys`/`afterGroupIds`/`beforeGroupIds`), and notice models. Register in `fragments.json`. |
| `bob-plugins/plugins/bob-navigation-hotkeys/src/544b-today-walk-notice.js` *(new)* | `.bob-nh-notice.bob-nh-today-walk` toast renderer (Pomodoro-hue grouped dot/bar rail, merged swatches, running `▶`, lane status chip, contextual hints, calm clear cards). Register in `fragments.json`. |
| `bob-plugins/plugins/bob-navigation-hotkeys/src/544c-plugin-today-walk.js` *(new)* | `BobNavigationHotkeysTodayWalkMixin`: Vim count consumption, `findUniqueLinkPickerTargetLine`-backed `resolveLine`, one stale retry, `todayWalkChain`, Work Log read. Register in `fragments.json` & `690-install-plugin-mixins.js` / `700-exports.js`. |
| `bob-plugins/plugins/bob-navigation-hotkeys/src/546-plugin-bracket-repeat.js`, `547-bracket-mode-indicator.js`, `547a-bracket-mode-view.js`, `482-walk-mode-nav-api.js`, `490-plugin-lifecycle.js`, `styles.css` | Add `"t"` to repeat plans and `BRACKET_MODE_FAMILIES` (`[[ s t w n b ]]`); bump `walkMode` to v8; register 4 commands; clean up `todayWalkNotice` / `todayWalkAnchor` on unload; add `.bob-nh-today-walk` CSS. |
| `~/bob/obsidian_vimrc.md` | Add `exmap` + `nnoremap` bindings for `]t`, `[t`, `]T`, `[T` and update repeat comments. |
| `bob-plugins/docs/` & `bob-cli/docs/` | Update `bob-navigation-hotkeys.md` (Today walk section + generated command table), `bob-ledger-tools.md` (`t` walker footer), `plugin-apis.md` (`todayWalk` v1, `walkMode` v8), `walks.md` (note `t` is intentionally attention-free like `n`), and `today-marks.md`. |
| `bob-cli/sase/memory/` *(via `/sase_memory_write`)* | Add [`glossary/today-walk.md`](#draft-glossary-strand); update `glossary/walker-footer.md` (five members: `s / t / w / n / b`) and `glossary/link-walk.md` ("Not the `]s` review walk, the `]t` today walk…"); record the new `decisions:today-walk-...` strand and run `sase memory init`. |

Every hand-edited fragment in `bob-plugins` must remain `≤ 1,000` lines, pass `npm run build`, `npm test`, `npm run validate`, and `npm run docs:check`, and deploy via `bob plugins sync`.

### Conformance vectors and verification suite

Conformance vectors (`TW1`–`TW16`):

**Oracle parity (`TW1`–`TW4`):** Assert `todayWalkQueueFromTasks` matches `bob plan -f json` (`today_tasks`) on `T1`–`T9`, `SP5`, and `SP13` — including a queued entry above a running entry (pure ledger order preserved, no hoist), a task linked under both an earlier queued entry and a later running entry ([first entry owns the group](#figure-first-link-ownership); `alsoRunningRange` recorded), closed/cancelled/struck/nested/mixed links excluded, and exempt `PLAN` + off-clock `#off` + Blocked `[?]` tasks included.

**Duplicate `^blockId` & stale safety (`TW5`–`TW6`):** Two `#task` lines sharing `^dup`, or one `#task` and one plain bullet sharing `^dup`, skip the target and increment `counts.unresolved`; if edited into ambiguity before landing, `resolveLine` rejects and retries once cleanly. [The duplicate-block-ID diagram](#figure-duplicate-block-id) traces how proposed queue checks catch plain-bullet duplicates and how a second landing check guards the jump before saving the walk position.

<div id="figure-duplicate-block-id">

```mermaid
---
title: "How would Today Walk handle a duplicate block ID?"
accTitle: "Proposed checks before and during a jump"
accDescr: "Check the task list and editor or metadata for duplicate IDs. Skip known duplicates. If a new conflict appears at landing, reject that attempt and retry once. Save the position after a successful landing settles."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 250
---
flowchart TD
  QUEUE["`**Proposed queue check**<br/>Tasks plus editor or metadata`"]
  DUP{{"`**Duplicate block ID?**`"}}
  SKIP["`**Skip the target**<br/>Count one unresolved link`"]
  VERIFY{{"`**Still unique at landing?**`"}}
  RETRY["`**Reject stale target**<br/>Retry once`"]
  SAVE["`**After landing settles**<br/>Save the walk position`"]
  QUEUE -.->|"Check the target note"| DUP
  DUP -.->|"Yes, even a plain bullet"| SKIP
  DUP -.->|"No, recheck the line"| VERIFY
  VERIFY -.->|"No, an edit created a duplicate"| RETRY
  VERIFY -.->|"Yes, land on the task"| SAVE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef proposed stroke-dasharray:5 3
  class QUEUE,SAVE focus
  class DUP,VERIFY decision
  class SKIP,RETRY risk
  class QUEUE,DUP,SKIP,VERIFY,RETRY,SAVE proposed
```

_The walk would skip known duplicates, retry once if an edit creates ambiguity and save its position after a successful landing settles._

</div>

**Origin, cold start & group jumps (`TW7`–`TW11`):** Cold `]t` with a running occupied Pomodoro enters the running Pomodoro's first task (without reordering `1..N`); cold `]t` with only placeholders enters `entries[0]`; `]T` skips empty placeholders and duplicate-only entries; `[T` from mid-Pomodoro lands on the **previous** occupied Pomodoro's first task; single occupied Pomodoro `]T` wraps to `1/N` with `wrapped: true`; counted `3]t`, `2]T`, `2]]`, `2]}` land once with one `<C-o>` jump.

**Daily-note Tier-2 entry (`TW12`–`TW13`):** Cursor on `- [[sase#^updates-stopwatch]]` in `## Pomodoros` opens `sase.md` at `^updates-stopwatch` (never skipping it); cursor on a duplicate link in Pomodoro 3 opens the task on `]t` and steps from Pomodoro 3 on `]T`; cursor on `- [ ] () — WRITE` enters `WRITE 1/4` on `]t` and `WRITE 4/4` on `[t`.

**Anchor-gap & isolation (`TW14`–`TW15`):** Completing, unlinking, or snoozing a landed Today task triggers zero auto-advance, leaves `]s` anchor/attention untouched, and makes the next `]]` / `]}` land on the first surviving [`afterKeys` / `afterGroupIds` neighbor](#origin-resolution-and-anchor-gap-recovery).

**Footer & preview rendering (`TW16`):** Starting or renaming an open Pomodoro (`detailsChanged` only) immediately updates `▶`, range, label, and hue in the `t` walker footer; `scripts/preview-walker-footer.cjs` renders `t` at `1100`, `700`, and `460 px` in light and dark themes with `≥ 4.5:1` text contrast, zero overflow, and clean end-first shedding.

### Draft glossary strand

Draft for `sase/memory/glossary/today-walk.md` *(to be routed through `/sase_memory_write` during implementation alongside updates to `glossary:walker-footer` and `glossary:link-walk`)*:

```markdown
---
title: Today Walk
aliases:
  - t walk
  - today bracket walk
summary: The ]t / [t bracket walk over open tasks linked under today's open Pomodoros, grouped by Pomodoro (]T / [T).
---

The `t` bracket walk over Today's planned work: open `#task` lines that have a
dedicated [[task-link]] under today's open [[pomodoro]] entries in today's daily
note (`docs/plan.md#today`, [[decisions:today-is-read-from-the-ledger]]).

`]t` / `[t` step forward and backward through task definitions in first-link
ledger order (deduplicated by `(path, blockId)`), wrapping; `]T` / `[T` jump to
the first task of the next / previous occupied open Pomodoro, cycling; and
`]]` / `[[` and `]}` / `[{` repeat them while `t` is selected in the
`[[ s t w n b ]]` status-bar indicator. A cold forward start enters the running
Pomodoro when one is open and occupied, otherwise the first planned task; from a
Task Link or open Pomodoro header inside today's daily note, `]t` dives directly
into that task or Pomodoro; and after a task leaves Today, the next step resumes
at its surviving ledger neighbour.

The walk is read-only and navigation-only: it writes nothing, carries no
selector attention dot (`bob walks` remains `s`, `w`, `b`), never auto-advances
on task edits or closes, and never moves the `]s` review cursor. [[snoozed-task]]
rows stay out until woken. Its status-bar panel is the `t` member of the
[[walker-footer]], wearing each Pomodoro's [[task-type]] hue. Not the `]s`
review walk, the `]w` off-Today lane walk, the `]n` [[link-walk]], or the `]b`
bank walk. See `docs/reference/plugins/bob-navigation-hotkeys.md`.
```
