# Highest-impact bob-cli task beads after epic bob-cli-x9

> **Research query:** Identify the highest-impact ready SASE task beads for bob-cli, rank the ones this swarm should fix, and recommend a sequential epic the lander can verify and close.

**Researcher:** `research.61.grk`  
**Trees checked:** bob-cli `edd11bf3`, bob-plugins `6f216e07` (2026-12-16)  
**Bead store snapshot:** 4680 beads · 483 ready tasks · 152 ready bugs · 16 in-progress epics

## Recommendation

Work **eight ready bug beads** in one sequential epic, one bead per phase, in this order:

1. `bob-cli-xe` — `bob periods brief` panics on a Work Log italic lead (small)
2. `bob-cli-xa` — direct cancel deletes authored notes under a Pomodoro link (medium)
3. `bob-cli-xb` — cancel prune turns `- [[a]], [[b]]` into `-, [[b]]` (small)
4. `bob-cli-xc` — reconcile deletes indented paragraphs under a consumed link (small)
5. `bob-cli-xd` — reconcile deletes a prose line whose completed link is a duplicate (small)
6. `bob-cli-ye` — same-note Task Split always rolls back (small)
7. `bob-cli-yk` — cycler Done on an unclosed `[cancelled::` drops text (small)
8. `bob-cli-yl` — cancelling a Done task keeps stale `[completion::]` (medium)

That is the leftover **vault-text-loss and complete-breakage** set after closed epic `bob-cli-x9` (ten verified bugs, 2026-12-12..13). Every bead above still matches current source. Six are size `small` and two are `medium`, so phases implement directly. The lander verifies each fix with a failing-before / passing-after regression and closes that bead before the next phase starts.

Skip a larger mix this round. 483 ready tasks include 227 features, 40 CI failures, and 39 flakes; folding those into the same sequential epic would stall the data-loss cluster behind investigation-sized work such as `bob-cli-xp` (release-train Ubuntu hang, large).

## Ranked work list

| Rank | Bead | Type | Size | Why it is this round |
| --- | --- | --- | --- | --- |
| 1 | `bob-cli-xe` | bug | S | One Work Log row crashes every period brief that reads it (`exit 101`). |
| 2 | `bob-cli-xa` | bug | M | Direct cancel still deletes authored notes that reconcile now keeps. |
| 3 | `bob-cli-xb` | bug | S | Same `prune.rs` pass breaks the surviving list item, so Next/In Progress drop the live link. |
| 4 | `bob-cli-xc` | bug | S | Unattended reconcile deletes indented prose under a consumed link. |
| 5 | `bob-cli-xd` | bug | S | Unattended reconcile deletes a prose line, then can delete the Pomodoro that held it. |
| 6 | `bob-cli-ye` | bug | S | Every same-note Task Split in Obsidian rolls back after writing. |
| 7 | `bob-cli-yk` | bug | S | Done on a malformed `[cancelled::` silently drops the new completion date and authored text. |
| 8 | `bob-cli-yl` | bug | M | Cancelled Done lines still report a completion date to Tasks/Dataview. |

Related links already recorded on the beads: `xa`↔`xb`↔`xc`↔`xd` (shared writers), `yk`↔`yl` (shared close-field twins). Sequential phases honor those file-sharing edges.

## Epic shape for the planner

Create **one epic plan** whose phases run **one after another**. Mirror closed epic `bob-cli-x9`: one verified bead per phase, lander owns verification and bead close.

**Phase prefix and size** (description must start with the slug and `: `):

1. `xe-brief-panic:` parse Work Log stamps with `parse_task_log_stamp` in `dated_entry_text`. Size small.
2. `xa-cancel-keeps-notes:` give Task Card cancel, cancel labels, and project cancel the keep-notes rule reconcile already uses. Size medium. Requires the planner question below.
3. `xb-prune-list-marker:` stop `remove_token_and_normalize_gap` from trimming the list marker's own space. Size small. Same file as phase 2.
4. `xc-indented-prose:` treat a nonblank indented continuation as an authored note in both canceled-link and blocked-link passes. Size small.
5. `xd-duplicate-prose:` delete a completed-link duplicate only when the bullet is a dedicated link. Size small. Same planner as phase 4 (`plan_structural_changes` / `plan_duplicate_line_removals`).
6. `ye-split-rollback:` strip the line ending before `navTaskSettleLineBlockId` / identity text in `applyTaskSplitSameNote`. Size small. bob-plugins.
7. `yk-unclosed-cancelled:` strip `[cancelled::]` before appending `[completion::]`, or anchor the strip so it cannot cross a `[`. Size small. Update cycler `022` and nav `016` together.
8. `yl-clear-stale-completion:` Cancelled close clears `[completion::]` in Rust `set_close` and both JS twins; reverse Done-over-cancelled already differs across engines. Size medium. Same twins as phase 7.

**Lander (`*.land`):**

- Re-read each phase bead and its target task bead before declaring the phase done.
- Confirm a regression that failed on the parent SHA and passes after the phase commit.
- Close the **task bead** with `sase bead close <id> --note` naming the SHA and the passing test.
- Close phase beads as they complete. Close the epic only after all eight task beads are closed.
- File new defects as `PROPOSED FOLLOW-UP:` notes on the phase bead. Create no new task beads.

**Do not** mix these eight with in-progress epics `bob-cli-z0` (universal snapshots), `bob-cli-w6` (named parent for queued refs), `bob-cli-qq` (property card cabinets), or the other 13 in-progress plans. None of the eight is in those scopes.

## How a bead got into this round

![Filter that selects the eight sequential beads](ranking_filter.png)

*A ready task bead enters this eight-phase round when it still reproduces, it deletes vault text, panics a daily command, or makes a shipped gesture a no-op, and the known fix is small or medium.*

Rendered size: 754.9 × 954 px; fit scale: 86.5%. Mermaid CLI 12.0.0.

![Sequential order of the eight beads](sequential_phases.png)

*Fix the periods-brief panic, then the cancel and reconcile writers that share `prune.rs` and `structure.rs`, then the Obsidian Task Split rollback, then the paired close-field twins.*

Rendered size: 436.2 × 1000 px; fit scale: 89.3%.

## Evidence for each recommended bead

### 1. bob-cli-xe — period brief panic (small, bug, ready)

`src/native/periods/brief.rs::dated_entry_text` still slices `stamp[..4]` by byte at bob-cli `edd11bf3`:

```rust
if stamp.len() < 10
    || !stamp[..4].chars().all(|ch| ch.is_ascii_digit())
```

A Work Log row whose italic lead holds an em dash or emoji in the first four bytes panics: `end byte index 4 is not a char boundary`. The lander of `bob-cli-x9` reproduced it at `e697024a` with `bob periods brief 2026-W29 -f json` (`exit 101`). One such row anywhere in the vault blanks every brief that reads it, including ended-week and quarterly reviews.

The Rotten Log path already uses `parse_task_log_stamp`. The fix is to use that parser here and treat a non-stamp italic lead as undated text, plus a unit test whose first four bytes sit inside `—` and an emoji.

Governs daily GTD review output. Independent of the cancel/reconcile cluster, so it can land first without merge conflict.

### 2. bob-cli-xa — cancel deletes authored notes (medium, bug, ready)

`decisions:consumption-keeps-notes-and-recorded-time` already requires capture, `bob task reconcile`, and plugin writers to keep authored child notes when they consume a link-only bullet. Reconcile does that after `bob-cli-v8` / `bob-cli-x9.2` (`c137627b`). Direct cancel still calls `prune_daily` in `src/native/task_cancel/prune.rs`, which removes the dedicated link bullet **and its whole subtree**. Callers: Task Card cancel, cancel labels (`src/native/task_cancel/mod.rs`), and project cancel (`src/native/project_cancel/cascade.rs`).

Repro at `e697024a`: day file `- [ ] Later` / `  - [[tasks#^alpha]]` / `    - my authored note`; after `bob task relate -o -l "duplicate of" …`, both the link and the note are gone. Reconcile on the same shape keeps the note.

Epic `bob-cli-x9` deferred this on reviewer decision `direct_cancel_notes = no` as a **budget cut for that ten-bead epic**. It did not write a new standing decision. This round should complete the already-accepted consumption rule for the remaining writers. Update `tests/fixtures/task_cancel/vectors.json`, copy it to bob-plugins, and pass `keepNotes` at the plugin cancel sites.

### 3. bob-cli-xb — prune breaks the list marker (small, bug, ready)

Same function, next defect. `remove_token_and_normalize_gap` (`prune.rs:305`) does `prefix.trim_end()` whenever the character before the removed link is whitespace. For `  - [[a]], [[b]]` that whitespace is the list marker's required space, so the line becomes `  -, [[b]]`. The surviving live link stops counting toward Next / In Progress.

Confirmed still present at `edd11bf3`. Reconcile's `link_removal` in `structure.rs` already drops only the gap **after** the link. Reuse that rule; add a vector next to xa's.

### 4. bob-cli-xc — reconcile deletes indented paragraphs (small, bug, ready)

In `plan_structural_changes` (`structure.rs:414-427`), a dedicated canceled (or blocked) link keeps the bullet only when a **child list item** survives:

```rust
} else if subtree.clone().any(|line_index| {
    is_list_item(lines[line_index])
        && !deleted_lines.contains(&line_index)
        && !moves_away(line_index)
}) {
    BlockedLinkAction::NotesKept
} else {
    deleted_lines.insert(bullet.line_index);
    deleted_lines.extend(subtree.filter(|line_index| !moves_away(*line_index)));
```

An indented continuation paragraph is not a list item, so the bullet and the paragraph both go. Reconcile runs unattended. `decisions:consumption-keeps-notes-and-recorded-time` calls that prose an authored note. Treat any nonblank indented line the pass would delete as a note; keep removal when only blanks remain. Update the rule table in `docs/task-status-hooks.md`.

### 5. bob-cli-xd — reconcile deletes duplicate prose (small, bug, ready)

`plan_duplicate_line_removals` (`structure.rs:100-154`) records a removal whenever a bullet's resolved links already appear in an earlier open Pomodoro. It never checks `dedicated` / `only_links`. A line such as `  - wrote it up in [[tasks#^done]]` is deleted whole; an emptied Pomodoro can then disappear.

The canceled-link pass already guards `bullet.dedicated || !canceled_lines.contains(..)`. Apply the same dedicated-link test here. Check `plan_duplicate_line_removals` and the later `plan_structural_changes` completed-link path together so the two writers cannot collide with phase 4.

### 6. bob-cli-ye — same-note Task Split always rolls back (small, bug, ready)

`applyTaskSplitSameNote` (`bob-plugins` `653-plugin-task-split.js:833-841` at `6f216e07`) takes `stagedTaskText` from `taskSplitLines(after)`. `taskSplitLines` **keeps the trailing `\n`** on every non-final line (`256-task-split-plan.js:462`). `navTaskSettleLineBlockId` / `getTrailingBlockId` reject a newline, so `navResolveSettledTaskAnchor` returns null and the gesture restores the source with "Split task anchor could not be resolved; the split was rolled back".

`taskSplitStripEnding` already exists at line 470 of the same plan file and is unused at this call site. Strip before the block-ID lookup and the identity text; add a gesture test through a settled write; confirm once in live Obsidian.

Filed by `bob-cli-y6.11.1.land` as independent of the birth-minute epic. Same-note split is a complete no-op today.

### 7. bob-cli-yk — Done drops text on unclosed `[cancelled::` (small, bug, ready)

Cycler `022-task-close-fields-twin.js` (copied to nav `016`) still uses:

```js
cancelled: /[ \t]*\[cancelled::\s*[^\]\n]*\]/g,
```

Done re-appends `[completion:: date]` and then strips `[cancelled::…]`. On `- [ ] #task Unclosed [cancelled:: oops` the strip runs through the new field's `]`, so both the completion date and the authored word `oops` disappear. Reproduced by `bob-cli-y6.land` on bob-plugins `1b03da71`; the regex is unchanged at `6f216e07`. The twin copies and `task_close_fields` vectors must move together.

### 8. bob-cli-yl — Cancelled keeps stale `[completion::]` (medium, bug, ready)

The same twins document the current rule in the file header: "Cancelled keeps any `completion`". Rust `set_close` for `CloseStatus::Cancelled` only upserts `[cancelled::]` and never strips `[completion::]`. After a Done→Cancelled cycler close the line carries both fields (and a double space). Dataview and Tasks still see a completion date.

`decisions:task-lines-carry-birth-and-close-minutes` says Done and Cancelled share one `[closed_at::]` and that `[completion::]` / `[cancelled::]` stay date-only Tasks fields. It does not say a cancelled line may keep a completion date. Planner question: **Cancelled close clears `[completion::]`** (recommended), and Done over `[cancelled::]` clears the cancelled field in **both** engines (JS already re-appends that way; Rust does not). Phase 8 updates Rust `task_close_fields.rs`, both JS twins, and both fixtures after phase 7's strip-order fix.

## Inventory and method

`sase bead stats` on 2026-12-16:

| Status / type | Count |
| --- | --- |
| Total beads | 4680 |
| Ready | 483 |
| In progress (all types) | 16 |
| Closed | 4164 |
| Task beads | 892 |
| Ready bugs | 152 |
| Ready CI | 40 |
| Ready flakes | 39 |
| Ready features | 212 (+ 15 snoozed) |
| Ready memory | 39 |

Method:

1. Listed every ready/open/snoozed/in-progress task by catalog type (`bug`, `ci`, `flake`, `feature`, `memory`).
2. Swept tasks created in the last week (123 rows, 11 already closed).
3. Read in-progress epic titles so this round would not steal work from `bob-cli-z0`, `bob-cli-w6`, `bob-cli-qq`, and the other live plans.
4. Read closed epic `bob-cli-x9` (the previous sequential ten-bug round) and every follow-up task its lander filed (`xa`–`xp`).
5. Audited `sase bead read` on the data-loss, panic, split, close-field, undo, CI-hang, and bank candidates.
6. Confirmed the eight recommended defects against current source (paths and snippets above).
7. Read `decisions:consumption-keeps-notes-and-recorded-time`, `decisions:task-log-entries-are-stamped-at-write`, `decisions:task-lines-carry-birth-and-close-minutes`, and `decisions:bob-cli-releases-ride-a-daily-train`.

Ranking weights, in order:

1. Silent vault-text loss on an unattended or common gesture (reconcile, cancel, split, close).
2. Hard crash of a daily command (`bob periods brief`).
3. Complete no-op of a shipped Obsidian gesture (Task Split).
4. Wrong task truth that readers and Dataview will treat as real (`[completion::]` on a cancelled line).
5. Known small/medium root cause so a sequential phase can finish.
6. Shared files, so neighboring beads land as adjacent phases rather than as parallel merge conflicts.

Plus-one count was **not** the primary sort. The most-corroborated open tasks are long-running flakes (`bob-cli-3w` +36, `bob-cli-s2` +13, `bob-cli-m1` +13). Those tax agents; they do not delete vault notes. `bob-cli-x9` already showed that a sequential product-bug epic can land in a day when each phase is a known defect.

## Explicit exclusions (next round or a different epic)

**CI / release train (high project cost, wrong shape for this epic)**

| Bead | Why it waits |
| --- | --- |
| `bob-cli-xp` | Release-train full Ubuntu job hangs to 45 minutes (large flake). Two hung release runs; GitHub dropped the logs. Needs a `ci/full/**` instrumented branch. Own epic. |
| `bob-cli-xu` | bob-mac-capture watchdog kills a healthy suite at 20 minutes (small flake). Known one-line policy change. Pair with Mac CI work, or a tiny follow-on tale. |
| `bob-cli-zc` | `albums::prose_rules` proptest panics on saved seeds (medium CI, +1). Deterministic once the seed is committed; current `just check` can still pass until a seed lands. |
| `bob-cli-s2`, `bob-cli-tf`, `bob-cli-fo`, `bob-cli-ul`, `bob-cli-x6` | High +1 docs/clippy/pandoc beads. `bob-cli-x9.land` already left re-check notes and the reviewer chose `close_stale_beads = no`. Re-check; close if green; otherwise a CI-green prepend phase. |

**Real bugs that lose to the eight on blast radius or size**

| Bead | Why it waits |
| --- | --- |
| `bob-cli-y4` | Plugin-run bob can read a note as empty while Obsidian saves (medium). Fails loudly and writes nothing; retry cost, no silent delete. |
| `bob-cli-yg` | Sized Pomodoro Work Log stamp uses session end, against `decisions:task-log-entries-are-stamped-at-write` (small). Wrong minute, surviving text. |
| `bob-cli-xf` | Ended-period briefs count Rotten Log step/stay/drop rows as keeps (small). Same `brief.rs` family as xe; land immediately after xe if the epic has room, else next round. |
| `bob-cli-y1` | Guarded JSON refuses `\ud83d\ude80` surrogate pairs (small, +1). Python `json.dumps` clients; Schema Card sends raw UTF-8 and is fine. |
| `bob-cli-xz`, `bob-cli-y0` | Record/album Undo refuses inverse ops (medium, y0 has +1). Edits apply; Undo is the broken part. y0 notes no live album uses inline YAML fields. |
| `bob-cli-xm`, `bob-cli-xn` | Bank check suggests unsavable match text; create form drops the candidate (medium). Weekly bank walk, leftover from `bob-cli-x9.9`. |
| `bob-cli-yh` | Cancel of a `^prj` leaves cascaded residents ungrouped (large). Needs its own plan. |
| `bob-cli-ye`'s cousins `bob-cli-xh`, `bob-cli-xj`, `bob-cli-xg` | Capture-parse/menu leftovers from `bob-cli-x9.4`. Preview/submit mismatch, no vault delete. |
| `bob-cli-cd` | Vault git still tracks `bob-emoji` after `bob-articles` was ignored (+5, reopened). Coordinated three-host `.gitignore` / `git rm --cached`. Vault-ops, not this code epic. |
| `bob-cli-ym` / `yn` / `yo` / `yp` | Native `bob query` Dataview gaps. Product correctness for dashboards; no silent ledger rewrite. |
| Features and memory | 212 ready features and 39 memory notes, including snoozed `bob-cli-zi`. Out of scope for a bug-close epic. |

If the planner wants a **ninth** phase after yl, take `bob-cli-xf` (same brief reader as xe) or `bob-cli-xu` (smallest CI flake with a known fix). Stop at eight unless master `just check` is red, in which case prepend one CI-green phase after a live re-check of `tf` / `s2` / `x6` / `zc`.

## Planner questions

Ask these in the epic plan. Recommended defaults in parentheses.

1. **`direct_cancel_notes`** — Include `bob-cli-xa` this round, implementing keep-notes for Task Card cancel, cancel labels, and project cancel? (`yes`.) This completes `decisions:consumption-keeps-notes-and-recorded-time`. The `bob-cli-x9` `direct_cancel_notes = no` answer was a ten-bead budget cut.
2. **`cancel_clears_completion`** — A Cancelled close strips `[completion::]` in Rust and both JS twins? (`yes`.) Needed to close `bob-cli-yl` without leaving Dataview a stale Done date.
3. **`deferral_keeps_notes`** — Plugin deferral prune also keeps notes under the link? (`no` this round; record as follow-up.) xa's description already splits this out.
4. **`prepend_ci`** — If live `just check` is red on master, prepend one phase that closes the currently failing CI bead? (`yes`, only after a re-check; do not assume `s2`/`tf` still fail).

## What would change this ranking

- A live `just check` that is red on master for a deterministic lib/docs failure. Then that CI bead outranks xe for phase 1, the same way `bob-cli-x9.1` led with "turn master CI green".
- A reproduction of `bob-cli-xp` with a surviving log that names one test. Then a dedicated release-train epic outranks a ninth product bug.
- Reviewer `direct_cancel_notes = no` again. Drop xa; keep xb/xc/xd; the consume/reconcile disagreement remains.

## Sources

- `sase bead stats`, `sase bead list --type task --task-type {bug,ci,flake,feature,memory}`, `sase bead ready`, `sase bead list --type plan --tier epic --status in_progress`
- Audited reads: `bob-cli-x9`, `bob-cli-xe`, `bob-cli-xa`, `bob-cli-xb`, `bob-cli-xc`, `bob-cli-xd`, `bob-cli-ye`, `bob-cli-yk`, `bob-cli-yl`, `bob-cli-y4`, `bob-cli-yh`, `bob-cli-xp`, `bob-cli-xu`, `bob-cli-xf`, `bob-cli-xh`, `bob-cli-xj`, `bob-cli-xm`, `bob-cli-xz`, `bob-cli-y0`, `bob-cli-y1`, `bob-cli-zc`, `bob-cli-cd`, `bob-cli-s2`, `bob-cli-tf`
- `sase memory read` `sase_beads.md`, `sase_artifacts.md`, `sase_sizes.md`, `roster:decisions`, `decisions:consumption-keeps-notes-and-recorded-time`, `decisions:task-log-entries-are-stamped-at-write`, `decisions:task-lines-carry-birth-and-close-minutes`, `decisions:bob-cli-releases-ride-a-daily-train`
- bob-cli `edd11bf3`: `src/native/periods/brief.rs`, `src/native/task_cancel/prune.rs`, `src/native/task_status_hooks/structure.rs`
- bob-plugins `6f216e07`: `plugins/bob-navigation-hotkeys/src/653-plugin-task-split.js`, `256-task-split-plan.js`, `plugins/task-status-cycler/src/022-task-close-fields-twin.js`
