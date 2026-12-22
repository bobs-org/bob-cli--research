# Gmail Task Indicator: An Envelope Pill That Only Shows Up for News

*Researcher `cld` · 2026-12-22 · task `bob.md#^gmail-task-indicator` · code read at bob-cli
`7b06d7950` and bob-plugins `58aabc22`*

> **Task (verbatim):** "Start showing nice little icon in the bottom of Obsidian that shows how
> many gmail tasks unread/rotten!" — *"The goal is to start showing me, at a glance, how many
> unread email tasks I have."*

## Recommendation

**Build it: a small blue envelope pill just left of the Keep bulb, hidden when there is nothing
to do.** Two parts of the request need care:

1. **Count only tasks you can act on.** The obvious rule ("new, rotten, or has a reply") would
   have been lit in 47% of samples over the last six weeks, mostly because of one task you had
   deliberately scheduled for later. Leaving out Blocked tasks brings that down to 11%.
2. **Fix a blind spot in reply tracking as part of this work.** If you confirm a Next or WIP
   email task in the morning and a reply lands that afternoon, no Bob signal flags it. That
   happened to 12 of the 17 replies I could trace. A pill that stays dark for those is not
   reliable.

![Mock of the pill in light and dark themes](gmail_task_indicator_mock__cld.png)

*Mock rendered in Chromium with the same color formula as the Keep pill. Sample titles are made
up. It has not been tested inside Obsidian.*

## What the vault's history shows

I replayed the vault's git history from Nov 11 to Dec 21, sampling every two hours from 07:00 to
23:00 (369 samples, 41 days), and applied each candidate rule.

| Rule | Samples lit | Days lit | Highest count |
| --- | --- | --- | --- |
| Every open Gmail Task | 100% | 41 | 13 |
| New, rotten, or replied, including Blocked | 47% | 29 | 4 |
| **Same, but actionable tasks only (recommended)** | **11%** | **21** | **4** |
| Recommended, plus the reply fix below (estimate) | 18% | 25 | 4 |

- **The number is usually 1.** Only 6 of the 42 lit samples showed 2 or more. This is a
  presence signal more than a counter, so the pill must look good and make sense at "1".
- **New email tasks are short-lived.** 32 of the 45 threads Bob filed arrived between 05:00 and
  09:00, right before the morning review. Replies during the day are where the pill adds most.
- **Rotten adds little.** The rotten part was lit in 4% of samples, and alongside unread in only
  4 samples. It is worth keeping because it costs almost nothing, but it should stay secondary.

## Is this a good idea?

**Yes, with a narrow job: "is there email news I haven't dealt with?"**

- **In favor:** the review footer's `NEW` count mixes email with everything else, and it gives
  way to other panels when another walk is selected. Nothing on screen today says "someone wrote
  back".
- **Against:** it partly repeats `NEW` and `ROTTEN`, and the bar is already crowded. Hiding the
  pill at zero answers both, and matches how the Keep and agent items already behave.
- **What it cannot tell you:** no pill means no unread email *tasks*. It does not mean an empty
  inbox. Mail you never labelled `bob` is invisible to it, and labelled mail can take up to an
  hour to arrive because `bob tick` syncs Gmail hourly.

## Adjusted requirements

| # | Request | Change | Why |
| --- | --- | --- | --- |
| A1 | "Unread" | Unread means **you haven't confirmed the task since the last message arrived**. It is not Gmail's unread flag | Reading mail on your phone clears Gmail's flag without deciding anything. Bob does not store that flag either |
| A2 | "Unread" | Includes **replies on existing tasks**, not only new tasks | A reply is the most time-sensitive case |
| A3 | "How many" | **Blocked tasks never count** | You already chose to wait. One such task alone would have lit the pill for about 15 days |
| A4 | "Unread/rotten" | **Unread leads and rotten follows.** They are never added into one number | They need different responses: read it, or decide on it |
| A5 | Show a count | **Hidden at zero** | It would otherwise be an idle icon most of the time |
| A6 | *Not requested* | **Clicking opens the next one** | A count you can't act on is a nag |
| A7 | *Not requested* | **Close the same-day reply gap** | Needed for "reliable" |

I read the red box in your screenshot as "put it here", left of the bulb. I did not read it as a
request to change the word `today`.

## Design

### What counts

Start with open Gmail Tasks (the glossary definition) that are Ready, Next, or WIP and visible in
their lane. Hidden, dependency-blocked, future-scheduled, and conflict-copy rows are out.

- **Unread:** the task is Ready and NEW, **or** its row shows the `↩` reply badge.
- **Rotten:** the task is Ready, is in the existing `rotten` bucket, and is not already unread.
  This bucket includes a "no reply yet" nudge that has come due.

Both reuse rules Bob already has, so the pill agrees with the badges and the `]s` walk. A Next or
WIP task that is merely due for its daily review does not count.

### How it looks

| State | Pill |
| --- | --- |
| Nothing | No pill |
| Unread | Filled blue, closed envelope, `2` |
| Unread and rotten | Same, plus an orange `+1` |
| Rotten only | Hollow orange outline, **open** envelope, `1` |

Fill, envelope shape, and the `+` carry the meaning, so it does not depend on color. Blue is the
usual color for unread mail and is unused in that part of the bar. In the mock, text contrast is
at least 4.7:1 in light and 6.7:1 in dark. That required darkening the light-theme ink slightly
from the Keep pill's setting (lightness 0.50 instead of 0.52), which gave only 4.3:1 on blue.

Leave out animation, red, sounds, and pop-ups. The leaf icon is also out, because freshness marks
already use it for "needs a decision".

### How it behaves

- **Hover** lists the tasks: who replied and when, what is new, and what is overdue.
- **Click** jumps to the task row, with the oldest reply first, then new, then rotten. Clicking
  again moves to the next. `⌘↵` on that row already opens the thread in Gmail.
- **Right-click** lists every task, plus "Hide until restart".
- **Opening a task does not clear it.** Confirming, scheduling, or closing it does, as everywhere
  else in Bob. Jumping never writes to the vault.
- **Commands:** "Go to next email task" and "Toggle email task indicator".

### Where it lives

Put it in **`bob-ledger-tools`**, not `bob-mail`. That plugin already has the task cache, the
freshness rules, and the reply badge. It also creates the bulb, so it can place the pill directly
before it.

Counting happens inside Obsidian from data already in memory: no `bob` process, polling, or Gmail
calls. It recounts when tasks or mail notes change, plus once a minute to keep ages and midnight
right. It stays hidden until the task cache is ready, so it never flashes a wrong number.

## The two reliability gaps

**1. Same-day replies on Next and WIP tasks are never flagged.** `[fresh::]` stores only a date.
If you confirm a task at 08:11 and a reply arrives at 08:33, both carry the same date, so Bob
treats the reply as seen. Ready tasks are safe because sync marks them with
`[unblocked:: today]`. Next and WIP rows are deliberately left alone
(`hold.rs`, test `h11_unheld_next_stays`).

- *Evidence:* I saw 17 incoming messages on already-open tasks. Three were flagged. For 12 of the
  other 14, the confirm was committed before the reply arrived. All 12 were on Next or WIP rows.
- *Caveat:* judging by their subjects, 11 of the 12 were automated machine alerts and one was
  from a person. You may also have seen some of them in Gmail.
- *Fix:* when a counted reply arrives on an unheld Next or WIP task already confirmed that day,
  let sync write the same `[unblocked:: today]` marker. The lane does not change, every confirm
  already clears the field, and no new field is needed.

**2. A same-day reply loses its badge at midnight.** The badge requires `[unblocked::]` to equal
*today*, while the review walk accepts any date from the confirm up to today. An evening reply
therefore stops looking like a reply the next morning. This happened once in the replay. *Fix:*
use the walk's rule for the badge too.

## Alternatives considered

| Option | Verdict |
| --- | --- |
| Do nothing and rely on `NEW` and `]s` | Reasonable for new tasks, but misses replies on Next and WIP |
| Show Gmail's real unread count | Cheap (one `labels.get` call returns `threadsUnread`), but it answers a different question and brings back the inbox noise that labelling filters out |
| Add a `]m` mail walk and a letter in `[[ s t w n b ]]` | Too much for a list that is usually 0 or 1 items. Reconsider if it regularly exceeds 3 |
| Add an email group to the review footer | Disappears when another walk is selected, and that footer already drops groups when space is tight |
| One combined number | Simpler, but hides whether you need to read or decide |
| Count through a new `bob` command | Right if Mac Capture should show this too. Unnecessary for Obsidian alone |

## Build plan

1. **bob-cli: reply marker.** Extend `apply_lift` in `src/native/gmail/sync/hold.rs` to Next and
   WIP rows as described, and replace test H11. This narrows the "skip Next/Pending" rule in
   `decisions:unblocked-tasks-resurface-as-ticklers` and extends
   `decisions:gmail-reply-wait-is-a-tagged-hold`, so record a new decision.
2. **bob-plugins: badge fix.** Change the tie rule in `142i-mail-link-marks.js`.
3. **bob-plugins: the pill.** Add model, render, and runtime fragments beside the Keep ones
   (`292`–`295`). Mount it in `setupStatusBarItems()` between the review footer and Keep.
4. **Docs.** Put the contract and test cases in `docs/mail-link-marks.md`, which already owns the
   badge.

Steps 2 and 3 are useful on their own, but I would not call the feature reliable until step 1
ships.

**Test cases to pin**

| Gmail Task | Pill |
| --- | --- |
| Ready, never confirmed | unread 1 |
| Ready, reply newer than the confirm | unread 1, not also rotten |
| Next, reply the same day, marker present | unread 1 |
| Same row the next day, still unconfirmed | unread 1 |
| Same row after a confirm | hidden |
| Blocked, with a reply | hidden |
| Ready, three days since confirm, no reply | rotten 1 |
| `#awaiting_reply` with the nudge date due | rotten 1 |
| Next, due for daily review, no reply | hidden |
| Mail link only in a nested note | hidden (not a Gmail Task) |
| Mail link on a direct child bullet | counted (4 of 51 Gmail Tasks are wired this way) |
| Row in `_conflicts/`, or task cache not ready | hidden |

## Decisions for you

1. **May sync write `[unblocked:: today]` on Next and WIP email tasks?** I recommend yes. Without
   it the pill misses the replies that matter most.
2. **Should Blocked tasks stay out even when someone replies?** I recommend yes. The row's
   tooltip already says "Also: Ada replied". The cost is that a reply to a task you snoozed by
   hand stays quiet until its date.
3. **Is it right that opening a task does not clear it?** I recommend yes, to match the rest of
   Bob. If "unread" then feels wrong in use, change the word rather than the rule.

## Method and limits

- The replay is my own approximation of Bob's rules, not the plugin's code. It uses today's
  three-day review interval throughout, and two-hour sampling misses short-lived states.
- Confirm times come from vault commits, so a confirm happened at or before the time I used. A
  second confirm later the same day leaves no trace.
- The 18% figure assumes each missed reply stays lit until the task's next recorded change.
- Everything was read-only. I made no Gmail calls and changed no vault files or product code.

## Sources

- **bob-cli:** `docs/gmail.md` (Sync, Watch, Where it runs), `docs/mail-link-marks.md` (ML1–ML10),
  `docs/freshness.md` (§4, §5, §10b), `docs/tick.md`, `src/native/gmail/sync/hold.rs`
- **bob-plugins:** `docs/bob-ledger-tools.md`; ledger-tools fragments `142i`, `142k`, `240`,
  `244c`, `244d`, and `292`–`295`
- **Decisions:** `ready-is-freshness-gated`, `gmail-reply-wait-is-a-tagged-hold`,
  `unblocked-tasks-resurface-as-ticklers`, `review-attention-follows-the-walk`,
  `task-lanes-are-sticky`
- **Prior research:** `202610/gkeep_inbox_footer_indicator/gkeep_inbox_footer_indicator__final.md`
- [Obsidian: Status bar](https://docs.obsidian.md/Plugins/User+interface/Status+bar): custom items
  are desktop only, with a default gap between items
- [VS Code: Status bar guidelines](https://code.visualstudio.com/api/ux-guidelines/status-bar):
  short labels, one icon, no custom colors. I depart from the last point to match Bob's existing
  tinted Keep pill
- Gmail API: [label counts](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.labels)
  and [quota costs](https://developers.google.com/workspace/gmail/api/reference/quota)
  (`labels.get` costs 1 unit)
