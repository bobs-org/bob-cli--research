---
title: "Reparenting references: one residence rule, two engines, every gesture"
author: cld (research swarm 8b)
date: 2026-12-07
question: >
  Should Bob add `bob ref reparent` and reuse its logic so a reference note follows its
  reading task when the task moves (for example with Ctrl+Shift+M)? Which other
  interfaces should change, and what is the best design?
---

# Reparenting references: one residence rule, two engines, every gesture

## Short answer

Yes, build `bob ref reparent`, but not as the place where the "the note follows the
task" logic lives. Bob already treats the reading task's location as the truth about
where a reference lives. The frontmatter `parent:` is only a copy, and today only the
Mac's `bob ref scan` updates it, up to six hours later. What is missing is a single
**residence rule**: whenever a reading task moves, the same write batch also repoints
the reference note's `parent:` and its managed embed. That rule belongs inside the two
engines that already move tasks: the Rust task-move engine and the JavaScript one
behind Ctrl+Shift+M. `bob ref reparent` then becomes a thin front door that:

- resolves the reference and its parent,
- handles every reading-task state (live, archived, or no task),
- moves the task (or edits frontmatter), and
- reports the result.

Your plan covers half the problem. Yesterday's incident (the bob.md task
`^fix-weird-state`) went the other way: the frontmatter `parent:` was edited, and the
scan silently put it back five minutes later. Moving tasks better would not have
prevented it. The design below therefore also routes every **reference-side** gesture to
the same operation: Ctrl+Shift+- on a ref note, the Ref Card's "Lives under" row, a new
Bob Refs card, and an offer after a raw YAML edit.

The recommended solution is in [§8](#8-recommended-solution).

## 1. How reference parents work today

### 1.1 The model

- A modern (v2) reference note `ref/<type>/<stem>.md` has one reading task,
  `- [ ] #task #ref [[ref/<type>/<stem>|Title]] … ^ref-<slug>`. It lives in an area,
  project, or inbox note's `## Tasks`. After it closes, it may be archived to
  `done/<parent>_done.md`.
- The note body carries a managed embed `![[<residence>#^ref-<slug>]]` one blank line
  below the H1. The frontmatter carries `parent: "[[<residence>]]"`.
- **The residence is the truth.**
  - `bob ref list` reports `parent` from the task's location, not from frontmatter
    (`src/native/ref_library/mod.rs:425-451`).
  - The scan renders frontmatter `parent` from the residence
    (`src/native/highlights_ref/projection.rs:21-25`). It keeps `parent` out of its
    stored sync base and hash so a refile never looks like a two-sided edit
    (`projection.rs:4-11`; `docs/highlights-ref-sync.md` "Reading Tasks In Parent Notes
    (v2)").
- The props contract makes "Lives under" a disabled row ("Residence is projected from
  where the reading task lives; move the task.", `src/native/props/contract/read.rs:357-369`).
  It refuses generic `parent` writes, including the YAML escape hatch, whenever a
  reading task exists (`docs/props.md` "Reference settings").
- Files never move: the note stays in `ref/<type>/` and the PDF in `lib/<type>/`
  whatever the parent is. A reparent is a Markdown-only change and needs no PDF write.
  Tick's scheduled `bob ref scan -w` (`--write-pdfs`) refreshes the PDF marker's
  `parent` hint later.

### 1.2 What each gesture does today

| Gesture | Moves the task | Repoints the embed | Updates frontmatter `parent:` | Notes |
| --- | --- | --- | --- | --- |
| Ctrl+Shift+M on the reading task (nav plugin, pure JS) | yes | yes (vault-wide link repair) | **no** | Stale until a scan runs. No git commit. No ref special-casing anywhere (`bob-navigation-hotkeys/src/250-task-move.js`, `655-plugin-inbox-route.js:191-509`). |
| `bob task move`, `-t`, capture move bullets, inbox routing (Rust) | yes (open tasks only) | yes (repairs `ref/` too) | **no** | Verified in a scratch vault (§1.4). |
| Ctrl+Shift+- "Change parent" on a ref note | **no** | no | yes | The next scan reverts it silently (`682-plugin-parent-change.js:274-309`). Its only ref rule is "no notebook parent" (`208-parent-note-picker-model.js:93-126`). |
| Ref Card `=` → "Lives under" | — | — | — | Read-only. Enter opens the reading task (`bob-ledger-tools/src/249v…:85-122`). |
| Property Editor `y` / Ctrl+E YAML excursion | **no** | no | yes | Raw Source-mode edit that bypasses bob's protection entirely. This is yesterday's incident. |
| Bob Refs (Mac) | — | — | — | Has no parent action. The inspector shows `parent` from `bob ref list` (`RefsDecoding.swift:45-89`). |
| `bob ref scan` (Mac, tick `refs` step) | no | heals | yes, from the residence | Scheduled scans run only when `lib/` or `xlib/` changed, or six hours after the last full scan (`docs/tick.md:102-105`). |

Two more problems sit in nearby code:

- **The "Lives under" row shows the wrong parent after a hand edit.** `bob props show`
  echoes the frontmatter value even when it disagrees with the residence (§1.4).
- **An existing hint points at a low-level command.** `bob ref create`'s overwrite
  refusal tells users to "move the reading task with bob task move"
  (`src/native/highlights_ref/overwrite.rs:389-393`). That is a correct but awkward
  workaround, and it would become `bob ref reparent`.

### 1.3 Yesterday's incident

In `bob.md` (Next & In Progress) you filed both this feature (`^better-ref-reparent`)
and `^fix-weird-state`: "Fix weird state … of `ref/chat/sase_blog_zettel_anchor_fold_triage.md`
after changing the parent from `[[bob]]` to `[[sase_blog]]` using the YAML editor from
the property editor card!" The vault history shows exactly what happened:

- `f4c1096f9` (2026-12-06 20:22): the excursion edit, `parent: "[[bob]]"` →
  `"[[sase_blog]]"`. The reading task stayed at `bob.md:111`, with its managed embed
  still pointing at `bob#^ref-…`. The screenshot `img/20261206_202358.png` shows the
  raw frontmatter in Source mode, with `[[sase_blog]]` above `![[bob#^ref-…]]`.
- `67dbc0015` (20:27): the next Mac scan wrote `parent: "[[bob]]"` back and dropped
  `highlights_marker_replaced_hash`. Nothing told you it had undone your edit.

Your intent was clear and correct ("this belongs under sase_blog"). Bob had no gesture
that carried it out, and the one you used was silently reverted. A reparent design must
answer **both** directions.

### 1.4 Scratch-vault experiment (bob 0.7.0)

I used a throwaway git vault with `bob.md` and `sase_blog.md` as areas, plus one v2 ref
note whose reading task sat in `bob.md`.

1. `bob task move -o bob sase_blog -b ref-demo-ref` moved the task and rewrote the embed
   to `![[sase_blog#^ref-demo-ref]]`. It left `parent: "[[bob]]"`. `bob ref list` then
   reported `parent: sase_blog` with
   `parent_mismatch: frontmatter parent bob ≠ residence sase_blog; the next scan sets it`.
2. Going the other way, I reset the vault and edited only the frontmatter to
   `[[sase_blog]]`.
   - `bob ref list` kept `parent: bob` and raised `parent_mismatch`.
   - `bob props show` reported the disabled "Lives under" row with
     **value `[[sase_blog]]`** and target `![[bob#^ref-demo-ref]]`. The editor
     therefore shows a parent the reference does not have.

### 1.5 Who would be reparented

Counts come from `bob ref list -A -R all -f json` on the live vault, 2026-12-07,
1,466 references in total:

| Where the reference's parent comes from | Refs | Share |
| --- | ---: | ---: |
| v2 reading task, open, in a live note | 35 | 2% |
| v2 reading task, closed, still in a live note | 48 | 3% |
| v2 reading task archived under `done/` | 464 | 32% |
| v1 closed in-note `^ref` tracker (frontmatter is the truth) | 317 | 22% |
| Legacy or zorg note with no task (frontmatter is the truth) | 602 | 41% |

**Only about 5% of references have a live reading task.** A reparent that only moves
open tasks, which is what `bob task move` and Ctrl+Shift+M do, would refuse almost the
whole library. Finished references matter here because "what did I read about X" is
answered by `bob ref list -P X`, and that reads the archived residence.

### 1.6 How often parents change, and why

In the vault's git history since 2026-06-01 there are **94** `parent:` changes across
71 ref notes:

- 29 came from `bob ref migrate-tasks`, and 59 arrived through vault-sync commits from
  Obsidian edits and scans.
- **77 of 94 were agent reports** under `ref/chat/`.
- **43 of 94 moved within one name family**, mostly to a more specific sub-project:
  `sase` → `sase_blog`, `sase_pypi_releases`, `sase_memory_plan`; `job` →
  `job_2026` → `job_2026_apply_20`.
- 19 notes changed twice or more, counting refinements in steps and the flip-flop
  above.

The demand is mostly for narrowing an agent-filed report to the right sub-project soon
after it was created. That shapes the picker ([§5.4](#54-obsidian-bob-plugins)).

## 2. Critique of the plan

**What is right.**

- A first-class `bob ref reparent` command is the right front door for the CLI, agents,
  and the Mac app. Today the only correct path is "find the reading task, open its
  note, Ctrl+Shift+M, then wait for a scan", and nobody can discover that.
- The name is good. It sits next to `bob ref rename` (`rename <REF> <NAME>` and
  `reparent <REF> <PARENT>`), and it says plainly that no file moves. That matters
  because `rename` *does* move files.
- Making Ctrl+Shift+M carry the reference along is the right instinct.

**What I would change.**

1. **"Reuse the command's logic from Ctrl+Shift+M" does not work as stated.**
   - Ctrl+Shift+M is pure JavaScript. The nav plugin never spawns bob (§1.2), and it
     writes through open editors, whose buffers can reach disk up to about two seconds
     later.
   - Calling `bob ref reparent` after the JS move would either move the task a second
     time or read stale bytes from disk.
   - Making Ctrl+Shift+M delegate to bob instead would add lock waits, git commits, and
     dirty-buffer conflicts to a gesture that is instant today.
   - Share the **rule**, not the command: implement it once in Rust and once as a JS
     copy (a "twin"), held equal by shared golden vectors. Bob already does this:
     `tests/fixtures/dependent_moves/vectors.json` is checked byte-for-byte by
     `bob-plugins/scripts/test-dependent-moves-vectors.cjs`.
2. **The rule must sit in the move engines, not in the command.** At least seven writers
   move a reading task:
   - Ctrl+Shift+M (also with a count),
   - inbox routing,
   - `bob task move`,
   - `bob task move -t`,
   - capture move bullets and `> @dest` transfers,
   - `bob task restore -d`.

   If only `bob ref reparent` updates the note, every other path still leaves it stale.
3. **The plan only covers task → note.** Your actual failure was note → task (§1.3).
   Reference-side gestures must perform a real reparent, not edit a projection.
4. **"Ref tasks" is the wrong unit.** Users reparent *references*. The task is how Bob
   stores where a reference lives, and 63% of references have no live task at all
   (§1.5).
5. **Do not let a background job move tasks on its own.** A tempting fix for hand edits
   is to have the scan move the task to match an edited `parent:`. That is the
   status-sync pattern, where a frontmatter-only status change already drives the
   checkbox. But a background structural move is action at a distance. It is also
   unsafe while any device runs an older plugin build: a Ctrl+Shift+M from that device
   (task moved, frontmatter not updated) looks exactly like a hand edit, so the scan
   would move the task back. Offer the move at the moment of the edit instead
   (§5.4.5), matching the decision
   [decisions:unblocked-tasks-are-offered](#references).

## 3. Requirement adjustments

Each of these changes or extends what you asked for:

- **R1. Reparent references, not tasks.** `bob ref reparent` works whatever state the
  reading task is in: open, closed but live, archived, or absent (frontmatter-owned).
  Only an open v1 in-note tracker (none in the vault today) or several open claimants
  refuse.
- **R2. Automatic following lives in the shared move engines.** It does not live in
  `bob ref reparent`. All seven movers, plus the new command, get it, and golden vectors
  keep Rust and JS identical.
- **R3. Reference-side gestures become real reparents.** This covers Ctrl+Shift+- on a
  ref note, Ctrl+Shift+M on the managed embed line (refused today), the Ref Card's
  "Lives under" row, and a new Bob Refs card. Each moves the reading task instead of
  editing `parent:`.
- **R4. A raw `parent:` edit is offered, never silently reverted.** The YAML excursion
  offers the move at Done. The scan stays the backstop for anything that slips through,
  and it now reports each revert with the exact command that would have carried out the
  edit.
- **R5. Reparent is Markdown-only and runs on any host.** It never writes PDF bytes and
  never moves note or PDF files. The Mac's scheduled `bob ref scan -w` refreshes the PDF
  marker's `parent` hint as it already does.
- **R6. Annotation follow-up tasks stay put by default.** They are separate work, and
  fewer than ten are open in the vault today. The report lists them, and `-F` moves
  them too.
- **R7. Identity is preserved.** The `^ref-…` block ID, the reference `id`, the title,
  and `source_url` never change. A block-ID collision at the destination refuses instead
  of renaming, which is capture's rule rather than `bob task move`'s suffix-renaming.
  This extends [decisions:reference-renames-keep-identity](#references).
- **R8 (scope guard).** No new capture grammar. Existing `> @dest` transfers inherit the
  rule through the Rust engine.

## 4. Design overview

```mermaid
---
title: "Which path changes where a reference lives?"
accTitle: "Reference reparent routing"
accDescr: "Ctrl+Shift+M uses the JavaScript move engine; bob task move, capture, and the proposed bob ref reparent use the Rust task-move engine; both engines apply one shared residence rule so the reading task, managed embed, and frontmatter parent change in one write batch; the scan only repairs hand edits."
config:
  layout: dagre
  flowchart:
    rankSpacing: 26
    nodeSpacing: 14
    wrappingWidth: 220
---
flowchart TB
  T1["`**Ctrl+Shift+M**<br/>on the reading task`"]
  T2["`**bob task move**<br/>capture, inbox route`"]
  R1["`**Reference-side gestures**<br/>Ctrl+Shift+-, Ref Card, Bob Refs`"]
  JS["`**Nav plugin engine**<br/>JavaScript, no commit`"]
  REP["`**bob ref reparent**<br/>resolves reference and era`"]
  RS["`**Rust task-move engine**<br/>guarded writes, one commit`"]
  RULE["`**Shared residence rule**<br/>golden vectors keep twins equal`"]
  OUT["`**One write batch**<br/>task, embed, and parent: agree`"]
  SCAN["`**bob ref scan**<br/>backstop for hand edits`"]
  T1 --> JS
  T2 --> RS
  R1 -.->|"proposed"| REP
  REP -.->|"proposed"| RS
  JS -.->|"proposed twin"| RULE
  RS -.->|"proposed"| RULE
  RULE ==> OUT
  SCAN -->|"repairs, now loudly"| OUT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class T1,T2,R1,SCAN muted
  class JS,RS focus
  class REP focus
  class REP proposed
  class RULE outcome
  class RULE proposed
  class OUT outcome
```

*Task-side gestures keep their engines. Reference-side gestures converge on
`bob ref reparent`. Both engines apply one residence rule, so the task, embed, and
`parent:` change in the same write batch. The scan is left with hand edits, and it now
reports what it reverts.*

Rendered with `@mermaid-js/mermaid-cli` 12.0.0 using the research-PDF configuration:
704.7 × 746 px, fit 92.6%.

## 5. Design details

### 5.1 The invariant

> **A reference lives where its reading task lives.** For every v2 reference, the
> reading task's residence, the managed embed's target, and frontmatter `parent:` agree
> after every Bob write. Every writer that moves a reading task updates all three in one
> write batch. Frontmatter-owned references (v1 closed trackers and legacy notes) keep
> `parent:` as their truth.

This keeps today's ownership model, under which status, lanes, Today, root-parent stats,
`ref list -P`, and the Mac inspector already read the residence. It only removes the
window in which the stored copy lies.

### 5.2 The shared residence rule

The rule is a pure function, `ref_residence::follow(ref_note_text, moved_block, new_residence)`.

- **Trigger.** A moved block is a v2 reading task: its line has `#ref` and a `^ref-…`
  block ID, and it links `[[ref/…]]`. The reference note is the one that line links
  to, confirmed by its managed embed pointing at that block. When the two disagree, the
  rule makes no frontmatter edit and adds a warning; the scan's existing healing covers
  it.
- **Effect** on that note, merged into the file edit the engines already make for the
  embed:
  1. The embed becomes `![[<new residence>#^<id>]]`. Link repair already does this
     today.
  2. `parent:` is set to the residence route as `parent: "[[<route>]]"`, which is
     `residence_parent_value`, byte-preserving and inserted in canonical position if
     the key is missing. An archived residence maps to the archive's `parent:`, as
     `bob ref list` already does.
- **Never.** The rule never touches the PDF, `status`, the sync base or hashes, other
  frontmatter keys, or body text outside the managed slot.
- **Where.**
  - Rust: `src/native/task_move/plan.rs`, after link repair. That covers `bob task move`,
    `-t`, capture move bullets and transfers, inbox routing, `bob task restore -d`, and
    the archive transplant in §5.3.
  - JS: `planTaskMoveAcrossFiles` in `bob-navigation-hotkeys/src/250-task-move.js`,
    which covers Ctrl+Shift+M, counted moves, and inbox routing.
- **Parity.** `tests/fixtures/ref_residence/vectors.json`, holding input files, the
  moved block, the destination, and the expected bytes. bob-cli tests consume the file,
  and plugin copies are checked byte-equal, exactly as the dependent-moves fixtures are.
- **Reporting.** `bob task move` JSON gains an additive `ref_parents[]`
  (`{note, from, to}`). The Ctrl+Shift+M notice gains
  "📖 *Title* now lives under **sase_blog**."

### 5.3 `bob ref reparent`

**Help** (options sorted by long name per `cli_rules`; every long option has a short
alias):

```text
Move a reference under another area, project, or inbox; its reading task moves there and the note's parent follows

Usage: bob ref reparent [OPTIONS] <REF>... <PARENT>

Arguments:
  <REF>...  Reference: note path, stem, id, URL, arXiv ID, DOI, or exact title
  <PARENT>  Area, open project, or inbox: stem, path, [[link]], or project_name_aliases entry

Options:
  -b, --bob-dir <PATH>   Bob vault root; defaults to BOB_DIR or ~/bob
  -d, --dry-run          Print the plan without writing, committing, or syncing
  -F, --follow-ups       Also move open annotation follow-up tasks that live beside the reading task
  -f, --format <FORMAT>  Output format [default: human] [possible values: human, json]
  -o, --offline          Commit locally; skip vault sync before and after
  -r, --ref-dir <PATH>   Reference note directory; defaults to BOB_HIGHLIGHTS_REF_DIR or ref
  -h, --help             Print help

Reparenting never moves files or writes PDFs; the Mac's scheduled bob ref scan -w refreshes the PDF marker hint. Reparenting to the current parent repairs a stale parent: or embed. The reading task keeps its ^ref block ID, so Today, Task Links, and dependencies keep working.

Examples:
  bob ref reparent sase_blog_zettel_anchor_fold_triage sase_blog -d
  bob ref reparent karpathy_llm_wiki docs_backed_memory sase_memory_plan
```

It goes in the `Library` help section between `rename` and `show`.

**Resolution.**

- `REF` uses the shared reference resolver that `rename`, `show`, and `today` use.
  Failures are `ambiguous_reference` or `unknown_reference`, with candidates.
- `PARENT` uses `parent_notes::resolve_parent`, the single resolver behind
  `bob ref create -P` and `ref list -P`. It accepts areas, non-terminal projects, and
  inboxes, with aliases. It is "never fuzzy when mutating", and near misses become
  hints. One vocabulary for "parent" across `create`, `list`, and `reparent` is part of
  what makes the command feel coherent.

**Behavior by ownership** (shares from §1.5):

| State | Share | Action |
| --- | ---: | --- |
| v2 task in a live note, open or closed | 6% | Move the block with the Rust task-move engine (closed allowed for this caller, as `restore` already does). The residence rule updates the embed and `parent:`. The destination rules of `bob task move` apply. A blocked-project destination still refuses Ready tasks; that keeps today's behavior and needs no new rule. |
| v2 task archived in `done/` | 32% | **Archive transplant.** Move the closed block into the destination's paired archive under its close month, creating and binding `done/<dest>_done.md` with `done_tasks:` through `collect_done`'s pairing resolver. Drop a month heading left empty, as `restore` does. Repair links. The residence rule updates the note. A binding conflict refuses with `archive_binding_conflict`. |
| No v2 task (v1 closed tracker, legacy, zorg) | 63% | Single-file guarded frontmatter write of `parent:`, using the props writer. For v1 PDFs the marker follows on the next `scan -w`, because `parent` is still a synced field for v1. |
| Open v1 in-note tracker | 0 today | Refuse `open_v1_tracker` with the hint `bob ref migrate-tasks`. |
| Several open v2 claimants | rare | Refuse with the existing `multiple_open_ref_tasks` detail. |
| Already under `PARENT` | — | Outcome `unchanged`. If the embed or `parent:` is stale, repair it, report outcome `repaired`, and exit 0. This mirrors "a same-stem rename repairs a mismatch" in [decisions:reference-ids-follow-file-stems](#references). |

**Follow-ups.**

- Open annotation follow-ups (`[[ref/…#^h-…|🔖]]`) whose residence equals the old
  parent are listed as `stayed`.
- `-F` moves them in the same plan.
- Follow-ups elsewhere are never touched.

**Transaction.** This is the same shell as `bob task move` and `bob ref rename`:

- bounded `bob_sync.lock`, pre-sync, plan from the synced snapshot,
- write the destination first, then link-only notes, then the source,
- one commit, `bob ref reparent <stem> -> <parent>` (or `-> <parent> (N refs)`),
- post-sync; `-o` skips both syncs.

It also requires a vault match for online writes. Many references with one parent make
one plan and one commit, which suits bulk reorganization days like 2026-10-19 (33
`bob task move` commits).

**Human output.** Color follows the existing report style, and `NO_COLOR` is honored:

```text
↪ SASE blog zettel: consolidated anchor/fold triage critique
  lives under   bob  →  sase_blog   (project · sase_blog.md)
  📖 task       bob.md:111  →  sase_blog.md:57   ^ref-sase-blog-zettel-anchor-fold-triage
  note          ref/chat/sase_blog_zettel_anchor_fold_triage.md   parent · embed
  links         3 repaired in sase.md, sase_blog.md, 2026/20261206.md
  follow-ups    none
✓ Committed 1a2b3c4  bob ref reparent sase_blog_zettel_anchor_fold_triage -> sase_blog
```

**JSON** (`command: "ref reparent"`, `schema_version: 1`, the same error envelope as
`ref find` and `rename`). For each reference:

- `outcome`: `moved`, `repaired`, or `unchanged`
- `ownership`: `reading_task`, `archived_task`, or `frontmatter`
- `from` and `to`, each `{route, kind, label}`; `to.matched` is `stem` or `alias:…`
- `task`: `{from: {path, line}, to: {path, line}, block_id}`
- `note`: `{path, parent_before, parent_after, embed_before, embed_after}`
- `follow_ups`: `{moved[], stayed[]}`
- `marker`: `"follows_on_scan"` or `"none"`
- `repaired_files[]`
- `undo`: the argv that reverses this reparent, so clients can offer one-key Undo

At the top level: `commit`, `sync`, `warnings`, and `error`.

**Errors.** `unknown_parent` (with near misses), `ambiguous_parent`, `terminal_project`
(hint: reopen first), `not_a_parent` (notebook, record, or plain note),
`block_id_collision`, `blocked_destination`, `archive_binding_conflict`,
`open_v1_tracker`, `multiple_open_ref_tasks`, and `vault_mismatch`. Usage errors exit 2;
operational errors exit 1.

### 5.4 Obsidian (bob-plugins)

1. **Ctrl+Shift+M on a reading task.** Add the JS twin of the residence rule. The ref
   note is already in the write batch for the embed repair, so the frontmatter edit
   shares its guarded write and rollback. The walk behavior stays as decided: follow the
   task and park ([decisions:task-move-never-advances-the-walk](#references)). Picker
   rows can carry a quiet "📖 reference follows" subtitle when the cursor task is a
   reading task.
2. **Ctrl+Shift+- in a ref note whose parent comes from a task.** Today it writes
   `parent:` only and the scan reverts it. Instead:
   - Open the same parent picker, filtered to valid residences (areas, open projects,
     inbox).
   - Commit through a new ledger-tools API, `refReparent(notePath, route)`, which runs
     `bob ref reparent -f json` through the existing `bobSpawnJson` helper. The
     precedent is `taskMerge`.
   - On a frontmatter-owned (legacy or v1) note, run the same command. It performs the
     frontmatter edit, so every reference takes one path.
3. **Ctrl+Shift+M on the managed embed line** of a ref note. It is refused today ("Move
   tasks must start on a real #task checkbox"). It should open the same reparent picker:
   the task is visible on that line, so "move it" should work there.
4. **Ref Card "Lives under".** Make the row actionable. Enter opens the parent picker
   instead of only opening the task. Change the props contract route from
   `reading_task` (disabled) to `ref_reparent` (an action), and advertise a capability
   such as `ref_reparent_v1` so older clients keep today's row. Fix the row's value to
   show the **residence**, not the frontmatter echo (§1.4).
5. **YAML excursion and native-property edits.** When an excursion closes (Done) and
   `parent:` changed on a ref note whose parent comes from a task, show an inline offer:
   "Move the reading task to **sase_blog**? ⏎ move · Esc put back". Enter runs the
   reparent; Esc restores the line. This fixes the incident at the moment of intent and
   asks first, as Bob's other offers do.
6. **Picker ranking**, from the history in §1.6:
   1. the current parent's sub-projects,
   2. its siblings,
   3. last used,
   4. everything else.

   Show the current parent pinned and disabled with a "current" badge. `bob capture-targets`
   needs an additive `parent` field per target for this; the Mac card can share it.

Vocabulary, used the same way everywhere:

| Where | Text |
| --- | --- |
| Rows and fields | **Lives under** (the Ref Card's existing label) |
| Action labels | **Change parent…** (matching the existing `change-parent-note` command) |
| CLI | `reparent` |
| Reports | "now lives under X" |

### 5.5 Bob Mac Capture (Bob Refs panel)

- Add a **Change Parent** card on **⌘P**, which is free in Refs (the "P" stands for
  parent), and a ⌘K menu entry beside Rename and Link to Today. Avoid ⌘M: it means
  Meeting notes in Capture.
- **Destinations.** Reuse `CaptureRefFileUnder`: it keeps inbox, area, and project; puts
  the last-used route first; and ranks aliases. Feed it the cached `bob capture-targets`
  through `RefsPanelModel`, with the ranking from §5.4.
- **Apply.** Return applies immediately, because the pick itself is the confirmation.
  - Model the run on the Rename card: `["ref","reparent","-f","json","--",notePath,route]`
    in its own `refs-reparent` lane.
  - Then follow bob's reported result: refresh the snapshot and re-select the row. The
    inspector already shows `<parent> · <lane>` from `bob ref list`.
  - ⌥Return adds `-F`.
- **After success.** A banner reads "Now lives under sase_blog · ⌘Z undo", built from
  the JSON `undo` argv. If follow-ups stayed behind, the banner says so.
- **Rules.** It stays a thin client
  ([decisions:mac-capture-is-a-thin-client](#references)). List the command in
  `docs/protocol.md` as optional, with an older-bob fallback that hides the card.

### 5.6 Scan, diagnostics, agents, docs

- **Scan backstop.** Keep the projection, but report it.
  - When the scan rewrites a `parent:` that disagreed with the residence, add one report
    line, with a Mac notification on scheduled runs:
    `↩ parent sase_blog → bob (reading task lives in bob.md) · to move it: bob ref reparent <stem> sase_blog`.
  - Also drop the `parent` difference from the "weird state". Today the revert removes
    `highlights_marker_replaced_hash`, which is worth a look under `^fix-weird-state`.
- **`parent_mismatch` hint.** It currently reads "the next scan sets it". It should
  offer both directions:
  `bob ref reparent <stem> <residence>` repairs; `bob ref reparent <stem> <frontmatter parent>` moves the task.
- **Overwrite refusal** (`overwrite.rs:389-393`). The hint becomes `bob ref reparent`.
- **Agents.** Agent reports are 77% of parent changes. The `bob_ref` skill and
  `docs/ref.md` should name `bob ref reparent` as the fix, and say: "pick the most
  specific open project at `bob ref create -P`". Better birth parents are a separate
  follow-up.
- **Documentation.**
  - `docs/ref.md`: add a "Choose a command" row, "Move a reference under another area
    or project", and a `bob ref reparent` section.
  - `docs/highlights-ref-sync.md` v2 section: the projection is now written by every
    mover, and the scan is the backstop.
  - `docs/task-move.md`: the residence rule and `ref_parents[]`.
  - `docs/props.md`: the `ref_reparent` route.
  - The plugin reference (Ctrl+Shift+-, embed-line Ctrl+Shift+M, Ref Card) and Bob
    Refs `docs/refs.md`.
  - Run `just docs-gen` and `just docs-check`.
- **Memory**, through `/sase_memory_write`, not done here:
  - a new decision record, "A reference lives where its reading task lives; every move
    writer keeps the parent and embed in agreement", citing this report;
  - an update to the glossary *Reference Note* line "Frontmatter `parent` is projected
    from where that task lives" to name the write-time rule.

## 6. Alternatives considered

| Alternative | Verdict | Why |
| --- | --- | --- |
| **A. Command-only.** `bob ref reparent` owns the following logic; Ctrl+Shift+M calls it | Rejected | Seven other movers stay stale. Calling bob from a JS move either moves twice or reads unsaved buffers. |
| **B. Frontmatter is the truth.** The scan or reconcile moves the task to match an edited `parent:` | Rejected | Background structural moves are action at a distance. Any device on an older plugin would have its Ctrl+Shift+M moves undone. The embed-based three-way merge that would avoid this is clever but fragile. |
| **C. Drop `parent:` from v2 ref notes** | Rejected | Removes the whole class of stale copies. But vault notes require `parent`; Obsidian graph, backlinks, Dataview, `bob query`, and the Ref Card's local-first crumbs all read it. |
| **D. Scan more often** (for example, also on Markdown changes to reading tasks) | Partial | Still slow, still reverts silently, still offers no gesture. Fine as an extra later; not a fix. |
| **E. Archived refs via restore + nightly re-archive** | Fallback only | Composes two existing engines, but closed rows clutter the live note for a day, and a destination with `archive_keep: off` keeps them forever. Use it only if the direct transplant proves hard. |
| **F. A `bob ref move` name** | Rejected | "Move" sounds like moving files, which `rename` actually does. `reparent` says what changes. |

## 7. Risks and edge cases

- **Root-parent stats move with the reference.** The root parent is derived at read
  time, so a reference's past reading time is attributed to its new parent. That is
  usually what a topic reorganization means. It is the same for every task move;
  document it.
- **Pomodoro type churn.** When `plan.reading_type` is configured it takes precedence
  over the nearest note's `task_type`. Reparenting a reading task then never relocates
  its live Task Link. When it is unset, the move engine's existing relocation rule
  applies.
- **Dependencies and `[id::]`.** The incident's task carries
  `[id:: bob__ref-…]`, a Depends-On link from `sase_blog.md:42`, and a BLOCKS mirror at
  `sase.md:708`. Both engines already repair these. Add them to the golden vectors.
- **Rereads (`-vN`).** Each reading has its own task, and `REF` selects one note. The
  report should mention family members that live elsewhere ("earlier reading v1 lives
  under sase (archived)") but never move them implicitly.
- **Mixed plugin versions across devices.** Under this design an old build only leaves a
  stale `parent:`, which is today's behavior and which the scan repairs. It never makes
  Bob move a task back. This is the main reason to prefer offers over alternative B.
- **Contract changes.** The new subcommand and the JSON fields are additive (`feat`, no
  `!`). Turning the props `parent` row from disabled into an action changes what
  `bob props show` reports. Gate it behind a capability, and mark it `!` if any client
  hard-codes `route == "reading_task"`.
- **Old PDF marker hints.** The marker's `parent` hint stays stale until the next
  `scan -w` on the Mac. It matters only when a note is re-created from its PDF.
  Acceptable, and the same as a task move today.

## 8. Recommended solution

Adopt **"one residence rule, two engines, every gesture"** in five phases, in this order:

1. **Residence rule (bob-cli).**
   - Add `ref_residence::follow` and call it from the Rust task-move planner.
   - Add `tests/fixtures/ref_residence/vectors.json`.
   - Add the additive `task move` field `ref_parents[]`.
   - Make the scan report reverts loudly, and update the `parent_mismatch` and overwrite
     hints.
   - *Acceptance:* after `bob task move` of a reading task, `bob ref list` shows no
     `parent_mismatch`, and `bob ref scan --dry-run` plans no change for that PDF.
2. **`bob ref reparent` (bob-cli)** for live tasks (open or closed) and frontmatter-owned
   references.
   - Many `REF`s per call, `-d`, `-f json`, `-o`, and `-F`.
   - Repair-on-same-parent, refusal of `^ref` ID collisions, and an `undo` argv.
   - Docs and `just docs-gen`.
   - *Acceptance:* the §1.3 incident reference moves to `sase_blog` in one commit; a
     second run reports `unchanged`; `bob ref reparent <stem> bob` restores it.
3. **Archived references (bob-cli).** Archive-to-archive transplant using
   `collect_done` pairing and month headings. This covers the 32% of the library that
   phases 1–2 cannot reach.
4. **Obsidian (bob-plugins).**
   - JS twin in Ctrl+Shift+M, held by the vectors test.
   - Ctrl+Shift+- and the embed line route to `refReparent` through ledger-tools.
   - Ref Card "Lives under" becomes actionable and shows the residence.
   - The YAML-excursion offer.
   - Picker ranking (sub-projects first).
   - Run `bob plugins sync`.
5. **Bob Refs (bob-mac-capture).** The ⌘P Change Parent card with `CaptureRefFileUnder`
   ranking, the undo banner, and the protocol table entry. Watch the macOS CI run.

Close out with the decision record and the glossary update (§5.6), and close
`^fix-weird-state` against phases 1 and 4.

**Until this ships**, the safe manual reparent is: open the parent note, put the cursor
on the 📖 reading task, Ctrl+Shift+M to the new parent, then ⌘S in Highlights (or wait
for a scan) to refresh `parent:`. Do not edit a ref note's `parent:` by hand; the next
scan reverts it.

## References

- Decisions read (`sase memory read decisions:<key>`):
  - `reference-renames-keep-identity`
  - `reference-ids-follow-file-stems`
  - `references-are-ingested-at-birth`
  - `task-move-never-advances-the-walk`
  - `unblocked-tasks-are-offered` (roster summary)
  - `mac-capture-is-a-thin-client` (roster summary)
  - `decision-rules-are-read-at-planning-time` (roster summary)
- Glossary: Reference Note, Reference Task, Ref Card, Ref Panel, Root Parent, Task
  Type, Successor Offer.
- bob-cli:
  - Docs: `docs/ref.md`, `docs/highlights-ref-sync.md` ("Reading Tasks In Parent Notes
    (v2)", "Required Parent…", "Synced Properties"), `docs/task-move.md`,
    `docs/task-archive.md`, `docs/props.md`, `docs/tick.md`.
  - Code: `src/native/ref_library/mod.rs:425-451`,
    `src/native/highlights_ref/projection.rs`,
    `src/native/highlights_ref/overwrite.rs:380-395`,
    `src/native/props/contract/read.rs:330-390`, `src/native/parent_notes.rs`,
    `src/native/ref_tasks/`, `src/native/task_move/plan.rs`,
    `tests/fixtures/dependent_moves/`.
- bob-plugins (`plugins/bob-navigation-hotkeys/src`):
  - Move: `240-cancel-and-lanes.js`, `250-task-move.js`, `655-plugin-inbox-route.js`.
  - Parent change: `208-…`, `211-…`, `682-plugin-parent-change.js`,
    `490-plugin-lifecycle.js`.
  - Ref Card and property editor (`bob-ledger-tools/src`): `249v-…`,
    `298s-plugin-property-editor-yaml-stage.js`, `298m-…`; `bobSpawnJson` in
    `236-plugin-stats-data.js`.
  - Vectors test: `scripts/test-dependent-moves-vectors.cjs`.
- bob-mac-capture:
  - `Sources/BobMacCapture/Refs/RefsKeyRouter.swift`,
    `RefsActionsMenu.swift`, `RefsPanelModel.swift`, `RefsInspectorView.swift`.
  - `Sources/RefsCore/RefsFetching.swift:152-173`, `RefsRename.swift`,
    `RefsDecoding.swift`.
  - `Sources/CaptureCore/CaptureRefFileUnder.swift`.
  - `docs/refs.md`, `docs/protocol.md`.
- Vault evidence:
  - `bob.md` tasks `^better-ref-reparent` and `^fix-weird-state`.
  - Commits `f4c1096f9` and `67dbc0015`, and screenshot `img/20261206_202358.png`.
  - `git log -G'^parent:' -- ref/` since 2026-06-01 (94 changes).
  - `bob ref list -A -R all -f json`, 2026-12-07 (1,466 references).
- Scratch-vault experiment (§1.4): bob 0.7.0, throwaway git vault, deleted afterwards.
