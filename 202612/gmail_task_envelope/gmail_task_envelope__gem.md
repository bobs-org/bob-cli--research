# Gmail Task Status-Bar Indicator (`^gmail-task-indicator`) — Design & Architectural Research

## 1. Executive Summary

Adding a Gmail Task indicator to Obsidian's desktop status bar is a **genuinely high-value feature — provided it is built as a zero-polling, zero-at-rest, local-cache indicator inside `bob-ledger-tools` rather than a Gmail poller or a `bob-mail` widget.**

Live vault forensics prove why existing signals miss the mark: on `2026-12-21` at `15:18:37` (65 seconds before Bryan captured `img/20261221_151942.png` and filed `^gmail-task-indicator`), `bob gmail sync` routed a new email from Chans Dykes (`Quick questions from Paperclip`) directly into `job.md` via routing labels, leaving `gmail_inbox.md` at `0`. Because it bypassed `inbox.md`, the `📥` inbox tray in `bob-keep-inbox` stayed dark; because the walker footer is modal (`s`/`t`/`w`/`n`/`b`), email arrivals disappear completely whenever you work in `t` (Today) or `n` (Links), and even inside `s` they blend indistinguishably into `NEW` alongside routine backlog captures.

At the same time, Bryan's own screenshot shows the desktop status bar is already near horizontal saturation: his red target oval overlaps the trailing `today` word of the `s` review footer (`✓ 3 today`) right beside the gold Keep pill (`💡 3`). A naive implementation — always visible at `0`, polling Gmail's `UNREAD` label, splitting into multiple badges, or opening an empty `gmail_inbox.md` on click — would actively degrade the workspace.

### Recommended Solution at a Glance

- **Home & architecture:** `bob-ledger-tools` (`setupStatusBarItems()`), mounted directly to the left of `bob-keep-inbox` (`💡 3`). Reads **100% locally and synchronously** from Obsidian's already-warm `freshnessEnsureMemo()`, Tasks cache, and `metadataCache` (`mail/` frontmatter + `listItems`/`links` for direct child wires). **Zero subprocesses on render, zero background polling, zero `bob-cli` changes required for v1.**
- **Semantics ("unread / rotten"):** Strictly derived from Bob's existing freshness + mail-turn contracts (`docs/freshness.md`, `docs/mail-link-marks.md`), never Gmail's remote `UNREAD` label:
  - **Unread** = open visible Gmail Task that is unconfirmed (`NEW` / unstamped Ready or lane), has an unseen reply (`turn: yours` newer than `[fresh::]`, or same-day `[unblocked:: today]` tie), or has an overdue `#awaiting_reply` nudge (`scheduled <= today` on Ready).
  - **Rotten** = open visible Ready Gmail Task whose freshness state is age-expired `rotten` or scheduled `resurfaced` (`TICKLER`).
  - **Calm (hidden)** = fresh Ready, future `#awaiting_reply`, deferred/blocked `[?]` without a newer reply, Today/snoozed tasks without a newer reply, and routine daily `WIP`/`NEXT` lane checks.
- **Visual design:** One ultra-compact pill (~36–40 px) matching `.bob-keep-pill` geometry, **completely hidden (`0 px`) at zero**. Dual-encoded by Lucide icon shape, OKLCH hue, and border style:
  - `unread > 0`: solid soft-crimson capsule (`--color-red`), Lucide **`mail-unread`** icon (envelope with dot), bold tabular total (`unread + rotten`).
  - `unread === 0 && rotten > 0`: quieter dashed amber/orange capsule (`--color-orange`), Lucide **`mail`** icon (plain envelope), bold tabular total (`rotten`).
- **Interactions:** Hover shows a scannable per-task preview (sender, subject, home note, reason, age). Left-click **jumps straight to the task line** when `total === 1`, or opens a **read-only, keyboard-first Gmail Tasks picker modal** when `total >= 2` (`Enter` → task line, `⌘↵` → open in Gmail, `⇧↵` → saved mail note, `Esc`/`q`/`Ctrl+[` → close). Right-click offers on-demand `Sync Gmail now`, `Preview Gmail sync…`, `Open mail.base`, `Gmail setup check`, and `Hide until restart`.

---

## 2. Forensic Context & Live-Vault Evidence

Inspecting the vault history around `^gmail-task-indicator` (`~/bob/bob.md:85-87`) clarifies the exact workflow pain that motivated this task:

> `- [*] #task Start showing nice little icon in the bottom of Obsidian that shows how many gmail tasks unread/rotten! [created_at:: 2026-12-21T15:21] [created::2026-12-21] ^gmail-task-indicator`
> `- The goal is to start showing me, at a glance, how many unread email tasks I have.`
> `- ![[img/20261221_151942.png|400]]`

### 2.1 What Happened 65 Seconds Before the Screenshot

| Time (EST, `2026-12-21`) | Vault Commit / Event | What Changed in Obsidian |
| --- | --- | --- |
| `15:18:37` | `57771e3ed` — `gmail: sync 1 threads` | `bob tick` ran `bob gmail sync`, saved `mail/2026/261221_quick_questions_from_paperclip.md` (`turn: yours`), and filed a new unstamped `#task` directly into `job.md` (via routing label), bypassing `gmail_inbox.md`. |
| `15:19:42` | `img/20261221_151942.png` captured | On `dev.md`, Obsidian's status bar read `↻ Review 4/7 · WIP 2/5 · never confirmed · Alt+P set P1 · NEW 2 · ✓ 3 today` beside `(💡 3)` and `[🤖 3 · ✕ 1 · ✓ 1]`. No inbox tray (`📥`) appeared (`gmail_inbox.md` was empty), and the new recruiter email was invisible inside `NEW 2`. |
| `15:21` | `^gmail-task-indicator` created | Bryan circled the slot directly left of `(💡 3)` (overlapping `today`) and wrote the task. |
| `15:23:14` | `2cf59edce` — manual triage | Bryan moved the task from `job.md` to `job_2026_paperclip.md`, promoted it to `[*]`, and stamped `[fresh:: 2026-12-21]`. |

### 2.2 Live Vault Census (`~/bob`, `2026-12-21` EST)

A full scan of `~/bob` (excluding `mail/`, `done/`, `_conflicts/`, `_templates/`, `_generated/`, `.obsidian/`, `.bob/`) and `.bob/gmail/*.jsonl` reveals the real operating profile of Bryan's Gmail workflow:

- **Monthly volume:** Across `2026-11` and `2026-12`, `.bob/gmail/*.jsonl` records **45 `gmail.filed`**, **3 `gmail.adopted`**, **88 `gmail.turn`**, and **40 `gmail.archived`** events (~20–26 new email tasks per month; ~1/day).
- **Routing bypasses `gmail_inbox.md`:** With `gmail.sync.route_prefixes: ["#", "+"]`, **`gmail_inbox.md` currently holds 0 open tasks**. Almost every enrolled thread routes straight into `job.md`, `dev.md`, `cash.md`, or a project note.
- **Total saved mail notes:** 51 notes under `mail/` (`26` yours+archived, `18` yours+active, `2` theirs+active, `1` theirs+archived, `4` no-turn+archived).
- **Active open Gmail Tasks right now:** **6** total (5 inline wires + 1 direct link-only child wire in `sase.md:581-582`). Note that `cash.md:61` and `cash.md:87` contain `- [ ] [[mail/...]]` checkbox requirements from merged tasks, which are **not** Gmail Task wires under `src/native/gmail/sync/scan.rs` (`OPEN_STATUSES` + direct link-only plain bullet).

| Live Task | Wire | Box & Key Fields | Mail Frontmatter | Expected Classification (`2026-12-21`) | When It Should Light Up |
| --- | --- | --- | --- | --- | --- |
| `job.md:31` (Kelly Donnelly) | inline | `[ ]`, `fresh: 2026-12-21`, `keeps: 1` | `turn: yours`, `turn_since: 2026-12-12` | **Calm** | `2026-12-24` → **Rotten** (3-day interval) |
| `job.md:38` (Greg Essakow) | inline | `[ ]`, `fresh: 2026-12-21` | `turn: yours`, `turn_since: 2026-12-18` | **Calm** | `2026-12-24` → **Rotten** |
| `job.md:56` (Paraform) | inline | `[?]`, `dependsOn`, `fresh: 2026-11-12` | `turn: yours`, `turn_since: 2026-11-11` | **Calm** | Only if a reply arrives after `2026-11-12` → **Unread** |
| `job_2026_paperclip.md:29` (Chans Dykes) | inline | `[?] #awaiting_reply`, `fresh: 2026-12-21`, `scheduled: 2026-12-24` | `turn: theirs`, `turn_since: 2026-12-21T21:11` | **Calm** | Reply arrives → **Unread (`replied`)**; or `2026-12-24` with no reply → **Unread (`no-reply`)** |
| `job_email_recruiters.md:17` (EcoGPT) | inline | `[?]`, `priority: medium`, `fresh: 2026-12-15`, `scheduled: 2026-12-24` | `turn: yours`, `turn_since: 2026-11-13` | **Calm** | `2026-12-24` → **Rotten (`tickler`)** |
| `sase.md:581-582` (PyPI org) | child bullet | `[?]`, `priority: low`, `fresh: 2026-12-05`, `scheduled: 2027-03-02` | `turn: yours`, `turn_since: 2026-09-19` | **Calm** | Reply arrives → **Unread**; or `2027-03-02` → **Rotten** |
| *Replay: `job.md:43` at `15:19:42`* | *inline* | *`[ ]`, no `[fresh::]`, `created: 2026-12-21`* | *`turn: yours`, `turn_since: 2026-12-21T14:32`* | ***Unread (`new`)*** | *Immediately lit **`1`**; cleared at `15:23:14`!* |

This census proves two critical things:
1. **Steady-state count is usually `0`–`3`**, meaning a zero-at-rest pill will stay invisible most of the workday and shine brightly exactly when email genuinely needs attention.
2. **Counting "all open Gmail tasks" (`6`) would be permanent noise**, because blocked, deferred, awaiting-reply, and freshly confirmed tasks sit open for weeks.

---

## 3. Critique of the Plan & Justified Requirement Adjustments

### 3.1 Is This a Good Idea?

**Yes — with clear boundaries.** At first glance, a Gmail status-bar indicator looks like it might duplicate the `s` review walk (`NEW` / `TICKLER` / `ROTTEN` + the `s` attention dot on `[[ s t w n b ]]`) or the `📥` inbox counter in `bob-keep-inbox`. Upon closer inspection, it fills a real structural gap that neither existing surface covers:

1. **Routing labels intentionally empty `gmail_inbox.md`.** Because `bob gmail sync` files `#/job` and `+/dev` threads straight into their destination notes, the inbox-tree tray (`📥`) only catches misrouted or unlabelled mail — almost never real email tasks.
2. **The review footer is modal.** During deep work, Bryan switches the bracket walk to `t` (Today), `w` (Lanes), or `n` (Links). While in `t` or `n`, the `s` review footer is gone; a newly synced email or reply produces only an undifferentiated red/blue dot on `s` that looks identical to ordinary backlog review.
3. **Email carries external counterparty latency.** An unconfirmed refactor idea can wait three days; an interview follow-up or a reply that just lifted `#awaiting_reply` has a human waiting on the other side (`turn: yours`). Surfacing that distinct signal in Obsidian reinforces `bob gmail`'s core promise: **you don't need to keep a distracting Gmail tab open to avoid missing important replies.**

### 3.2 Five Failure Modes to Guard Against

1. **Status-bar crowding (visible in Bryan's screenshot).** On a 1440 pt logical Mac screen, the status bar already carries core stats (`backlinks`, `properties`, `words/characters`), the flexing walker footer (`.bob-freshness`), Keep (`💡 3`), Agents (`🤖 3 · ✕ 1 · ✓ 1`), the walk selector (`[[ s t w n b ]]`), and the sync dot. Bryan's red target box literally lands on `today` inside the review footer. Adding an always-visible badge or a multi-segment pill would force `.bob-freshness` to shed `hint` and `detail` constantly.
2. **The literal Gmail `UNREAD` trap.** Bob never fetches, stores, or clears Gmail's `UNREAD` label (`docs/gmail.md`: sync and archive never mark read/unread, and mail notes have no `unread` frontmatter key). Worse, Bryan often reads an email on his phone to decide which `bob` / `#/job` label to apply — so Gmail already marks it read before Bob ever files it — and reading the saved mail note in Obsidian never clears Gmail's `UNREAD` flag. Polling Gmail's `UNREAD` label would be persistently wrong in both directions.
3. **Routine daily lane noise (`WIP`/`NEXT`).** Bryan sets `freshness.pending_interval: 1` and `freshness.next_interval: 1`. Under `decisions:review-walk-is-tiered`, `WIP` and `NEXT` rows are **not** `bucket = rotten` and **not** `state = rotten`; they are daily lane commitments in `]s`. If a `NEXT` Gmail Task lit the Gmail icon every morning at midnight with no new email and no staleness, the badge would become background noise.
4. **Dead-end click target.** Copying `bob-keep-inbox`'s click handler ("open `gmail_inbox.md`") would open an empty file >95% of the time because routed Gmail Tasks live in `job.md`, `dev.md`, and project notes.
5. **Redundant background polling.** Unlike Google Keep (`tick.steps.gkeep: manual`), Gmail sync **already runs automatically every hour on the Mac** via `bob tick` (`tick.steps.gmail: 1h`) plus daily-note creation (`291g-plugin-gmail-sync.js`). Adding a second Keep-style `bob gmail status -r` poller in Obsidian would contend for `$XDG_STATE_HOME/bob/gmail/sync-<digest>.lock`, fail on non-writer hosts, and add ~500 lines of backoff/auth state machinery for negligible benefit.

### 3.3 Justified Adjustments to Requirements (Called Out Explicitly)

| # | Original Assumption / Wording | Recommended Adjustment | Justification |
| --- | --- | --- | --- |
| **A1** | "how many unread email tasks I have" (could imply Gmail's `UNREAD` label or remote polling) | **Define "unread" strictly from local Bob truth** (unstamped `NEW`, unseen `turn: yours` reply per `ML1`–`ML10`, or overdue `#awaiting_reply` nudge per `NR1`–`NR2`). Zero Gmail polling on render. | Local vault truth is instant (<1 ms), offline-safe, works identically on every host, and avoids Gmail `UNREAD` drift. (If faster sync latency than 1 h is ever wanted, lower `tick.steps.gmail` in `config.yml` — a 1-line config change.) |
| **A2** | One undifferentiated count for "unread/rotten" vs two separate counters | **One compact pill showing total (`unread + rotten`), hiding completely at `0`, with dual-encoded severity** (`mail-unread` solid red when `unread > 0`; `mail` dashed amber when only `rotten > 0`). | Preserves status-bar width (~38 px when lit, `0 px` at rest) while distinguishing "new mail/reply arrived" from "older email task went stale" at a glance without hovering. |
| **A3** | Unspecified click / navigation behavior | **Left-click jumps directly to the task line when `total === 1`, and opens a read-only keyboard-first picker modal when `total >= 2`** (`Enter` task line, `⌘↵` Gmail web, `⇧↵` mail note). Right-click exposes `Sync Gmail now`, `Open mail.base`, and `Hide until restart`. | Routed Gmail Tasks live across many notes; clicking must immediately resolve the attention it raised, with zero modal friction for the common 1-item intraday case. |
| **A4** | Implied scope of "rotten" might include daily due `WIP`/`NEXT` lane rows or unstamped `[?]` rows | **Exclude routine daily `WIP`/`NEXT` checks, Today/snoozed tasks, and unstamped `[?]` deferred rows** — UNLESS a strictly newer `turn: yours` reply arrived (`turn_since > fresh`, or same-day unblock tie). | Keeps signal high and prevents false positives when a task is deliberately deferred (`%s`) or actively tracked in a lane. Verified: `[?]` tasks with a new reply (`AP1`) can be cleanly dismissed with `Alt+F` because `freshnessStampLine` stamps `[?]` rows. |
| **A5** | Unspecified plugin ownership (might assume `bob-mail`) | **Implement inside `bob-ledger-tools` (`setupStatusBarItems()`), not `bob-mail`.** | `bob-mail` loads after `bob-navigation-hotkeys` in `community-plugins.json`, placing its status-bar items *right* of `[[ s t w n b ]]`. `bob-ledger-tools` already owns `freshnessEnsureMemo()`, `mail-link-marks`, `bob-keep-inbox`, and `bob-agents-status` (just as Agents status bar lives in `bob-ledger-tools`, not `bob-sase`). |

---

## 4. Semantic Specification: What Counts as Unread vs Rotten

### 4.1 Canonical Gmail Task Wire Detection

To stay in exact parity with `glossary:Gmail Task`, `src/native/gmail/sync/scan.rs`, and `142k-gmail-open-hint.js`, an open `#task` qualifies as a **Gmail Task** if and only if:

1. Its checkbox status is open: `[ ]`, `[*]`, `[/]`, or `[?]`, carrying exact `#task` (not closed `[x]`/`[X]`/`[-]`, not a Pomodoro ledger row).
2. Its file is outside `_templates/`, `_conflicts/`, `done/`, `_generated/`, and `mail/`, and the task is not tagged `#hide`, not recurring (`repeat`), and not a canonical daily-note row (`^gtd` / Event Task).
3. It carries at least one **wire** resolving to a saved mail note (`blockMarkIsMailFrontmatter(fm)` — i.e., `type: [[mail]]` or string `gmail_thread_id`):
   - **Inline wire:** A non-embedded `[[…]]` wikilink on the task line itself (outside inline code, via `mailLinkMarkTokens(rawLine)`).
   - **Direct child wire:** A direct child **plain bullet** (`listItem.parent === taskLine0 && listItem.task === undefined`) whose sole content is one non-embedded wikilink (`- [[mail/…]]`, as in `sase.md:582`). Checkbox requirements (`- [ ] [[mail/…]]`, as in `cash.md:61`), nested bullets, and prose bullets with links do **not** wire.
4. **Deduplication:** A task wired to multiple mail notes counts as **1 Gmail Task**. Its mail-reply predicate is `true` if **any** wired mail note has an unseen reply (matching `docs/gmail.md`: *"A new incoming move or bounce lifts even when other threads still wait"*). Two distinct tasks wired to the same mail note evaluate independently.

### 4.2 Classification Decision Tree

```mermaid
---
title: "How does an open Gmail Task classify?"
accTitle: "Open Gmail Task indicator classification"
accDescr: "Three checks route each open visible Gmail Task into Unread, Rotten, or Calm (hidden)."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 250
---
flowchart TD
  START["`**Open visible Gmail Task**<br/>Inline or direct child mail wire`"]
  Q1{{"`**New or unseen reply?**`"}}
  Q2{{"`**Overdue no-reply nudge?**`"}}
  Q3{{"`**Ready rotten or tickler?**`"}}
  UNREAD["`**Unread**<br/>Red mail-unread pill`"]
  ROTTEN["`**Rotten**<br/>Amber mail pill`"]
  CALM["`**Calm (hidden)**<br/>Blocked, awaited, fresh, or lane`"]

  START ==> Q1
  Q1 -->|"Unstamped Ready/lane,<br/>or newer turn: yours"| UNREAD
  Q1 -->|No| Q2
  Q2 -->|"Ready #awaiting_reply<br/>with scheduled <= today"| UNREAD
  Q2 -->|No| Q3
  Q3 -->|"Freshness bucket rotten<br/>(age-expired or tickler)"| ROTTEN
  Q3 -->|No| CALM

  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class UNREAD risk
  class ROTTEN decision
  class CALM outcome
```

*Caption: Every open, visible Gmail Task routes through three read-only checks into Unread (new, unseen reply, or overdue no-reply nudge), Rotten (age-expired or scheduled tickler), or Calm (hidden), leaving awaited, deferred, fresh, and routine lane tasks quiet. (Rendered and verified with Mermaid CLI `12.0.0`: `758.4 × 944 px`, `86.1%` PDF fit.)*

### 4.3 Exact Reason Taxonomy & Priority Order

Each qualifying Gmail Task receives at most **one** primary classification (first match wins), which drives both its bucket (`unread` vs `rotten`), its sort order in tooltips/modals, and its inline badge text:

1. **`unread` · `replied`** — Any wired mail note has `turn === "yours"` AND:
   - On a non-blocked row (`[ ]`, `[*]`, `[/]`): `mailReplyBadgeShouldShow(rawLine, mail, today)` is true (`!fresh`, or `turnSinceDate > fresh`, or `turnSinceDate === fresh && unblocked === today`), **excluding** brand-new unstamped rows (which take `new` below when `!fresh` and `state === "new"` so a freshly filed thread says `new`, not `replied`, unless it carries a `REOPEN LOG` / `[unblocked::]`).
   - On a blocked row (`[?]`): `fresh !== null` AND `turnSinceDate > fresh` (the `AP1` *"Also: \<who\> replied"* event from `docs/mail-link-marks.md`). Requiring `fresh !== null` on `[?]` prevents false positives on newly captured future-scheduled tasks. Dismissing with `Alt+F` stamps `[fresh:: today]` via `freshnessStampLine` (`080-freshness-placement.js:421-445`) and immediately clears the item.
   - Also covers reopened tasks (`📬 REOPEN LOG` + `[unblocked:: today]` + `turn: yours`), even when `turn_since` is same-day (`ML3` tie rule).
2. **`unread` · `new`** — Non-blocked, non-Today, non-snoozed Gmail Task (`[ ]`, `[*]`, `[/]`) with `fresh === null` (including `state === "new"`). Catches every thread freshly filed by `bob gmail sync` — **even automated alerts with no `turn` (`apollo`, `Cron Daemon`) or self-started threads (`turn: theirs`)**, guaranteeing no newly filed email ever slips past unseen.
3. **`unread` · `no_reply`** — Ready (`[ ]`) Gmail Task carrying exact `#awaiting_reply` with `scheduled <= today` (exact parity with `NR1`/`NR2` in `docs/mail-link-marks.md`, where `freshnessEvaluate` sets `state: "resurfaced"`). The reply window expired without an answer — actionable email follow-up!
4. **`rotten` · `tickler`** — Ready (`[ ]`) Gmail Task with `state === "resurfaced"` not already matched above (e.g., a P-level deferred email like EcoGPT returning on its scheduled date, or an unblocked Ready task whose mail note lacks `turn: yours`).
5. **`rotten` · `rotten`** — Ready (`[ ]`) Gmail Task with `state === "rotten"` (confirmed earlier, now aged past its `freshness.interval`, 3 days in Bryan's config).
6. **`calm` (omitted)** — Everything else: fresh Ready, future `#awaiting_reply`, blocked/deferred `[?]` without a newer reply, Today/snoozed tasks without a newer reply, and routine daily `WIP`/`NEXT` lane reviews (`pending_interval: 1`, `next_interval: 1`) where `fresh !== null` and no newer reply arrived.

### 4.4 Transparent Note on Same-Day Reply Granularity

Because Bob's `[fresh:: YYYY-MM-DD]` field is date-only (`docs/freshness.md`), a second reply arriving later on the **same calendar day** after you already stamped `[fresh:: today]` on a non-`#awaiting_reply` task yields `turnSinceDate === fresh` with no `[unblocked:: today]` — matching `ML4` in `docs/mail-link-marks.md` (`mailReplyBadgeShouldShow === false`). Replies that lift `#awaiting_reply` or reopen a closed task **do** write `[unblocked:: today]` (`decisions:gmail-reply-wait-is-a-tagged-hold`, `UB16`–`UB19`) and **do** fire immediately via the `ML3` tie rule. Keeping the status-bar indicator in 100% parity with `ML1`–`ML10` ensures the status bar and the inline `↩ <who> · <age>` reply badge never contradict each other.

### 4.5 Conformance Vectors (`GI1`–`GI16`)

Today is `2026-12-21`, `freshness.interval = 3`, `A` = `[[mail/2026/261221_paperclip|✉️ Paperclip · Chans]]` (`type: [[mail]]`, `who: Chans`).

| ID | Task & Mail State | Expected Bucket / Reason |
| --- | --- | --- |
| `GI1` | `- [ ] #task A [created:: 2026-12-21]` (no `fresh`, `turn: yours`) | `unread` (`new`) |
| `GI2` | `- [ ] #task A [created:: 2026-12-21]` (no `fresh`, `turn: ""` automated alert) | `unread` (`new`) |
| `GI3` | `- [ ] #task A [fresh:: 2026-12-18]`, `turn: yours`, `turn_since: 2026-12-21T14:00` | `unread` (`replied`) |
| `GI4` | `- [ ] #task A [fresh:: 2026-12-21] [unblocked:: 2026-12-21]`, `turn: yours`, `turn_since: 2026-12-21T14:00` | `unread` (`replied` — `ML3` tie) |
| `GI5` | `- [ ] #task #awaiting_reply A [fresh:: 2026-12-18] [scheduled:: 2026-12-21]`, `turn: theirs` | `unread` (`no_reply` — `NR1`) |
| `GI6` | `- [?] #task #awaiting_reply A [fresh:: 2026-12-21] [scheduled:: 2026-12-24]`, `turn: theirs` | `calm` |
| `GI7` | `- [ ] #task A [fresh:: 2026-12-18]`, `turn: yours`, `turn_since: 2026-12-17T09:00` | `rotten` (`rotten`, 0d overdue) |
| `GI8` | `- [ ] #task A [fresh:: 2026-12-15] [scheduled:: 2026-12-21]`, `turn: yours`, `turn_since: 2026-11-13` | `rotten` (`tickler`) |
| `GI9` | `- [ ] #task A [fresh:: 2026-12-21]`, `turn: yours`, `turn_since: 2026-12-18` | `calm` (fresh) |
| `GI10` | `- [*] #task A [fresh:: 2026-12-20]`, `turn: yours`, `turn_since: 2026-12-18` (daily NEXT due) | `calm` (routine lane check) |
| `GI11` | `- [*] #task A [fresh:: 2026-12-20]`, `turn: yours`, `turn_since: 2026-12-21T10:00` (reply on NEXT) | `unread` (`replied`) |
| `GI12` | `- [?] #task A [fresh:: 2026-11-12] [dependsOn:: x]`, `turn: yours`, `turn_since: 2026-12-21T10:00` | `unread` (`replied` — `AP1`) |
| `GI13` | `- [?] #task A [scheduled:: 2027-01-01]` (no `fresh`, deferred at birth) | `calm` (deferred `[?]`) |
| `GI14` | `- [ ] #task Fix org` + direct child `- A` (no `fresh`, `turn: yours`) | `unread` (`new`, child wire) |
| `GI15` | `- [ ] #task Parent [fresh:: 2026-12-21]` + child req `- [ ] A` (`turn: yours`) | `calm` (req is not a wire) |
| `GI16` | Task wired to 2 mail notes (1 `turn: theirs`, 1 newer `turn: yours`) | `unread` (`replied`, counted once) |

---

## 5. Visual & Interaction Design

### 5.1 Status-Bar Placement & Composition

Mounting inside `bob-ledger-tools`'s `setupStatusBarItems()` right between `setupFreshnessStatusBar()` and `setupKeepInboxIndicator()` produces a cohesive left-to-right visual grammar that matches Bryan's screenshot target natively (no brittle DOM reordering):

```text
[ ↻ Review 4/7 · … · ✓ 3 today ]   ( ✉️• 1 )  ( 💡 3 )   🤖 3 · ✕ 1 · ✓ 1   [[ s t w• n b ]]
        flex: 1 1 auto              Gmail     Keep           Agents          Walk selector
      (sheds when narrow)          ← Intake Duo →         (Automation)        (Navigation)
```

Notice why the color progression works harmoniously on both light and dark themes:
- **Gmail (Unread):** Soft crimson/red (`--color-red`) — immediately evokes Gmail and matches Bob's `NEW` attention hue.
- **Gmail (Rotten-only):** Quiet dashed amber/orange (`--color-orange`) — matches Bob's `ROTTEN` hue and visually recedes below urgent red.
- **Keep (`💡 3`):** Warm gold (`--color-yellow`) — twin capsule right beside Gmail, never competing in hue.
- **Agents (`🤖 3 · ✕ 1 · ✓ 1`):** Monochrome-first with accent `?` and error `✕`.
- **Walk selector (`[[ s t w n b ]]`):** Accent-tinted active letter + tiny off-family dots.

When `total === 0`, the Gmail element carries `.bob-gmail-indicator-hidden` (`display: none !important; width: 0 !important; flex: 0 0 0 !important; aria-hidden="true"`), reclaiming **100% of its horizontal space** for the flexing walker footer.

### 5.2 Twin-Capsule Styling Specification

Mirroring `.bob-keep-pill` (`plugins/bob-ledger-tools/styles.css:9728-9879`) ensures both intake pills share identical height, baseline, padding, radius, and OKLCH WCAG-AA contrast normalization (`>= 4.5:1` in light and dark themes):

```css
.bob-gmail-indicator {
  display: inline-flex;
  align-items: center;
  flex: 0 0 auto;
  font-size: var(--font-ui-smaller, 12px);
  font-variant-numeric: tabular-nums;
  font-family: var(--font-interface);
  line-height: 1;
  --bob-gmail-ink-l: 0.50;
}
.theme-dark .bob-gmail-indicator {
  --bob-gmail-ink-l: 0.78;
}
.bob-gmail-indicator-hidden {
  display: none !important;
  margin: 0 !important;
  padding: 0 !important;
  border: none !important;
  width: 0 !important;
  flex: 0 0 0 !important;
  overflow: hidden !important;
  pointer-events: none !important;
}
.bob-gmail-pill {
  appearance: none;
  border-radius: 999px;
  padding: 0 0.5em 0 0.4em;
  gap: 0.3em;
  line-height: 1.35;
  border: 1px solid transparent;
  display: inline-flex;
  align-items: center;
  font: inherit;
  font-variant-numeric: tabular-nums;
  cursor: pointer;
}
.bob-gmail-pill[data-gmail-tone="unread"] {
  background: color-mix(in oklch, var(--color-red) 15%, transparent);
  border-color: color-mix(in oklch, var(--color-red) 30%, transparent);
  color: oklch(from var(--color-red) var(--bob-gmail-ink-l) min(c, 0.16) h);
}
.bob-gmail-pill[data-gmail-tone="rotten"] {
  background: color-mix(in oklch, var(--color-orange) 11%, transparent);
  border-style: dashed;
  border-color: color-mix(in oklch, var(--color-orange) 42%, var(--text-faint));
  color: oklch(from var(--color-orange) var(--bob-gmail-ink-l) min(c, 0.16) h);
}
.bob-gmail-pill-count { font-weight: 600; }
.bob-gmail-pill-icon { display: inline-flex; align-items: center; }
.bob-gmail-pill-icon svg { width: 1.05em; height: 1.05em; }
```

Accessibility & motion rules match `bob-keep-inbox` and `bob-agents-status`:
- **Never color alone:** `unread` uses Lucide `mail-unread` (envelope with dot) + solid border; `rotten` uses Lucide `mail` (plain envelope) + dashed border.
- **Subtle micro-motion:** 240 ms opacity fade on count increase (`.bob-gmail-pill-count-enter`) and gentle icon pulse only during an explicit user-triggered `Sync Gmail now` (`[data-syncing="true"]`), both disabled under `@media (prefers-reduced-motion: reduce)`.
- **High-contrast support:** `@media (forced-colors: active)` switches to `Highlight` / `HighlightText` on `unread` and `CanvasText` border on `rotten`.

### 5.3 Hover Tooltip (Zero-Click Preview)

Rendered via Obsidian's `setTooltip(btn, text, { placement: "top" })` (never raw `title`, refreshed on `mouseenter` so relative ages stay exact with zero idle DOM churn):

```text
Gmail tasks · 1 unread · 2 rotten
↩ Chans Dykes — Quick questions from Paperclip (job_2026_paperclip · 14m)
🥀 Kelly Donnelly — (no subject) (job · 3d rotten)
🥀 Greg Essakow — Ready for a new challenge… (job · 3d rotten)
Click to choose · right-click for actions
```

- Ordered by urgency: `replied` → `new` → `no_reply` → `tickler` → `rotten`, breaking ties by newest `turn_since` (for unread) or oldest `dueOn` (for rotten), then path/line.
- Caps at 4 preview rows + `+N more` footer, with subjects truncated cleanly at ~40 characters.

### 5.4 Click, Keyboard, and Context-Menu Interactions

| Gesture | Behavior |
| --- | --- |
| **Left-click (`total === 1`)** | Opens the task's source note in the active leaf (reusing it cleanly like `openKeepInboxNote`), places the cursor on the exact task line (`ch: 0`), focuses, and scrolls into view — ready for `⌘↵` (open in Gmail), `Alt+F` (confirm), `Ctrl+Shift+Enter` (add to Today), or `Space` (Task Card). |
| **Left-click (`total >= 2`)** | Opens the **Gmail Tasks Picker Modal**: a clean, read-only, keyboard-first list grouped/badged by reason (`REPLIED`, `NEW`, `NO REPLY`, `TICKLER`, `ROTTEN`). |
| **Picker: `Enter` / Click** | Closes modal and jumps to that task's exact line in its source note. |
| **Picker: `⌘↵` (`Mod+Enter`)** | Opens that email thread directly in Gmail in the browser (using the mail note's validated `gmail_url` via `bob-mail` / `openExternal`, read-only — never writes or stamps). |
| **Picker: `⇧↵` (`Shift+Enter`)** | Opens the saved `mail/2026/…` note itself. |
| **Picker: `Esc` / `Ctrl+[` / `q`** | Closes the modal (`q` closes when filter input is empty/unfocused, per `decisions:q-and-ctrl-bracket-mirror-esc`). |
| **Right-click (`contextmenu`)** | Native Obsidian `Menu`: quick-jump entries (up to 3) or `Open Gmail tasks…`, separator, `Sync Gmail now` (runs `bob gmail sync -q -f json -r 30` with single-flight guard + summary Notice), `Preview Gmail sync…` (Command Mode `bob gmail sync -d`), `Open mail.base` (if present), `Gmail setup check` (Command Mode `bob gmail doctor`), separator, `Hide until restart`. |
| **Command Palette** | `Open unread/rotten Gmail tasks` (same smart 1-jump / 2+-picker behavior; calm Notice `"All Gmail tasks are up to date"` at `0`) and `Toggle Gmail task indicator` (session-only hide/restore). |

Note that the picker is **deliberately read-only** in v1 — honoring Bob's principle (*"tasks stay in their source notes; review on the source line"*, `decisions:ready-is-freshness-gated`) so we never duplicate Task Card / decay-ladder / inbox-routing write paths inside a status-bar popover.

---

## 6. Architectural Alternatives & Trade-Offs

| Option | Summary | Latency & Reliability | Status-Bar Placement | Maintenance Cost | Verdict |
| --- | --- | --- | --- | --- | --- |
| **1. `bob-ledger-tools` local-cache indicator (Recommended)** | Pure model reading `freshnessEnsureMemo()` + `metadataCache` (`mail/` frontmatter + `listItems`/`links`), mounted in `setupStatusBarItems()`. | Instant (<1 ms), offline-safe, works on every desktop host, zero polling, zero subprocesses. | **Exact** — natively placed immediately left of `(💡 3)`. | Low — reuses `freshnessEnsureMemo()`, `mailLinkMarkTokens`, `mailReplyBadgeShouldShow`, `blockMarkIsMailFrontmatter`, `subscribeMinuteTick`. Zero `bob-cli` changes. | **Recommended** |
| **2. `bob-mail` status-bar item** | Mount `addStatusBarItem()` inside `plugins/bob-mail`. | Requires either duplicating freshness/Tasks evaluation or adding a new cross-plugin API from `bob-ledger-tools`. | **Wrong** — `bob-mail` loads after `bob-navigation-hotkeys`, landing to the right of `[[ s t w n b ]]` unless using fragile DOM `insertBefore` hacks. | High — splits ownership away from `mail-link-marks`, `keep-inbox`, and `agents-status` (which all live in `bob-ledger-tools`). | Reject |
| **3. `bob gmail status [-r]` subprocess poller** | Mirror `bob-keep-inbox`: add a new `bob gmail status` CLI command + background Obsidian poller checking Gmail remotely. | Slow (spawns Rust + `gog`), fails on non-writer/offline/locked-keyring hosts, contends with `bob tick`'s hourly sync guard lock. | Exact (if mounted in `bob-ledger-tools`). | Very high — touches `bob-cli` (daily release train per `decisions:bob-cli-releases-ride-a-daily-train`) + 500+ lines of Obsidian polling/backoff state. | Reject for v1 |
| **4. Fold into Keep `📥`, `s` footer, or 6th walk family `m`** | Merge into existing surfaces instead of adding a pill. | No new polling. | Keep `📥` misses routed emails; `s` footer is invisible in `t`/`w`/`n`/`b`; a 6th walk family `[[ s t w n b m ]]` bloats keymaps, `bob walks`, and Mac Capture. | Low for `s`/`📥` (wrong UX); very high for walk family `m`. | Reject |

### How Option 1 Stays Live Without Polling or Disk Reads

| Trigger Source | Obsidian Event / Hook | Cost & Debounce | What It Catches |
| --- | --- | --- | --- |
| Task edits, `Alt+F` stamps, closes, moves, `bob gmail sync` filing a new task | `workspace.on("obsidian-tasks-plugin:cache-update")` | 150 ms debounce; reads existing `freshnessEnsureMemo()` | New filed Gmail Tasks, confirmed stamps, closes, moves, `#awaiting_reply` lifts/holds. |
| `bob gmail sync` refreshing `turn: yours` / `turn_since` on an existing mail note (without editing the task file) | `metadataCache.on("changed", file)` + `vault.on("create"\|"delete"\|"rename")` filtered to `mail/` or `blockMarkIsMailFrontmatter` | 150 ms debounce; ignores non-mail notes | Replies arriving on `[?]`, `[*]`, or `[/]` tasks whose task line did not change! |
| Midnight date rollover (Ready tasks turning `rotten` or `scheduled <= today`) & tooltip age | `this.subscribeMinuteTick("gmail-indicator", …)` (existing shared ticker) | Free when `paintKey` unchanged; ages recomputed on hover | Tasks ageing into `ROTTEN` or `TICKLER` at midnight while Obsidian stays open. |
| Startup cold-cache guard | `workspace.onLayoutReady` + `tasksCacheState() === "Warm"` + `isTodayCacheReady()` | Hides until warm (no startup flash) | Never paints stale/zero startup frames. |
| Direct child-wire detection (`sase.md:582`) | `metadataCache.getFileCache(file)` (`listItems` + `links`) | O(1) in-memory map lookup per note; **zero disk I/O** | Plain direct child bullets (`item.parent === taskLine0 && item.task === undefined`) containing one link spanning the bullet; ignores checkbox reqs (`item.task !== undefined`) and prose bullets. |

---

## 7. Implementation Blueprint

All v1 changes live cleanly in `bob-plugins` (zero `bob-cli` changes needed):

1. **Pure model — `plugins/bob-ledger-tools/src/294a-gmail-indicator-model.js`** (~300 lines, pure & never-throwing):
   - `gmailIndicatorClassifyRow(row, evalResult, wiredMails, today, now)` implementing `GI1`–`GI16`.
   - `gmailIndicatorViewModel({ items, tasksReady, enabled, syncing, now })` returning `{ visible, tone, icon, count, unread, rotten, items, tooltip, aria, paintKey }`.
   - `gmailIndicatorPaintKey(view)` so unchanged minute ticks are no-ops.
2. **Pure DOM renderer — `plugins/bob-ledger-tools/src/294b-gmail-indicator-render.js`** (~180 lines):
   - `gmailIndicatorEnsureDom(el)` and `gmailIndicatorPaint(el, view)` using `obsidian.setIcon` (`mail-unread` / `mail`) and `setTooltip(..., { placement: "top" })` refreshed on `mouseenter`.
3. **Picker modal — `plugins/bob-ledger-tools/src/294c-gmail-indicator-modal.js`** (~220 lines):
   - Lightweight read-only modal listing classified Gmail Tasks with reason pills, sender, subject, home note, and `Enter` / `⌘↵` / `⇧↵` / `Esc` / `q` / `Ctrl+[` bindings (`decisions:q-and-ctrl-bracket-mirror-esc`).
4. **Plugin lifecycle mixin — `plugins/bob-ledger-tools/src/294d-plugin-gmail-indicator.js`** (~300 lines):
   - `setupGmailIndicator()` called from `setupStatusBarItems()` right between `setupFreshnessStatusBar()` and `setupKeepInboxIndicator()`.
   - Resolves inline wires via `mailLinkMarkTokens` and direct child wires via `metadataCache.getFileCache(file).listItems` + `.links`.
   - Subscribes to `obsidian-tasks-plugin:cache-update`, mail-filtered `metadataCache.on("changed")`, mail `vault` events, and `subscribeMinuteTick`.
   - Implements direct jump on `1`, picker modal on `2+`, native right-click `Menu` (including single-flight `Sync Gmail now` reusing `gmailEventsSyncArgs()` + `gmailEventsDecodeSync()` from `291g-plugin-gmail-sync.js`), and the two Command Palette commands.
   - Optional config opt-out: reads `gmail.status_bar` from the existing shared config snapshot (`default: true` — visible whenever count > 0, disabled cleanly if set to `false`).
5. **Styles & docs:**
   - Append `.bob-gmail-indicator*` and `.bob-gmail-picker*` rules to `plugins/bob-ledger-tools/styles.css`.
   - Register the four new fragments in `plugins/bob-ledger-tools/src/fragments.json` and exports in `350-exports.js`.
   - Add conformance tests (`scripts/test-ledger-tools-gmail-indicator.cjs`) covering `GI1`–`GI16`, paint-key idempotence, child-wire vs req distinction, cold-cache hiding, click routing, and keyboard modal keys.
   - Document in `bob-plugins/docs/bob-ledger-tools.md` (and run `npm run build`, `npm run validate`, `npm run docs:check`, and `bob plugins sync`).

### Optional v2 Extensions (Out of Scope for v1, Cleanly Enabled by This Design)

- **Faster email arrival:** If hourly `bob tick` feels too slow for urgent threads, changing `tick.steps.gmail: 15m` in `~/.config/bob/config.yml` gives 4× fresher arrivals with zero code changes.
- **Bob Mac Capture parity:** If Bryan later wants the same count beside `s`/`w`/`b` in Bob Mac Capture's idle agenda (`decisions:idle-capture-mirrors-walk-attention`), `bob-cli` can expose the exact `GI1`–`GI16` predicate in a read-only JSON report pinned to the same conformance vectors.
- **Sync staleness hint:** Only if `bob tick`'s existing 2-hour staleness warning ever proves insufficient, `bob gmail status` could later feed a dashed warning tone — never needed for v1.

---

## 8. Recommended Solution & Decision Checklist

**Proceed with Option 1** (`bob-ledger-tools` local-cache status-bar pill + smart 1-jump / 2+-picker + right-click sync menu). It solves the exact `15:18` workflow gap proven in the vault, costs `0 px` whenever email is handled, aligns with `bob-keep-inbox` and `bob-agents-status` visually and architecturally, and ships entirely in `bob-plugins` with zero `bob-cli` coupling.

Before drafting `/plan`, Bryan only needs to confirm three quick preferences:

1. **Count display when both unread and rotten exist:** Confirm **single total (`unread + rotten`)** with icon + color carrying highest severity (`mail-unread` crimson if any unread; `mail` dashed amber if only rotten), vs preferring two separate counts. *(Recommended: single total.)*
2. **Routine daily `WIP`/`NEXT` Gmail tasks:** Confirm excluding `[*]`/`[/]` rows unless unstamped or carrying a newer `turn: yours` reply (so the pill doesn't light up every morning at 00:01 for already-active email tasks). *(Recommended: exclude routine lane checks.)*
3. **Config default:** Confirm **enabled by default** (since it hides completely at `0` anyway) with an optional `gmail.status_bar: false` opt-out and session toggle, vs gating opt-in behind `gmail.status_bar: true` like `agents_dash.status_bar`. *(Recommended: enabled by default, matching `bob-keep-inbox`.)*
