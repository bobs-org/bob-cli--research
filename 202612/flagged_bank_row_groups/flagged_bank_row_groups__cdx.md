# Flagged bank rows · One task per conversation

Independent design research by cdx · 19 December 2026 · `bob.md#^flagged-bank-row-groups`

**I would build this.** If two identical charges look odd, the useful thing tomorrow morning is a single question with both charges a click away. “Did we pay twice at the café?” survives a night’s sleep better than two orange flags. Let Bryan mark rows while filing, see exactly what will be grouped, then create one ordinary task in Cash. Make that task the group.

The most important product distinction is between **marked** (a draft on this device), **follow-up open** (a real task), and **waiting** (a bank checkbox). They can coexist. Acknowledging a charge says it was filed. It says nothing about whether the charge was legitimate.

## What the task asks for

I read the task and its nested **The Goal** bullet with a read-only `bob query` on `bob.md`. It asks for a keymap to mark one or more transactions, a trigger that creates a “Bankroll flag task” associated with that set, and a reminder by the next morning GTD review so Bryan can ask someone about the charges. The conversation is the unit of work. There is no request to contact anyone, judge fraud, change accounting, or schedule a reminder for a particular hour.

### Requirements I would adjust

| Decision | Why |
| --- | --- |
| Interpret “Bankroll” as a bank-row follow-up. Create it in `cash.md` by default. | Vault queries found an existing Cash area, no matching Bankroll filename or alias, and the only matching list text was this request. This is an interpretation. If Bankroll is a desired name, change the caption without creating another task home. |
| Keep the two-step path. Also let the trigger **preview this row** when nothing is marked. | One suspect charge is common enough to deserve one fewer gesture. With any marks, the cursor never silently joins them. |
| Give the trigger one small confirmation with an editable, prefilled question. | A mistaken mark in another month can be easy to miss. One preview handles single and multiple rows without requiring typing. |
| Keep existing `⚑` and `!!` as manual flags. Derive a distinct follow-up indicator from task links. | This trades a literal flag visible in raw month Markdown for a single durable write, no destructive cleanup, and no stale task backlink in every statement. |
| Initially require a unique bank ID for an **exact** group. Offer a clearly separate manual reminder path for unlinked rows. | Every observed row qualifies. An unmatched typed row has no dependable identity. This narrows automatic grouping and deserves explicit acceptance. |
| Promise eligibility for the next review once saved and synced, until Bryan acts on the task. | A closed, deliberately deferred, hidden, or already reviewed task should follow normal GTD rules. This provides review visibility without adding a timed notification. |

## Evidence that changes the design

**The real rows favor exact links.** I aggregated `bob bank list -a -f json` locally. All 143 rows across two months were acknowledged, all had distinct eight-digit hexadecimal IDs, and none carried a manual flag. **16 rows in seven sets** were indistinguishable by (day, account, signed cents, payee). These are collisions in a proposed lookup key, with no implication about duplicate spending. A waiting-only feature would have reached zero rows. A fuzzy matcher could have attached the wrong evidence. No live payees, amounts or IDs appear here.

**The review path works today.** I used temporary vaults with Dataview Tasks settings, synthetic bank notes and `BOB_NOW`. The installed CLI was `bob 0.10.0+55.ge4fcad5`. I inspected bob-cli `7ad6be7d` and bob-plugins `6564c6bc`. The checkout has newer task layout code, so rerun these cases against the build that ships.

| Probe | Observation | Consequence |
| --- | --- | --- |
| Capture at `@bank` and a dry run at the actual `@cash` with synthetic links | The hub refused with `bank_holds_no_tasks`. Cash previewed one task, a drawer and two authored children, even with invented IDs. | Reuse task construction. Independently validate every row. |
| Capture in a temporary vault on Dec 18 at 19:40. Query `bob freshness list -f json` then and on Dec 19. Repeat across two months with 8- and 12-digit IDs. | Each group appeared once in `new`, lane `ready`. A control born with `%f0` stayed fresh and missed both queues. The month files were byte-identical. | Create an unstamped task. No new review tier or tomorrow job. |
| Preview `bob task tidy cash` and `bob task reconcile -d`. Change the fixture checkbox to done, canceled, then back to its original blank state. Preview archival after the keep window. | Tidy proposed zero repairs. Reconcile showed no dependency references. Review counts went 0, 0, 1. Archive selected one root for `done/cash_done.md`. | Ordinary task structure already covers most of the lifecycle. Restoring fixture bytes did not test a UI reopen gesture, which can stamp freshness. |
| Repeat an identical capture. Duplicate one bank ID in the fixture. Compare waiting and all scopes. | Reusing a task ID raised an error. The all-rows list returned both duplicate IDs and `bank check` reported `bank_id_duplicate`. A checked `!!` row appeared in the all-rows flagged count only. | A duplicate task error is insufficient as a retry receipt. Index bank IDs to **lists** of matches and reject ambiguity. |

For a repeatable check, start from the temporary vault setup in `tests/cli/capture/bank_hub.rs` and `tests/cli/support.rs::write_blocked_tasks_settings`. Pass the example question below with `@cash^bank-flag-1ae9b034`, a first-level `- **Bank rows**` and two nested link bullets indented by two ASCII spaces as one capture draft. Use synthetic matching row anchors in the month. Compare `queue[].tier` by block ID before and after changing `BOB_NOW` and the daily path. Repeat with `%f0` and a fresh task ID.

The governing records are `decisions:bank-hub-is-path-canonical-never-area`, `decisions:task-block-anatomy`, `decisions:drawers-keep-their-names`, `decisions:task-lines-carry-birth-and-close-minutes`, `decisions:ready-is-freshness-gated`, `decisions:review-walk-is-tiered` and its update `decisions:recurring-occurrences-walk-when-due`. See also `docs/bank.md` (Ownership, Matching, JSON), `docs/freshness.md` §4, `docs/walks.md`, and `tests/cli/capture/bank_hub.rs`.

## The interaction I would ship

Imagine Monday’s filing session. A charge looks familiar. Press **Ctrl+M**, then file it as usual. Another matching charge appears. Mark that one too. A small control now reads **2 marked · Review**. Open it with **Ctrl+Alt+M**. The card already contains a usable title. Type a better question if helpful, press Enter, and carry on from the same transaction.

```text
   2 marked                                      Review  ⌃⌥M
   ─────────────────────────────────────────────────────────
   ①   ☑    $12.50   Corner Cafe          Dining       Dec 18
       ☐    $38.10   Market                           Dec 18
   ②   ☐    $12.50   Corner Cafe                       Dec 18
```

```text
   ⚐    Flag for follow-up                        2 rows
        Cash  ›  New at review

   What do you want to check?
   ┌──────────────────────────────────────────────────────┐
   │ Ask whether the café charged us twice                │
   └──────────────────────────────────────────────────────┘

   ①    Dec 18   Corner Cafe          Checking    $12.50  ×
   ②    Dec 18   Corner Cafe          Checking    $12.50  ×
        ───────────────────────────────────────────────
        Selected debits                           $25.00

   Back  Esc            Clear marks       Create 1 task  ↵
```

The numbers follow marking order and disambiguate identical lines. Preview, removal and saved links share that order. Show the account label, never raw account numbers. For mixed directions, separate **Selected debits** and **Selected credits** with exact integer cents. A charge and refund should never vanish behind a zero net. These are selected amounts, independent of Bob’s period spending exclusions. Omit the subtotal for a single row.

### Key and focus contract

| Where | Action | Result |
| --- | --- | --- |
| Valid desktop bank month row, waiting or checked, or the base Category card | **Ctrl+M** or **Mark** | Toggle just that row, renumber, keep cursor, highlight and filing progress. No category, tick, jump or write. |
| Same surfaces, filing summary, or the marked-count control | **Ctrl+Alt+M** or **Review** | Open the exact set. With no marks, preview one eligible current row. On a summary with no selection, hide the action. |
| Preview | **Enter** in the title or activate **Create 1 task** | Submit once after validation. Default title such as “Check bank charges from Dec 18”. Focus and select its text for easy replacement. Enter on Remove removes only that item. |
| Preview | Remove, **Clear marks**, or **Back** | Remove updates the draft and count. Clear is explicit and reversible before dismissal. Empty selection disables Create and never falls back to the cursor. Back preserves marks and edited text for the same set. |
| After success | Stay, or choose **Open task** | “Added to Cash · 2 rows · Open task”. Stay on the same row or return to the filing card. An explicit jump records a return location for Ctrl+O. |

While on the Category card, marking a waiting row leaves it waiting. Keep filing or back out to move past it without acknowledging. Use one in-memory selection per vault session across tabs, month boundaries, filing advancement and the change from WAITING to ALL. Multiple views reflect the same set. Never require a bank walk landing. Keep marks through a canceled preview or error, clear committed marks on verified success, and make the count discoverable again at filing completion and on return to a bank note. Say **Marked for this session** on the first mark. Reload discards unsent marks. If the user returns with a changed set, show it again before reusing a title.

Use an in-card stage during filing, the same view as a dialog from the editor. Esc, q outside text controls, and Ctrl+[ back out one layer via the same handler (`decisions:q-and-ctrl-bracket-mirror-esc`). Preserve q as text in the question. Keep Enter from leaking through to a filing action on return. Ignore repeat, composing keys and stale async completions. Consume shortcuts only in the applicable context. Leave category letters, Space, /, +, -, Ctrl+Enter, Ctrl+Shift+M and bracket walks alone.

**Why these keys.** Bob Command Mode already uses Ctrl+M for ordered marks with a numbered tray (`bob-plugins/docs/bob-command-mode.md`, Sequences). Adding Alt makes the second gesture easy to remember. I ran the current Category key functions in Node with a mock `m` category. Bare m filed it, while both proposed chords collapsed to `Mod+m` and were ignored.

Dispatch exact modifiers before that fallback in `247-plugin-bank-category-card-ui.js`, including a tested Option-key path on Mac. Its modal scope consumes keys, so a palette command alone will fail. Register rebindable **Bank: mark row for follow-up** and **Bank: review marked rows** with conditional checks per [Obsidian’s command API](https://docs.obsidian.md/plugins/ui/commands). Verify native Vim, macOS and personal bindings before freezing defaults. I did not test a live keyboard.

### How it should look after filing

Keep the statement quiet. Use a small hollow pennant and an ordinal while selecting. After save, replace the ordinal with a single stroke pennant and **Follow-up ↗** in the existing Cash accent. Activating it opens the owning task. When the task closes, remove that indicator. Keep the original warning-colored `⚑` for manual flags, with “Manual flag” in its accessible label. Where both occur, show one compact pair with distinct names. If the derived index is unavailable, expose “Follow-ups unavailable” in the review control and omit unverified links.

Use the existing Category card’s typography, `--bob-bank-accent`, tabular figures and neutral debit ink. Let a single fine rule separate the action from its evidence. Keep the checkbox, subscription affordance and note caption in place. A compact inline count can sit alongside the Category header or in the month view when marks exist. Leave the walker footer, waiting meter and day badges unchanged. Even on a caret line, in Source or with decorative marks off, the selection count and commands must still work.

At narrow widths, move account and date under the merchant, protect amounts and the primary action, and scroll only the evidence list. Keep a visible focus ring, named Remove controls, a polite live count, no essential motion, and a label or shape for every color distinction. Keep Tab within the card and return focus to its invoker, consistent with the [WAI modal dialog guidance](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) and [WCAG use of color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html). On mobile, preserve ordinary task and link navigation. Desktop owns creation in this first release.

## The only persistent record

This is a synthetic example of the Markdown the existing capture engine accepted. The child indentation is shown with tabs.

```markdown
- [ ] #task Check whether the café charged us twice [created_at:: 2026-12-18T19:40] [created::2026-12-18] ^bank-flag-1ae9b034
	- **Bank rows**
		- [[bank/2026-12#^bank-11223344|Dec 18 · 1]]
		- [[bank/2026-12#^bank-55667788|Dec 18 · 2]]
```

Use a random, collision-checked task ID in the `bank-flag-` namespace (longer than this short fixture in production). The task is ordinary, open, unhidden, unscheduled and unlinked to Today, with birth stamps and **no** `fresh`, `%f`, `%f0`, snooze, priority, dependency, recurrence, `#gtd` or custom status. Its meeting with Bryan happens through `NEW` on `]s`. Opening the task or following a row link never stamps it. Once reviewed, it can stay open without remaining NEW. Show “In New” only with current evidence. A sync or indexing delay deserves truthful wording.

A standard [Obsidian block link](https://obsidian.md/help/Linking%20notes%20and%20files/Internal%20links) can target an individual list item. The short alias makes the Markdown legible while leaving amounts and payees out of generated task text. Inside the vault, the task view can show live day, merchant and signed amount by resolving each safely. Its click lands on that exact row, even while the bank walk currently skips acknowledged rows. Prefer links over embeds that expose another editable checkbox. Never copy notes, raw descriptions, account numbers, FITIDs or statement text into generated titles, logs, command arguments or commit subjects. A user-authored question can of course contain personal details.

**Membership rule.** Recognize link-only note bullets directly inside a task’s case-folded **Bank rows** drawer, with an unstruck, non-embedded target of a canonical bank month and a valid `^bank-<hex>` block. Use the owning task and current link targets as truth. Ignore aliases, display titles, prose mentions, other drawers, code, comments, logs and nested task ownership. An ordinary task explicitly given that drawer can participate. The generated task ID is a retry and navigation handle, never the sole membership evidence. No generated `LINKED FROM`, task relation, new task-child role, row field, hidden group file or bank journal event.

**Reverse lookup.** Build a disposable map from normalized row ID to current task location(s), status and member links. Scan eligible task blocks including moved tasks, independent of the due-only freshness queue. Filter closed and canceled tasks out of the active map. Treat a duplicate drawer, repeated target, missing anchor, or lost drawer on a generated task as a repair finding. Renaming the identifying drawer can break derived membership, so explain this in help. Reopening restores the indicator according to the actual task status. Archives retain the outgoing links. After merge, split or promotion, expose only demonstrable ownership and report ambiguity. Never guess based on title. The Markdown remains useful even with plugins disabled.

**When there is no bank ID.** A typed row may have a perfectly valid non-bank block ID. Import can append its own ID later. Manufacturing `^bank-…` now can change matching and replay behavior. Reject exact grouping at mark time with “No bank ID yet · Import first or make a reminder”. Offer a normal Cash capture draft with the actual day-heading link and a user-authored question, visibly labeled **Day only**. This also works for cash rows that may never match. Keep any existing marks separate and require explicit submission. Do not auto-upgrade that reminder later. If typed rows become common, revisit stable identity with the import owner before promising parity.

## Implementation that resists stale edits

Keep Bob responsible for interpretation and mutation. Let `bob-ledger-tools` handle selection, display and focus. Start with a small, versioned interface under the bank noun. These are **proposed** commands.

| Call | Contract |
| --- | --- |
| `bob bank follow-up list -f json` | Read-only active groups, current task locators, per-member resolutions, findings and completeness. Isolate this work from normal bank list, report, walks and badges. |
| `bob bank follow-up create -d -f json -i -` | Read a schema-1 JSON request on stdin with a once-generated request ID and ordered row observations. Resolve, check overlap, preview the proposed question and links, return a state fingerprint and affected path. No writes or sync. |
| `bob bank follow-up create -f json -i -` | Same request plus `expect` from preview and final plain-text question. Validate again. Return a typed outcome, current task path and ID, member count, and separate local-save and sync states. |

A row observation includes the bank ID, vault-relative month path and the identity checks below. Bob resolves all paths internally and accepts only canonical bank months. The preview fingerprint covers the selected facts, ordered membership, destination preimage and existing owners. A plain title edit need not rescan the vault. Treat the question as data, validate its final rendered task before writing, and show any required correction in place. Reject newlines, hidden tags, injected fields, block IDs and other task-control syntax. Never interpolate bank text into a free-form capture command. Unknown schema, malformed payload, missing Cash area, unsupported Tasks settings or an old CLI disable apply with a precise reason. Never create a guessed destination.

1. **Mark locally.** Use the active source parser and the card’s captured row. Keep normalized ID plus original anchor spelling, path, day, effective account, integer cents and payee as observations. Treat line as a hint. Keep one selected entry per identity, refuse known duplicates and make toggling a local operation with no subprocess. A successful category or note edit must preserve the mark.
2. **Preview the live facts.** Reconcile open editors with disk, including every pane showing Cash or a selected month. Detect divergent panes before saving. Await pending filing saves, compare generations and refuse if unsafe. Verify each ID occurs on exactly one valid top-level row under a valid day across the entire bank, with a single resolvable anchor. Reject duplicates even outside the visible month. Preserve case in actual link targets. Parse the full hex suffix, including extended IDs. Line drift is fine. Repaint ordinary checkbox, category or note changes. A changed amount, payee, date, path or account requires explicit re-review. Missing or ambiguous rows stay visible with a repair action. Never silently drop a row.
3. **Commit once.** On confirmation, freeze that selection and guard against repeat. Under the shared maintenance lock, pre-sync, reread, check existing receipts, re-plan and compare expectations. Validate read dependencies including relevant month membership, hub/defaults, task owners and Cash. Stage just the Cash insertion with capture’s actual task and drawer ordering. Reparse the result to prove one eligible task and exactly the requested links. Verify installed bytes, commit only the change and post-sync. Do not run a nested capture subprocess or patch an open editor from two writers. The lock coordinates participating Bob operations. Other editors still require preimage checks and stale-result handling.
4. **Project and recover.** Refresh task and bank surfaces on a confirmed result. Return to the same verified row or safely close the filing stage if its row vanished. Keep an in-memory index while bank views are active, invalidate on relevant edits, moves, deletes, syncs and task status changes. Coalesce reads and discard late generations. Apply always checks authoritative data. A failed lookup must never masquerade as “no open follow-ups”.

### Failure and repeat behavior

| Situation | Response |
| --- | --- |
| Same request after a double press, timeout or restart | Derive the initial task anchor from the random request ID. Look up that anchor across current and archived tasks before insisting on the old preview. Verify the expected member targets. Return the existing locator for an exact replay, even after closure. If identity or evidence is ambiguous, show the candidate and refuse to recreate it. |
| New request, same active set in a different order | Offer **Open existing**. Do not replace the title or claim the task is back in NEW. Show its real review state. |
| Partial overlap | Name the occupied rows and offer Open existing or Remove those marks. Re-preview the remaining rows. Default to one open follow-up per row. No automatic merging, extension or duplicate task. |
| Prior task resolved | Allow a deliberately new follow-up with a new ID. Reopening the old task can expose two owners. Surface both for repair. |
| Lock busy, stale target, write failed | Preserve selection and text. Show Retry or Review changes. Only claim nothing was saved after verifying that outcome. Roll back only still-owned writes. |
| Local commit succeeded, post-sync failed | “Saved in Cash on this device · Retry sync”. Clear the committed draft. Retry only `bob vault-sync`. Never repeat creation as a sync remedy. |
| Two hosts independently create before seeing one another | Pre-sync reduces the window but cannot guarantee global uniqueness. After sync show multiple owners as a conflict, with links to both. Leave resolution to a human. |
| Linked row later edited, deleted or moved | Recompute visible facts from source. If the exact link no longer resolves, show “Row unavailable” alongside the saved alias and ID. A sole same-ID candidate elsewhere can be offered for explicit repair. Keep the task open and never synthesize a replacement row. |

Use the same request ID until a definitive result. For reload recovery, retain just the opaque in-flight ID and an ordered member digest locally while apply is uncertain, then discard both after resolution. Never retain a second mutable record of the group. An unknown result must first offer **Check save**, including lookup after a lost response. This cannot prove prior creation after arbitrary manual deletion or identity rewrites.

### Where to implement it

- **Rust bank model.** Reuse `src/native/bank/{grammar,month,scan,model}.rs` and `check.rs`. Validate status, day and ownership explicitly. `model::collect_rows` is a projection. Reusing the single-value ID map in `ack::plan_ack` would lose duplicate evidence. The JS bank ID regex is case-insensitive even for the prefix, whereas Rust’s `split_trailing_bank_id` strips literal lowercase `bank-`. Add shared parity fixtures.
- **Rust task integration.** Use `note_tasks.rs`, `task_anatomy.rs`, `task_block_layout.rs` and `task_dependencies::block_link_spans`. Share the typed birth and placement path in `capture/plan.rs` and `capture/sections.rs`, including `canonicalize_new_task_block`. Reuse `host_catalog/txn.rs` and the guarded plan pattern in `bank/import_run.rs`. Capture’s own `commit.rs` explicitly limits its preimage checks to optimistic protection. Keep existing bank schema 1 and freshness schema 16 untouched.
- **Obsidian.** In `plugins/bob-ledger-tools/src/`, use `241i` and `241o` for source, `241k` for commands, `241p/q` for decorations, `245–248` for the keyed Category stage, and the `248e` guarded session and editor-save pattern. Follow `241j` for cached reads. Add focused fragments to `fragments.json`. Do not hand-edit generated JS. Existing “Toggle bank marks” controls decoration, so avoid using that label for selection. Leave `task-status-cycler` and `bob-navigation-hotkeys` in charge of their current gestures.

## Alternatives and release tests

[YNAB’s flags guide](https://support.ynab.com/flags-a-guide-Skh8Xb4kj?mobile-help=true) explicitly describes marking transactions for partner discussions and selecting multiple rows. Borrow the selection pattern. A color label still requires someone to go searching. Bob already has a reliable place to ask the question tomorrow.

| Approach | Benefit | Decisive cost here |
| --- | --- | --- |
| Just toggle `⚑` or add a flagged bank walk | Tiny and familiar | No guaranteed NEW task. A boolean cannot represent several separate conversations. |
| Create one task per transaction | Exact one-to-one links | Duplicate charges become duplicate review work. |
| Write flags and task backlinks across months | Both directions visible in raw text | More writes, risk around authored tails and stale editors, ambiguity about clearing existing flags, extra work on close, move and archive. |
| Separate case note or journal | Rich history and additional states | Two lifecycles and a reconciliation problem. Revisit only if users need dispute histories independent of tasks. |
| Prefill ordinary capture from the plugin | Fast prototype with working review behavior | It accepts broken links. Keep this as a prototype until the guarded row resolver exists. |

**Build in two slices.** First prove the typed planner, task projection and transaction in a disposable vault. Then add the desktop editor and Category card together. A feature that forces Bryan to leave the filing session misses its best moment.

**Release gates**

1. Two visually identical charges, one checked and one waiting, selected across days or months. File or annotate one after marking. Confirm once. Resolve each link, see one NEW item now and the next morning in both CLI and `]s`, then close the task. Original flags, amounts, waiting state, categories, links and journal show zero changes attributable to grouping.
2. Exercise an ID-less row, 12-digit ID, duplicate anchor, fenced example, invalid checkbox, child bullet, conflicting editor buffers, inserted lines, changed cents, missing month, stale Cash, unsafe title and unavailable CLI. No partial group or silent retargeting.
3. Test a held shortcut, repeated Enter, lock contention, failure before commit, timeout after commit, post-sync failure, cross-host duplicates, task move, archive and restore. Check one local task per confirmed intent and truthful recovery messages.
4. In real Obsidian test Vim on/off, a category bound to m, text inputs, keyboard-only removal, focus return and screen-reader announcements. Inspect light, dark, forced colors, narrow panes and long names. Measure local mark response and warm/cold preview latency separately. No full vault work per mark, cursor movement or title keystroke.

The evidence here covers current CLI behavior and selected pure UI functions. The proposed writer, visual design, end-to-end gestures and multi-host behavior still need implementation and testing.

## Recommended solution

**Build “Flag for follow-up” as a short selection gesture that creates one Cash task with a Bank rows drawer.** Mark while filing, review once, and return to the same row. Keep the bank statement untouched. Let the open task supply the row indicator and let the existing NEW tier supply the reminder. Start with exact bank IDs, make the day-only alternative explicit, and spend the engineering effort on correct links, safe retries and a calm return to filing.
