# Gmail Task Envelope: Consolidated Design for `^gmail-task-indicator`

**Lead researcher · 2026-12-22.** Consolidated from four independent reports in this
directory (`__cdx`, `__cld`, `__grk`, `__gem`) plus my own verification. Code read at
bob-cli `7b06d7950` and bob-plugins `58aabc22`; I re-verified the reply-badge predicate
(`142i-mail-link-marks.js`), the Keep pill CSS, the review-footer tier hues,
`apply_lift` in `src/native/gmail/sync/hold.rs`, Bryan's freshness config, the
`docs/mail-link-marks.md` conformance rules, and the task's screenshot. No Gmail call,
no vault write, no product change.

> **Task (verbatim, `bob.md#^gmail-task-indicator`):** "Start showing nice little icon
> in the bottom of Obsidian that shows how many gmail tasks unread/rotten!" — child
> note: "The goal is to start showing me, at a glance, how many unread email tasks I
> have." The screenshot circles the trailing `today` of the review footer, directly
> left of the Keep bulb `(💡 3)` — a placement cue, not a request to change that chip.

## Verdict: BUILD

Ship a small, hide-at-zero, two-segment envelope pill in Obsidian's desktop status
bar, between the review footer and the Keep indicator, implemented entirely in
`bob-ledger-tools` from data already in memory. **Zero bob-cli changes, zero Gmail
calls, zero polling in v1.** All four researchers independently reached this verdict,
and the gap is real and specific:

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
`UNREAD` label) would be permanent noise; the adjustments below are what make the
icon truthful.

## Consensus across all four reports (adopt without further debate)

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

## The disagreements, resolved

### 1. What "unread" means — merged predicate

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
point; keep the word "unread" out of user-facing copy, see A1).

### 2. Does the second segment include resurfaced ticklers? — Yes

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
schedule-driven one lands in **due again**. That split also papers over cld's
midnight gap: an evening reply whose `↩` badge dies at midnight (badge requires
`unblocked === today`; verified) is still `resurfaced` the next morning, so the pill
keeps showing it in the due segment.

### 3. Blocked rows — dark unless the row itself shows reply news

cld excluded Blocked always; gem and grk included newer-reply cases. Resolution:
blocked `[?]` rows never enter the due segment (the evaluator gives them no bucket),
and they enter unread only when the badge predicate itself fires on the row — a
strictly-newer counted reply, or unstamped with `turn: yours`. That is exactly what
the row already displays (the badge shows on any open `#task` line; the `[?]` hold
tooltip adds "Also: ⟨who⟩ replied", AP1), so pill-row parity holds, and a deliberate
`#awaiting_reply` hold or a long dependency wait stays quiet
(`gmail-reply-wait-is-a-tagged-hold`). Alt+F stamps `[?]` rows, so each such entry
has a one-keystroke clear.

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

### 4. Color — Bob's tier grammar wins: red news, orange residue

cld and grk argued blue ("unread mail" convention); cdx and gem argued the footer's
tier hues. I verified the footer styles: **blue is not free** — `--color-blue` is the
TICKLER *and* READY tier hue in this exact strip of the bar (styles.css
`[data-review-tier]` rules), so a blue envelope would claim the "returned/backlog"
hue for news and invert Bob's color grammar. Use the hues the tiers already taught:

- **Unread segment:** `--color-red` (the NEW tier hue — these rows *are* NEW-tier or
  reply news), as a washed Keep-style capsule, not a solid alarm: ~15% oklch wash,
  ~30% border, ink via the verified Keep formula
  `oklch(from var(--color-red) var(--ink-l) min(c, 0.16) h)` with `--ink-l` 0.50
  light / 0.78 dark (cld's contrast lesson: 0.52 only reaches 4.3:1; 0.50 clears
  4.5:1).
- **Due-again segment:** `--color-orange` (the ROTTEN tier hue, which the dashboard
  fold already uses for the same bucket), at a visibly quieter wash so it reads as
  residue, with a dashed or hollow treatment so hue is never the only carrier.

### 5. Click — jump and cycle; no picker modal

gem's keyboard picker modal for 2+ items is rejected for v1 (grk and cld concur it is
a second product): counts are usually 0–3, and the tooltip already lists the rows.
Click behavior: **unread segment → oldest unread** (oldest `turn_since` first,
unstamped NEW by created date, then path/line); **due segment → first due in `]s`
walk order**, so the click lands where the walk would. A repeat click cycles to the
next row (cld). Revalidate the target against a fresh snapshot before every jump; if
the task moved or changed, refresh and Notice "Gmail tasks changed — try again",
never jump somewhere else silently (cdx). Reuse the existing open-note-at-line path
the Keep inbox uses; a missing note shows a Notice and creates nothing.

### 6. Right-click and commands — minimal; no sync items

gem's `Sync Gmail now` / `Preview sync` / `doctor` context menu is rejected for v1
(3-to-1): the pill is a vault-fact display, sync is `bob tick`'s job, and Keep-style
spawn/backoff machinery is exactly what this design avoids. Right-click: **Open
oldest unread**, **Open first due**, **Hide until restart**. Palette: **Go to next
Gmail task to review** (works while hidden; calm Notice at zero) and **Toggle Gmail
task indicator** (session-only, default on, same lifecycle as the Keep toggle). No
new config key in v1.

### 7. The bob-cli reply-marker change — not in v1; a real finding to keep

cld found the one true reliability hole: `[fresh::]` is date-only, and sync
deliberately skips Next/WIP rows when a counted reply arrives ("Lane rows never
resurface here; their walk covers them" — verified in `hold.rs` `apply_lift`; test
`h11_unheld_next_stays`). So a reply arriving later the same day you confirmed a
Next/WIP email task is never flagged as a reply — the badge and this pill stay dark
until the lane's next daily review (interval 1, so at most one morning late) or a
later-day reply. cld proposed letting sync write `[unblocked:: today]` on unheld
Next/WIP rows in that case.

**Defer it.** It is a bob-cli product change that narrows
`unblocked-tasks-resurface-as-ticklers` and extends
`gmail-reply-wait-is-a-tagged-hold`, needing a new decision record and Bryan's
sign-off; cld's own evidence softens the urgency (11 of the 12 missed replies were,
by subject, automated machine alerts); and pill-badge parity holds either way — the
pill never lies, it shares the badge's known, documented blind spot (ML4). Ship v1 at
parity, state the limit in the docs, and put the sync change before Bryan as a
fast-follow decision if human replies get missed in practice.

## Adjusted requirements (called out explicitly)

| # | Literal request | Adjustment | Why |
| --- | --- | --- | --- |
| A1 | "unread" | Means **never confirmed, or a counted reply since your stamp** — Bob truth, not Gmail's flag. User-facing copy says "new", "replied", "due again" — never "unread" | Reading on a phone or in Obsidian decides nothing; Bob records decisions (cdx), and Gmail's label is wrong in both directions (gem) |
| A2 | "unread/rotten" as one number | **Two segments, never summed**; a task in both counts once, as unread | News and residue demand different actions: read/triage vs. decide again |
| A3 | "rotten" | Means the **resurfaced + rotten bucket fold**, including overdue no-reply nudges and scheduled returns | Matches the dashboard fold and recovers the email-actionable tickler cases (§2) |
| A4 | icon, implicitly always there | **Hidden at a verified zero**, hidden while caches are cold | The bar is saturated (screenshot); Keep already behaves this way; an idle `✉ 0` is chrome |
| A5 | *(unspecified)* | **Click navigates to the counted task; repeat cycles; nothing is written** | A count you cannot act on is a nag (cld A6); writes from the bar would clear before reading |
| A6 | *(unspecified)* | **The row badge grows to task-level wires** (direct link-only child bullets, any wire) in the same release | Today the badge reads only the first mail link on the line; a pill that counts a child wire the row does not mark is a lie (grk §A5; `sase.md:581` is live proof) |
| A7 | *(unspecified)* | Blocked/held tasks stay dark unless the row itself shows reply news | A deliberate wait is the system working (`gmail-reply-wait-is-a-tagged-hold`); one such task would have lit a naive pill ~15 days (cld) |

## Recommended solution (spec for the planner)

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
- **Eventing:** recompute on Tasks-cache update, on `metadataCache` changes filtered
  to mail notes (replies change the mail note without touching the task file —
  gem's key trigger), at local-midnight rollover, and on visibility regain; debounce
  ~150ms to one trailing run; cursor/selection changes never recompute; drop
  out-of-order results; publish count + first-target from one snapshot atomically
  (cdx); dispose everything on unload.
- **Wire detection:** exact parity with the close-guard/glossary identity — open
  `#task` (statuses `[ ]` `[*]` `[/]` `[?]`), a non-embedded wikilink on the row or
  one direct link-only plain child bullet resolving to `type: "[[mail]]"` or string
  `gmail_thread_id`; checkbox children, nested bullets, prose mentions, inline code,
  embeds, and struck links never wire; unresolved/ambiguous links contribute nothing
  once indexing completes. Extract the pure membership helpers shared with the
  mail-close model per the repo's twin convention and run both against
  `tests/fixtures/mail_close/vectors.json` (cdx).
- **Code shape:** pure model fragment + listener-free DOM renderer + lifecycle mixin
  beside the Keep fragments (`292`–`295`), CSS beside `.bob-keep-inbox`, fragments
  registered in `fragments.json`, conformance tests in a
  `scripts/test-ledger-tools-gmail-indicator.cjs` beside the keep/freshness tests.
  Docs: a section in the bob-ledger-tools reference beside "Keep inbox indicator",
  plus a "See the count in Obsidian" pointer from `docs/gmail.md`. No new CLI, no
  release-train contract change.

**Test vectors to pin** (merged from gem's GI set, cld's table, cdx's regressions,
adjusted to the merged semantics): unstamped new (any turn, incl. automated) →
unread; reply newer than stamp → unread, not also due; same-day tie with
`[unblocked:: today]` → unread; same-day reply after stamp, no marker → dark (ML4
parity, documented limit); evening-reply tie next morning → due (resurfaced);
overdue `#awaiting_reply` Ready nudge → due; future `#awaiting_reply` `[?]` → dark;
scheduled deferral due today → due; aged past interval → due; blocked `[?]` with
strictly-newer reply → unread; blocked quiet → dark; Next/WIP daily lane review due,
no reply → dark; child-wire task counts, checkbox-req child does not; two wires = one
task; two tasks on one thread = two; closed/cancelled/`_conflicts/` → dark; cold
cache → item absent, no flash; count and first destination always from one snapshot;
no writes, no network, no subprocess, no recompute on cursor movement.

**In-app verification (grk's four checks):** file→`✉ 1`→Alt+F clears→later-day reply
relights; an overdue nudge shows due and the first click lands on the `]s` rotten-walk
row; `#awaiting_reply` future hold never lights; both-zero leaves no hole, Keep does
not shift, the footer still sheds first, hide-until-restart survives until relaunch,
reduced-motion and forced-colors match Keep.

## Rejected alternatives (keep rejected)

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

## Open questions, each with a recommended default

1. **Include resurfaced ticklers in the due segment?** → **Yes** (§2; flip to
   rotten-tier-only by deleting one state from the filter if it nags).
2. **Unread hue red or blue?** → **Red** washed capsule per tier grammar (§4); blue
   is TICKLER/READY's hue in the same strip.
3. **Count brand-new automated-alert tasks as unread?** → **Yes** — one triage each,
   clears on first Alt+F; no newly filed email ever slips past unseen.
4. **Blocked rows with strictly-newer replies?** → **Count as unread** — the row
   itself shows the badge; parity beats a special case.
5. **bob-cli lane reply-marker (`[unblocked:: today]` on Next/WIP)?** → **Not in
   v1.** Present to Bryan as a fast-follow needing a new decision record; adopt if
   real human replies get missed (§7).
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

## Governing decisions and key sources

Decisions: `gmail-reply-wait-is-a-tagged-hold`, `ready-is-freshness-gated`,
`review-walk-is-tiered`, `recurring-occurrences-walk-when-due`,
`unblocked-tasks-resurface-as-ticklers`, `review-attention-follows-the-walk`,
`task-lanes-are-sticky`, `task-block-anatomy`, `today-is-read-from-the-ledger`,
`answering-advances-the-walk`, `q-and-ctrl-bracket-mirror-esc` (only if a modal ever
returns), `mac-capture-is-a-thin-client`, `bob-cli-releases-ride-a-daily-train` (no
CLI change in v1, so no train impact).

Sources verified this pass: bob-cli `docs/mail-link-marks.md` (ML1–ML10, NR1–NR8,
AP1–AP4), `docs/freshness.md`, `docs/gmail.md`, `docs/mail-close-card.md`,
`src/native/gmail/sync/hold.rs` (`apply_lift`); bob-plugins
`142i-mail-link-marks.js`, `080-freshness-placement.js`, `230-plugin-freshness-api.js`,
`240-plugin-freshness-status.js`, `292–295` Keep fragments, `styles.css` (Keep pill,
tier hues, `--bob-anatomy-glyph-rotten`, `.bob-keep-inbox-hidden`); Bryan's
`config.yml` (`freshness.interval: 3`, lane intervals 1); glossary `Gmail Task`,
`Task Freshness`, `Walker Footer`, `Morning GTD Review Footer`; prior research
`202610/gkeep_inbox_footer_indicator` (conventions precedent); the task screenshot
`img/20261221_151942.png`. Per-report evidence: cld's 41-day vault replay and the
lane-reply gap; gem's vault census, event taxonomy, and CSS blueprint; cdx's bucket
fixture, atomic-publish and revalidation rules, and space measurements; grk's parity
principle, sort orders, and rejected-alternatives analysis — all preserved in the
sibling reports in this directory, including cld's rendered mock
(`gmail_task_indicator_mock__cld.png`) and grk's original classification figure.
