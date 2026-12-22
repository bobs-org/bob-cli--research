# A quiet mail pill: unread on the left, rotten on the right

> **Research query.** Design `^gmail-task-indicator`: a small icon at the bottom of Obsidian that shows how many Gmail Tasks are unread or rotten. Make it intuitive, reliable, and beautiful. Critique the idea, call out justified requirement changes, and end with a recommended solution.

**Researcher:** grk. Independent swarm report. Baselines: glossary `gmail-task`, `task-freshness`, `morning-gtd-review-footer`, `walker-footer`; decisions `gmail-reply-wait-is-a-tagged-hold`, `ready-is-freshness-gated`, `review-walk-is-tiered`, `unblocked-tasks-resurface-as-ticklers`, `task-lanes-are-sticky`, `task-block-anatomy`, `today-is-read-from-the-ledger`, `mac-capture-is-a-thin-client`; `docs/gmail.md` (Save turn fields, Watch, `bob tick` hourly sync), `docs/mail-link-marks.md`, `docs/mail-close-card.md`, `docs/freshness.md`, `docs/gkeep.md` Status, `docs/reference/plugins/bob-ledger-tools.md` Keep inbox indicator; deployed `bob-ledger-tools` `mailReplyBadgeShouldShow` and `.bob-keep-inbox`. The bob-plugins checkout did not open (the workspace filesystem was under the clone reserve), so fragment names below come from those docs and from the deployed bundle, not from a fresh plugin-repo read.

Vault snapshot for sizing: 2026-12-22, `bob query` over non-`done` notes. Six open `#task` rows carry a mail link on their own line (two Ready `[ ]`, four Blocked `[?]`). One of the Blocked rows wears `#awaiting_reply`. One extra `[ ] [[mail/…]]` line is a checkbox child, so it is not a Gmail Task. Both Ready rows already have Rotten Log entries. The icon is a small-number instrument.

## Bottom line

**Build it. Put one hide-at-zero intake pill in the status bar, immediately before the Keep indicator, with two segments that already have meanings in Bob.**

The left segment counts **unread**: open Gmail Tasks whose mail wire would light the existing reply badge (`turn: yours`, and the task has not been freshness-stamped on or after that turn's calendar day). The right segment counts **rotten**: open Gmail Tasks whose review-walk tier is `rotten`, leaving out any task already counted as unread. Awaiting-reply holds, ticklers, closed rows, and Gmail's own UNREAD label stay out of both numbers.

Clicking a segment opens the oldest row in that segment and writes nothing. The pill hides when both counts are zero. It never calls Gmail, never runs `bob`, and never stamps `[fresh::]`.

Three requirement changes carry the design. Without them the icon either nags, disagrees with the row badge, or starts a network poll from the status bar.

1. **Unread is the reply-badge predicate, applied to the task's wires.** It is not Gmail's UNREAD label, and it is not every NEW Gmail Task.
2. **Rotten is the review-walk tier `rotten`.** The dashboard bucket that folds resurfaced ticklers into ROTTEN is the wrong function.
3. **The row badge and the pill share one predicate**, including a direct child wire and any linked thread that is in Bryan's court. A count that the row does not mark is a lie.

## What the task asks

`~/bob/bob.md` `^gmail-task-indicator` (created 2026-12-21, status `[*]`):

> Start showing nice little icon in the bottom of Obsidian that shows how many gmail tasks unread/rotten!

The only note under it says the goal is to see, at a glance, how many unread email tasks he has. The embedded screenshot is an Obsidian window with the status bar in frame and a circle on one existing count pill in that bar. The request is a placement cue (the bottom bar, a small counted mark), not a spec of which existing chip to copy.

## What already exists

A Gmail Task is an open or closed `#task` whose own line, or one direct link-only child bullet, links a saved mail note (`type: "[[mail]]"` or a string `gmail_thread_id`). The link is the wire. A mention in a nested note is not a wire and does not watch. One thread may wire several tasks. Filing, capture, **Task from this email**, and a hand-written line all create them (`glossary:gmail-task`, `docs/mail-close-card.md`).

Whose court the thread is in already lives on the mail note, written by save and by sync, offline after that:

- `turn: yours` when the newest counted message is theirs or a bounce.
- `turn: theirs` when Bryan wrote last.
- `turn_since` is that message's local time.

Automated and ignored messages never decide the turn. `bob tick` runs `bob gmail sync` hourly on the writer. Sync does not stamp `[fresh::]` (the filing tests assert the new row has no fresh field). Hold and lift do not stamp either.

The reply badge in Ledger Tools is the display of "they wrote, and he has not confirmed since." `mailReplyBadgeShouldShow` is true when the line is a `#task`, `turn` is `yours`, and either there is no `[fresh::]` or `turn_since`'s calendar date is after `[fresh::]`. A same-day tie counts only when `[unblocked:: today]` is on the line. The badge is display-only, metadata-cache only, and listener-free. It currently looks at the first mail wikilink on that one line, so a wire that lives only on a child bullet does not light the parent row.

Freshness is a read-time bucket. A visible non-recurring Ready task is NEW (no stamp), resurfaced (tickler), or ROTTEN (the stamp is at least its interval old). The `]s` walk order splits TICKLER from ROTTEN. The status-bar review footer shows that split, and only while `s` is the active bracket walk. The dashboard ROTTEN chip folds the two together via `freshnessBucketForState`. An overdue `#awaiting_reply` row is a tickler, with the no-reply pill, because the hold is an ordinary `[scheduled::]` date (`decisions:gmail-reply-wait-is-a-tagged-hold`, `decisions:unblocked-tasks-resurface-as-ticklers`).

The visual and behavioral template is the Keep intake item, not the review footer. `.bob-keep-inbox` sits beside the footer, does not flex (the footer shrinks first), hides each segment at zero, uses a 999px pill, tabular numbers, a 1.05em stroke icon, and a session hide. Its remote half comes from `bob gkeep status` on an attended budget. Its local half is recomputed from the Tasks cache. Mail marks already forbid a Gmail request during render.

## Is this a good idea?

Yes. The hole is specific.

Reply badges are visible only on the note already open. Gmail Tasks are filed into whatever area or project the routing label names, plus `gmail_inbox.md`, so "open the inbox" is not a complete glance. The review footer answers a different question — every due review row, of every kind — and it is on screen only while `]s` is the active walk. A fresh task can receive a reply and stay out of ROTTEN for the whole freshness interval (default seven days). That reply is exactly the thing a bottom-of-the-window mark should show when he is in some other note.

Rotten mail tasks are a weaker addition, and they are still worth a quiet second segment. They already walk in `]s`. Today's vault has two Ready mail tasks that have already been kept through a Rotten Log, which is the "I confirmed this once and then left it" case. A second segment, drawn as residue rather than news, reminds him when he is not in the review walk. If one segment has to be cut, cut rotten and keep unread. Unread is the gap. Rotten is a convenience.

A single number of all open Gmail Tasks would be a bad idea. On this vault that number mixes two Ready rows, a real awaiting-reply hold, and other Blocked rows. The awaiting hold is the system working (`decisions:gmail-reply-wait-is-a-tagged-hold`). Lighting the bar for it trains him to ignore the icon.

Counting Gmail's UNREAD label would also be a bad idea. Bob does not store that label. The status bar would have to poll Google, which breaks the mail-mark rule that render never contacts Gmail, and it would disagree with `turn` whenever he has already stamped the task or is legitimately waiting. The hourly sync lag is the existing contract. The pill reports vault facts, which update when sync writes `turn`.

## Adjustments to the request

These are changes to the literal wording. Each one is required for the icon to stay truthful.

| # | Literal reading | Adjustment | Why |
| --- | --- | --- | --- |
| 1 | "Unread" might mean Gmail UNREAD, or every NEW mail task | Unread means the reply-badge predicate on the task | The badge is already "ball in his court, not confirmed since." A NEW task whose turn is `theirs` (he filed his own sent thread) belongs in `]s` NEW with everything else |
| 2 | "Rotten" might mean the dashboard ROTTEN chip | Rotten means walk tier `rotten` only | That chip includes resurfaced ticklers. An overdue "no reply" hold would then look like a stale task |
| 3 | One combined count | Two segments; a task in both counts only as unread | News and residue are different actions. One headline number hides which click he wants |
| 4 | Show the icon as a permanent fixture | Hide the whole item at zero, and hide each segment at zero | Keep already works this way. A permanent `✉ 0` adds chrome to a crowded bar |
| 5 | The badge stays line-local | The badge and the pill share one task-level predicate | Otherwise the number can include a child wire the row does not mark |
| 6 | A click might sync, stamp, or open Gmail | A click only opens the task line | Stamping on click would clear the count before he has read. Sync writes the vault. Opening Gmail is already `⌘↵` |
| 7 | "Gmail tasks" might include any checkbox that links mail | Count `#task` wires only, open statuses `[ ]` `[*]` `[/]` `[?]` | The EcoGPT child `[ ] [[mail/…]]` is a checklist under a task. Closed and cancelled rows stay out. Dataview's `!completed` still listed a `[-]` row |

Inherited limit, kept on purpose: freshness and the badge compare calendar dates. A reply later on the same day he already stamped stays quiet until `turn_since` moves to a later date, unless the row also has `[unblocked:: today]`. The pill uses that same rule so it cannot outrun the badge.

## Rejected alternatives

- **A new `]g` walk or a `g` family in `[[ s t w n b ]]`.** The walker footer is one slot for the active bracket family. Mail attention is not a walk family. At the current size (a handful of rows) "open the oldest" is the whole walk.
- **A status-bar popover listing every subject.** Tooltips already carry who, age, and subject for the first few rows. A custom popover fights the footer and is a second product. Revisit only if a segment is routinely past about eight.
- **`bob gmail status` on the hot path.** Worth a later script command if something outside Obsidian needs the same counts. The pill must not spawn `bob`. The Tasks cache plus the metadata cache are enough, which is how the inbox half of Keep and all mail marks already work.
- **A Mac menu-bar twin.** Bob Mac Capture is a thin client of `bob` (`decisions:mac-capture-is-a-thin-client`). The request names the bottom of Obsidian. A menu-bar badge waits until a `bob` command owns the count.
- **Painting sync-staleness or sign-in failure on this pill.** Keep does that because its count is a remote observation. This count is a vault fact. Doctor already warns when the last successful sync is older than two hours. A dashed envelope would make a correct local number look broken.
- **Reusing gold, red, or the review footer's NEW treatment.** Gold is Keep. Red is the NEW review tier. This pill is mail.

## Recommended solution

### Classification

One open Gmail Task contributes to at most one segment. "Any wire" is inside the second question: one wire in his court is enough to take the unread branch.

![Which Gmail Tasks light the status-bar pill?](gmail_task_indicator_classification.png)

*An open Gmail Task lights the unread segment when any wire is in his court and still unconfirmed since that turn. Otherwise only a review-walk rotten tier lights the wilted segment. Awaiting holds, ticklers, and closed rows stay off the pill.*

Rendered with `@mermaid-js/mermaid-cli@12.0.0`: 527.9×736 px, fit 100%.

```mermaid
---
title: "Which Gmail Tasks light the status-bar pill?"
accTitle: "Gmail task indicator classification"
accDescr: "An open Gmail Task with any wire in his court and unconfirmed since that turn counts as unread. Otherwise a review-walk rotten tier counts as rotten. Awaiting holds, ticklers, and closed rows stay hidden."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 240
---
flowchart TD
  Q1{{"`**Open Gmail Task?**`"}}
  Q2{{"`**Any wire in his court?**`"}}
  Q3{{"`**Walk tier rotten?**`"}}
  UNREAD["`**Unread segment**<br/>Waiting on him`"]
  ROTTEN["`**Rotten segment**<br/>Confirmed, now stale`"]
  HIDDEN["`**No segment**<br/>Pill ignores the row`"]
  Q1 -->|No| HIDDEN
  Q1 -->|Yes| Q2
  Q2 -->|Yes| UNREAD
  Q2 -->|No| Q3
  Q3 -->|Yes| ROTTEN
  Q3 -->|No| HIDDEN
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class Q1,Q2,Q3 decision
  class UNREAD focus
  class ROTTEN outcome
  class HIDDEN muted
```

**Open Gmail Task.** Quote-aware `#task` line, status in `[ ]`, `[*]`, `[/]`, `[?]`. A mail note is linked on that line or by a direct link-only child bullet. Resolve like the close guard: note identity from the wikilink, then frontmatter `type: [[mail]]` or a string `gmail_thread_id`. Embeds, struck links, inline code, fenced code, deeper descendants, and plain mentions do not qualify. The folder-prefix anatomy helper is narrower (it misses a basename link); the pill follows the watch and close-guard identity.

**Unread.** Any resolved wire has `turn: yours` and `mailReplyBadgeShouldShow(taskLine, thatWire, today)` is true. Missing `turn`, `turn: theirs`, and a stamp on or after `turn_since`'s calendar day (without the unblocked same-day tie) leave the wire quiet. Several wires still count as one task. The tooltip names the oldest unread wire.

**Rotten.** `freshnessEvaluate(row).tier === "rotten"`. Use the tier, not `freshnessBucketForState`. Resurfaced ticklers, PRE/POST, NEW, PROJECTS, PENDING, NEXT, and RECURRING stay out. A blocked row is rotten only when the evaluator already says so, which keeps the pill and `]s` on the same row.

**Sort.** Unread: oldest `turn_since` first, missing stamps last, then path, then line. Rotten: the review-walk rotten order (interval ascending, due date ascending, created descending, path, line), so the first click is the first rotten mail row `]s` would reach.

### What he sees

The item is `bob-gmail-tasks`, a sibling inserted immediately before `bob-keep-inbox`. It does not flex. The review footer keeps `margin-right: auto` and still shrinks first. Interface font, 12px, tabular numbers. Desktop only, same as Keep and the walker footer.

```text
review footer ………………  ( ✉ 2 ) › ( 🥀 1 )   ( 💡 3 ) › ( 📥 1 )    [[ s t w n b ]]
                         unread    rotten      keep bulb   keep inbox

only news:               ( ✉ 2 )
only residue:            ( 🥀 1 )
both zero:               item removed from the bar
```

The unread segment is a 999px pill: 1px stroke envelope, 1.05em, count in weight 600. Wash is `--color-blue` at about 14 percent, edge at about 28 percent, ink via the same oklch cap Keep uses for yellow (`min(c, 0.16)`). Blue is free: Keep owns gold, NEW owns red, the rotten tier owns orange.

The rotten segment reuses the wilted-stem glyph already defined as `--bob-anatomy-glyph-rotten`, in the rotten tier's orange (`--color-orange`), at a lower wash than the unread pill so it reads as residue. A chevron between the segments appears only when both are visible, matching Keep's connector, in `--text-faint`.

Hover and focus use `--background-modifier-hover`. Focus-visible is a 2px `--interactive-accent` ring with offset 2, radius `--radius-s`. Forced colors follow the Keep pill (Highlight / HighlightText). A count change fades in over 240ms. There is no pulse: Keep pulses only for a user-started network check, and this pill never checks. `prefers-reduced-motion` drops the fade.

The item's accessible name is a sentence, for example "2 email tasks waiting on you, 1 rotten." Each segment button has its own name. The tooltip lists at most three unread rows (`↩ Kelly · 9d — (no subject)`) and three rotten rows (`job.md · 3d overdue`), then "+N more". A row that is unread and also rotten says "also rotten" on the unread line. No `title` attribute; the badge's `aria-label` plus `data-tooltip-position=top` pattern is the one to copy.

### What a click does

- Unread click opens the oldest unread task at its line, in the existing "open this note at this line" path the Keep inbox already uses. A missing note shows a Notice and creates nothing.
- Rotten click opens the first rotten mail task in walk order, the same way.
- The click leaves the vault unchanged. It does not stamp freshness, does not change a lane (`decisions:task-lanes-are-sticky`), does not write a today mark (`decisions:today-is-read-from-the-ledger`), does not advance `]s`, and does not open Gmail.
- Right-click: **Open oldest unread**, **Open oldest rotten**, **Hide until restart**. No Sync item.
- Palette: **Toggle Gmail task indicator**, session-only, default on, same life cycle as **Toggle Keep inbox indicator**.

### How it stays current

Recompute when the Tasks cache updates, when a mail note's metadata cache changes, at local midnight, and when the app becomes visible again. Debounce to one turn. Do not recompute on cursor or selection. Until the Tasks cache is ready, keep the item hidden rather than flashing a zero. A thrown resolver or a missing frontmatter contributes nothing and raises no Notice, same as the badge's "truthful or neutral" rule.

The companion badge change is display-only and small: `mailReplyBadgeShouldShow` grows from "first mail link on this line" to "any wire of this task," using the child-hop resolver the open hint already has. The pill and the badge then cannot disagree. That is part of this feature, not a follow-up, because a disagreed count fails the reliability bar.

### Where the code lives

Ledger Tools, not Bob Mail. Mail marks, freshness evaluation, the Tasks-cache subscription, and the Keep status item already live there. Bob Mail keeps link, open, refresh, and send.

- Pure model beside `src/142i-mail-link-marks.js`, called by both the badge and the pill.
- DOM beside the Keep indicator renderer. Listener-free builders. The hidden-at-zero class copies `.bob-keep-inbox-hidden` so a hidden item takes no space.
- CSS beside `.bob-keep-inbox` in the ledger stylesheet.
- Conformance vectors in the same style as the mail-mark vectors: child wire counts, second wire counts, same-day stamp clears, unblocked same-day tie keeps, `#awaiting_reply` with tier tickler is absent, tier rotten is present, a task that is both is unread only, closed and cancelled are absent, a non-`#task` mail checkbox is absent.
- Docs: a section in `docs/reference/plugins/bob-ledger-tools.md` next to Keep inbox indicator, plus a short "See the count in Obsidian" note on `docs/gmail.md` or `docs/guides/link-emails-to-tasks.md`. No new CLI, so no command-catalog change and no contract break for the release train.

Editor-performance inventory: this is a status-bar listener on metadata and cache events, not a decoration on document, viewport, or selection. Say so when the inventory is next refreshed.

## Verification

The vectors above are the proof. In the app, after that, check four things and stop:

1. A filed incoming task with no `[fresh::]` shows `✉ 1`. Alt+F on its turn day clears the segment. A later calendar day's reply brings it back. A same-day reply after the stamp stays clear.
2. An `#awaiting_reply` row, including one whose nudge is due, leaves the pill unchanged.
3. A Ready Gmail Task the walk lists under ROTTEN shows the wilted segment, and the first click lands on that same row. Stamping it clears the segment when the evaluator leaves the tier.
4. With both counts at zero the item is absent, the Keep pill does not shift into a hole, and the review footer still shrinks first. Hide-until-restart survives until the next Obsidian launch. Reduced motion and forced colors match Keep.

## Decisions that govern this

- `decisions:gmail-reply-wait-is-a-tagged-hold` — an awaiting row is a scheduled hold. The pill does not treat it as unread or rotten.
- `decisions:ready-is-freshness-gated` — NEW and ROTTEN are read-time review states. The pill stores nothing on the task.
- `decisions:review-walk-is-tiered` — TICKLER and ROTTEN are different tiers. The pill uses the rotten tier.
- `decisions:unblocked-tasks-resurface-as-ticklers` — a Ready lift writes `[unblocked::]`, which the badge's same-day tie already understands. The pill does not invent a second resurfacing mark.
- `decisions:task-lanes-are-sticky` — navigation from the pill does not change Next, Pending, or Ready.
- `decisions:task-block-anatomy` — a wire is a direct link-only child, not a note bullet and not a nested checklist.
- `decisions:today-is-read-from-the-ledger` — the pill does not write a today field.
- `decisions:mac-capture-is-a-thin-client` — a future menu-bar copy would render a `bob` result. This version stays in Obsidian and does not add that command.
