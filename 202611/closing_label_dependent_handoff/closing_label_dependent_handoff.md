# Closing labels that move dependents: consolidated design

> **Research query:** Should a relation label configured in `cancel_labels` or
> `complete_labels` gain a configurable behavior that hands off (moves) any task
> dependencies on the source task to the destination task, starting with `superseded by`,
> `verified by`, and `implemented by`, and is a complex entry such as
> `{ label: "verified by", transfer_deps: true }` the right configuration schema? Make
> clear on the closed source task which dependencies moved, critique the plan, call out
> any justified requirement adjustments, and recommend an intuitive, reliable, and
> beautiful solution.

![Infographic summarizing the proposed design: a moving closing label re-points open dependents from source S to target T before S closes, opts in per label with dependents: move, keeps closing when a dependent cannot move, leaves a frozen MOVED receipt on S, and runs on one shared Rust planner](closing_label_dependent_handoff_infographic.png)

## Bottom line

**Build it. [All five researchers](#about-this-report) independently said yes**, and the vault already
proves the need: twice in the last week (11-25 and this morning at 07:00) you closed a
task with a closing label and then hand-patched the freed dependent's DEPENDS ON line
onto the destination within minutes (cld §2, vault commits `7a0b3bec`, `4dc2dd69`,
`9dd09c47`). Today's contract is explicit — `docs/task-relations.md:1373`: a closing
label performs "**no successor offers** and no dependency transfer" — so when S is
replaced, implemented, or awaiting verification, every open task waiting on S is
*freed* even though the work it waited for has not happened. That false unblock is the
gap this feature closes.

The consolidated design, with each departure from your sketch called out in [requirement adjustments](#requirement-adjustments):

1. **Config:** long-form entries in the existing lists —
   `- {label: superseded by, dependents: move}` — not `transfer_deps: true` ([configuration schema](#configuration-schema)).
2. **Semantics:** when a moving label closes S through an explicit gesture, every open
   task that **depends on S** is re-pointed to T in the same staged batch, *before*
   the close; a dependent that cannot move stays on S and is freed exactly as today.
   No dependent ever makes the close fail ([semantics](#semantics)).
3. **Record:** one frozen `🧱 **MOVED:** [[D1]] • [[D2]] → [[T]]` line on S, beside
   its frozen BLOCKS line ([the record on S](#the-record-on-s)).
4. **Engine:** extract `bob task merge`'s dependent re-pointer
   (`src/native/task_merge/retirement.rs`) into one shared Rust planner; capture uses
   it directly, Obsidian delegates through a new `bob task relate` when anything
   moves, and the Mac renders bob's strings ([architecture](#architecture)).

## Is this a good idea

**Yes, with high conviction and two honest costs.** The idea is not convenience
sugar; it fixes a correctness gap in the dependency model. The earlier cancel-labels
research (`research:202610/cancel_labels_for_task_relations/`) rejected transfer
because one real vault chain would have cycled; every researcher re-examined that
evidence and concluded it argues against *unconditional or refusing* transfer, not
against transfer that understands cycles (the [per-dependent fates](#per-dependent-fates) table handles that exact chain
correctly).

The costs to accept knowingly:

- **A link gesture becomes a cross-note write.** Committing one relation can now edit
  several other notes. Mitigation: the pre-commit cue names every moved task, the
  result lists each one, and S keeps a durable MOVED record. This is the same bargain
  merge labels already made.
- **`verified by` gates harder than today.** In one real case (cld case E, in [vault evidence](#vault-evidence) below)
  two dependents would have waited three extra days for an e2e verification. That is
  exactly the semantics you asked for, but it is per-label and opt-in: if some
  verifications should not gate dependents, keep a second, non-moving label (open
  question Q1 in [open questions for Bryan](#open-questions-for-bryan)).

What no researcher would do instead: virtual forwarding (derive Blocked through S's
closing edge — breaks "relations never block" and makes config changes rewrite vault
state), always-on transfer for every closing label (removes the escape hatch and
silently changes the shipped CL4 contract), a merge label for these cases (merge
copies notes into T and always cancels — wrong operation), or moving S's **own
prerequisites** onto T (silently blocks T on work it never owned; merge deliberately
leaves them as `prerequisites_left[]`).

### Vault evidence

cld's scan was the decisive input.

Label use today: `implemented by` 166, `superseded by` 40, `merged into` 22,
`verified by` 14, `duplicate of` 5. Of ~237 closed closing-label sources, only ~9 had
open dependents at close — the feature is rare per close but decisive when it fires:

| Case | What happened | What a move would have done |
| --- | --- | --- |
| **A. Roost** (`bob.md`, 11-30) | `verified by` close freed `sase#^roost-skill`; you hand-added the verification task to its DEPENDS ON 3 minutes later | Your manual fix, automated, with a record on S |
| **B. WhisperFlow** (`job.md`, 11-25) | `superseded by` close; same commit hand-moved the dependent | Same |
| **C. Write introduction** (`done/sase_blog_done.md`) | `superseded by [[#^intro-v1]]`, but the new intro *depends on* the freed draft ("write last") | A move would cycle → the dependent stays and is freed. Correct — and the reason October's research rejected transfer |
| **D. Real ID** (`done/cash_done.md`) | `duplicate of` freed a dependent you later hand-relinked to the duplicate's target | The dependent would have waited on its real prerequisite |
| **E. Video** (`done/sase_done.md`) | `verified by` freed two dependents on 11-17; verification finished 11-20 | Both wait three more days — the `verified by` policy question |

## Requirement adjustments

All adjustments are called out:

| # | Your requirement | Adjusted to | Why |
| --- | --- | --- | --- |
| R1 **[CLARIFIED]** | "any task dependencies on the source task" | **Open dependents only**: open tasks whose DEPENDS ON names S. S's own prerequisites, notes, dates, and closed history stay on S. | Unanimous across all five reports. "Deps" is directionally ambiguous; moving S's prerequisites would silently block T. Merge made the same call. |
| R2 **[CHANGED]** | `{label: X, transfer_deps: true}` | `{label: X, dependents: free\|move}`, default `free`; a bare string stays a plain close. | All five rejected `transfer_deps` ([configuration schema](#configuration-schema)). The enum names the fate in Bob's own words and leaves room for `ask` later. |
| R3 **[ADDED]** | — (failure policy) | A dependent that cannot move **stays on S and is freed as today**, named in the cue with a reason. A moving label never refuses a close a plain label would allow. | Case C. Makes the feature purely additive — it cannot regress a working gesture. Resolves the swarm's biggest split ([where the swarm disagreed](#where-the-swarm-disagreed)). |
| R4 **[ADDED]** | — (target state) | A closed, archived, or Event Task target moves nothing; dependents are freed with an amber caveat. An already-closed S gets the link only. | A dead task cannot carry obligations; CL5/CP5 already allow closed targets, and retroactive moves would re-block tasks you may have since started. |
| R5 **[ADDED]** | three labels | **Also `duplicate of`** (recommended; confirm in Q2). | Case D is the same false unblock. When the canonical target is closed — the common duplicate case — R4 makes it a harmless no-op. |
| R6 **[ADDED]** | "very clear on the source task" | One frozen `🧱 **MOVED:**` line on S ([the record on S](#the-record-on-s)). BLOCKS + MOVED together list everything that waited on S at close. | Frozen BLOCKS already means "was blocking, then **freed**" (`✓ freed N` chips); reusing it would lie. |
| R7 **[INHERITED]** | — | Fires once, at an explicit gesture's commit, like CL1/CP1: never on reconcile, rename, hand edits, config changes, or an `Unchanged` re-add. Reopening S never pulls dependents back; relabel-away never un-moves. | Relations are history. Unanimous. |
| R8 **[ADDED]** | — | `merge_labels` always move dependents; `dependents:` is not accepted there (or warns `has no effect`). | Merge is "cancel + copy notes + move dependents"; documenting it that way makes the model one idea. |

## Configuration schema

### Recommended schema

```yaml
relations:
  cancel_labels:
    - {label: duplicate of, dependents: move}    # R5, pending Q2
    - {label: superseded by, dependents: move}
  complete_labels:
    - {label: implemented by, dependents: move}
    - {label: verified by, dependents: move}
  successor_labels: [starts after]
  merge_labels: [merged into]                    # merges always move
```

Grammar: an entry is a string (≡ `{label: X, dependents: free}`) or a mapping with
required `label` and optional `dependents: free | move`. This is the familiar YAML
idiom of Docker Compose `ports:` and GitHub Actions steps: string for the common
case, mapping when a label needs more.

### Why this shape

Backed by 4 of 5 researchers:

| Option | Verdict |
| --- | --- |
| **Long-form entries in the existing lists** (your sketch, refined) | **Recommended** (cdx, cld, mus; gem's runner-up). Everything about a label in one place; strict superset of today's grammar; no duplicated strings; extends to future per-label options. |
| Sibling list `handoff_labels: [...]` / `transfer_dependents_labels: [...]` (grk) | Rejected. Duplicates each label across two lists (rename/typo drift), and inverts the learned rule that a label in two lists is an error. grk's real objection — old parsers skip mappings — is answered by rollout order ([rollout safety](#rollout-safety)). |
| Unified `relations.labels:` map, `{effect, dependents}` per label (gem) | Right **end state** if per-label options keep growing (it makes one-effect-per-label structural, like `types:` in `themes.rs`), but today it means migrating four shipped lists across Rust, JS, vectors, docs, and chezmoi for one boolean's worth of need. The long form is this map partitioned by effect, so it can migrate later without a semantic change. |
| Per-list or global boolean | Dead on arrival: cannot split `duplicate of` from `superseded by`. |
| Always-on, no config | Silently changes the shipped CL4 contract; removes the per-label escape hatch. |

**Field name.** All five reports independently rejected `transfer_deps`:
"deps" invites the opposite (outgoing) reading six months later, "transfer" already
names capture's `>` transfer lines, and "hand-off" already names the `hand_off`
successor-offer group ("Hand-offs", verified at `docs/task-dependencies.md:1051`) and
the `x*` park gesture. `dependents: move` states exactly what moves and matches the
MOVED line and the "now waits on" copy; the cdx/mus/gem alternative
`transfer_dependents: true` is acceptable but leaves the vocabulary split.

### Parse rules

Fail toward fewer effects, never toward a silent plain close.

- A bad mapping entry is **skipped whole**, with a precise warning naming the list,
  index, and reason: missing/illegal `label`, unknown key, a `dependents` value other
  than exact `free`/`move`, or `dependents` in a merge/successor list. A skipped
  label just **links** — it must never close-and-free, because that is the exact
  outcome the flag exists to prevent (cdx's key safety argument, adopted over mus's
  "treat bad flag as false").
- Duplicate normalized keys in one list collapse; conflicting `dependents` values
  warn and the first wins. The four-list overlap rule, catalog overlay,
  hide-is-not-disable (`decisions:relation-label-hide-is-suggestions-only`), and
  "bob never edits config.yml" are unchanged.
- Rust: `CancelLabel` gains `dependents: DependentsPolicy {Free, Move}`;
  `RelationsConfig::dependents_policy(key)` returns `Move` for merge labels. JS
  (`021/022-relations-*.js`) gains a `move` key set from the same YAML. Keep the
  deliberate per-entry `serde_yaml::Value` validation style — serde untagged unions
  have weak mismatch diagnostics (cdx).

[The config-fallback diagram](#figure-config-fallback) shows both failure paths, an
invalid entry under an updated parser or any mapping under an old one, ending at link-only
rather than a silent close-and-free.

<div id="figure-config-fallback">

```mermaid
---
title: "Proposed: can this mapping enable a moving close?"
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TD
  ENTRY["`**Mapping entry**<br/>Intends to move dependents`"]
  SUPPORT{{"`**Parser supports mappings?**`"}}
  VALID{{"`**Entire entry valid?**`"}}
  LINK["`**Link only**<br/>Skip mapping; warn`"]
  CLOSE["`**Moving close enabled**<br/>On an explicit gesture`"]
  ENTRY -.-> SUPPORT
  SUPPORT -->|"No: old parser"| LINK
  SUPPORT -.->|"Yes: updated parser"| VALID
  VALID -.->|"No"| LINK
  VALID -.->|"Yes"| CLOSE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class SUPPORT,VALID decision
  class ENTRY,LINK muted
  class CLOSE outcome
  class VALID,CLOSE proposed
```

_Either invalidity or an old parser yields link-only; only a supported, valid mapping enables a moving close._

</div>

### Rollout safety

Verified in `src/native/config/relations.rs:330`: today's parser warns
`expected a string; skipping` on any mapping, and the JS twins do the same. An
out-of-date bob or plugin therefore turns a long-form label into **link-only** (no
close at all) — safe but inert. Ship bob-cli, bob-plugins, and the Mac app first;
flip chezmoi **last**. This is the same ordering cancel labels used, and it is why
the long-form hazard grk flagged is manageable rather than disqualifying.

## Semantics

### The rule

> When an explicit relation gesture closes S through a label whose policy is
> `dependents: move`, every open task waiting on S waits on T instead, **before** S
> closes. A dependent that cannot wait on T stays on S and is freed by the close
> exactly as it is today. Nothing ever moves back.

```mermaid
---
title: "When a moving label closes S, where does each dependent go?"
accTitle: "Dependent fate under a moving closing label"
accDescr: "When an explicit gesture closes source S through a moving cancel or complete label, bob first checks whether target T can hold dependents, then routes each open dependent either onto T or leaves it on S, where the close frees it exactly as today."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 200
---
flowchart TD
  Q1{{"`**Can T hold dependents?**`"}}
  ALL["`**All stay on S**<br/>T closed, archived, or an event;<br/>the close frees them as today`"]
  Q2{{"`**Could D wait on T?**`"}}
  STAY["`**Stays on S**<br/>D is T, or T waits on D;<br/>the close frees it as today`"]
  Q3{{"`**Can bob rewrite D?**`"}}
  KEEP["`**Left untouched**<br/>malformed or read-only;<br/>named in a warning`"]
  MOVE["`**Moves to T**<br/>now waits on T, before S closes;<br/>named on S's MOVED line`"]
  Q1 -->|"No"| ALL
  Q1 ==>|"Yes · each open D"| Q2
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
close leaves it; the grey outcomes are today's behavior, so no dependent can ever
make the close fail. (Rendered 808 × 908 px, fit 80.8%, mermaid-cli 12.0.0 under the
PDF config.)

### Per-dependent fates

| Dependent D | Fate |
| --- | --- |
| Open, writable, well-formed DEPENDS ON, no cycle | S's link becomes T's canonical link; `[dependsOn::]` rebuilt; D leaves S's BLOCKS projection and joins T's. |
| D already waits on both S and T | Deduplicate to one T edge; still counts and lists as moved. |
| D **is** T (verification waits on implementation — the common `verified by` shape) | Stays and is freed; T recovers normally and, on complete, may be offered. Never create T → T. |
| T waits on D, directly or through a chain (case C) | Stays and is freed — the cycle-aware answer that makes October's counterexample come out right. |
| Malformed or uncertain DEPENDS ON; unresolved links | Line left byte-for-byte (merge's R4 breadcrumb policy); warned with location. |
| In the read-only previous daily note | Left untouched; warned. |
| No `^block-id` | **Mint one** in the batch, as BLOCKS writers and capture `&` already do. (Merge refuses here — `merge_dependent_missing_id`, verified `retirement.rs:271` — but a close gesture should not inherit that refusal.) |
| Closed dependent | Never touched. History is not rewritten into new commitments. |

Cycle checks run against the **whole proposed batch graph** (merge's
`validate_repoint_cycles` already tests proposed edges, including `^prj` project
inheritance via `merge_dependency_edges`), so two individually harmless moves cannot
jointly cycle. One source closed by two moving edges to two targets fans out: D
waits on **both** (S was split; D needed all of it), and the MOVED line lists both —
see [where the swarm disagreed](#where-the-swarm-disagreed) for the dissent.

### Interactions

- **Recovery and `[unblocked::]`.** Moves land before the close (merge's MG9
  ordering), so recovery never sees a moved dependent: no transient unblock, no
  `[unblocked::]` stamp, no TICKLER resurfacing. Dependents that stay are recovered
  exactly as today.
- **Successor offers.** A moved dependent is never offered as a `hand_off` row (it
  is still Blocked, now on T). Per `decisions:unblocked-tasks-are-offered`, T is
  never auto-linked; offering T in S's Pomodoro slot (as merge does) is a follow-up,
  not v1.
- **Projects.** A `^prj` dependent's own S link moves once; residents inherit the
  changed blocker naturally (`decisions:projects-block-from-prj-line`). Residents are
  never given manufactured T links. If S is a `^prj`, only authored incoming edges
  move; its residents keep the existing close behavior.
- **Tree close (`!`).** Only S's own dependents move; embedded subtasks freed by the
  tree close free their dependents as today (documented v1 limit).
- **`~~` with a new target.** Dependents move onto the task the capture creates;
  multi-item drafts plan over earlier items' staged results, so a chain S1→S2→S3
  lands on S3.
- **Plain-link absorption.** A re-point that joins (D, T) absorbs any plain LINKS
  entry between them, as merge's MG21 does; labelled relations stay.
- **Cancelled S with `starts after` successors.** Follow-up: emit merge's
  `successors_orphaned[]` warning.

### Invariants

Each invariant below is a property test:

1. A moving close followed by `bob task reconcile` is a no-op.
2. No dependent is ever transiently unblocked.
3. `--dry-run` equals the commit except `dry_run`; an `Unchanged` re-run writes
   nothing.
4. On a closed S, frozen BLOCKS + MOVED together list S's open dependents at close.
5. Deleting every MOVED line changes no blocking, promotion, offer, field, or edge —
   nothing reads it as input.
6. The moving label's outcome on **S's own status** always equals the plain label's.

## The record on S

One frozen MOVED line:

```markdown
- [-] #task Ship v1 via REST [cancelled:: 2026-11-30] ^rest
	- ⛓️ **DEPENDS ON:** [[#^api-design]]
	- 🧱 **BLOCKS:** [[#^rest-load-test]]
	- 🧱 **MOVED:** [[#^mobile-app]] • [[docs#^api-guide]] → [[#^graphql]]
	- 🪢 **LINKS:** superseded by [[#^graphql]]
```

The block reads top to bottom: what S waited on, what its close freed, what it passed
on, and why. Four of five researchers converged on exactly this shape — one frozen
managed line in the BLOCKS family (cld `MOVED`, grk/gem `HANDED OFF`, mus
`TRANSFERRED`); cdx's timestamped multi-line log is strictly more history than one
close event needs. **MOVED** wins the name because `hand_off` and "Hand-offs" are
already the successor-offer group and `transfer` already names capture's transfer
lines — and "moved" is your own word in the request.

Non-negotiable constraints, all satisfied (gem's analysis):

- **Written once by the closing commit, then frozen.** Reconcile never rewrites or
  deletes it; reopening S leaves it as history (the reopen notice says so); a later
  reopen-and-re-close appends a second line. The membership is a snapshot of the
  event — if T later hands off to U, S still says it handed off to T.
- **Closed-registry grammar duties.** The Depends-On/BLOCKS/LINKS/LINKED FROM
  parsers return not-a-line for it (cross-parse vectors); mentions rule M2 exempts
  its links so no dependent gains a spurious `(💬 mentions)`; it is never a drawer;
  tidy orders it; `bob task move` / `archive` / renames repair its links like any
  managed line. A beautiful receipt that created phantom mentions or became a
  tree-close target would be a serious defect.
- **Chip** (ledger-tools, frozen BLOCKS family, muted, no edit controls):
  `🧱 moved ( ? Mobile app ) ( ? API guide ) → ( / GraphQL API )`, with live status
  boxes and the tooltip `Waited on this task until 2026-11-30 · now waits on "…"`.
- **No D-side annotation.** D's DEPENDS ON simply names T; T's LINKED FROM already
  shows `[[S]] (superseded by)`, and T's BLOCKS projection picks the dependents up.

## Indication

Name the tasks, add one ⛓ clause to the existing ⊘/✓ sentence, stay calm. ⛓ is
already merge's dependency-copy glyph; color never carries the meaning alone.

| Where | Copy |
| --- | --- |
| Label row / catalog / `relations list` | `⊘ cancels · ⛓ moves dependents` / `✓ completes · ⛓ moves dependents` |
| Consequence strip (nav, counted from the live reverse index) | `⊘ Cancels "{S}" · ⛓ 2 dependents now wait on "{T}" · removes its links from today's open Pomodoros` |
| A dependent that stays | `· 1 freed ("{T}" waits on it)` / `· 1 freed (it is "{T}")` |
| Closed target (amber) | `"{T}" is Done · nothing to wait on · {n} dependents are freed` |
| Capture result, per task (merge's sentence, byte-identical) | `⛓ "{D}" now waits on "{T}"` / `🔓 "{D}" freed · "{T}" waits on it`; dry run says `would` |
| Return hint | `↵ link, move deps & cancel` · batch banner counts moves · reopen notice: `its {n} moved dependents keep waiting on "{T}"` |
| Mobile | `⛓ moving dependents needs the desktop app` |
| Rename warning | `"{label}" is a cancel label that moves dependents in config.yml — update relations.cancel_labels` |

`capture-complete` never scans the vault (CL7/CP7); gem's trick keeps the typed cue
honest at O(1): it already reads S's note, so S's own BLOCKS line yields an instant
`· moves {k} dependents to "{T}"` estimate, and the settled `--dry-run` preview shows
the authoritative named list before submit. Do not say `unblocked N` or `freed N`
for moved tasks anywhere.

**JSON (additive, `schema_version` stays 1, omitted when inapplicable):**
`capture-complete` rows/verdicts and `capture-parse` label spans gain
`moves_dependents: true`; `relation_cancels[]` / `relation_completes[]` gain
`dependents: {moved[], stayed[] (with reason), target_verdict, moved_line}` rows of
`{path, line, block_id, text}`; `bob relations list` rows gain `moves_dependents`.
No `!` contract break anywhere in this feature.

## Architecture

1. **One shared planner in Rust.** Extract `find_open_dependents`,
   `validate_repoint_cycles`, `repoint_dependents`, and the BLOCKS add/remove helpers
   from `task_merge/retirement.rs` into a neutral module (e.g.
   `src/native/dependent_moves/`) with two policy knobs: `on_cycle: Refuse` (merge) /
   `Stay` (labels) and `missing_id: Refuse` (merge) / `Mint` (labels). Merge's public
   behavior stays byte-identical (MG5/MG7/MG9/MG21 tests guard it); do **not** call
   `plan_task_merge` as a shortcut — merge copies notes and retires as Cancelled.
   Preview, counts, receipt, and JSON must all derive from this one plan.
2. **Capture.** In `relations_close.rs`, run the planner over the staged batch for
   each closing edge whose policy is `Move`, **before** composing the cancel/complete
   plan; recovery then naturally skips moved tasks. Use the guarded staged snapshot
   (as `relations_merge.rs` does) so preimage checks cover every scanned note. Write
   order follows merge: T, then dependents, then S **last** — a partial failure
   leaves S open (visible duplication, never a lost obligation).
3. **A non-capture entry point: `bob task relate`.** An explicit relation gesture
   command (joins the CL1/CP1 gesture list) using merge's shell: lock, pre-sync,
   plan-retry loop, guarded staged writes, one commit, `--dry-run` equal to the
   plan, and `cli_rules.md` conventions. Agents also gain a safe scriptable relation
   writer — today their hand edits never fire effects.
4. **Obsidian.** The cue comes from nav's live reverse index (no subprocess). On
   Return, when the planned close moves ≥ 1 dependent, nav previews and commits
   through `bob task relate`, mirroring `429a-relation-merge-commit.js` (same offer
   picker, same guarded whole-operation Undo, same walk settle — one gesture advances
   the walk once). Otherwise the existing JS cancel/complete path runs unchanged;
   mobile refuses moving labels with the teaching line. See [where the swarm disagreed](#where-the-swarm-disagreed)
   for the JS-twin dissent.
5. **Mac.** Thin client (`decisions:mac-capture-is-a-thin-client`): decode
   `moves_dependents` and `dependents`, render bob's strings; a new plugin/Mac build
   must refuse the move action when its backend lacks the capability.
6. **Vectors.** `tests/fixtures/dependent_moves/vectors.json` with `config`, `rule`,
   `moved_line`, and `copy` sections; bob-plugins copies byte-for-byte for cue
   parity. Feed the same config fixtures to Rust and JS.
7. **Docs and decision.** Amend task-relations §17 CL4 / §18 CP4, add a "Moving
   dependents" section; add MOVED to task-dependencies §14 and mentions rule M2;
   update configuration reference and glossary; write a new decision record
   `closing-labels-can-move-dependents` recording why this reverses the October
   research's rejection (cycle-aware stays plus vault cases A/B/D). Contract and
   vectors first, then engine, then capture+Mac, then `bob task relate`+nav, then
   **chezmoi last**. Releases ride the daily train as usual
   (`decisions:bob-cli-releases-ride-a-daily-train`).

[The Obsidian dispatch diagram](#figure-obsidian-dispatch) traces nav's branches for a
moving-label close: mobile refuses, a zero-move close keeps the JS path, and any move
goes through `bob task relate` to the shared planner.

<div id="figure-obsidian-dispatch">

```mermaid
---
title: "Proposed: when does Obsidian delegate a close?"
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 200
---
flowchart TD
  NAV["`**Moving-label close**<br/>Obsidian; capable backend`"]
  MOBILE{{"`**On mobile?**`"}}
  REFUSE["`**Refuse moving label**<br/>Desktop app required`"]
  MOVES{{"`**Any dependents will move?**`"}}
  JS["`**Existing JavaScript path**<br/>Cancel or complete`"]
  RELATE["`**bob task relate**<br/>Preview and commit`"]
  RUST["`**Shared Rust planner**<br/>Plan dependent rewrites`"]
  NAV -.-> MOBILE
  MOBILE -.->|"Yes"| REFUSE
  MOBILE -.->|"No: desktop"| MOVES
  MOVES -.->|"No: zero"| JS
  MOVES -.->|"Yes: at least one"| RELATE
  RELATE -.->|"uses"| RUST
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class NAV,RELATE,RUST focus
  class MOBILE,MOVES decision
  class REFUSE,JS muted
  class MOBILE,MOVES,REFUSE,RELATE,RUST proposed
```

_With a capable backend, desktop moves use Rust; zero-move closes retain JavaScript, and mobile refuses moving labels._

</div>

## Where the swarm disagreed

The lead's resolutions, question by question:

| Question | Positions | Resolution |
| --- | --- | --- |
| Cycle / unsafe dependent | **Refuse the whole operation** (cdx, mus, gem) vs **stay-and-free** (cld, grk) | **Stay-and-free.** Case C is a real, legitimate close that refusal would break; the rule makes the feature purely additive ([invariant 6](#invariants)). The refusers' under-application worry is met by naming every stayed dependent with its reason in the cue and result. Merge keeps refusing — folding identity into T is a different promise. |
| Closed target with dependents | Refuse (cdx) vs skip + amber caveat (rest) | **Skip + caveat.** CL5/CP5 deliberately allow closed targets; a loud caveat beats breaking a legal gesture. |
| Missing `^block-id` | Refuse like merge (cdx, mus) vs mint (cld, gem) | **Mint.** BLOCKS writers and capture `&` already mint; a close gesture refusing on a technicality would regress R3. |
| Config shape | Long form in existing lists (cdx, cld, mus) vs sibling list (grk) vs `relations.labels` map (gem) | **Long form**; map is the documented promotion path when a second per-label option appears; sibling list rejected for key drift. |
| Field spelling | `dependents: move` (cld) vs `transfer_dependents: true` (cdx, mus, gem) vs `handoff` (grk) | **`dependents: move`** for one vocabulary across config, MOVED line, and copy; the boolean is an acceptable fallback, `transfer_deps` and `handoff` are not (verified collisions). |
| Two targets in one commit | Refuse (cdx, grk) vs fan out — D waits on both (cld, gem) | **Fan out.** Deterministic (no order dependence), semantically faithful to "S was split", and the MOVED line lists both targets. Rare enough that refusal would be pure friction. |
| Record on S | One frozen line (cld, grk, gem, mus) vs timestamped log subtree (cdx) | **One frozen line** (`🧱 **MOVED:**`); one close event is one line; a reopen-and-re-close appends. |
| Obsidian engine | Delegate to Rust (cdx, cld, grk) vs pure-JS twin with shared vectors (mus, gem) | **Delegate via `bob task relate`** when anything moves. Merge labels already prove the delegation pattern survives nav's close flow (undo, offers, walk settle); one engine kills the drift risk that a vault-wide multi-note rewrite cannot afford. Cost accepted: desktop-only moves and ~150 ms latency on this rare path. gem's integration inventory (mail-close confirm, req-close audit, successor picker, walk advance) becomes the delegation checklist, not a reason to fork the engine. |
| `duplicate of` | Enable (cld, gem) vs leave off (cdx, mus, grk) | **Recommend enabling** (R5): case D is real evidence, and R4 makes the closed-target duplicate case a no-op. Explicitly flagged for your confirmation since you named three labels. |

## Open questions for Bryan

1. **`verified by` gating** (case E): should every `verified by` hold dependents
   until verification lands? If not, keep a second non-moving label for light QA.
2. **`duplicate of`**: include in the first enablement? (Recommended yes.)
3. **D-side history**: replace S with T on D's DEPENDS ON (recommended; the MOVED
   line carries history), or keep S and append T as your manual fixes did? The
   latter turns the live source of truth into a history log and shows S as a
   *satisfied* prerequisite, which it is not — but it was your hand-rolled habit, so
   it is flagged.
4. **Nav delegation**: is desktop-only moving (with the mobile teaching refusal)
   acceptable? The alternative is gem's JS twin pinned by shared vectors.

## Recommended solution

1. Extend `cancel_labels` / `complete_labels` entries with a long form,
   `{label: X, dependents: free|move}` (default `free`; bare string unchanged; bad
   entries skipped whole toward link-only, never toward close-and-free).
2. Enable `dependents: move` for `superseded by`, `implemented by`, `verified by` —
   and, pending [Q2](#open-questions-for-bryan), `duplicate of`. Merge labels always move.
3. On an explicit moving-label close of an open S: re-point every open dependent of
   S to T in the same staged batch, before the close. Dependents that cannot move
   stay and are freed exactly as today; a closed/archived/event T moves nothing
   (amber caveat); an already-closed S moves nothing; no dependent ever fails the
   close; nothing ever moves back.
4. Write one frozen `🧱 **MOVED:** [[D…]] → [[T]]` line on S beside its frozen
   BLOCKS line; render it as a muted live-status chip; exempt it from mentions,
   dependency inference, and reconcile.
5. One shared Rust planner extracted from merge (`on_cycle: Stay`,
   `missing_id: Mint` for labels); capture composes it before the close; nav
   delegates through a new `bob task relate`; the Mac renders bob's strings;
   everything pinned by shared vectors.
6. Ship contract + vectors + decision record first, then engine, then surfaces;
   flip chezmoi last. All JSON additive; no `!` break.

This is intuitive (the label that says "T is the real work" keeps the graph waiting
on T), reliable (one engine, moves land before the close, purely additive failure
policy, explicit-gesture-only), and beautiful (a task block whose BLOCKS, MOVED, and
LINKS lines tell the whole story in three readable lines).

## About this report

*Lead consolidation · 2026-11-30 · merges independent reports cdx, cld, grk, mus, and
gem (siblings in this directory) plus the lead's own source verification in bob-cli
`b0df92e7`.*

**Question.** Should a `cancel_labels` / `complete_labels` label such as
`superseded by`, `verified by`, or `implemented by` hand the source task's
dependencies off to the destination task? What is the best config schema, and how
should the closed source make the moves unmistakable?

### Evidence

Sibling reports: `closing_label_dependent_handoff__{cdx,cld,grk,mus,gem}.md` (grk's
rendered figures ride along as `dependent_routing.*` / `schema_choice.*`). Lead
verification in bob-cli `b0df92e7`: `src/native/config/relations.rs:307–345`
(string-only `parse_effect_labels`, "expected a string; skipping"),
`docs/task-relations.md:1373` ("no successor offers and no dependency transfer"),
`src/native/task_merge/retirement.rs:271` (`merge_dependent_missing_id`),
`docs/task-dependencies.md:1051` (`hand_off` offer group). Vault evidence and label
counts are cld's live-vault scan; the October rejection is
`research:202610/cancel_labels_for_task_relations/`. Decisions consulted:
`task-deps-are-depends-on-links`, `unblocked-tasks-are-offered`,
`unblocked-tasks-resurface-as-ticklers`, `task-lanes-are-sticky`,
`projects-block-from-prj-line`, `capture-link-drops-blocking-deps`,
`relation-label-hide-is-suggestions-only`, `relation-label-rename-rewrites-history`,
`relation-label-prefs-live-in-per-host-journal`, `mac-capture-is-a-thin-client`,
`task-log-entries-are-stamped-at-write`, `decision-rules-are-read-at-planning-time`,
`bob-cli-releases-ride-a-daily-train`.
