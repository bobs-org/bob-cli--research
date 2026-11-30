# Moving dependents with closing relation labels

*Researcher cld · 2026-11-30 · bob-cli, bob-plugins, Bob Mac Capture, vault*

**Question.** Should a cancel or complete label such as `superseded by`, `verified by`,
or `implemented by` hand the source task's dependents to the target task? What should
the config look like, and how should the closed source show what moved?

## 0. Summary

**Build it.** Your vault already shows the problem and your manual fix for it. This
morning at 07:00 you completed *"Figure out how to leave MacBook online…"* with
`verified by [[dev#^finish-roost]]`. Three minutes later you added `[[dev#^finish-roost]]`
to `sase#^roost-skill`'s DEPENDS ON line by hand, because the close had just freed it.
You did the same on 11-25 for `superseded by` in `job.md`. Bob already has an engine
that does this safely: `bob task merge` re-points dependents
(`task_merge/retirement.rs`). This feature is that one slice of merge, attached to
closing labels.

I recommend these five changes to your sketch. §4 lists every adjustment.

1. **Config: keep your long-form entry, but name the field for what it moves.** Write
   `- {label: superseded by, dependents: move}`; the default is `dependents: free`. A
   bare string still means a plain close. I would not use `transfer_deps: true`:
   - "deps" is ambiguous, and only **dependents** should move, never prerequisites;
   - "transfer" already names capture's `>` transfer lines;
   - "hand-off" already names the **Hand-offs** successor-offer group, and 🤝 already
     marks meeting refs.
2. **Add `duplicate of` to the first use cases.** It has the same false-unblock problem.
   The one vault case (`done/cash_done.md`) shows the dependent's real prerequisite was
   the duplicate's target.
3. **Never refuse the close because of a dependent.** A dependent that cannot move stays
   on S and is freed exactly as it is today: it *is* T, T waits on it (a cycle), its line
   is malformed, or its note is read-only. The cue names it before Return. Merge refuses
   cycles. The prior cancel-labels research rejected transfer outright because of a real
   cycle in your vault (`Write introduction!` → `Intro v1 (write last)`). Under this
   rule, that case comes out right.
4. **Record the move on S with one frozen line in the BLOCKS family.** The line reads
   `🧱 **MOVED:** [[D1]] • [[D2]] → [[T]]`. Today, a close leaves the frozen BLOCKS line
   listing everyone the close freed. After a move, S's frozen BLOCKS line holds the
   dependents that were freed, and MOVED holds the ones that now wait on T. Together they
   list every task that waited on S when it closed.
5. **One engine in Rust.** Extract merge's re-pointer into a shared module.
   - Capture uses it directly.
   - Obsidian keeps its JS path when nothing moves, and delegates to bob when something
     does, which is exactly how merge labels already work in nav.

```yaml
relations:
  cancel_labels:
    - {label: duplicate of, dependents: move}
    - {label: superseded by, dependents: move}
  complete_labels:
    - {label: implemented by, dependents: move}
    - {label: verified by, dependents: move}
  successor_labels: [starts after]
  merge_labels: [merged into]      # merges always move dependents
```

## 1. What exists today

| Fact | Source |
| --- | --- |
| A cancel label cancels S at commit and composes Task Card Cancel: one S write, the mirror, today's open-Pomodoro prune, and recovery. Step 4 says: "There are **no successor offers and no dependency transfer**." | `docs/task-relations.md` §17 CL4 |
| A complete label runs exactly what `!note:id` runs: tree close, scoped link retirement, recovery with `[unblocked::]`, and successor offers. | §18 CP4 |
| Both fire only on explicit gestures (capture `~`/`~~`, nav `l`/`⇧L` → `⌃↵`, batches), once, at commit. They never fire on reconcile, rename, hand edits, config changes, or an `Unchanged` re-add. | §17 CL1, §18 CP1 |
| Merge labels already move dependents. "Open tasks that depend on S (other than T)" are re-pointed to T, deduplicated, and their BLOCKS mirrors are updated. Unresolved links stay as breadcrumbs. A cycle **refuses** the whole merge, and an ID-less dependent refuses too. Re-pointing lands **before** the cancel, "so cancel recovery never releases them". S's own prerequisites are *not* transferred; they are reported in `prerequisites_left[]`. | `docs/task-merge.md` §2, §5, §11; `src/native/task_merge/retirement.rs` (`find_open_dependents`, `validate_repoint_cycles`, `repoint_dependents`) |
| The re-pointer is pure, works over a staged snapshot, and takes a `sources` set plus one `target`. It removes D from each source's BLOCKS line and adds it to T's. | `retirement.rs:257–433` |
| A closed owner's BLOCKS line **freezes as history**: "Closes, cancels, reopens → None". The chip renders `🧱 was blocking ( ✓ … ) ( ? … ) ✓ freed 2`. No engine reads BLOCKS back. | `docs/task-dependencies.md` §14, §14.3, §14.7 |
| Bob's word for "a close releases dependents" is *free*: 🔑 "finishing this frees N tasks" and "✓ freed 2". | `docs/frees-marks.md` |
| **Hand-off is taken.** The successor-offer group `hand_off` has the visible header **Hand-offs**: a closed task's direct dependents offered to take its Pomodoro slot. "Hand-off gesture" also names the `x*` park. 🤝 marks meeting refs in ledger-tools. | `decisions:unblocked-tasks-are-offered`; task-dependencies §12; `docs/reference/plugins/bob-ledger-tools.md:415` |
| **Transfer is taken.** Capture `>` writes *transfer lines* (`transfer_extra_text`, `transfer_arrow_spacing`, …). | `docs/task-merge.md` §10 |
| Config is four flat label lists of `{key, name}` with one effect per label (`LabelEffect::{Cancel, Complete, Merge, Successor}`). A key found in two lists is dropped from both. Entries that are not legal labels warn and are skipped: "parsing fails toward fewer closes". | `src/native/config/relations.rs`; §17 CL2 |
| The JS loader parses the same YAML and skips non-string entries (`typeof entry !== "string"`). | bob-plugins `bob-navigation-hotkeys/src/021-relations-cancel-labels.js:136`, `022-relations-close-labels.js` |
| Nav commits merge labels **through bob**: it previews and applies with `bob task merge` (`bobSpawnJson`, desktop only), feeds offers to the existing picker, and undoes with a guarded preimage restore (`showGuardedUndoNotice`, "Undo merge"). | bob-plugins `429a-relation-merge-commit.js` |
| Close recovery runs over the staged snapshot and keys on `[dependsOn::]` ids. A dependent re-pointed earlier in the same batch therefore no longer names S, and it is never recovered or stamped. | `src/native/task_complete/recovery.rs`, `task_cancel/recovery.rs` |
| Prior research rejected transfer for cancel labels. A7: "Standard cancel recovery: no successor offers, no dependency transfer… transfer would have created a cycle." It accepted the "false unblock" risk because freed tasks resurface as TICKLER. | `research:202610/cancel_labels_for_task_relations/cancel_labels_for_task_relations__final.md` §2–§4 |

## 2. Evidence from the vault

Label use (`bob relations list -f json`): `implemented by` 166, `superseded by` 40,
`merged into` 22, `verified by` 14, `duplicate of` 5, `starts after` 4.

I scanned every LINKS entry with a closing label, and checked whether its source still
carries a frozen BLOCKS line. A frozen line means the source had open dependents when it
closed, and the close freed them.

| Label | Closed sources | With a frozen BLOCKS line |
| --- | --- | --- |
| superseded by | 41 | 5 (6 dependents) |
| verified by | 15 | 3 (one is a sync-conflict copy) |
| duplicate of | 5 | 1 |
| implemented by | 176 | 0 |

BLOCKS lines only date from mid-October, so older closes are undercounted. Even so, the
pattern is clear. Most closing-label sources have no dependents, so nothing changes for
them. The ones that do are exactly the cases below.

| Case | What happened | What a move would have done |
| --- | --- | --- |
| **A. Roost** (`bob.md`) | Completed 11-30 07:00 with `verified by [[dev#^finish-roost]]`, which freed `sase#^roost-skill`. At 07:03 you hand-added `[[dev#^finish-roost]]` to roost-skill's DEPENDS ON (vault commits `7a0b3bec`, `4dc2dd69`). | Exactly your manual fix, in the same commit, with a record on S. |
| **B. WhisperFlow** (`job.md`) | `superseded by [[#^ref-261123-…]]`. The same commit hand-added that ref to `send-yogi-follow-up`'s DEPENDS ON (`9dd09c47`). | Same: automated. |
| **C. Write introduction** (`done/sase_blog_done.md`) | `superseded by [[sase_blog#^intro-v1]]`. S blocked `^v1-draft`, but `^intro-v1` **depends on** `^v1-draft` ("write last"). | A move would form a cycle, so `^v1-draft` stays on S and is freed. That is correct: the new intro comes *after* the draft. |
| **D. Real ID** (`done/cash_done.md`) | `duplicate of [[#^do-real-id]]` freed `^call-real-id`, which you later marked `superseded by [[#^do-real-id]]` yourself. | `^call-real-id` would have waited on `^do-real-id`, its real prerequisite. |
| **E. Video** (`done/sase_done.md`) | `verified by [[#^e2e-video-edit]]` closed S on 11-17. That freed `^e2e-test-sase-video`, which is stamped `[unblocked:: 2026-11-17]`. The verification finished on 11-20. | Both dependents would have waited three more days. This is the policy question for `verified by` (§11, Q1). |

## 3. Is this a good idea?

**Yes.** It turns a two-step habit (close, then hand-patch each dependent) into one
gesture. It also removes a real correctness gap. Today a closing label always *frees*
S's dependents, but when S is replaced, delegated, or awaiting verification, the work
they waited for has not happened yet. A close that frees a task wrongly is invisible in
the moment. The TICKLER resurfacing that the earlier research relied on did not stop you
from fixing A and B by hand within minutes.

The earlier objection was the cycle, and it still deserves respect. It argues against
*unconditional or refusing* transfer, not against transfer that understands cycles.
Case C shows the right answer: when T already comes after D, D has nothing left to wait
for, so freeing it is correct. A move that keeps that case's current behavior and moves
the rest is strictly better than today.

Real risks, and how the design handles them:

| Risk | Answer |
| --- | --- |
| Over-blocking: `verified by` holds dependents that only need the implementation (case E). | It is per label and opt-in. The consequence strip names every dependent before Return. If you want some verifications not to gate dependents, keep a second, non-moving label. |
| Hidden cross-note writes from a "link" gesture. | The cue counts and names the moved tasks. The result names each one with merge's existing `⛓ “D” now waits on “T”` row. S keeps a durable MOVED record. |
| A dependent that is briefly unblocked and then re-blocked. | The move lands before the close, as merge already guarantees (MG9). Recovery never sees a moved task. |
| Engine drift between Rust and JS. | Rust is the one planner, and nav delegates when anything moves. JS only renders the cue. |
| A partial write in Obsidian across several notes. | bob's staged, preimage-checked batch plus nav's guarded Undo, as with merge labels. |

## 4. Requirement adjustments

| # | Your requirement | Adjusted to | Why |
| --- | --- | --- | --- |
| R1 **[CLARIFIED]** | "any task dependencies on the source task" | **Dependents only**: open tasks whose DEPENDS ON names S. S's own prerequisites stay on S as history. | "Deps" is ambiguous in Bob. Copying S's prerequisites onto T would silently make T Blocked, possibly while it is In Progress. Merge made the same call. |
| R2 **[CHANGED]** | `{label: …, transfer_deps: true}` | `{label: …, dependents: free\|move}`, with `free` as the default. A string is the short form. | See §5. The enum states the fate in Bob's own words ("frees", "now waits on") and avoids the transfer and hand-off collisions. |
| R3 **[ADDED]** | first use cases: superseded by, verified by, implemented by | **Also `duplicate of`.** | Same false unblock (case D). A duplicate's dependents wait on the same work, and T is that work. |
| R4 **[ADDED]** | (failure policy) | Each dependent that cannot move **stays on S and is freed as today**. The cue and result name it with a reason. **A moving label never refuses a close that a plain closing label would allow.** | Case C. The rule is purely additive, so it cannot regress a gesture that works today. |
| R5 **[ADDED]** | (target state) | Nothing moves when T is closed, archived, or an Event Task (dependency writers already refuse those as prerequisites). Dependents are freed, with an amber caveat. | A closed T has nothing left to wait for. Writing edges to dead tasks is churn. |
| R6 **[ADDED]** | (already closed S) | **Moves happen only when the close happens.** An already-closed S gets the link only and moves nothing. | Moving now would re-block tasks freed earlier, possibly ones you have since linked or started. Blocked tasks lose today's Task Links. |
| R7 **[ADDED]** | "very clear on the source task" | S gains one frozen `🧱 **MOVED:**` line. Its BLOCKS and MOVED lines together list everything that waited on S when it closed. | §7. One line, in the slot where readers already look for "what waits on this task". |
| R8 **[ADDED]** | (merge labels) | `merge_labels` always move dependents. `dependents:` is not accepted there. | Merge is "cancel + copy notes + move dependents". Documenting it that way makes the model one idea. |
| R9 **[INHERITED]** | — | Fires only on explicit gestures, once, at commit. It never fires on reconcile, rename (including `--reverse`), hand edits, config changes, or an `Unchanged` re-add. Reopening S never pulls dependents back. | CL1/CP1 verbatim. Relations are history. |
| R10 **[ADDED]** | (Obsidian) | When the planned commit moves at least one dependent, nav commits through bob, as merge labels do. With nothing to move, the existing JS path is unchanged. On mobile, moving refuses with `⛓ moving dependents needs the desktop app`. | One semantic engine and an atomic multi-note write, following the existing precedent. |

## 5. Configuration schema

### 5.1 Options considered

| Option | Shape | Verdict |
| --- | --- | --- |
| **A. Long-form entry** (your sketch, refined) | `cancel_labels: [duplicate of, {label: superseded by, dependents: move}]` | **Recommended.** Everything about a label sits in one place, with no duplicated strings. It is a strict superset of today's grammar, so existing configs need no change. Out-of-date clients skip the long-form entry with a warning, which fails toward fewer effects. It also extends naturally to future per-label options. |
| A′. Whole list as a mapping | `cancel_labels: {superseded by: {dependents: move}}` | Rejected. It changes the whole list's shape, and an old client then rejects the entire list ("cancelling nothing"). |
| **B. Modifier list** (runner-up) | `relations: {dependents: {move: [superseded by, …]}}` | Compact, and old clients ignore it. But each label must *also* appear in an effect list, which breaks the rule readers learned that "a label in two lists does nothing". It duplicates strings, so a typo leaves an orphan. An old client then closes and *frees*, the exact outcome you are configuring away from. |
| C. Per-label table | `relations: {labels: {superseded by: {effect: cancel, dependents: move}}}` | It is the right end state *if* per-label options keep growing, and it makes one-effect-per-label structural. Today it means migrating four shipped lists across Rust, JS, four vector files, docs, and chezmoi. A is C partitioned by effect, so it can migrate to C later without a semantic change. |
| D. Always on, no config | every closing label moves | All four of your closing labels want it, and that is telling. But it silently changes a shipped contract (CL4) and removes the escape hatch for labels where gating is wrong. |
| E. New effect lists | `supersede_labels`, `delegate_labels` | Rejected. It multiplies lists, and it makes "superseded by" a different *effect* from cancel when it is a cancel with one extra consequence. |

The mixed short and long form is the familiar YAML idiom of Docker Compose `ports:`,
ESLint rule entries, and GitHub Actions steps. A string is the common case, and a
mapping appears only when a label needs more.

### 5.2 Grammar and parse rules

```text
cancel_labels | complete_labels:
  <entry> := <label>                                      # short form ≡ {label: <label>, dependents: free}
           | {label: <label>[, dependents: free | move]}  # long form
merge_labels | successor_labels:
  <entry> := <label> | {label: <label>}                   # dependents: not accepted (merge always moves)
```

- **A bad entry is skipped whole, never half-applied.** This covers a missing or illegal
  `label`, an unknown key, a `dependents` value other than `free` or `move` (exact,
  lowercase), and `dependents` in a merge or successor list. Each warns, for example:
  `invalid relations.cancel_labels entry in <path>: dependents must be free or move; skipping “superseded by”`.
  Skipping means the label just links. It never closes and frees, which is the outcome
  you are configuring away from.
- **Duplicate keys in one list** collapse, as today. If their `dependents` values
  differ, the first wins and a warning names the conflict.
- **Unchanged:** the overlap rule across lists, catalog overlay, hide-is-not-disable,
  `relation_label_key` matching, host-wide YAML, and the rule that bob never edits
  `config.yml`.
- **Rust:** `CancelLabel` gains `dependents: DependentsPolicy { Free, Move }`, and
  `RelationsConfig::dependents_policy(key)` returns `Move` for every merge label.
- **JS:** `loadRelationsCloseLabels()` gains a `move` key set. The existing views stay
  as they are.

### 5.3 Rollout safety

An out-of-date bob or nav skips long-form entries with a warning, so those labels only
link until the client updates. Ship bob-cli, bob-plugins, and the Mac app first, and
flip chezmoi **last**. That is the same ordering cancel labels used.

## 6. Semantics

### 6.1 The rule

> When an explicit relation gesture closes S through a label whose policy is
> `dependents: move`, every open task waiting on S waits on T instead, **before** S
> closes. A dependent that cannot wait on T stays on S and is freed by the close exactly
> as it is today. Nothing ever moves back.

Figure 1 applies only when the close fires (R6).

```mermaid
---
title: "When a moving label closes S, where does each dependent go?"
accTitle: "Dependent fate under a moving closing label"
accDescr: "When the close fires, bob checks whether T can hold dependents, then routes each open dependent of S either to T or leaves it on S, where the close frees it as today."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 220
---
flowchart TD
  Q1{{"`**Can T hold dependents?**`"}}
  ALL["`**All stay on S**<br/>T closed, archived, or an event;<br/>the close frees them as today`"]
  Q2{{"`**Could D wait on T?**`"}}
  STAY["`**Stays on S**<br/>D is T, or T waits on D;<br/>the close frees it`"]
  Q3{{"`**Can bob rewrite D?**`"}}
  KEEP["`**Left untouched**<br/>malformed or read-only; warned`"]
  MOVE["`**Moves to T**<br/>D waits on T;<br/>named on S's MOVED line`"]
  Q1 -->|"No"| ALL
  Q1 ==>|"Yes, for each open D"| Q2
  Q2 -->|"No"| STAY
  Q2 -->|"Yes"| Q3
  Q3 -->|"No"| KEEP
  Q3 -->|"Yes"| MOVE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class Q1,Q2,Q3 decision
  class MOVE outcome
  class ALL,STAY,KEEP muted
```

**Figure 1.** Each open dependent either moves to T or stays exactly where today's
close leaves it. No dependent can make the close fail. The grey outcomes are today's
behavior.

### 6.2 Each dependent's fate

| Dependent D | Fate | Reason code |
| --- | --- | --- |
| Open, writable, well-formed DEPENDS ON, no cycle | S's link becomes T's canonical link, deduplicated (D already waiting on T counts as moved). `[dependsOn::]` is rebuilt, D leaves S's BLOCKS line, and D joins T's BLOCKS line. | — (moved) |
| D is T (the verification task waits on the implementation) | Stays and is freed. This is the common `verified by` shape. | `is_target` |
| T already waits on D, directly or through a chain | Stays and is freed. | `target_waits_on_it` |
| Malformed or uncertain DEPENDS ON | Left untouched and warned, as merge does. | `uncertain` |
| In the previous daily note (read-only) | Left untouched. | `read_only` |
| No `^block-id` | **Mint one** in the batch, as BLOCKS writers and capture `&` do. Merge refuses here; labels should not. | — |
| Closed dependent | Never touched. History. | — |
| An unresolved or ambiguous link on D's line | Kept byte-for-byte, along with its field breadcrumb (merge's R4 policy). | — |

The target-side verdict is `moves`, `target_closed`, `target_archived`, or
`target_event_task`. Only `moves` writes anything.

### 6.3 Interactions

- **Recovery and `[unblocked::]`.** Moved dependents still name an open prerequisite, so
  they are never recovered or stamped. Dependents that stay are recovered exactly as
  today.
- **Successor offers (complete labels).** A moved dependent is not freed, so it is
  never offered as a `hand_off` row. `starts after S` successors still fire on S's done
  event, unchanged.
- **Cancel labels and `starts after S`.** A cancelled S never fires its successors, so
  they are orphaned. Merge already warns about this (`successors_orphaned[]`). I suggest
  a follow-up that emits the same warning for moving cancel labels (§10).
- **Pomodoros.** A moved D was Blocked before and stays Blocked, so its Task Links do
  not change. S's prune or strike is unchanged.
- **🔑 frees marks** forecast a plain Ctrl+Enter and stay correct. Only the label
  gesture's own cue reports moves.
- **`^prj` S.** Its direct dependents move. Residents are untouched, and the cue keeps
  "its N open tasks stay open".
- **`~~` with a new T** (`New plan ~~old:a|"superseded by"`). Dependents move onto the
  task this capture creates. Its id is always minted (§5), and its birth block gets a
  BLOCKS line.
- **Several sources into one T** (counted or marked batches, multi-item capture). The
  union is deduplicated, and cycles are checked against the whole proposed batch graph
  (`validate_repoint_cycles` already tests only proposed edges). Sequential capture
  items plan over earlier items' staged results, so a chain S1→S2→S3 ends on S3.
- **One S closed by two moving edges** (`superseded by T1` and `superseded by T2` in one
  commit). D waits on **both**: S was split, and D needs all of it. The MOVED line lists
  both targets.
- **Tree close (`!`).** Only S's own dependents move. Embedded subtasks that `!` closes
  free their dependents as today. This is a v1 limit worth documenting.
- **Reopen S (Alt+]).** The moved dependents keep waiting on T, and the MOVED line stays
  as history. The reopen notice says so.

### 6.4 Invariants (property tests)

1. A moving close followed by `bob task reconcile` is a no-op.
2. No dependent is ever transiently unblocked. Moves land before the close (MG9).
3. `--dry-run` equals the commit except for `dry_run`, and a re-run (`Unchanged`)
   writes nothing.
4. On a closed S, the frozen BLOCKS line and the MOVED lines together list S's open
   dependents at close. (A BLOCKS line that was stale before the close stays stale, as
   today.)
5. Deleting every MOVED line changes nothing about blocking, promotion, offers, fields,
   or edges. Nothing reads it as input.
6. For any vault and gesture, the moving label's outcome on S's status equals the plain
   label's.

## 7. The record on S

```text
<indent>- 🧱 **MOVED:** <dependent> • <dependent> … → <target> [• <target>]
```

Before:

```markdown
- [ ] #task Ship v1 via REST ^rest
	- ⛓️ **DEPENDS ON:** [[#^api-design]]
	- 🧱 **BLOCKS:** [[#^mobile-app]] • [[docs#^api-guide]] • [[#^rest-load-test]]
```

After `@api+rest ~api:graphql|"superseded by"`, where `^rest-load-test` is what
`^graphql` itself waits on:

```markdown
- [-] #task Ship v1 via REST [cancelled:: 2026-11-30] ^rest
	- ⛓️ **DEPENDS ON:** [[#^api-design]]
	- 🧱 **BLOCKS:** [[#^rest-load-test]]
	- 🧱 **MOVED:** [[#^mobile-app]] • [[docs#^api-guide]] → [[#^graphql]]
	- 🪢 **LINKS:** superseded by [[#^graphql]]
```

The block reads top to bottom: what it waited on, what it freed, what it passed on, and
why.

- **Why "MOVED" and 🧱.** It is the BLOCKS family: downstream, "what waited on this
  task". "MOVED" is your word, and it avoids the hand-off and transfer collisions in §1.
  The arrow names the destination without making the reader cross-check LINKS, which
  matters when S has several LINKS entries.
- **Written once** by the closing commit. It is frozen, like a closed owner's BLOCKS
  line, and reconcile never rewrites or deletes it. Dependents are listed in canonical
  BK21 order, and links use `canonical_link` from S's note.
- **Slot.** Directly after S's BLOCKS line, or in the BLOCKS slot when there is none.
  The LINKS slot rule (§4) adds MOVED to the lines LINKS goes after. When a later
  reopen-and-close moves new dependents, a second MOVED line is appended; one close
  event writes one line.
- **Grammar duties.**
  - The Depends-On, BLOCKS, LINKS, and LINKED FROM parsers return not-a-line for it,
    pinned by cross-parse vectors.
  - Rule M2 adds it to the edge lines whose links are never mentions; without that,
    every moved D would gain `(💬 mentions)`.
  - It is never a drawer, and `bob task tidy` orders it.
  - `bob task move`, `bob task archive`, and renames repair its links like every other
    line.
- **Chip** (ledger-tools, same family as frozen BLOCKS): `🧱 moved ( ? Mobile app ) ( ? API guide ) → ( / GraphQL API )`.
  It uses live statuses, with the tooltip `Waited on this task until 2026-11-30 · now waits on “GraphQL API”`.
- **No D-side annotation.** D's DEPENDS ON simply names T. T's LINKED FROM already shows
  `[[S]] (superseded by)`.

## 8. Indication (canonical copy)

Name the tasks, add one ⛓ clause to the existing ⊘ or ✓ sentence, and stay calm. ⛓
is already the dependency glyph in merge's copy (`⛓ “D” now waits on “T”`).

| Where | Text |
| --- | --- |
| Row meta (nav) / `relations list` / zsh | `⊘ cancels · ⛓ moves dependents` / `✓ completes source · ⛓ moves dependents` |
| Verdict (`capture-complete`, never scans) | `⊘ Cancels “{S}” · {Status} → Cancelled · its dependents will wait on “{T}”` |
| Consequence strip (nav) | `⊘ Cancels “{S}” · ⛓ {n} dependents now wait on “{T}” · removes its links from today's open Pomodoros`; complete: `✓ Completes “{S}” · ⛓ {n} dependents now wait on “{T}” · offers successors` |
| A dependent that stays | `· 1 freed (“{T}” waits on it)` / `· 1 freed (it is “{T}”)` |
| Target closed (amber) | `“{T}” is Done · nothing to wait on · {n} dependents are freed` |
| Capture row / preview | `⊘ cancelled “{S}” · Next → Cancelled · ⛓ 2 dependents now wait on “{T}”`, then merge's row per task: `⛓ “{D}” now waits on “{T}”` / `🔓 “{D}” freed · “{T}” waits on it`; dry run says `would wait on` / `would be freed` |
| Structured warning `relation_dependents_moved` | `⛓ {n} dependents of “{S}” now wait on “{T}”`. Older Mac builds render every bob warning, as cancel labels relied on. |
| Notice (nav) | `🪢 {S} — {label} → {T} · ⊘ cancelled · ⛓ moved {n} to “{T}”` |
| Batch banner | `⊘ Cancels {N} tasks · ⛓ moves {m} dependents — ↵ again to confirm` |
| Reopen notice | `stays Cancelled · reopen with Alt+] · its {n} moved dependents keep waiting on “{T}”` |
| Mobile | `⛓ moving dependents needs the desktop app` |
| Rename warning | `“{label}” is a cancel label that moves dependents in config.yml — update relations.cancel_labels` |

**JSON (additive, `schema_version` stays 1, omitted when not applicable):**

- `capture-complete` rows and verdicts gain `moves_dependents: true`.
- `capture-parse` label spans gain `moves_dependents: true`.
- `relation_cancels[]` and `relation_completes[]` rows gain:

  ```text
  dependents: {
    moved[]:  {path, line, block_id, text},
    stayed[]: {path, line, block_id?, text, reason},
    target_verdict,
    moved_line: "inserted" | "appended" | "none"
  }
  ```

- `relation_updates[]` rows gain `dependents_effect: "moved" | "freed"`.
- `bob relations list` rows gain `moves_dependents`.

## 9. Architecture

1. **Shared planner.** Move `find_open_dependents`, `validate_repoint_cycles`,
   `repoint_dependents`, and the BLOCKS add/remove helpers out of
   `task_merge/retirement.rs` into a neutral module (for example
   `src/native/dependent_moves/`). Add two policy knobs:
   - `on_cycle`: `Refuse` for merge, `Stay` for labels;
   - `missing_id`: `Refuse` for merge, `Mint` for labels.

   Add the MOVED-line writer. Merge output must stay byte-identical; the existing MG5,
   MG7, MG9, and MG21 tests guard that.
2. **Capture.** In `relations_close.rs`, for each closing edge whose policy is `Move`,
   run the planner over the staged batch **before** composing `plan_task_cancel` or
   `!`. Recovery then naturally skips moved tasks. Write order follows merge: T, then
   dependents, then S last. A failure leaves S open, which means visible duplication,
   never loss.
3. **A non-capture entry point for nav: `bob task relate`.** Proposed name and shape:

   ```text
   bob task relate [-d] [-f human|json] -l LABEL [-o] [-p PICKS] [-r SECONDS] -t TASK SOURCE...
   ```

   - It is an explicit relation gesture, so it joins the CL1/CP1 gesture list and fires
     configured effects.
   - It uses merge's shell: lock, pre-sync, plan retry loop, guarded staged writes, one
     commit, post-sync, and `--dry-run` equal to the plan.
   - Agents also get a safe, scriptable relation writer. Today their hand edits never
     fire effects.
4. **Nav.**
   - The cue comes from the live reverse index (`id → open dependents`, §14.9), so it
     needs no subprocess.
   - On Return, if the planned close moves at least one dependent, nav previews and
     commits through `bob task relate`.
     - It mirrors `429a-relation-merge-commit.js`: the same offer picker with `-p`, the
       same guarded "Undo" restore, and the same walk settle.
     - Otherwise the existing JS cancel or complete path runs unchanged.
5. **Mac.** It stays a thin client: it decodes `moves_dependents` and `dependents`, and
   renders bob's strings.
6. **Vectors.** Add `tests/fixtures/dependent_moves/vectors.json` with these sections:
   - `config`: short and long forms, every skip path, conflicts across lists;
   - `rule`: every §6.2 row and target verdict, R6, and the two-target case;
   - `moved_line`: grammar, slot, and order bytes;
   - `copy`.

   bob-plugins copies it byte-for-byte for cue parity.
7. **Contract and decision.**
   - Amend task-relations §17 CL4 step 4 and §18 CP4, and add §23 "Moving dependents".
   - Add the MOVED line to task-dependencies §14 and the mentions rule M2.
   - Update `docs/reference/configuration.md` and the glossary.
   - Write a new decision record, `closing-labels-can-move-dependents`. It reverses the
     cancel-labels research's A7 and records why: cycle-aware moves plus cases A and B.
     No existing decision record is superseded. The A7 rejection lives in research and
     in CL4's contract text.
8. **Performance.** Recovery already walks the staged snapshot. The dependent scan
   reuses that snapshot and runs only when a moving closing edge is in the draft. Check
   the Mac live preview with the existing capture-measure harness (task-dependencies
   §12.7).

**Phases:**

1. contract, vectors, and decision record;
2. engine extraction and config parsing, with merge unchanged;
3. capture integration and JSON, then the Mac render;
4. `bob task relate`, nav delegation, the JS loader, and ledger chips;
5. chezmoi enablement last.

None of these breaks a CLI or JSON contract, so no `!`.

## 10. Rejected alternatives and follow-ups

- **Virtual forwarding.** Here D keeps `[[S]]`, and Blocked derivation follows S's
  closing edge to T. Rejected because:
  - it breaks the core "relations never block" invariant;
  - a config change would re-block tasks across the vault;
  - all four engines would need forwarding;
  - D's chip would show a closed prerequisite while D is Blocked.
- **Add T instead of replacing S** on D's line, which is your manual habit in A and B.
  It keeps D-side history for free. But it turns DEPENDS ON, the live source of truth,
  into a history log, and it shows S as a *satisfied* prerequisite when S was really
  handed over. It also diverges from merge. The MOVED line carries the history instead.
  This was the closest call; Q3 asks for your preference.
- **Per-dependent picker at close.** `unblocked-tasks-are-offered` governs Pomodoro
  links, not gating. The label already is the choice, and the strip names every task.
  If you ever want it, add `dependents: ask` later; the enum leaves room.
- **Refusing on cycles, as merge does.** It would have refused case C, a legitimate
  close.
- **Moving prerequisites, or `starts after` successors.** Prerequisites would silently
  block T. Successors are relations, and relations are history. Follow-up: warn about
  orphaned successors on moving cancel labels, as merge does.
- **Recording on S through the Cancel Log.** Complete labels write no log, and cancel
  labels prepend only to an existing one. The record would be inconsistent and
  scattered.
- **Follow-up:** for moving cancel labels, offer T in S's place in today's Pomodoros, as
  merge's §3 does.

## 11. Open questions for you

1. **`verified by` gating.** In case E, two dependents would have waited three extra
   days for the e2e test. Do you want that for every `verified by`? If not, add a second,
   non-moving label.
2. **`duplicate of`.** Should it move too? (Recommended: yes.)
3. **D-side history.** Replace S with T (recommended), or keep S and add T as you did by
   hand?
4. **Nav.** Is delegating to bob through `bob task relate`, desktop only, acceptable?
   The alternative is a JS twin of the planner with shared byte vectors.
5. **Merge parity.** Should merge also adopt "stay on cycle"? I would leave merge alone
   for now.

## 12. Recommended solution

1. Extend `cancel_labels` and `complete_labels` entries with a long form,
   `{label: X, dependents: free|move}`. A bare string stays a plain close, and a bad
   entry is skipped whole.
2. Enable `dependents: move` for `duplicate of`, `superseded by`, `implemented by`, and
   `verified by`. Merge labels always move.
3. When a moving label closes an open S through an explicit gesture, re-point every open
   dependent of S to T in the same staged batch, **before** the close.
   - Dependents that cannot wait on T stay on S and are freed as today.
   - A closed, archived, or event T moves nothing.
   - An already-closed S moves nothing.
   - No dependent ever makes the close fail.
4. Write one frozen `🧱 **MOVED:** [[D…]] → [[T]]` line on S, beside its frozen BLOCKS
   line. Render it as a chip, keep it out of mentions, and never reconcile it.
5. Extract merge's re-pointer into one shared Rust planner.
   - Capture uses it directly.
   - Nav uses it through `bob task relate` whenever something moves.
   - The Mac renders bob's strings.
6. Ship the contract, a new decision record, and shared vectors first. Flip chezmoi last.
