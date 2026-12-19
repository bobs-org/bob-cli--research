# Today Walk · From the plan to the work

**Independent design research · cdx · 2026-12-19**

For `bob.md#^today-walk` in Obsidian. Decision requested on interaction, scope and implementation.

**Build the fifth walk.** Press `]t` to land on an open task in the order you planned it. Press `]]` to keep moving. Press `]T` to skip to the next Pomodoro that has work. The most useful thing about this shortcut is where it leaves you, on the editable task with its notes, dependencies and history in reach.

## Why this one earns a letter

I read the task and its children through `bob query` and confirmed the ID with `bob capture-tasks -r bob -f json` (line 68 at inspection). The requirements are a glossary strand and first-class support alongside the four walks. The notes propose `]t` and all open tasks with Task Links under today's open Pomodoros. They leave ordering, repetition, group jumps, attention and behavior after edits open.

There is a gap in the daily workflow. Link a Next task for today and it leaves the ordinary lane walk and ordinary freshness review. Now, just when you intend to work on it, the familiar stepping keys search elsewhere. The daily note and dashboard can show it. The 🍅 mark and *Go to today's Task Link* can take you back to the plan. A walk through the **definitions** gives you the missing direction. See bob-cli `docs/plan.md` §§ Today and Lanes, `docs/freshness.md` § Planned-today conformance, and `docs/today-marks.md` § Interaction.

I checked one live plan to see how often a group jump could help. The installed `bob 0.10.0+55.ge4fcad5` returned local day **2026-12-18** during this UTC research session. The read-only `bob plan -f json` sample contained the following shape, with titles and paths omitted.

| Ledger entry line | Distinct open tasks | Walk positions | First stop via group jump |
| ---: | ---: | ---: | ---: |
| 104 | 1 | 1 | 1 |
| 106 · exempt PLAN | 1 | 2 | 2 |
| 108 | 2 | 3–4 | 3 |
| 111 | 4 | 5–8 | 5 |
| 116 | 2 | 9–10 | 9 |

Those **10 stops spanned four files**. The budget showed **9/13**, because the exempt entry contributed zero budget links. All five entries were queued. A running-only walk would have had zero stops. From task 6, `]T` buys a direct jump to 9 and `[T` goes to 3. This is one snapshot, useful for checking the design, insufficient to infer daily averages. Even `^today-walk` itself was In Progress but absent from this snapshot's `today_tasks`. A checkbox cannot answer the membership question.

### Alternatives and trade-offs

| Approach | Best use | Cost for this task |
| --- | --- | --- |
| Follow links from the daily note, or add a picker | Find one task by sight or name | Each comparison takes a return trip or another choice. Keep both as complements. |
| Add TODAY to `]w` | Save a selector slot | Changes an established off-plan walk, mixes planning with execution and breaks its count relationship to the dashboard. |
| Visit each link or sort by running entry, project or priority | Audit each occurrence or favor a work category | Repeats destinations, changes rank when the clock starts, or splits one handwritten Pomodoro across jumps. |
| Dedicated `t`, grouped by physical entry | Repeatedly visit planned work in context | One new letter and one more panel to maintain. Use the existing selector, status item and landing machinery to contain the cost. |

## Requirements I would clarify or adjust

1. **One stop per distinct task.** Its first qualifying link owns its place. All other occurrences are context. This follows `decisions:today-is-read-from-the-ledger` and the identity rule in `decisions:consumption-keeps-notes-and-recorded-time`.
2. **Make uppercase mean Pomodoro.** Each occupied open entry is one group, even with a repeated name, multiple types or no name. Entries holding only duplicate destinations disappear from the group cycle. There is no extra mode for running work.
3. **Give Today full navigation parity and quiet attention.** Like `n`, `t` is useful whenever selected. Simply having plans is normal. A permanent dot would compete with due review, lane excess and waiting bank rows. Keep `bob walks` schema 1 and Mac marks at `s/w/b` (`docs/walks.md`, `decisions:review-attention-follows-the-walk`). This keeps the implementation in Obsidian.
4. **Leave advancement explicit.** Completion, unlink, release, snooze and moves update membership through their existing writers. Today never pulls the cursor away afterward. `]]` is the cheap next action. A successor jump or move retains the focus it earned. Revisit auto-advance only if repeated use shows the extra key outweighs the cost of losing your place.

## What the user sees

Append `t` so the existing four letters retain their order and indices. The selector always allocates all five slots. Parentheses stand in for the existing sliding highlight. The example names are invented, using the measured group sizes.

```text
Off a task
🍅 Today 10 tasks  ·  5 Pomodoros  ·  ]] next task                   [[ s w n b (t) ]]

On the second task in BUILD
🍅 Today 6/10  ·  BUILD 2/4  ·  Queued  ·  ]} next Pomodoro  ·  CALLS 2   [[ s w n b (t) ]]

After the same entry starts
🍅 Today 6/10  ·  BUILD 2/4  ·  Running 09:20–09:50  ·  ]} next Pomodoro

Compact                                    Minimum
🍅 Today 6/10  ·  BUILD 2/4                 🍅 Today 6/10
```

**The position is an address.** “6/10” means the sixth of ten currently reachable definitions. “BUILD 2/4” means the second task in that entry. The session time belongs to the owning entry, independent of the task's lane. Show the other groups in order, starting with the next one and wrapping. The example shows room for only one. Hover exposes full group names, counts, positions, the next group in each direction and extra occurrences. Reserve the meter slot for a useful fact such as the occupied Pomodoro count. Never imply completion or show the budget denominator here.

On landing, replace the previous walk notice in place. Keep the name of the work larger than its metadata. After BUILD starts, the notice could look like this.

```text
 🍅 Today 6/10                          BUILD  2/4
 ○   ○   ○ ○   ○ ◉ ○ ○   ○ ○
 Fix the parser crash
 engine  ·  Running 09:20–09:50
 ]] next task                           ]} next Pomodoro
```

- Put a small gap between groups and a ring inside the current dot. Give past and future dots equal weight. Keep `↻` for wrap. Over 30 stops, switch to the lane notice's compact bar treatment, segmented by entry with a position marker. Keep textual rank when there are too many groups to draw legibly.
- Use the existing 🍅 silhouette as the single warm accent, tabular numerals and the host's normal title ink. Keep session text readable in monochrome. A merged name remains intact. For unnamed entries use the existing home label, time range or “Unnamed Pomodoro”. Disambiguate identical labels by occupied ordinal, e.g. `BUILD · #3`. Truncate the name before the counts and keep the full text in the accessible name.
- Shed distant groups first, mark omission with `…`, then lose extra detail, the hint and the meter before the current group. Keep the selector still. Reuse the host's 120 ms family transition, suppress motion when requested, and avoid animation on rank changes. Let the selector keep editor focus, preserve focus rings and forced colors, and announce one concise change through the existing polite status region. See [W3C on color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) and [status messages](https://www.w3.org/WAI/WCAG22/Understanding/status-messages.html).
- **Design check.** Against the light and dark preview backgrounds in `scripts/preview-walker-footer.template.html`, the raw red text tokens give 3.89∶1 and 4.38∶1 by sRGB luminance. Both miss the repository's 4.5∶1 text test. Prefer normal ink. If warm text is desired, illustrative fallback colors `#a33828` on `#f6f6f6` and `#ffad93` on `#262626` give 6.16∶1 and 8.40∶1. Measure final themed ink in the preview. The fifth selector segment costs only 1.3 em (15.6 px at 12 px). A long name like `DESIGN + WRITING 2/4` alone measured about 154 px in 12 px DejaVu Sans Bold. Fit to measured room, with no fixed character cutoff. These estimates still need a rendered Obsidian check.
## Interaction contract

| Gesture | Result |
| --- | --- |
| `]t` / `[t` | Select Today and move one definition forward / backward, crossing groups and wrapping. |
| `]T` / `[T` | Select Today and land on the **first** task of the next / previous occupied entry, even when going backward from mid-group. |
| `]]` / `[[` and `]}` / `[{` | Repeat steps and group jumps respectively. The key supplies direction. Counts work on all eight motions. `3]t` lands once, with one return jump. |
| Click `t` | Select only. Persist the letter per device and vault. Announce both key pairs in the tooltip. |
| Activate the Today footer | Run the forward repeat when ready. Never fall through to a review command. |
| `Ctrl+O` | Return to the original cursor, including within the same file. Existing 🍅 modifier-click and *Go to today's Task Link* retain their ledger destination. |

Expose four palette commands in Bob Navigation Hotkeys, for example `jump-to-{next,prev}-today-task` and `jump-to-{next,prev}-today-pomodoro`. Name the latter “Today walk — first task in next/previous Pomodoro” so nobody expects to land on a timer. Map normal-mode chords through the vault's `obsidian_vimrc.md` using the same `exmap` and `nnoremap` pattern as the other walks. Keep the palette useful independently. [Obsidian command guidance](https://docs.obsidian.md/plugins/ui/commands) and [plugin guidelines](https://docs.obsidian.md/plugins/releasing/guidelines) favor discoverable commands and caution about default hotkeys. [Custom status items are desktop-only](https://docs.obsidian.md/plugins/ui/status-bar).

**Keymap caveat.** I found no corresponding walk bindings in the Bob plugin sources. The vault query confirmed the vimrc exists but exposed no mapping text, and SASE had no registered `bob` checkout. Check all four mappings in the live vault before binding. [Neovim assigns these keys to tag navigation](https://neovim.io/doc/user/tagsrch.html). That is a potential muscle-memory conflict, with no evidence of a collision in Obsidian. Preserve a conflicting custom map and offer the palette commands until the preferred binding is agreed.

### Position after edits

Use a cursor sitting on an exact live **definition** first, then the last successful Today landing for this local date and daily path. A daily link, log, arbitrary child, embed or old line number alone cannot impersonate the definition. From those locations use the same anchor fallback. Following the link itself remains available when you want that particular row. Only the family survives restart. The footer shows a rank only on a verified cursor row. Off-row it can show the next destination from the planner in the tooltip.

- Without an origin, forward enters first and backward enters last. For uppercase these are the first tasks of the first and last occupied groups. One group cycles to its head. One row can show `1/1 ↻` without adding a redundant history entry when already there.
- If the anchored key survives a reorder, use its new position and owner. If it disappeared, keep its previous ordered keys and group boundaries in memory. Take the first still-live neighbor in the requested direction as step one. For uppercase, scan former adjacent groups in that direction for a survivor and land on its **current** group head. If no other group survives, enter from the requested end. Apply remaining steps on the new ring. New work enters the normal cycle. The slight cost is that a new insertion immediately beside a vanished anchor can wait one lap.
- Suppose the order is `[A B C] [D E]` and B closes under the cursor, leaving no live origin there. `]]` visits C, `[[` visits A and `]}` visits D. If the cursor sits on a verified E, E wins. Clear stale anchors at rollover or a confirmed empty queue. Loading alone must preserve a same-day anchor.
- On a stable snapshot, a counted move is `mod(i + direction × count, length)` on tasks or occupied groups, then choose the group head for uppercase. Use positive modulo. Cold forward starts at −1 and cold reverse at length. I checked this model against repeated single-step searches for every contiguous grouping of 1–7 tasks, both directions, all origins including cold, counts 1–15. All 53,760 comparisons across 127 layouts agreed. I separately checked 1,536 single-deletion step cases. These are model checks only.

## Which tasks enter

Adopt bob-cli `docs/plan.md` § Today, cases T1–T9 and `src/native/plan_budget/today.rs` as the oracle. The walk can reuse the existing definition.

- Read today's configured local daily note, regardless of the displayed note. Scan open top-level checkbox entries in the Pomodoros section, excluding `x`, `X` and `-`. Include timed, placeholder, exempt, off-clock, merged and unnamed entries. Take a dedicated, unfenced direct child at the first child indentation. Accept plain and embedded block links, aliases, leading 🍅 markers and same-note `[[#^id]]`. Skip mixed prose, deeper links, struck links, closed history and relationship or dependency mentions.
- Resolve to a unique open `#task` with that ID. Include Ready, Next, In Progress and even a still-linked Blocked task. Reconciliation owns any later removal. Include eligible hidden, scheduled, project, recurring, reference, checklist and daily Event Tasks. Lane visibility and Today-mark display rules would wrongly drop some of these. A snooze alone contributes nothing, even after its time passes. Wake adds the live link. A live link wins over a stale snooze row.
- Deduplicate by `path.md#blockId` in first valid ledger order. Use `entryLine` within a single daily snapshot as the group key. Equal names remain separate. Filter before numbering so ranks are contiguous. On removal of the first occurrence, the next live one becomes the owner. Keep the old mark's running-first tooltip and return-jump semantics. For a later running duplicate, say “Also running in …” in the walk tooltip.
- Keep existing review rules. An ordinary linked task leaves `w` and ordinary `s`, while linked PRE/POST chores can still appear in `s` (SP5). A Today jump never creates, clears or advances a review landing or records an answer. Independent answer gestures keep their existing rules. Relevant decisions include `decisions:task-lanes-are-sticky`, `decisions:answering-advances-the-walk`, `decisions:alt-n-answers-from-due-rows`, `decisions:successor-jump-parks-the-walk` and `decisions:task-move-never-advances-the-walk`.

### A small experiment that changes the implementation

I ran the installed CLI on a temporary synthetic vault and evaluated the actual Ledger Tools `050-plan-budget.js` and `060-today.js` helpers in Node with a simple resolver for the fixture's two files. The table gives the significant rows. The fixture also included struck, mixed, nested and closed-history controls.

| Entry line | Session | Dedicated targets in order | Stops owned |
| ---: | --- | --- | --- |
| 2 | PLAN | local prep | prep |
| 4 | BUILD queued | alias of A, closed task, hidden Next B | A, B |
| 11 | BUILD timed | embed of A, In Progress C | C |
| 14 | unnamed | Blocked D | D |
| 16 | LATER | A | none |

**Eight** qualifying links became **six** distinct JS keys. `bob plan` returned **five** open tasks in four groups and a budget count of **seven**. The JS keys still contained the closed task. More subtly, `todayLinkDetails` returned A's entry lines in order **11, 4, 16**. Assigning `details[0]` would put A in the timed group and split the queued group. Preserve the first resolved occurrence before sorting for mark display. Appending a plain note line ending in `^a` reduced the CLI result to four and emitted `today_link_unresolved` for all three A links. A task-only index cannot prove a block ID is unique across the note.
## How I would implement it

I inspected bob-cli at `771b8610` and the linked bob-plugins checkout at `6564c6bc` (Ledger Tools 1.187.42, Navigation Hotkeys 2.117.0). The installed CLI used for the experiments is identified above. Paths below are relative to each plugin's `src/` unless otherwise indicated.

### Ledger Tools owns one snapshot

Borrow the shape of `249-plugin-bank-walk-model.js` and `249a-plugin-bank-walk-index.js`. Add a frozen, guarded `api.todayWalk` v1 namespace in `170-plugin-lifecycle.js`, leaving the root API at v3. Expose `snapshot`, `plan`, `locate`, `resolve`, `anchor` and `setAnchor`. Both footer and keys use the same pure planner. Keep one ephemeral anchor, with the prior ring needed for recovery.

```text
ready      { available, date, dailyPath, revision, entries, groups, skipped }
entry      { key, path, blockId, line0, title, status, entryLine, ledgerLine, groupIndex }
group      { entryLine, label, range, running, firstIndex, count }
unready    { available: false, reason }
```

Keep ledger coordinates one-based like `today_tasks`, editor offsets zero-based. Derive ranks from filtered arrays. Build and refresh it in four steps.

1. In `290-plugin-today-and-location.js`, retain the ordered resolved links and the written targets from `060-today.js` before the mark-specific sort. Reuse the existing extraction on current daily editor text if it differs. Preserve diagnostics for unresolved links. The current `isTodayTask` is a key lookup and `todayRankOfTask` is a cache rank. Neither proves eligibility.
2. **Validate only the destinations in that small set.** On first selection or invocation, group candidate IDs by note. Prefer a consistent open editor buffer. Otherwise use a bounded set of cached reads. Scan each distinct target once for all requested IDs, including non-task duplicates. Reuse `143-today-marks.js` candidate and duplicate helpers with Markdown context checks for fences, frontmatter and inline code. Keep presentation gates such as daily-note suppression and mark visibility out of this path. This choice adds a small asynchronous warm-up (four files in the sample) and avoids a vault-wide Tasks scan or a subprocess per key. The Tasks cache may help invalidate or supply titles. Its availability need not gate a fully source-verified queue.
3. **Avoid wrong-note jumps.** The JS resolver calls `getFirstLinkpathDest`. Rust rejects ambiguous fallback basenames (`src/native/vault_links.rs`, `docs/plan.md` § Today). For walk candidates check the exact vault path first, then require a unique case-insensitive basename using a cached path inventory matching Bob's visibility rules. Skip uncertain or conflicting destinations, including duplicate IDs, with a count and source lines in the tooltip. Keep valid rows reachable. Test this stricter navigation check separately, leaving dashboard and mark policy intact.
4. Publish immutable revisions. Rebuild on daily membership **or detail** change, dirty target editor, relevant metadata or file create, rename, delete, task refresh and local day change. Also invalidate formerly missing targets on resolution. Recompute only affected notes. `todayCacheGen` guards async daily reads, and `freshnessTasksGen` catches in-place Tasks updates. Track the published snapshot independently. A placeholder starting can leave keys unchanged, so explicitly schedule the selected footer on detail-only refresh. Cancel obsolete results and unsubscribe at unload. Cursor-only paints do no file I/O. Coalesce the first command with an in-flight warm-up and recheck focus, day and mode before acting.

### Navigation owns the gesture

- Register the four callbacks in `490-plugin-lifecycle.js`. Extend both repeat tables and normalization in `546-plugin-bracket-repeat.js`, selector descriptors and text in `547*`, and `482-walk-mode-nav-api.js` to advertise `walkMode` v8. Keep `setAttention` restricted to existing families. Include empty hints, accessibility labels and repeat command descriptions. Select once at the command boundary. Keep selection on an empty day. Missing or old Ledger Tools should produce a clear update notice and leave other commands usable.
- Consume the Vim count synchronously, serialize presses, and plan each queued press after the previous landing settles. Respect the existing busy guards. Use `541-walk-landing.js` → `landOnWalkEntry` with `jumpOrigin` and a strict `resolveLine` adapter. The uniqueness and open-task behavior in `220-property-targets.js` → `findUniqueLinkPickerTargetLine` is a useful cross-check. Refuse nearby text or title fallbacks. Recheck the revision and exact destination in the editor on deferred opens. Require successful `settled` as in `549-plugin-bank-walk.js`. Only then update the anchor and show one notice. On stale identity refresh once from the original request, then stop with “Today changed · try again”. Never let a late result override a new user selection.
- Route `t` explicitly in Ledger's `122-walker-footer-host.js`, `240-plugin-freshness-status.js` (including `freshnessStatusClicked`) and `121-freshness-footer-paint.js` (modes and `data-walker-panel`). Otherwise an unknown mode can disappear, inherit review styling or invoke review on click. Preserve attention pushes, temporary overlays and the existing footer when the older partner loads. Ship the provider first or deploy the pair together.

| Situation | Selected footer and behavior |
| --- | --- |
| Loading, unresolved cache generation or indexing needed | “Today · loading…” with no stale rank. |
| Confirmed absent daily or section | “Today · no daily note” or “Today · no Pomodoros”. No creation. |
| Read failed or editor buffers disagree | “Today unavailable · retry”. Distinguish from absence explicitly. `180-plugin-plan-and-ready.js` currently returns null on both missing file and failed read. |
| Valid empty plan | “Today · no linked open tasks”. No jump, stamp or bogus victory message. |
| Some targets ambiguous or broken | “Today 5 tasks · 1 link skipped”. If none can be verified, explain the skipped links instead of claiming a clear plan. |

## Delivery and acceptance

1. Start with a shared ledger fixture and a pure planner. Compare ordered `(path, block_id, entry_line, ledger_line)` with `bob plan -f json` for T1–T9, the duplicate example above, mixed clock modes and daily events. Check SP5 and SP13 for review overlap and snooze wake. Include renamed targets, ID collisions, target-only close/reopen and identical keys after a timer starts.
2. Extend bob-plugins `scripts/test-navigation-bracket-repeat.cjs`, the walk and footer suites and `scripts/obsidian-walker-footer-e2e.cjs`. Exercise rapid same- and cross-note jumps, removed anchors, a midnight rollover mid-read, one stale retry, busy dialogs, back history and mixed plugin versions. Verify unchanged vault bytes and review state from navigation alone. Check the four actual Vim maps, counted repeats, keyboard activation and focus in Obsidian.
3. Add Today fixtures to `scripts/preview-walker-footer.cjs` at 1100, 700 and 460 px in both themes. Require readable ink, stable selector geometry across five modes, fixed height, no overflow, forced colors and reduced motion. Edit source fragments, keep each within 1,000 lines, rebuild, run unit, validation and docs checks, then deploy with `bob plugins sync` during implementation. Update both plugin guides, the API table, repeat tables and the walk-attention documentation.
4. Include the requested **Today Walk** glossary strand and update **Walker Footer**, whose four-member list becomes incomplete. Capture both in the implementation's memory decisions and regenerate via `sase memory init`. Suggested strand wording follows.

> **Today Walk** (t walk) visits each open task with a dedicated Task Link under today's open Pomodoros once, in first-link order. `]t` and `[t` step through task definitions. `]T` and `[T` move to the first task of the next or previous occupied Pomodoro. While selected, `]]` and `[[` repeat steps, and `]}` and `[{` repeat group jumps. The Walker Footer shows position. Walking leaves the plan and review state unchanged.

## Recommended solution

Ship **`]t` for the next planned task and `]T` for the next occupied Pomodoro**, with reverse keys, counts, repeats, one quiet selector letter and one contextual footer. Make the daily ledger authoritative for order and the open task definition authoritative for landing. Keep the next move in Bryan's hands. I would accept the feature when Bryan can start in another note, reach planned work, finish one task, press `]]` once and land on the task that followed it, even after the ledger and note have both shifted.
