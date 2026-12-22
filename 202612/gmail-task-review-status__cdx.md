# An envelope for Gmail tasks in Obsidian

**Design research for `bob.md#^gmail-task-indicator` · cdx · 22 December 2026**

Put **✉ 6 (3 new)** beside the inbox tray. Six Gmail tasks need a decision in Bob. Three have never been confirmed. Press the envelope to go to the first of the six. Reading a thread leaves the count alone. Confirming its task can lower it.

Gmail tasks scatter across projects. A count earns its space if Bryan can predict **which action will make it fall**. The task title asks for “unread/rotten” and its child asks for unread *email tasks* at a glance. I would count Bob review work. Here is a quick way to check that interpretation.

## What makes the number fall?

| What Bryan does | Gmail read state | Bob review state | Proposed display for this one task |
|---|---|---|---|
| Reads an email on the phone, labels it for Bob, and Bob files a Ready task | Read | NEW | ✉ 1 new |
| Opens it again with the existing Gmail shortcut | May be read | Still NEW | ✉ 1 new |
| Confirms the Ready task today with Alt+F | Independent | Fresh | Hidden |
| A week later, its seven-day review interval expires without another message | Still read | ROTTEN | ✉ 1 to revisit |
| Sends a counted reply and Bob applies a future wait | Independent | Blocked | Hidden |
| The other person replies and sync lifts the hold on the previously confirmed, eligible task | Either | RESURFACED | ✉ 1 to revisit |

If reading on the phone should clear the first row, **choose the Gmail-label alternative below**. That is the cleanest test of intent. If confirming what to do should clear it, Bob already has the right signal. A new message on a still-fresh task will be invisible here unless Bob makes the task due. It cannot replace a new-mail alert.

### Proposed changes to the request

1. **Name the feature “Gmail tasks to review.”** Use “new” for unconfirmed tasks and “to revisit” for previously confirmed work. Never label these counts “unread.” Bob records decisions, and opening a note or Gmail is an unreliable proxy for making one.
2. **Include returned tasks.** Bob's ROTTEN dashboard bucket includes both age-expired tasks and TICKLER returns. A strict ROTTEN walk-tier filter drops replies, reopens and follow-up nudges. A nudge can arrive with no reply at all, so call it a return. Keep the distinction in the details.
3. **Give the icon one safe action.** Reveal the actual task. No dismiss, Gmail mutation, stamp, sync, new bracket walk or default hotkey. Keep Meta+Enter for opening the conversation from its row.
4. **Start on desktop and disappear at a verified zero.** This matches the neighboring intake controls. Obsidian [supports custom status bar items on desktop](https://docs.obsidian.md/plugins/ui/status-bar). A mobile substitute would need its own placement decision.

## Why the obvious shortcuts disagree

I queried the named task and its children with `bob query`, then took a read-only sample using the installed `bob 0.10.0+138.g42dfd96`. I made no live Gmail requests. The attachment reference was `img/20261221_151942.png`. Bob confirmed its origin, but SASE could not open the vault checkout under the host's 20 GiB free-space requirement. I could not inspect that screenshot. The layout below follows the plugin source. It still needs comparison with the screenshot and an in-app fit check.

| Signal in the sample | Count | Why it matters |
|---|---:|---|
| Saved threads from offline `bob gmail list -a -f json` | 51 | This includes history. |
| Saved threads with `turn: yours` | 44 | Last speaker says nothing about task confirmation. |
| Open tasks matched to indexed notes by full path | 5 | They lived in three notes. All five had stamps. Three were blocked. |
| Of those five, in `gmail_inbox.md` | 0 | A file counter missed every match. |
| Of those five, due in Bob on the sampled local day | 0 | Even four open tasks with `turn: yours` contributed zero. |
| Of those five, due with the same files and the clock advanced seven days | 2 | Both aged into ROTTEN. A file-change-only implementation would miss this. |

**Method and limits.** I used a Dataview TASK query for uncompleted `#task` candidates with links or children, checked open boxes, extracted own-line and direct link-only full paths, matched the offline list, and joined to the unlimited `bob freshness list -f json` by note and line (Dataview line + 1). The CLI reported local 2026-12-21. I also used `BOB_NOW=2026-12-22T11:00:00` and `2026-12-28T11:00:00` for read-only comparisons. The first override still gave zero. Treat these numbers as a sample only. The offline index had no duplicates or malformed skips. Dataview reported ambiguous names and freshness warned about stamp placement and a Today link. I used full-path matches only. Short links and loosely typed mail notes can fall outside this check. No private titles, IDs or senders are needed to reproduce the design tests.

## How it should look and feel

```text
Review 4/18   NEW 2/3   …          [Keep] › [inbox] 4    ✉ 6 (3 new)     [agents]
Today 2/4   BUILD   …                       [inbox] 4    ✉ 2 to revisit  [agents]
Review clear                                                [inbox] 4    [agents]
```

This is a placement sketch. The right-hand group stays together as the walk changes. At zero the remaining controls close the gap. Use one `addStatusBarItem()` with one native button, mounted after Keep/inbox and before Agents in Ledger Tools. It stands alone even when Keep is hidden or no walk is selected. The Keep chevron belongs only to Keep's intake path. An inbox task can also be a Gmail task, so never sum the two indicators.

| Known state | At rest | Meaning |
|---|---|---|
| New only | **✉ 2 new** | Both await their first confirmation. |
| Mixed | **✉ 6** (3 new) | The leading number is the total. Parentheses make the subset explicit. |
| Previously confirmed only | **✉ 3 to revisit** | No new tasks. Time or a return made three due. |
| None | No item or gap | The completed local check found zero. |
| Not ready or failed | **✉ —** | No trustworthy count. Explain “Indexing Gmail tasks” or “Gmail task count unavailable” on focus. |

**Use the shape and weight of the inbox control.** Draw the built-in Lucide `mail` outline via [Obsidian’s setIcon](https://docs.obsidian.md/plugins/ui/icons), about 1.05 em, with 0.3 em to the total. Set the number in 600-weight tabular figures at the existing UI size. Keep the parenthesis and words regular weight. Use normal text for the number and quieter, contrast-tested ink for secondary copy. Give the envelope the footer’s normalized NEW red when there are new tasks, TICKLER blue for returns, otherwise ROTTEN orange, in that order. Match the local theme, including forced colors. No red bubble, logo, pulse, filled pill or permanent border. On hover show the native hover surface. On keyboard focus use the neighboring two-pixel accent ring.

**Space is a real cost.** I measured glyph advances with 12 px DejaVu Sans regular and bold, adding a 13 px icon, 4 px gap and 8 px padding. `6 (3 new)` took about 84 px, `2 new` 62 px and `3 to revisit` 90 px. Two labeled counts (`3 new · 3 back`) took 114 px. A bare `6` took 33 px but hid the answer to the primary question. These are sizing estimates. Test the actual Mac font with the fullest footer. Keep a single line. Under real space pressure preserve the total and shorten the secondary copy first. Drop to the envelope and total only as a last resort. Keep the full breakdown accessible in every size. Never truncate a digit or change the leading number's meaning.

**Hover and focus** should show the same brief explanation as the accessible name and description, with zero categories omitted and correct singular forms.

```text
6 Gmail tasks to review
3 new · 2 returned · 1 stale
Go to first task
```

Leave sender, subject, excerpt and note names off the bar and tooltip. Let the whole item respond to click, Enter and Space. Offer the same action as **Go to first Gmail task to review** in the command palette, including a clear or unavailable result when invoked without a count. Use the existing session toggle convention for hiding the item. The command still works while hidden. Keep text legible at [4.5 to 1 contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html), carry meaning [without color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html), and aim for a [24 CSS pixel target or equivalent spacing](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html). Use [native button behavior](https://www.w3.org/WAI/ARIA/apg/patterns/button/). Avoid repeated live announcements on every cache update.

## One definition for both the number and the destination

Start from the same ordered, answered-row-adjusted review snapshot the footer uses. Take entries whose **bucket** is `new` or `rotten` and whose task block satisfies the Mail Close Card's Gmail predicate. Split by **state** for the detail. Keep the existing order. In pseudocode, with a complete classification for this snapshot,

```js
const due = projectedMemo.queue.filter(row =>
  (row.bucket === "new" || row.bucket === "rotten") &&
  gmailRows.has(row.path, row.line)
)
const total = due.length
const first = due[0]
const detail = tally(due, "state")  // new, resurfaced, rotten
```

Here `gmailRows.has(path, line)` denotes a lookup by both values within this snapshot. Each physical row contributes once. Two tasks sharing a thread count twice. One task linking two threads counts once. Two identical lines without block IDs are distinct. Never collapse by title, thread, link count or the bare block ID. For navigation carry path, one-based line, optional block ID and original Markdown. Convert to the zero-based editor line exactly once.

- **Freshness decides eligibility.** Ordinary Ready NEW, RESURFACED and ROTTEN states count. A visible Ready `^prj` with any of those states still counts in PROJECTS. PRE/POST checklists, WIP, Next and recurring reviews have no qualifying bucket. Let the evaluator handle Today, snoozes, dependencies, hidden rows, schedules, exclusions and local dates. There is no additional test on `#awaiting_reply`, last sender, URL, priority or inbox residence. The `s` mark can stay lit with no envelope.
- **The task's own links decide identity.** Require an open `#task` with at least one real wikilink on the row or an immediate link-only child to a resolved note with `type: "[[mail]]"` or nonempty string `gmail_thread_id`. Check all eligible links. Strip aliases and fragments for resolution. Prefer exact vault paths, then unique case-insensitive basenames. A missing or ambiguous link contributes nothing once indexing is complete. A later valid link still wins. Exclude fenced examples, inline code, embeds, raw Gmail URLs, struck child links, nested notes, prose children and links to another task that itself links mail. Missing `gmail_url` can disable opening Gmail without disqualifying the task.
- **Actions stay separate.** Activation revalidates the first displayed task and reveals it in Obsidian. If already there, just focus it. Use normal jump history. Don't call the generic next-review command, which can land on a non-mail row, or change the selected walk. Existing Meta+Enter can open Gmail where its hint is live. Review, link, schedule and close gestures keep their ordinary behavior, including the close confirmation.

**Source trail.** See `docs/mail-close-card.md` § What a Gmail Task is, `src/native/gmail/close_guard/predicate.rs`, `src/native/gmail/sync/scan.rs`, `src/native/vault_links.rs`, `docs/freshness.md` §§4–5 and UB16–UB19, `docs/gmail.md` §§ Watch and Reopen, `docs/mail-link-marks.md` and `docs/walks.md`.

**Governing decisions** include `decisions:task-block-anatomy`, `decisions:gmail-reply-wait-is-a-tagged-hold`, `decisions:unblocked-tasks-resurface-as-ticklers`, `decisions:ready-is-freshness-gated`, `decisions:recurring-occurrences-walk-when-due`, `decisions:review-attention-follows-the-walk` and `decisions:answering-advances-the-walk`. I inspected bob-cli `7b06d7950` and bob-plugins `58aabc22`.

## Implementation in Ledger Tools

**Keep the first release in bob-plugins.** Ledger Tools already owns the review data, mail marks and neighboring controls. Leave the CLI, Gmail sync, Mac app, task format and `bob walks` schema alone. There is no reason to poll Gmail, spawn a vault scan on focus, store another read flag or require a migration.

1. **Mount separately.** In `plugins/bob-ledger-tools/src/294-keep-inbox-indicator.js`, extend `setupStatusBarItems()` with an independently guarded setup call. Follow `292–295` for model, DOM, lifecycle and command separation. Leave Keep's remote checks independent. Put new fragments in `src/fragments.json`, install the mixin in `310-install-methods.js`, and scope CSS beside `.bob-keep-inbox` in `styles.css`. Reuse one DOM node. Keep rendering isolated from the current walk panel, its overlays and the mail-link-marks toggle.
2. **Share the review input.** `100-freshness-evaluate.js` defines the buckets. `110-freshness-queue.js` includes state, bucket, original Markdown and source location but no child text. `226/227` build and publish the memo. `240-plugin-freshness-status.js` applies `freshnessProjectAnswered` using navigation's `reviewWalk.answers()`. Feed the indicator the same projected input before route-specific returns, including while the walker is hidden. Reuse that projection's expiry and the existing refresh scheduler. A cursor-only repaint must never launch classification or a synchronous full memo rebuild. The dashboard helper in `230-plugin-freshness-api.js` is useful for readiness checks. Its visible queue filters to resurfaced and rotten rows, so taking it alone loses NEW.
3. **Share the predicate, skip close orchestration.** Extract the pure membership helpers from Navigation Hotkeys' `061-mail-close-model-twin.js` into matching source fragments in both plugins with a byte-parity test, following the repository’s twin convention. Exercise both against `tests/fixtures/mail_close/vectors.json`. The build confines fragments to each plugin's `src/`. The existing `mailCloseGuard.classify` in `063-mail-close-guard-api.js` expects an actual close transition, reads extra mail content and can turn errors into an empty list. The `142k-gmail-open-hint.js` open hint requires a usable URL and recognizes extra navigation hops. Neither is the counting contract.
4. **Bound work by the due candidates.** Group by source path. For changed groups, take one [cached read](https://docs.obsidian.md/plugins/vault) per note off the paint path, use `080b-task-fences-twin.js`'s `taskMarkdownIndex` to identify live lines and direct parents, and check the row still matches. Pass the eligible children and actual line to the predicate. Resolve links from a shared path/basename index and cached frontmatter. Avoid enumerating every Markdown file per link. Cache row identities, candidate targets and membership facts only in memory. Invalidate on a source edit even when its checkbox line stays identical. Target frontmatter edits, renames, creates, deletes and newly ambiguous stems must also invalidate matching candidates, including former misses.
5. **Publish atomically.** Coalesce vault, metadata, Tasks and Today changes. Reuse local-day rollover and check the day on resume. Track the memo generation, source/target changes and answer projection. Drop late results, run one trailing refresh, and dispose listeners and pending work on unload. Require usable Tasks data, Warm where reported, Today readiness and resolved metadata. Unknown cache, read failure or mismatched source means unavailable, never a partial total. Keep the last complete view through a short coalescing interval, guard clicks while updating, then show the dash if still uncertain. Recover automatically. A settled broken link is a known miss. A cache still loading that link is unknown.
6. **Revalidate on activation.** Check the current projection, source block including children, and mail target again. Navigation Hotkeys' `480-review-jump-and-nav-api.js` has the `resolveReviewQueueLine` pattern for exact line or a unique unchanged match. Use it as a model, with a live-context check even for an exact line. If the selected task changed, disappeared, became ambiguous or lost its wire, refresh and say “Gmail tasks changed. Try again.” Never open a different task silently or create a missing file. If the number stays equal but the first task changes, update the destination too.

## What the test caught

I ran a disposable 17-task vault with the CLI test status settings, a fixed local day of 2026-12-22, three synthetic mail notes and one Today link. I joined the actual schema 16 `bob freshness list -f json` result to the existing JavaScript `mailCloseVectorPredicate`, injecting note identities and each candidate's source children. The 17 shared predicate vectors separately passed for both verdict and ordered notes. This tests the definition. Live event timing and Obsidian rendering remain untested.

| Candidate rule over that fixture | Result | Explanation |
|---|---:|---|
| Every Gmail task in the walk | 9 | Also counted a WIP, a Next and a recurring review. |
| Walk tiers NEW and ROTTEN only | 3 | Two ordinary new rows plus one age-expired row. |
| Add the TICKLER tier | 5 | Recovered a same-day unblock and a scheduled nudge. |
| **Use review buckets** | **6** | Recovered the Ready project task. Three new, two returned, one stale. |

Changing only the direct mail child to a prose mention took six to five. Also confirming one new row took five to four. Removing one of two mail links on a still-linked task kept six. Making two tasks identical and ID-less still gave six. These are useful permanent regression cases.

### Before shipping

Add focused tests alongside `scripts/test-ledger-tools-freshness-queue.cjs`, `test-ledger-tools-keep-inbox.cjs` and `test-navigation-mail-close-vectors.cjs`. In particular, simulate cold start → ready zero, a failed target read → recovery, changed child with unchanged task key, a rename into ambiguity, out-of-order reads, a pending review answer, sleep across midnight and unload during a read. Assert no writes, no network, no subprocess and no new reads on cursor movement. Check that the count and first destination always come from one snapshot.

Use `npm run build`, `npm run build:check`, the focused tests, `npm run validate` and `npm run docs:check` in the plugin checkout before deploying through `bob plugins sync`. In desktop Obsidian, check light, dark and high contrast, 100% and enlarged UI, narrow windows with Keep and Agents present, every walk and no walk. Test zero, one, mixed and three-digit counts. Watch whether Bryan can say **how many need review and how many are new** without hovering. Then click during a task move, use Meta+Enter, confirm a task, and verify only the real review action reduces the number.

## When literal unread is the better product

Gmail's [label model](https://developers.google.com/workspace/gmail/api/guides/labels) puts `UNREAD` on individual messages. A thread can have an old unread message and a read latest reply. Bob's `turn` records the last counted speaker. `bob gmail list --remote` computes the positive difference between live and saved message counts (`src/native/gmail/list.rs`, `read_remote_counts`). Marking a message read can change neither value. The offline list exposes no current unread flag.

If phone or browser reads should change this indicator, define **open tasks linked to any thread with at least one unread message**. Decide explicitly whether to count old messages, automated mail and blocked work. Deduplicate by task after joining identity by account and thread. Have Bob obtain label snapshots through its existing authenticated sync path with an observation time and unknown/error states. Verify label-only transitions, including marking unread again. A history-based approach needs [recovery when Gmail history expires](https://developers.google.com/workspace/gmail/api/guides/sync). The plugin should only read the result and distinguish stale from zero. Keep stale-task review separate, since a task can satisfy both and each count clears differently. Choose this larger scope if mailbox parity is the measure of success.

## Recommended solution

Ship **Gmail tasks to review** as one desktop Ledger Tools status button beside the inbox. Show **✉ 6 (3 new)** for six due tasks, three unconfirmed. Use the existing NEW and ROTTEN buckets, including returned tasks, intersected with the Mail Close Card predicate. Let one click reveal the first counted task without changing it. Hide the button only after a reliable zero. That gives Bryan a reason to trust the number. Each task it counts can be found and reviewed, wherever it was filed.
