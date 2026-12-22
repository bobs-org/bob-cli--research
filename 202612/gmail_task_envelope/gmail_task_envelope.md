# Gmail Task Envelope: Consolidated Design for `^gmail-task-indicator`

> **Research query:** What is the best way to implement the `^gmail-task-indicator`
> task in `~/bob/bob.md` so that the feature is intuitive, reliable, and beautiful? Is
> the plan a good idea in general, or would a different approach be better: critique it,
> clearly call out any justified adjustments to the requirements, and end with a
> recommended solution.

![Infographic of the proposed Obsidian status-bar indicator for Gmail tasks: a red envelope pill counts new or replied tasks, a dashed orange wilted-flower pill counts tasks due again, clicking jumps to a task and clicking again cycles, Alt+F confirms, and the count comes from local vault data and hides at zero](gmail_task_envelope_infographic.png)

## Bottom line

**Verdict: BUILD.** Ship a small, hide-at-zero, two-segment envelope pill in Obsidian's
desktop status bar, between the review footer and the Keep indicator, implemented
entirely in `bob-ledger-tools` from data already in memory. **Zero bob-cli changes, zero
Gmail calls, zero polling in v1.** All four researchers independently reached this
verdict, and [the gap is real and specific](#why-it-is-worth-building).

- **What it counts.** The red segment counts
  [unread](#unread-means-new-or-replied) tasks: never confirmed, or a counted reply since
  your stamp. The orange segment counts tasks
  [due again](#due-again-includes-resurfaced-ticklers): resurfaced or rotten. A task in
  both counts once, as unread, and the segments are never summed.
- **What a click does.** It [jumps to the counted task](#clicks-jump-and-cycle), and a
  repeat click cycles. Nothing is written.
- **What changes from the request.** Seven [adjusted requirements](#adjusted-requirements)
  are what make the icon truthful.
- **What v1 leaves out.** A reply that lands later the same day you confirmed a Next/WIP
  email task [stays dark](#same-day-replies-and-the-lane-blind-spot), as it does on the
  row badge today. Ship at parity, document the limit, and put the bob-cli sync change before
  Bryan as a fast-follow decision if human replies get missed in practice.

The full spec for the planner is the [recommended solution](#recommended-solution).

## Why it is worth building

Names such as `cld` and `gem` refer to the four source reports listed under
[how this report was made](#how-this-report-was-made). Three gaps exist today:

1. **Routing labels empty `gmail_inbox.md` by design**, so the Keep `📥` tray almost
   never sees a real email task (gem verified: the recruiter email that motivated this
   task was filed straight into `job.md` 65 seconds before the screenshot, lighting
   nothing).
2. **The review footer is modal** — it shows only while `s` is the active bracket
   walk, and even there a new email task hides inside an undifferentiated `NEW 2`.
3. **A reply on an already-confirmed task is invisible** anywhere but the open note's
   own `↩` badge, for up to the whole freshness interval (Bryan's Ready interval is 3
   days).

The count is small and bursty — cld's six-week vault replay found the recommended rule
lit in only ~11% of two-hour samples, usually at 1; gem's live census found 6 open
Gmail Tasks of which 0–3 would ever show. That is the right shape for a
presence-signal pill that vanishes at zero and shines exactly when email needs
attention. A naive version (always visible, every open Gmail Task, or Gmail's remote
`UNREAD` label) would be permanent noise; the
[adjustments below](#adjusted-requirements) are what make the icon truthful.

## Adjusted requirements

Each departure from the literal request is called out explicitly:

| # | Literal request | Adjustment | Why |
| --- | --- | --- | --- |
| A1 | "unread" | Means **never confirmed, or a counted reply since your stamp** — Bob truth, not Gmail's flag. User-facing copy says "new", "replied", "due again" — never "unread" | Reading on a phone or in Obsidian decides nothing; Bob records decisions (cdx), and Gmail's label is wrong in both directions (gem) |
| A2 | "unread/rotten" as one number | **Two segments, never summed**; a task in both counts once, as unread | News and residue demand different actions: read/triage vs. decide again |
| A3 | "rotten" | Means the **resurfaced + rotten bucket fold**, including overdue no-reply nudges and scheduled returns | Matches the dashboard fold and recovers the email-actionable tickler cases ([due again](#due-again-includes-resurfaced-ticklers)) |
| A4 | icon, implicitly always there | **Hidden at a verified zero**, hidden while caches are cold | The bar is saturated (screenshot); Keep already behaves this way; an idle `✉ 0` is chrome |
| A5 | *(unspecified)* | **Click navigates to the counted task; repeat cycles; nothing is written** | A count you cannot act on is a nag (cld A6); writes from the bar would clear before reading |
| A6 | *(unspecified)* | **The row badge grows to task-level wires** (direct link-only child bullets, any wire) in the same release | Today the badge reads only the first mail link on the line; a pill that counts a child wire the row does not mark is a lie (grk §A5; `sase.md:581` is live proof) |
| A7 | *(unspecified)* | Blocked/held tasks stay dark unless the row itself shows reply news | A deliberate wait is the system working (`gmail-reply-wait-is-a-tagged-hold`); one such task would have lit a naive pill ~15 days (cld) |

## What all four reports agreed on

Adopt these without further debate:

- **Home:** `bob-ledger-tools`, mounted from `setupStatusBarItems()` between the
  review footer and the Keep inbox item. It already owns the freshness memo, the mail
  link marks, the Tasks-cache subscription, and both neighboring status items.
  `bob-mail` would land right of the walk selector and would need a cross-plugin API.
- **Local truth only:** count from `freshnessEnsureMemo()` + `metadataCache` (mail
  frontmatter, `listItems`/`links`). Never poll Gmail, never spawn `bob`, never read
  disk on the paint path. `bob tick` already syncs Gmail hourly on the writer; the
  pill reports vault facts that sync maintains.
- **Never Gmail's `UNREAD` label.** Bob does not fetch or store it; Bryan reads mail
  on his phone before labelling, so the flag is already cleared before filing; and
  reading a saved note never clears it. All four reports rejected it independently.
- **Hidden at zero**, hidden until caches are warm (never flash a wrong number), no
  partial totals — unavailable is a dash/absence, never a lie.
- **Click navigates, never writes.** No stamp, no lane change, no walk advance, no
  Gmail open (that stays `⌘↵` on the row), no vault mutation of any kind.
- **One task, one count.** A task wired to several threads counts once; two tasks on
  one thread count twice; never sum the two segments into one number; never sum with
  the Keep inbox count.
- **Desktop only**, matching the walker footer and Keep (Obsidian custom status items
  are desktop-only anyway).

## What the envelope counts

The reports disagreed on the points in this section and
[the next](#how-it-looks-and-responds). Each one is resolved here.

### Unread means new or replied

The reports split: cdx counted review buckets NEW+ROTTEN; cld counted Ready-NEW plus
the reply badge; grk counted only the reply-badge predicate; gem counted
new/replied/no-reply reasons. The merged rule keeps every surface in agreement:

> **Unread** = an open Gmail Task that **(a)** has never been confirmed — its
> evaluated review state is `new` (no `[fresh::]` stamp) — **or (b)** would light the
> existing reply badge on any of its wires: `turn: yours` and no stamp, or
> `turn_since` after the stamp's calendar day, or the same-day `[unblocked:: today]`
> tie (`mailReplyBadgeShouldShow`, verified at `142i-mail-link-marks.js:90`).

Rationale: (a) covers the motivating case — a freshly filed thread, including
automated alerts and self-started threads, needs exactly one triage and clears on the
first Alt+F (3 of 4 reports counted all NEW; grk's turn-only rule would hide a filed
sent-thread task that `]s` still calls NEW). (b) is Bob's established "ball in his
court, not confirmed since" test, so the pill can never contradict the row badge.

Opening or reading anything clears nothing — Bob records decisions, not reads (cdx's
point; keep the word "unread" out of user-facing copy, see
[adjustment A1](#adjusted-requirements)).

### Due again includes resurfaced ticklers

grk excluded ticklers ("the system working"); cdx, cld, and gem all counted them.
Include them: an overdue `#awaiting_reply` nudge (follow-up due, nobody answered) and
a scheduled email deferral coming due are precisely email work due today, and the
modal footer that would otherwise show them is the gap this pill exists to cover. The
dashboard precedent agrees — ROTTEN chips already fold TICKLER into ROTTEN
(`review-walk-is-tiered`), and cdx's 17-task fixture showed the bucket rule recovering
a same-day unblock and a scheduled nudge that a strict rotten-tier rule dropped.

> **Due again** = an open Gmail Task whose evaluated review state is `resurfaced` or
> `rotten` (the dashboard bucket fold, per-row from the memo — not the
> `freshnessReviewModel` visible queue, which filters to resurfaced|rotten and loses
> NEW; verified at `230-plugin-freshness-api.js:662`), and that is not already
> unread. A task in both buckets counts once, as unread.

A reply-driven resurfacing lands in **unread** via the same-day tie rule; a
schedule-driven one lands in **due again**. That split also covers
[replies that arrive in the evening](#same-day-replies-and-the-lane-blind-spot).

### Blocked rows stay dark without reply news

cld excluded Blocked always; gem and grk included newer-reply cases. Resolution:
blocked `[?]` rows never enter the due segment (the evaluator gives them no bucket),
and they enter unread only when the badge predicate itself fires on the row — a
strictly-newer counted reply, or unstamped with `turn: yours`. That is exactly what
the row already displays (the badge shows on any open `#task` line; the `[?]` hold
tooltip adds "Also: ⟨who⟩ replied", AP1), so pill-row parity holds, and a deliberate
`#awaiting_reply` hold or a long dependency wait stays quiet
(`gmail-reply-wait-is-a-tagged-hold`). Alt+F stamps `[?]` rows, so each such entry
has a one-keystroke clear.

### How a task is classified

![Which Gmail Tasks light the envelope, and where?](gmail_task_envelope_classification.png)

*An open Gmail Task counts as unread when it has never been confirmed or a counted
reply is newer than its stamp on any wire; otherwise it counts as due again only when
its evaluated review state is resurfaced or rotten; fresh, lane-walked, future-held,
and quiet blocked tasks leave the pill dark (hidden entirely at zero). Rendered with
`@mermaid-js/mermaid-cli@12.0.0`: 681.4 × 786 px, fit 95.8%.*

```mermaid
---
title: "Which Gmail Tasks light the envelope, and where?"
accTitle: "Gmail task envelope classification"
accDescr: "An open Gmail Task counts as unread when it was never confirmed or a reply is newer than its stamp; otherwise it counts as due again only when its review bucket is resurfaced or rotten; everything else leaves the pill dark."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 250
---
flowchart TD
  Q1{{"`**Open Gmail Task?**`"}}
  Q2{{"`**New, or unseen reply?**`"}}
  Q3{{"`**Resurfaced or rotten?**`"}}
  UNREAD["`**Unread segment**<br/>Red envelope: never confirmed,<br/>or a reply since the stamp`"]
  DUE["`**Due-again segment**<br/>Orange wilt: stale, or a hold<br/>or deferral came due`"]
  DARK["`**No segment**<br/>Fresh, lane-walked,<br/>held, or blocked quiet`"]
  Q1 -->|No| DARK
  Q1 ==>|Yes| Q2
  Q2 -->|Yes| UNREAD
  Q2 -->|No| Q3
  Q3 -->|Yes| DUE
  Q3 -->|No| DARK
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class Q1,Q2,Q3 decision
  class UNREAD risk
  class DUE decision
  class DARK muted
```

### Same-day replies and the lane blind spot

The split between unread and due again papers over cld's midnight gap: an evening reply
whose `↩` badge dies at midnight (badge requires `unblocked === today`; verified) is
still `resurfaced` the next morning, so the pill keeps showing it in the due segment.

cld also found the one true reliability hole: `[fresh::]` is date-only, and sync
deliberately skips Next/WIP rows when a counted reply arrives ("Lane rows never
resurface here; their walk covers them" — verified in `hold.rs` `apply_lift`; test
`h11_unheld_next_stays`). So a reply arriving later the same day you confirmed a
Next/WIP email task is never flagged as a reply — the badge and this pill stay dark
until the lane's next daily review (interval 1, so at most one morning late) or a
later-day reply. cld proposed letting sync write `[unblocked:: today]` on unheld
Next/WIP rows in that case. [The same-day reply diagram](#figure-same-day-replies)
follows both paths overnight: the proposed envelope keeps a resurfaced task visible
after midnight, while an unheld Next or WIP task relies on its daily review.

<div id="figure-same-day-replies">

```mermaid
---
title: "What happens overnight to a same-day reply?"
accTitle: "Two replies after confirmation on the same day"
accDescr: "With today's unblock marker the proposed envelope shows news, then due again after midnight. An unheld Next or work-in-progress task gets no such marker, so the daily lane review covers it."
config:
  flowchart:
    rankSpacing: 32
    nodeSpacing: 32
    wrappingWidth: 260
---
flowchart TD
  MAIL["`**Counted reply**<br/>After confirmation the same day`"]
  TIE["`**Resurfaced task**<br/>Marked unblocked today`"]
  LANE["`**Next or work in progress**<br/>Sync skips the marker`"]
  NEWS["`**Reply badge visible**<br/>Proposed envelope shows news`"]
  DARK["`**No reply badge**<br/>Proposed envelope stays dark`"]
  DUE["`**Due again**<br/>Badge clears, task remains`"]
  WALK["`**Daily lane review**<br/>Covers the task`"]
  MAIL -->|"Reply with marker"| TIE
  MAIL -->|"Unheld lane task"| LANE
  TIE -.->|"That evening"| NEWS
  LANE -.->|"That day"| DARK
  NEWS -.->|"After midnight"| DUE
  DARK -.->|"Next review"| WALK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class MAIL,TIE,LANE focus
  class NEWS,DUE outcome
  class DARK,WALK muted
  class NEWS,DARK,DUE proposed
```

_After midnight, the proposed envelope keeps a marked task visible as due again, while unmarked lane tasks rely on daily review._

</div>

**Defer the bob-cli reply-marker change; it is not in v1, but it is a real finding to
keep.** It is a bob-cli product change that narrows
`unblocked-tasks-resurface-as-ticklers` and extends
`gmail-reply-wait-is-a-tagged-hold`, needing a new decision record and Bryan's
sign-off; cld's own evidence softens the urgency (11 of the 12 missed replies were,
by subject, automated machine alerts); and pill-badge parity holds either way — the
pill never lies, it shares the badge's known, documented blind spot (ML4). Ship v1 at
parity, state the limit in the docs, and put the sync change before Bryan as a
fast-follow decision if human replies get missed in practice.

## How it looks and responds

### Color follows the review tiers

Bob's tier grammar wins: red news, orange residue. cld and grk argued blue ("unread
mail" convention); cdx and gem argued the footer's tier hues. I verified the footer
styles: **blue is not free** — `--color-blue` is the TICKLER *and* READY tier hue in this
exact strip of the bar (styles.css `[data-review-tier]` rules), so a blue envelope would
claim the "returned/backlog" hue for news and invert Bob's color grammar. Use the hues
the tiers already taught:

- **Unread segment:** `--color-red` (the NEW tier hue — these rows *are* NEW-tier or
  reply news), as a washed Keep-style capsule, not a solid alarm: ~15% oklch wash,
  ~30% border, ink via the verified Keep formula
  `oklch(from var(--color-red) var(--ink-l) min(c, 0.16) h)` with `--ink-l` 0.50
  light / 0.78 dark (cld's contrast lesson: 0.52 only reaches 4.3:1; 0.50 clears
  4.5:1).
- **Due-again segment:** `--color-orange` (the ROTTEN tier hue, which the dashboard
  fold already uses for the same bucket), at a visibly quieter wash so it reads as
  residue, with a dashed or hollow treatment so hue is never the only carrier.

### Clicks jump and cycle

There is no picker modal. gem's keyboard picker modal for 2+ items is rejected for v1
(grk and cld concur it is a second product): counts are usually 0–3, and the tooltip
already lists the rows.

Click behavior: **unread segment → oldest unread** (oldest `turn_since` first,
unstamped NEW by created date, then path/line); **due segment → first due in `]s`
walk order**, so the click lands where the walk would. A repeat click cycles to the
next row (cld). Revalidate the target against a fresh snapshot before every jump; if
the task moved or changed, refresh and Notice "Gmail tasks changed — try again",
never jump somewhere else silently (cdx). Reuse the existing open-note-at-line path
the Keep inbox uses; a missing note shows a Notice and creates nothing.
[The click-revalidation diagram](#figure-click-revalidation) traces how every click,
including a repeat click, meets the same proposed check, and where a changed task or
missing note ends in a warning.

<div id="figure-click-revalidation">

```mermaid
---
title: "How would a click find the right Gmail task?"
accTitle: "Proposed navigation and recovery on a changed task"
accDescr: "The segment and whether the click is repeated select the target. Every jump rechecks the row. A changed task or missing note leads to a notice."
config:
  flowchart:
    rankSpacing: 30
    nodeSpacing: 22
    wrappingWidth: 230
---
flowchart TD
  NEWS["`**New or replied**<br/>Oldest first`"]
  DUE["`**Due again**<br/>First in review order`"]
  NEXT["`**Repeat click**<br/>Next task in segment`"]
  CHECK{{"`**What does rechecking show?**`"}}
  RETRY["`**Refresh and notify**<br/>Ask to try again`"]
  OPEN["`**Open note at row**<br/>Leave task unchanged`"]
  MISS["`**Show notice**<br/>Create nothing`"]
  NEWS -.->|"First click"| CHECK
  DUE -.->|"First click"| CHECK
  NEXT -.->|"Either segment"| CHECK
  CHECK -.->|"Moved or changed"| RETRY
  CHECK -.->|"Unchanged"| OPEN
  CHECK -.->|"Note missing"| MISS
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class NEWS,DUE,NEXT,OPEN focus
  class CHECK decision
  class RETRY,MISS risk
  class NEWS,DUE,NEXT,CHECK,RETRY,OPEN,MISS proposed
```

_The proposed indicator opens only an unchanged target and warns if the task moved, changed, or lost its note._

</div>

### Right-click and commands stay minimal

There are no sync items. gem's `Sync Gmail now` / `Preview sync` / `doctor` context menu
is rejected for v1 (3-to-1): the pill is a vault-fact display, sync is `bob tick`'s job,
and Keep-style spawn/backoff machinery is exactly what this design avoids.

- **Right-click:** **Open oldest unread**, **Open first due**, **Hide until restart**.
- **Palette:** **Go to next Gmail task to review** (works while hidden; calm Notice at
  zero) and **Toggle Gmail task indicator** (session-only, default on, same lifecycle as
  the Keep toggle).
- **Config:** no new config key in v1.

## Recommended solution

This is the spec for the planner. It builds on
[what the envelope counts](#what-the-envelope-counts) and
[how it looks and responds](#how-it-looks-and-responds).

### Placement and layout

**One status-bar item, `bob-gmail-tasks`, in `bob-ledger-tools`,** inserted
immediately before the Keep inbox item. Non-flexing; the review footer keeps
`margin-right: auto` and still sheds first. Interface font, 12px, tabular numerals,
Keep-pill geometry (999px capsule, 1px border, 1.05em stroke icon via `setIcon`,
0.3em gaps, 600-weight count).

```text
[ review footer … ]   (✉ 2)›(🥀 1)   (💡 3)›(📥 4)   [🤖 …]   [[ s t w n b ]]
                      unread  due     Keep intake duo
only news:            (✉ 2)
only residue:         (🥀 1)
both zero:            item absent; the gap closes
```

### Appearance and accessibility

- **Icons:** Lucide `mail` envelope for unread (`mail-unread`'s dot variant if
  available in the app's Lucide set); the existing wilted-stem glyph
  (`--bob-anatomy-glyph-rotten`, verified in styles.css, the 🥀 family) for due.
  Shape + fill treatment carry meaning without color; a faint `›` connector appears
  only when both segments show, matching Keep.
- **States:** unread-only; due-only (quieter, dashed/hollow); both (two segments,
  never summed); zero (absent, `display:none` like `.bob-keep-inbox-hidden`); not
  ready (absent — never a guessed number; a dash only for a mid-session failure with
  a "count unavailable" accessible description).
- **Tooltip / accessible name:** one sentence name ("2 email tasks waiting on you, 1
  due again"), then up to 3 rows per segment — `↩ Kelly · 9d — job` /
  `🥀 EcoGPT · returned today — job_email_recruiters` — then `+N more`. Correct
  singulars, zero categories omitted, no sender/subject beyond the mail note's `who`,
  no `title` attribute, `data-tooltip-position=top`, refreshed on `mouseenter`.
- **Motion & a11y:** 240ms count fade only; no pulse ever (nothing here is a network
  check); `prefers-reduced-motion` drops the fade; forced-colors uses the Keep
  Highlight/HighlightText pattern; focus-visible is the 2px accent ring; the whole
  item and each segment are real buttons answering click/Enter/Space; ≥4.5:1 ink.

### Which links wire a task

The row badge grows to task-level wires in the same release as the pill
([adjustment A6](#adjusted-requirements)). Today the badge reads only the first mail link
on the line. With the change, the badge and the pill apply the same reply test to any
wire on the task, including direct link-only child bullets.

Wire detection has exact parity with the close-guard/glossary identity — open
`#task` (statuses `[ ]` `[*]` `[/]` `[?]`), a non-embedded wikilink on the row or
one direct link-only plain child bullet resolving to `type: "[[mail]]"` or string
`gmail_thread_id`; checkbox children, nested bullets, prose mentions, inline code,
embeds, and struck links never wire; unresolved/ambiguous links contribute nothing
once indexing completes. [The reply-link diagram](#figure-reply-links) shows the row badge
and envelope sharing one proposed reply test across every eligible link on the row and
its direct link-only children.

<div id="figure-reply-links">

```mermaid
---
title: "Which mail links can trigger a reply badge?"
accTitle: "Current and proposed links checked for replies"
accDescr: "Today the badge checks just the first mail link on a task row. The proposal checks eligible links on the row and on a direct link-only child bullet. A qualifying reply on any such link lights both the badge and the envelope."
config:
  flowchart:
    rankSpacing: 26
    nodeSpacing: 18
    wrappingWidth: 235
---
flowchart TB
  subgraph PLAN["Proposed for open tasks"]
    direction TB
    ALL["`**Task row**<br/>All eligible links`"]
    CHILD["`**Direct child**<br/>Plain link-only bullet`"]
    NOTE["`**Mail note**<br/>One clear match`"]
    ANY["`**Reply test**<br/>Check every linked thread`"]
    MARK["`**Row badge**<br/>Marks the reply`"]
    COUNT["`**Envelope**<br/>Counts the task once`"]
    ALL -.->|"Resolves to"| NOTE
    CHILD -.->|"Resolves to"| NOTE
    NOTE -.-> ANY
    ANY -.->|"If any qualifies"| MARK
    ANY -.->|"If any qualifies"| COUNT
  end
  subgraph TODAY["Today"]
    direction TB
    ROW["`**Task row**<br/>First mail link only`"]
    TEST["`**Reply test**<br/>Check that thread`"]
    BADGE["`**Row badge**<br/>Marks the reply`"]
    ROW --> TEST
    TEST -->|"If it qualifies"| BADGE
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class ROW,TEST,BADGE muted
  class ALL,CHILD,NOTE,ANY focus
  class MARK,COUNT outcome
  class ALL,CHILD,NOTE,ANY,MARK,COUNT proposed
  style TODAY fill:none,stroke:#6B7280
  style PLAN fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```

_The proposed badge and envelope both flag a qualifying reply from either the task row or a direct link-only child._

</div>

Extract the pure membership helpers shared with the mail-close model per the repo's twin
convention and run both against `tests/fixtures/mail_close/vectors.json` (cdx).

### When the count updates

Recompute on:

- Tasks-cache update;
- `metadataCache` changes filtered to mail notes (replies change the mail note without
  touching the task file — gem's key trigger);
- local-midnight rollover;
- visibility regain.

Debounce ~150ms to one trailing run; cursor/selection changes never recompute; drop
out-of-order results; publish count + first-target from one snapshot atomically
(cdx); dispose everything on unload.

### Code and docs

- **Code shape:** pure model fragment + listener-free DOM renderer + lifecycle mixin
  beside the Keep fragments (`292`–`295`), CSS beside `.bob-keep-inbox`, fragments
  registered in `fragments.json`, conformance tests in a
  `scripts/test-ledger-tools-gmail-indicator.cjs` beside the keep/freshness tests.
- **Docs:** a section in the bob-ledger-tools reference beside "Keep inbox indicator",
  plus a "See the count in Obsidian" pointer from `docs/gmail.md`.
- **Contract:** no new CLI, no release-train contract change.

## How to verify it

### Test vectors to pin

These are merged from gem's GI set, cld's table, and cdx's regressions, adjusted to the
merged semantics:

| Case | Expected |
| --- | --- |
| Unstamped new (any turn, incl. automated) | unread |
| Reply newer than stamp | unread, not also due |
| Same-day tie with `[unblocked:: today]` | unread |
| Same-day reply after stamp, no marker | dark (ML4 parity, documented limit) |
| Evening-reply tie next morning | due (resurfaced) |
| Overdue `#awaiting_reply` Ready nudge | due |
| Future `#awaiting_reply` `[?]` | dark |
| Scheduled deferral due today | due |
| Aged past interval | due |
| Blocked `[?]` with strictly-newer reply | unread |
| Blocked quiet | dark |
| Next/WIP daily lane review due, no reply | dark |
| Child-wire task | counts |
| Checkbox-req child | does not count |
| Two wires | one task |
| Two tasks on one thread | two |
| Closed/cancelled/`_conflicts/` | dark |
| Cold cache | item absent, no flash |

Two more rules hold in every case: count and first destination always come from one
snapshot; and there are no writes, no network, no subprocess, and no recompute on cursor
movement.

### In-app checks

grk's four checks:

1. File → `✉ 1` → Alt+F clears → later-day reply relights.
2. An overdue nudge shows due and the first click lands on the `]s` rotten-walk row.
3. `#awaiting_reply` future hold never lights.
4. Both-zero leaves no hole, Keep does not shift, the footer still sheds first,
   hide-until-restart survives until relaunch, reduced-motion and forced-colors match
   Keep.

## Rejected alternatives

Keep these rejected:

- **Gmail `UNREAD` polling / `labels.get`** — answers a different question, wrong in
  both directions, breaks the no-network-on-render rule.
- **A `bob gmail status` subprocess poller** — Keep needs one because its count is a
  remote observation; this count is a vault fact. Revisit only if something outside
  Obsidian (Mac Capture idle agenda) should show the same number; then bob-cli
  exposes the identical predicate as read-only JSON pinned to these vectors
  (`mac-capture-is-a-thin-client`).
- **A sixth walk family `m` / a `]g` walk** — keymap, `bob walks`, and Mac Capture
  cost for a list that is usually 0–1 rows; "open the oldest" is the whole walk.
- **Folding into the review footer or Keep `📥`** — the footer is modal and sheds
  under pressure; the inbox tray misses routed mail by design.
- **A subjects popover / picker modal** — second product; revisit if a segment
  routinely exceeds ~8.
- **Sync-staleness paint on this pill** — doctor already warns at 2h; a dashed
  envelope would make a correct local number look broken.

## Open questions

Each one has a recommended default:

1. **Include resurfaced ticklers in the due segment?** → **Yes**
   ([why](#due-again-includes-resurfaced-ticklers); flip to rotten-tier-only by deleting
   one state from the filter if it nags).
2. **Unread hue red or blue?** → **Red** washed capsule per
   [tier grammar](#color-follows-the-review-tiers); blue is TICKLER/READY's hue in the
   same strip.
3. **Count brand-new automated-alert tasks as unread?** → **Yes** — one triage each,
   clears on first Alt+F; no newly filed email ever slips past unseen.
4. **Blocked rows with strictly-newer replies?** → **Count as unread** — the row
   itself shows the badge; parity beats a special case.
5. **bob-cli lane reply-marker (`[unblocked:: today]` on Next/WIP)?** → **Not in
   v1.** Present to Bryan as a fast-follow needing a new decision record; adopt if
   real human replies get missed
   ([the blind spot](#same-day-replies-and-the-lane-blind-spot)).
6. **Picker modal at 2+?** → **No**; click cycles, tooltip lists.
7. **Right-click sync actions?** → **No**; minimal menu (open oldest unread / first
   due / hide until restart).
8. **New config key?** → **No**; enabled by default, session toggle only, matching
   Keep. Add `gmail.status_bar` later only if Bryan asks.
9. **Badge task-level extension ships with the pill?** → **Yes**, same release —
   display-only change in `142i` + shared helper; a disagreeing pair fails the
   reliability bar.
10. **Word "unread" in UI copy?** → **Avoid**; say "new / replied / due again" in
    tooltips, Notices, and docs.

## Task and evidence

### The task as written

> **Task (verbatim, `bob.md#^gmail-task-indicator`):** "Start showing nice little icon
> in the bottom of Obsidian that shows how many gmail tasks unread/rotten!" — child
> note: "The goal is to start showing me, at a glance, how many unread email tasks I
> have." The screenshot circles the trailing `today` of the review footer, directly
> left of the Keep bulb `(💡 3)` — a placement cue, not a request to change that chip.

### How this report was made

**Lead researcher · 2026-12-22.** Consolidated from four independent reports in this
directory (`__cdx`, `__cld`, `__grk`, `__gem`) plus my own verification. Code read at
bob-cli `7b06d7950` and bob-plugins `58aabc22`; I re-verified the reply-badge predicate
(`142i-mail-link-marks.js`), the Keep pill CSS, the review-footer tier hues,
`apply_lift` in `src/native/gmail/sync/hold.rs`, Bryan's freshness config, the
`docs/mail-link-marks.md` conformance rules, and the task's screenshot. No Gmail call,
no vault write, no product change.

Per-report evidence:

- **cld:** the 41-day vault replay and the lane-reply gap.
- **gem:** the vault census, event taxonomy, and CSS blueprint.
- **cdx:** the bucket fixture, atomic-publish and revalidation rules, and space
  measurements.
- **grk:** the parity principle, sort orders, and rejected-alternatives analysis.

All of it is preserved in the sibling reports in this directory, including cld's rendered
mock (`gmail_task_indicator_mock__cld.png`) and grk's original classification figure.

### Governing decisions

`gmail-reply-wait-is-a-tagged-hold`, `ready-is-freshness-gated`,
`review-walk-is-tiered`, `recurring-occurrences-walk-when-due`,
`unblocked-tasks-resurface-as-ticklers`, `review-attention-follows-the-walk`,
`task-lanes-are-sticky`, `task-block-anatomy`, `today-is-read-from-the-ledger`,
`answering-advances-the-walk`, `q-and-ctrl-bracket-mirror-esc` (only if a modal ever
returns), `mac-capture-is-a-thin-client`, `bob-cli-releases-ride-a-daily-train` (no
CLI change in v1, so no train impact).

### Key sources

Sources verified this pass:

- **bob-cli:** `docs/mail-link-marks.md` (ML1–ML10, NR1–NR8, AP1–AP4),
  `docs/freshness.md`, `docs/gmail.md`, `docs/mail-close-card.md`,
  `src/native/gmail/sync/hold.rs` (`apply_lift`).
- **bob-plugins:** `142i-mail-link-marks.js`, `080-freshness-placement.js`,
  `230-plugin-freshness-api.js`, `240-plugin-freshness-status.js`, `292–295` Keep
  fragments, `styles.css` (Keep pill, tier hues, `--bob-anatomy-glyph-rotten`,
  `.bob-keep-inbox-hidden`).
- **Configuration:** Bryan's `config.yml` (`freshness.interval: 3`, lane intervals 1).
- **Glossary:** `Gmail Task`, `Task Freshness`, `Walker Footer`,
  `Morning GTD Review Footer`.
- **Prior research:** `202610/gkeep_inbox_footer_indicator` (conventions precedent).
- **Screenshot:** the task screenshot `img/20261221_151942.png`.
