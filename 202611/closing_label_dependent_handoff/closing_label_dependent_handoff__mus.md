# Transferring dependents on relation close: schema, semantics, and recommendation

Research report (`__mus`) — how `cancel_labels` / `complete_labels` should
optionally move the source task's dependents to the destination task, with a
critique of the proposal and a recommended design.

Scope: `docs/task-relations.md` §§17–18 (cancel/complete labels),
`src/native/config/relations.rs`, `src/native/capture/relations_close.rs`,
`src/native/task_merge/retirement.rs`, `src/native/task_cancel/recovery.rs`,
`src/native/task_complete/recovery.rs`, `docs/reference/configuration.md`.
Governing decisions: `decisions:relation-label-hide-is-suggestions-only`,
`decisions:mac-capture-is-a-thin-client`.

## 1. Verdict up front

This is a good idea, and it fixes a real semantic gap rather than adding
convenience: today closing S via a close label **releases** S's blocked
dependents to Ready even when the close names a living successor T
(`superseded by`, `implemented by`, `verified by`). For exactly these three
labels that release is wrong — the dependent's true prerequisite is now T,
which is still open. Transferring open dependents S → T at commit is the
correct default *for these labels*, not for close labels in general.

Recommended solution (details in §7):

- **Per-label opt-in co-located with the label**, accepting both a string and
  a mapping in `cancel_labels` / `complete_labels`, but with the flag named
  **`transfer_dependents`** (adjustment from the proposed `transfer_deps`;
  see §3 for why the rename matters):

```yaml
relations:
  cancel_labels:
    - duplicate of
    - label: superseded by
      transfer_dependents: true
  complete_labels:
    - label: implemented by
      transfer_dependents: true
    - label: verified by
      transfer_dependents: true
```

- **Transfer means incoming edges only**: every *open* task whose accepted
  `⛓️ DEPENDS ON` line names S is rewritten to name T instead, before close
  recovery runs. S's own prerequisites stay on S as history (merge precedent:
  `prerequisites_left`, not moved).
- **Provenance on S**: one new write-only managed child line,
  `↪️ TRANSFERRED`, plus additive JSON/human output and cue copy. Cancel Log
  behavior is unchanged.
- Enable for exactly `superseded by`, `implemented by`, `verified by`.
  Leave `duplicate of`, `merged into`, and `starts after` alone (§6).

## 2. What exists today

- `cancel_labels` / `complete_labels` (plus `merge_labels`,
  `successor_labels`) are `Vec<CancelLabel> { key, name }` parsed from
  **string-only** sequences (`src/native/config/relations.rs`,
  `parse_effect_labels`). Non-string entries warn and are skipped. One
  normalized key in more than one list is dropped from **all** lists with a
  warning (the one-effect-per-label rule, spanning four lists since merge
  labels landed).
- Committing an explicit add/relabel into a close label closes the **source**
  exactly as Task Card Cancel / managed Done would, once, at commit. It never
  fires on reconcile, rename, hand edits, unlink, relabel-away, or
  `Unchanged` re-adds (`docs/task-relations.md` §§17–18, CL1/CP1).
- Close recovery today **releases** dependents: cancelled/completed S stops
  blocking, and Blocked dependents with no other open reason recover to Ready
  (`task_cancel/recovery.rs`, `task_complete/recovery.rs`). There are no
  successor offers on cancel; complete runs the normal offer pass.
- Merge labels already do the closest thing to this proposal: merge repoints
  S's **open dependents** to T, refuses on cycle (`merge_dependency_cycle`),
  refuses when a dependent has no block id, leaves `T depends on S` in place
  for cancel-recovery to handle, drops absorbed plain links both directions
  (§22 tie rules), keeps S's own prerequisites as `prerequisites_left`, and
  reports orphaned `starts after` successors. Any transfer design should reuse
  `find_open_dependents` / `validate_repoint_cycles` in
  `src/native/task_merge/retirement.rs` rather than inventing a second
  dependent-finder.

## 3. Terminology adjustment: dependents, not deps

The request uses "dependencies on the source task", "transfer_deps", and
"transfer source task deps" interchangeably. Those name **opposite edge
directions**:

| Reading | Edges moved | Effect |
|---|---|---|
| **Dependents (incoming)** — tasks waiting **on S** now wait **on T** | D→S becomes D→T | D stays Blocked until T closes |
| **Prerequisites (outgoing)** — S's own prerequisites become T's | S→P becomes T→P | T becomes Blocked on S's old prerequisites |

Only the first reading is correct for these labels. "S superseded by T" means
whoever waited on S should wait on T. Moving S's *outgoing* prerequisites onto
T would block T on work T never owned, could cycle (T→…→S→P rewrites are the
classic surprise), and duplicates what merge deliberately refuses to do
(`prerequisites_left` is reported with a hint to add by hand). The flag must
therefore be named **`transfer_dependents`**, not `transfer_deps` — the
proposed name will mislead every future reader into the outgoing reading.
This is the one substantive adjustment to the proposal; the rest is detailing.

## 4. Critique of the plan

**Why it is right.** Without transfer, `superseded by` actively misleads:
D waits on S, S is superseded by open T, D pops to Ready as if unblocked
while its true prerequisite is untouched. The close label promises
continuity ("the work continues over there") and then breaks the chain. The
manual repair — finding every dependent and repointing by hand — is exactly
the toil close labels exist to remove, and it is error-prone across notes.

**Where the proposal as sketched is under-specified.**

1. Direction (fixed in §3).
2. Schema shape (fixed in §5): bare `{ label, transfer_deps }` needs a home
   for the existing string entries, unknown-key tolerance, and the overlap
   rule spelled out.
3. Visibility (fixed in §7): JSON output alone does not satisfy "very clear
   on the source task" — Done writes no log line today (CP4), so completes
   need a new surface while cancels can extend none (Cancel Log must stay
   pure cancel history; overloading it conflates two facts).
4. The release-vs-transfer interplay: transferred dependents must be
   **excluded** from close recovery and successor offers, or the feature
   silently does nothing (recovery would release them anyway) or double-reports.
5. Cycle and identity hazards need merge-grade answers, not ad hoc ones.

**What I would not do instead (alternatives considered and rejected).**

- *Always transfer on every close label.* Wrong for `duplicate of`: dupes
  usually point at already-closed canonical tasks, and transferring there is
  either a no-op (closed prereqs don't block) or re-blocks D on a dead task.
  Keep the default off — "fails toward fewer" is the established config
  philosophy (CL2/CP2).
- *A separate top-level list* (`transfer_labels: [...]`). Duplicates label
  keys in two places: renames drift, the overlap rule gains a second
  dimension, and the catalog overlay logic doubles. Co-location wins.
- *A per-list boolean.* Loses the granularity the feature exists for:
  `duplicate of` vs `superseded by` share the cancel list but need different
  behavior. This alone justifies per-label shape.
- *Successor-label machinery.* Successors are opt-in offers at park/done
  events that never move edges; transfer is a deterministic edge rewrite at
  commit. Different mechanism, different contract.
- *Merge-label for everything.* Merge copies S's notes into T and retires S
  as a tombstone — wrong for `verified by` / `implemented by`, where S's
  notes must stay with S and S earns a real Done.

## 5. Schema analysis

| Option | Shape | Pros | Cons |
|---|---|---|---|
| **A. Mixed string/mapping (recommended)** | `- superseded by` or `- {label, transfer_dependents}` | backward compatible; policy co-located with the label; one key, one place | parser + JS twin accept two shapes; mapping needs unknown-key warnings |
| B. Separate list | `transfer_dependents_labels: [...]` | no parser change to existing lists | key drift across lists; second overlap dimension; rename hazards |
| C. Per-list boolean | `cancel_transfer_dependents: true` | trivial parser | cannot split `duplicate of` from `superseded by`; dead on arrival |
| D. Global boolean | `transfer_dependents: true` | trivial | same as C, worse; changes `duplicate of` semantics silently |
| E. Mapping-only (breaking) | all entries become mappings | uniform | breaks every existing config; gratuitous |

Option A details:

- Entry forms: a string (transfer off, exactly today's behavior), or a
  mapping with required `label: <string>` and optional
  `transfer_dependents: <bool>` (default `false`). `{label: "x"}` ≡ `"x"`.
- Fail toward **no transfer** on any doubt, mirroring CL2/CP2: non-mapping
  non-string entry → warn + skip; bad label → warn + skip (as today);
  missing/non-boolean flag → warn + treat as `false`; unknown mapping keys →
  warn + ignore the keys (never fail the load, never touch
  `linked_from_lines`).
- The one-effect-per-label rule is unchanged and flag-agnostic: a key in two
  effect lists is dropped from both regardless of flags. The flag creates no
  fifth effect; `LabelEffect` stays `{Cancel, Complete, Merge, Successor}` and
  `transfer_dependents` rides as a per-entry bool on the cancel/complete
  entries. Overlap warning copy is unchanged.
- Setting the flag on a `merge_labels` / `successor_labels` entry warns
  `has no effect` (merge always repoints; successors never close) rather than
  refusing the load.
- `hide is not disable` extends naturally (`decisions:relation-label-hide-is-
  suggestions-only`): a hidden or `||` one-off transfer label still transfers
  when typed. To stop transferring, change the config.

## 6. Rollout: which labels, and what stays off

| Label | List | Transfer? | Rationale |
|---|---|---|---|
| `superseded by` | cancel | **on** | canonical case: the replacement is live work |
| `implemented by` | complete | **on** | waiters on the request should wait on the implementation |
| `verified by` | complete | **on** | waiters should wait on the verification outcome |
| `duplicate of` | cancel | off | canonical target usually closed; transfer would be noise or re-blocking on a dead task |
| `merged into` | merge | n/a | merge engine already repoints unconditionally |
| `starts after` | successor | n/a | no commit-time effect by design |

No migration: existing configs are string-only, so every current vault keeps
byte-identical behavior until Bryan opts labels in. Chezmoi enables the three
flags alongside the existing label enablement.

## 7. Recommended semantics and UX

### 7.1 Transfer rule

When a close-label commit closes S into T and the committed label's entry has
`transfer_dependents: true`:

1. Collect open dependents: tasks with an **accepted** `⛓️ DEPENDS ON` line
   naming S (reuse merge's `find_open_dependents`: direct dependents only,
   open-status only, conservative skips). Project-inherited residents are
   **not** enumerated separately — if their `^prj` transfers or recovers,
   existing project rules carry them.
2. Rewrite each dependent's line S→T in the **same staged all-or-nothing
   batch** (capture) / the same source-write transaction plus existing
   follow-up discipline (nav), **before** close recovery runs — so recovery
   never releases a transferred dependent (this ordering is load-bearing;
   it mirrors merge's "repoint before cancel").
3. Transferred dependents are excluded from successor offers for this close
   (they are still Blocked, on T now).

### 7.2 Scope and edge cases (merge-grade, no surprises)

- **S's own prerequisites stay on S.** History, plus `prerequisites_left`-style
  reporting is unnecessary here (nothing was supposed to move); JSON notes
  them only if cheap, otherwise omit.
- **T closed/archived:** skip transfer with an amber caveat
  (`"T" is Cancelled too`-style), still close S; skipped dependents recover
  per existing rules. Transferring onto a closed task would be a silent no-op
  (closed prereqs don't block) — say so instead of doing it.
- **T depends on S:** never repoint T onto itself; leave the edge for
  existing cancel/complete recovery (merge precedent, §2).
- **Dependent already waits on T:** drop the S link only (dedupe).
- **Dependent == S, self-links, malformed lines, unresolvable S links,
  quiet-deferred / `done/` / previous-daily dependents, dependents without a
  block id:** skip conservatively with a warning, or refuse the commit when
  safety demands it:
  - *Cycle* (`T` reaches `D` after repoint): **refuse the whole commit**
    (`relation_transfer_dependency_cycle`), mirroring
    `merge_dependency_cycle`. Capture is all-or-nothing anyway; nav re-plans
    at commit like midnight-rollover handling (CL5/CP5).
  - *Dependent without a block id:* refuse (merge precedent — it cannot be
    safely rewritten).
  - *Recurring dependents:* skip with a warning; their lines regenerate from
    the template and an edit would be lost or corrupt the series.
- **Tie absorption:** apply the §22 plain-link fold on every rewritten pair
  (drop plain LINKS entries both directions when the repoint joins a
  dependency pair; `drop_plain_link_entries` already exists).
- **BLOCKS mirrors:** reconcile-owned; no direct writes (same as merge's
  "BLOCKS mirrors follow the configured relation policy").
- **Only `Added`/`Relabeled` edges trigger**, only open S, only explicit
  gestures — the full CL1/CP1 never-list carries over unchanged
  (`already_closed` S gains the link only, relabel-away never un-transfers,
  rename into/out of a transfer label never transfers, reconcile never
  transfers).

### 7.3 Visibility: making it unmistakable and beautiful

Color carries status, never direction (`docs/task-relations.md` §10) — and
transfer is direction. So the mark is a glyph plus words, in the neutral
relation accent, never green/red:

- **Glyph: `↪`.** It reads as "forwarded here" in one character, sits well
  next to `⊘`/`✓`/`⤵`/`🪢`, and has no existing meaning in Bob copy.
- **On S (the requirement):** new write-only managed child line, owned solely
  by close-label transfers, appended/prepended once per transfer commit:

```markdown
- [-] #task Migrate off legacy queues ^migrate
  - 🪢 **LINKS:** superseded by [[queues#^new-queues]]
  - ↪️ **TRANSFERRED:** 2 dependent(s) to [[queues#^new-queues]] · [[a#^d1]] · [[b#^d2]]
```

  Managed-line registry gains one entry (parsers reject it like other
  machine lines; reconcile never reads it back — it is provenance, not
  input). Cancel Log is **not** extended: it stays pure cancel history, and
  completes have no log at all, so one uniform line beats two mechanisms.
  Reopen + re-close appends a second dated entry; that is correct for a log.
- **Cues before commit:** capture-complete `relation_label` rows for transfer
  labels gain `transfers_dependents: true`; the response gains an uncounted
  cue `↪ Moves open dependents to "T"` (capture-complete resolves only the
  token pair and never scans the vault — document the asymmetry; nav, which
  owns the live index, shows the counted form `↪ Moves 2 dependents to "T"`).
- **Commit output (additive, `schema_version` unchanged):** per item
  `transferred_dependents[]` (`{path, line, block_id, text}` per rewritten
  dependent), `transfer_skipped[]` with reasons
  (`target_closed`, `self`, `already_waits`, `recurring`, `unwritable`,
  `cycle_refused` as refusal not skip), warning
  `{code: "relation_transferred_dependents", label, count, message}`, and
  human renderer copy `↪ moved 2 dependents of "S" to "T" · "D1", "D2" stay
  Blocked`. `bob relations list` rows gain `transfers_dependents`; header
  gains `· N transfer` alongside `· N cancel` / `· N complete`.
- **Rename warning** extends in the existing pattern:
  `"…" is a transfer label in config.yml — update relations.cancel_labels /
  complete_labels`.

### 7.4 Architecture and vectors

- Rust: `CancelLabel` gains `transfer_dependents: bool`; one parser accepts
  both shapes (§5). Capture composes transfer between relation staging and
  close recovery in `plan_item_relations`
  (`src/native/capture/relations_close.rs`), reusing merge's
  `find_open_dependents` + `validate_repoint_cycles` + tie-drop helpers.
  Nav keeps its JS planner twin plus the existing follow-up/chip discipline;
  Mac renders flags and strings and decides nothing
  (`decisions:mac-capture-is-a-thin-client`).
- Vectors (bob-cli authoritative, byte-copied to bob-plugins per convention):
  extend `tests/fixtures/task_cancel/vectors.json` and
  `tests/fixtures/relation_complete/vectors.json` with `transfer` sections —
  rule rows (every §7.2 row), config rows (string form, mapping forms,
  bad-flag, unknown-key, cross-list overlap with flags), and byte rows for the
  `↪️ TRANSFERRED` line. New fixture or new section is an implementation
  choice; the rule/config/byte split is not.
- Docs: `docs/task-relations.md` §§17–18 gain a transfer subsection each
  (rule, config, edge table, copy strings), `docs/reference/configuration.md`
  gains the mapping form, and the contract-first rule applies — doc first in
  the same change.

## 8. Risks and open questions

1. **Surprise re-blocking.** A dependent Bryan expected to pop Ready will
   stay Blocked on T. Mitigated by the pre-commit cue (§7.3) and the on-task
   log, but the cue for capture is uncounted — worth aDedicated look at
   whether a bounded dependent scan in `capture-complete` is affordable.
2. **New managed line cost.** `↪️ TRANSFERRED` touches the closed managed-line
   registry (MC vectors), the nav chip renderer (must ignore it), and
   archive/move link-repair (must preserve it). Small but real; the
   alternative — JSON/human output only — fails the "very clear on the task"
   requirement, so pay it.
3. **Recurring-dependent skip** (§7.2) is a judgment call: skipping leaves D
   to recover while its siblings transfer. The alternative (refuse the whole
   commit) is louder but blocks legitimate closes on a template technicality.
   Skip-with-warning is the right first cut; revisit if it confuses.
4. **`duplicate of` later.** If duplicates start pointing at live canonical
   tasks, revisit enabling transfer there — explicitly out of scope for now.

## 9. Recommended solution (build order)

1. Config: mixed string/mapping entries with `transfer_dependents`
   (default `false`), fail-toward-off parsing, unchanged overlap rule.
2. Engine: transfer planner between relation staging and close recovery,
   reusing merge's dependent-finder, cycle validation, and tie absorption;
   refuse on cycle or id-less dependent, skip-with-warning otherwise (§7.2).
3. Provenance: `↪️ TRANSFERRED` managed line on S + additive JSON/human
   output + cue flags (`transfers_dependents`, uncounted capture cue,
   counted nav cue).
4. Twins: JS planner + shared vectors; Mac renders only.
5. Docs + chezmoi: contract subsections, configuration reference, enable the
  three labels.
6. Explicit non-goals: no outgoing-prerequisite moves, no `duplicate of`
   transfer, no successor/merge flag semantics, no reconcile/rename transfer,
   no un-transfer on relabel-away.
