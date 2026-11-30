# Relation-label dependency handoffs: preserve the obligation, show the history

Independent research by **cdx** · 2026-11-30

## Decision in brief

**Implement this.** Closing an obsolete or delegated task should not accidentally release work that still awaits its replacement. Make the behavior an explicit modifier on a configured cancel/complete label, redirect the source's **open dependents** before closing it, and leave a dated, readable handoff receipt on the source.

Keep the existing configuration lists. Accept strings and structured entries, but prefer the precise spelling `transfer_dependents: true` over `transfer_deps`. Reuse the dependency-repointing foundation of task merge without invoking merge's note-copying or cancellation semantics. The most substantial work is safe graph planning and consistent behavior across capture and Obsidian, not YAML parsing.

This report is independent: I did not read other swarm reports, transcripts, summaries, or findings. It proposes a design; no product implementation or live vault/configuration changes were made.

## 1. What Bob already does

The inspected bob-cli revision is `84f1793ac31687fa8417a268647ca0813a28ec43`. Linked repository revisions and precise source references appear under Evidence below.

| Existing behavior | Consequence for this feature |
| --- | --- |
| A dependent owns its prerequisites on `⛓️ DEPENDS ON`; `[dependsOn::]` is derived. `🧱 BLOCKS` is a generated reverse view. [C1] | Rewrite each dependent's canonical line and projection. Moving entries between BLOCKS lines alone would accomplish nothing. |
| Done and Cancelled prerequisites both cease blocking. Closing a dependent does not close its prerequisites. [C1] | The feature prevents premature release; it must operate before close recovery. |
| Cancel/complete labels act only on explicitly Added/Relabeled relations. Unchanged edges do nothing; already-closed sources receive link changes only. [C2, C5] | Preserve one-time, explicit action semantics. Do not turn relations into permanent redirects or background triggers. |
| The source is the task the label is phrased from. `~~` reverses which task is source, including when the destination is newly created. [C2] | Resolve source and destination identities before planning; never assume the task under the cursor is the retiring task. |
| Multiple closing-label targets can currently close one source once. [C2, C5] | Transferring creates a new ambiguity. It needs a destination rule that ordinary closure did not need. |
| Task merge already replaces open dependents' source links with its target, deduplicates, checks cycles, absorbs plain relations, and stages this before cancellation. It leaves the source's own prerequisites behind. [C3, C4] | There is a strong internal precedent and reusable code, but merge itself is not the right user operation. |
| A closed source's BLOCKS line freezes. Its rendered summary can say `freed N`. [C1 §14] | Leaving the old mirror unchanged would misleadingly imply transferred work was freed. Update the mirror while the source is open, and record transfer history separately. |
| Capture has a staged batch with read guards and rollback. Ordinary Obsidian relation closes use local JavaScript writes followed by cycler finalization. Merge labels already call a Rust command through a plugin adapter. [C2, C6, P2] | A cross-note handoff should use a shared transaction. A local close followed by best-effort dependency edits is insufficient. |
| Chezmoi already enables `superseded by` under cancellation, and `implemented by`/`verified by` under completion. `duplicate of`, `starts after`, and `merged into` have separate current roles. [H1] | Enable the new modifier on the requested three labels in the configuration source, after compatible clients ship. |

Governing decisions consulted: `decisions:task-deps-are-depends-on-links`, `decisions:capture-link-drops-blocking-deps`, `decisions:unblocked-tasks-are-offered`, `decisions:task-log-entries-are-stamped-at-write`, `decisions:relation-label-rename-rewrites-history`, and `decisions:mac-capture-is-a-thin-client`. Their constraints are applied below, rather than treated as optional inspiration.

## 2. Is this a good idea?

Yes, when the relation means **the destination now owns the condition other work was waiting for**.

For example, “Ship release” waits on “Implement migration.” Creating “Verify migration” with a `verified by` relation can complete the implementation task while moving Ship's prerequisite to verification. The implementation milestone is done; release readiness is not. For `superseded by`, the same mechanism prevents a replacement task from vanishing out of the dependency chain when the original is cancelled.

There are three important limitations:

1. **A label becomes a consequential action.** This already happens for completion/cancellation, but a handoff can edit many remote notes. The picker and preview must name the destination and affected dependents before commit.
2. **“Verified by” sounds retrospective.** Bob already documents that it can point at an open verification task [C2, CP5]. The handoff makes that convention coherent, but the interface should say “Completes implementation; 2 tasks now wait for verification.” It should never imply verification has already succeeded. If a task means the entire end-to-end outcome, keep that task open and model verification as its prerequisite instead.
3. **Not every dependent necessarily needs the replacement.** A task waiting only for implementation may not need testing. A label-level setting is intentionally broad: it expresses an obligation replacement for all eligible incoming edges. For genuinely selective workflows, adjust those edges explicitly or keep the relation informational. Do not add a per-dependent checkbox picker to the first version; it makes a supposedly reliable handoff easy to under-apply.

Use ordinary dependencies when S must remain open until T is finished. Use merge when S's content should become a requirement or notes under T. Use this feature when S should retain its own completed/cancelled identity and history while T takes over its incoming obligations. These are three useful, distinct operations.

As a modest external comparison, Linear documents both directional blocked/blocking relationships and a special duplicate outcome with a prominent link to the surviving issue. That supports explicit direction and visible provenance. Its documentation does **not** establish dependency-transfer behavior, so it is not evidence for copying an external algorithm. [Linear issue properties](https://linear.app/docs/issue-property)

## 3. Configuration: extend the lists, clarify the direction

Recommended personal configuration:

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

  successor_labels:
    - starts after
  merge_labels:
    - merged into
```

A string is shorthand for `{ label: STRING, transfer_dependents: false }`. An omitted modifier on an object is also false. Library defaults remain empty effect lists; the three opt-ins belong in `chezmoi:home/dot_config/bob/config.yml`, not hardcoded label checks in Rust or JavaScript.

### Alternatives considered

| Shape | Strength | Cost | Recommendation |
| --- | --- | --- | --- |
| Existing list entries become string-or-object | Opt-in policy lives beside the closing label; no migration for existing strings; compact three-label change | Mixed YAML forms; both current parsers need an explicit extension | **Use now** |
| Separate `transfer_dependents_labels: [...]` | Small parser change | Duplicates the label across lists; orphaned flags and surprising fallback on older binaries | Reject |
| Unified `relations.labels: { LABEL: { on_link: complete, ... } }` | One record per label; attractive for a larger rule catalog | Replaces four established lists and their overlap/ordering contracts; two-schema migration and precedence rules | Reconsider only with broader relation-policy requirements |
| Map-valued `complete_labels: { verified by: { ... } }` | Label is the key | Changes the list contract and introduces another shape without enough benefit | Reject |
| Per-gesture sigil or extra confirmation | Explicit at each use | Additional grammar and repeated interaction for the common case | Do not require it; show the consequence in the existing preview |

`transfer_dependents` deliberately names the tasks whose prerequisites are rewritten. `transfer_deps` could reasonably mean moving S's own prerequisites onto T—the opposite side of the graph. I would not introduce both spellings initially. If `transfer_deps` has already escaped into a published contract by implementation time, compatibility becomes a separate concern.

Keep this a boolean. An enum such as `dependents: transfer | release` is defensible, but there are only two current states and omission already preserves ordinary close behavior. Avoid reserving values for speculative future actions.

### Parsing and validation contract

- Use existing label normalization: case/spacing/trailing-colon equivalence, legal-label limits, and reserved-label checks.
- Accept only a string or an object with `label` and optional **boolean** `transfer_dependents`. Reject strings such as `"true"`, numeric flags, null flags, missing/blank labels, unknown keys, and duplicate YAML object keys.
- A malformed object disables the **whole rule**, with a precise field/index warning. Never interpret a misspelled transfer key as a plain close: that could release the very work the user intended to preserve.
- Identical normalized duplicates collapse. Conflicting duplicates, including a string plus a true object for the same key, disable that key and warn. Do not let order decide whether a dependency survives. Preserve the first display spelling only when duplicate policies agree.
- Maintain the existing one-effect-per-normalized-label rule across cancel, complete, successor, and merge. A modifier is part of its close rule, not a fifth effect list.
- Permit structured modifiers only in cancel/complete lists for this increment. Merge already has dependency semantics; successor means something different. Unsupported object use elsewhere must warn and skip the rule.
- Invalid rules remain inert and visibly diagnosed, consistent with existing conservative config loading. Other valid rules still work; the picker must not advertise a disabled rule as a close/handoff action.

Internally normalize to a neutral record such as `RelationLabelPolicy { key, name, effect, transfer_dependents }`; avoid extending the misleading shared `CancelLabel` name indefinitely [C7]. Retain explicit per-entry parsing and diagnostics. Serde supports untagged string/object unions, but documents weak default mismatch diagnostics and default unknown-field tolerance unless configured otherwise. That is a reason to preserve the current deliberate `serde_yaml::Value` validation style, not to derive the whole config and lose warning isolation. [Serde enum representations](https://serde.rs/enum-representations.html), [Serde container attributes](https://serde.rs/container-attrs.html)

## 4. Exact graph semantics

Notation: `D → S` means **D depends on S**. `S —label→ T` is the relation being committed.

```text
Before                         After
D → S                          D → T
S —verified by→ T              S is Done; relation remains
S → P                          S → P remains historical
```

For each eligible source S and selected destination T, replace S with T in each **open dependent's explicit prerequisite list**, preserving other prerequisites and relative order, and deduplicating by resolved identity. Do this in the staged graph **before** the source's managed close and before recovery or successor offers.

“Open” means the existing configured task-status classification, not a guessed set of checkbox characters. Already-closed dependents retain their historical links. The source's own prerequisites, notes, dates, time records, ordinary labelled relations, and `starts after` relations do not migrate.

### Boundaries and edge cases

| Case | Recommended behavior |
| --- | --- |
| D depends on S | Replace that dependency with T; derive its field and mirrors in the same transaction. |
| D already depends on S and T | Remove the S edge; retain one T edge. Report D as handed off with detail “already waited on destination,” not as a newly blocked task. Stable first-occurrence order after substitution is sufficient. |
| T itself depends on S | Keep T's S link as satisfied history after S closes. Never create T → T. Show T's actual recovery separately; do not count it as a moved dependent. This supports the common “verification follows implementation” case. |
| Closed D depends on S | Leave D unchanged. Historical work should not be rewritten into a new commitment. |
| No eligible moved dependents | Perform the existing close; show “No dependents to move” in expanded preview. Do not write an empty log or create irrelevant target metadata. |
| T is Done/Cancelled/archived and there are edges to move | Refuse the complete close-and-handoff operation. A closed destination cannot carry remaining work. With zero edges to move, keep existing ordinary-close target rules. This is an explicit scope adjustment. |
| T is Blocked or scheduled | Allow if T remains open and the proposed graph is safe. Its own prerequisites/date still apply. |
| Same source has two distinct transfer destinations in the draft | Refuse the entire draft with both task names. Do not choose first/last or fan out. Multiple triggering labels resolving to the same destination are not ambiguous. |
| Several sources hand off to one T | Allowed; collect all edits first and deduplicate once. Each source gets its own receipt of the edges it relinquished. |
| A target is also being retired in the same draft | Refuse in v1, including chained A→B→C handoffs. A later explicit gesture can hand B onward. Avoid silently flattening chains or making typed order decide the destination. |
| S is already closed | Existing link-only behavior; no retroactive handoff and no new receipt. Do not guess what dependencies existed when it closed. |
| Same edge is unchanged; repeated successful request | No handoff and no duplicate receipt. Changing configuration alone does not replay old relations. |
| Relation is renamed, removed, hidden, hand-edited, or reconciled | No handoff, reverse transfer, or reopening. Relinking an already-closed S is still link-only. |
| S is reopened later | Do not automatically take dependencies back from T. Its receipt remains historical. A new explicit close/handoff can create a new event. |
| A new dependency on S is added after the handoff | Normal dependency semantics. S is not a persistent alias for T. Open-task pickers already make this unusual; no new redirect resolver is warranted. |

**Projects require both explicit and effective graphs.** Rewrite a `^prj` dependent's own S link once; resident tasks inherit the changed blocker naturally. Never manufacture a new T link on each resident. The receipt should distinguish “1 project prerequisite moved” from “8 resident tasks remain blocked.” If S itself is a project task, only authored incoming edges are transferred; project containment is not a movable dependency. Existing close behavior for its residents remains and must be shown separately, including any recovery. [C1, C8]

**Completion may close additional tasks.** Capture's existing managed Done can close embedded descendants [C2]. Transfer only S's own incoming edges, not every descendant's obligations. Compute the complete closure set before validation. Refuse if it contains T or a dependent whose move would otherwise be reported as ongoing. Keep unrelated existing subtree semantics and show additional closes explicitly. This makes the boundary reviewable rather than pretending a relation close is always a one-row change.

**Cycles are a final-state question.** Validate all proposed replacements together, using production resolution and project inheritance. D → T is unsafe when T can reach D through active prerequisite edges after all planned closures/rewrites. A target inside a project whose `^prj` would now depend on it is one important cycle. Unrelated pre-existing cycles need not block unrelated handoffs; reject newly introduced cycles with a readable witness path. Do not traverse a closed prerequisite as if its historical prerequisites still blocked work.

## 5. Make the source tell the truth

Use a dedicated managed **DEPENDENCY HANDOFF** log on the source, placed after the relation/mirror zone and before ordinary logs/notes. It records one event per actual handoff, with the same minute timestamp used by the gesture's other logs. A new log grammar is justified because this is neither work performed nor cancellation alone.

Proposed plain Markdown:

```markdown
- [x] #task Implement migration [completion:: 2026-11-30] ^implement
  - 🪢 **LINKS:** verified by [[release#^verify]]
  - ↪ **DEPENDENCY HANDOFF**
    - *2026-11-30 14:20* — 2 dependents moved to [[release#^verify]]
      - [[release#^ship]]
      - [[docs#^publish-guide]]
```

For a source cancelled by `superseded by`, the exact same handoff log works beside its normal cancellation history. For a deduplicated edge, the affected-task row can add `— already waited on destination`. A source dependency held by T itself is not in the moved list; when useful, an event note can say `Destination's prerequisite on this task was satisfied`.

The receipt's destination and dependent membership are a **snapshot of the event**, independent of the current relation label or graph. If T later hands work to U, S continues to say it handed work to T. Clicking T reveals the subsequent event. Never regenerate the receipt from today's BLOCKS line, and do not edit its event text on relation-label rename. Avoid storing the label in the receipt: the relation already explains why, and label vocabulary changes should not demand extra history rewrites.

### Rendered presentation

```text
✓ Implement migration
  verified by  [Verify migration]
  ↪ 2 dependents moved to Verify migration       30 Nov · 14:20   ▸
```

Expanding the receipt reveals every affected task as a normal navigable task chip, with current task status but a clearly historical heading. The raw Markdown always includes the complete list, even when the UI collapses it. The destination already has a LINKS mirror and current BLOCKS projection; a second incoming handoff log there would be redundant.

Design details:

- Keep the existing ✓/⊘ status colors. Use a quiet arrow plus explicit words for transfer; neither color nor animation carries meaning alone.
- On the label row show `completes source · moves dependents` or `cancels source · moves dependents`. Expensive counts belong in settled preview, not every keystroke.
- Before commit: `Completes “Implement migration”. 2 tasks will now wait on “Verify migration”.` Expansion lists names and each old → new prerequisite.
- After commit: `Completed · 2 dependents moved · still waiting on Verify migration` when supported by the actual final graph. Separately list real recoveries, such as T becoming ready.
- Do not say `unblocked 2`, `freed 2`, or offer D as newly available merely because S closed.
- Remove transferred entries from S's generated BLOCKS line **before** closing S; add them to T's projection. A legitimate remaining entry, such as T itself, can freeze under the ordinary rules. Respect `dependencies.blocks_lines`; the handoff receipt is written even when mirrors are disabled.
- Avoid an extra confirmation for a single-source operation whose visible preview is unchanged. Keep existing multi-close confirmation; changed preview consequences require a fresh accept.
- If there are many dependents, render a summary with expandable/virtualized rows. Do not truncate the stored history or JSON result.

The new managed log must join the shared registry. Rust and plugin scanners must exclude its entire subtree from Task Links, mentions, dependency inference, tree-close, promotion, and successor detection. The links remain navigable history. Task move/archive link-rebasing must keep them resolving. This is necessary: a beautiful receipt that creates phantom mentions or closes the listed tasks would be a serious defect. [C1 §2.4]

## 6. Implementation architecture worth choosing

### One pure planner, composed into existing close operations

Extract a domain-neutral dependency-retarget planner from the useful portions of `task_merge/retirement.rs`; do not call `plan_task_merge` as a shortcut. Merge copies notes into requirements, retires as Cancelled, and offers a target—none of which follows automatically from “complete with handoff.” Keep merge's public behavior unchanged while sharing the primitive. [C3, C4]

A useful conceptual result is:

```text
DependencyHandoffPlan
  source, target, triggering relation(s)
  moved dependents: before prerequisites → after prerequisites
  deduplications and satisfied target-predecessor edges
  affected projects/residents
  projection and plain-relation edits
  source receipt
  read set, write set, diagnostics
```

The receipt, result JSON, counts, and preview must all derive from this one plan. Counting before identity resolution and writing from a different scan is a recipe for disagreement.

The merge helper is a **starting point, not a correctness certificate**. Its current discovery explicitly skips malformed lines and unresolved identities, and its field rewrite deserves a specific existing-custom-`[id::]` audit: the inspected loop derives IDs from path/block pairs. Do not inherit those details blindly or declare this research a confirmed merge bug. The new operation's complete-coverage requirement is stronger. [C4]

### Required planning sequence

1. Resolve all relation changes and close intents for the whole draft. Allocate any new destination identity through existing capture staging. Collect a source→target mapping; reject opposite close effects, multiple destinations, and retirement chains before an earlier item can hide the conflict by closing a source.
2. Snapshot the authoritative dependency view. Include relevant R2 field-only adoption and R3 healing in the staged plan, or refuse a specifically identified unsupported case. Do not silently omit a live field-only dependent.
3. Compute every replacement and relevant project effect against the combined staged state. Preserve non-source prerequisites, custom IDs, unresolved unrelated text, line endings, indentation, and final-newline state. Absorb plain relations that conflict with a newly created dependency, preserving labelled relations. [C1, C3]
4. Compute actual close sets and validate destination liveness, identities, coverage, writability, and new cycles. An open relevant dependent in a protected previous daily note is a refusal, not a warning-and-skip. For an affected dependent lacking a safe block identity, v1 can reuse merge's explicit refusal with a location and repair instruction; it must not drop the task from the report.
5. Stage canonical dependent lines/projections and mirrors; stage the event receipt and source relation; run existing managed Cancel/Done against that state; derive real recovery and offers from the final graph. Transferred D remains blocked while T is open and gets no transient `[unblocked::]` stamp.
6. Revalidate the complete read set, configuration policy, task settings, and scanned file membership before installing guarded writes. Commit as one operation, with rollback/recovery and accurate result reporting.

Whole-draft validation is especially important because capture currently groups close effects per item [C5]. Two individually harmless handoffs can jointly create a cycle. A terminal-phase graph validation or an explicit prepass is required; sequentially calling the new helper without a final draft-wide check is insufficient.

Relevant malformed/ambiguous dependency content must refuse with the affected task and repair reason. Scope this conservatism: unrelated malformed notes should not hold the whole vault hostage. A suspect reference matching S's link identity or field-ID breadcrumbs cannot be declared safely unrelated without resolving it. Protect existing unknown spans rather than treating arbitrary text matches as real edges.

### Transaction and failure guarantees

Capture already checks read-only inputs and Markdown membership, stages temporary files/backups, rechecks preimages, and rolls back handled failures. The rename transaction also has a durable intent journal and crash recovery. [C6, C9]

Use those foundations, but distinguish **handled-error rollback** from **process-crash recovery**. Require a recoverable intent record for the multi-file handoff (reuse or extract the existing journal primitive), and block ordinary recovery/reconcile while that handoff is incomplete. A process killed between file replacements must not leave a closed source with an unrecorded or partial transfer. If the chosen capture integration cannot provide this initially, describe that gap explicitly; “atomic” cannot mean merely “we planned everything first.”

For file order, prefer destination existence/identity first, dependent changes next, and source closure last. Each note still gets one postimage, including same-note source/target/dependents. This ordering reduces harm but does not substitute for rollback/journaling. Avoid placing contradictory ordering constraints on the same file. Local locking cannot promise atomic visibility to independent external editors or simultaneous offline hosts; preserve existing vault-sync conflict safeguards and surface unresolved recovery.

Idempotency is state-based: a committed source is closed and its event exists; ordinary retries do not append again. Interrupted transactions are settled from their recorded pre/postimages before retrying, rather than resuming from whatever edges happen to remain. Do not use the minute timestamp as a unique event key: reopen-and-close can legitimately happen within a minute.

### Obsidian and Mac

For the new transfer path, make Rust own the operation. The Obsidian merge-label adapter demonstrates an established subprocess pattern [P2]. Add a narrow shared relation-transaction endpoint—`bob task relate` is a reasonable public name because it rewrites task lines across the vault—or an equivalent typed internal interface, and call the same planner from capture. Do not require Obsidian to synthesize free-form capture text: escaping and differing managed-close scopes would become hidden coupling.

Keep the existing surface-specific close policy explicit. Obsidian currently delegates to its cycler; capture uses its managed Done path [C2]. The new endpoint must preserve the documented applicable close scope and return recovery/offer outcomes so the plugin does not run the cycler close a second time. One successful gesture advances the walk once.

If a public command is added, follow `cli_rules.md`: `--dry-run`, format, target, label, and other public long options get short aliases, sorted help, and teaching errors; no subcommand under `bob capture`. Exact transport spelling should be settled alongside the contract, not become a prerequisite for generalizing all relation actions.

The transfer-enabled Obsidian path changes the undo boundary from a local source-note edit to a cross-note operation. Provide one guarded whole-operation Undo using recorded postimage checks, or the established single-transaction revert workflow, and state its scope in the notice. Restoring only S while leaving D redirected is not a correct undo. Refuse Undo if intervening edits make reversal unsafe rather than overwriting them. New log events and existing closure dates should be restored as part of the same reversal.

Bob Mac Capture should decode and render additive output from bob, never scan the vault or compute graph effects. Add an optional `dependency_handoff` record beside each source's existing close result, plus an optional `transfers_dependents` capability/candidate hint for label pickers. Include explicit endpoints, moved-task records, deduplication outcomes, real recovery, and bob-authored copy. Omit the object for ordinary legacy labels; structured preview may report a zero-count eligible handoff so the UI can explain it. [M1]

Offer behavior remains separate: transferring dependency edges does not automatically put T in today's Pomodoro or copy S's priority/schedule. Existing legitimately unblocked tasks remain eligible under existing offer rules. A new destination handoff offer could be a later enhancement; it is not needed to make this feature correct. `decisions:unblocked-tasks-are-offered` rules out automatic linking.

## 7. Verification that would justify shipping

This research used static source/contract inspection and ran eight small specification-model checks: ordinary transfer; destination waits on source; deduplication; direct and indirect cycles; project-inherited cycle; two handoffs that jointly cycle; and two sources sharing a target. All passed. These validate the proposed examples, **not Bob's implementation**, and no product test suite or benchmark was run.

Implementation acceptance should focus on observable invariants:

| Area | Essential cases |
| --- | --- |
| Configuration parity | Legacy strings unchanged; mixed entries; omitted/false/true; malformed types/unknown keys; conflicting normalized duplicates; all four overlap combinations. Feed the same fixture vectors to Rust and JS. |
| Direction and entry points | Capture `~`, `~~`, new-target capture, existing target, aliases/flips, Obsidian forward/reverse stage, counted sources, multi-target and multi-item drafts. |
| Canonical storage | Same note/cross note; duplicate basenames; custom existing `[id::]`; unencodable path with a valid custom ID; field-only legacy dependency; R3 healing; unresolved unrelated prerequisite preserved; no unintended note formatting changes. |
| Graph correctness | Fan-in, deduplication order, target→source exception, direct/indirect/project cycles, no cycle introduced only by combined draft, unrelated old cycle allowed. |
| Project and closure scope | Project-owned edge moves once; inherited resident impacts reported separately; source project closure effects remain explicit; target inside completion subtree refuses. |
| State and history | Closed dependents unchanged; zero moves; closed target with moves refuses; already-closed source link-only; reopen/reclose; unchanged-edge retries; rename/hide/unlink never replay; source receipt retains original target after a later handoff. |
| Recovery and offers | D stays blocked; no false `unblocked` stamps, freshening, recovery offers, or `freed N` summary; T's own recovery still happens; ordinary successor rules remain intact. |
| Coverage/refusals | Relevant malformed/ambiguous/protected dependent refuses whole operation; unrelated warnings do not; missing safe identity gets actionable refusal. |
| Transactions | Dry-run has no writes; stale source/target/dependent/config/read-only graph input; new file appearing after scan; injected failure at each file replacement; process termination and journal recovery; rollback/Undo refuses over intervening edits. |
| Presentation/isolation | Complete/cancel previews; long lists; no-color/accessibility copy; raw Markdown remains readable; receipt links never become dependencies, mentions, Pomodoro links, or tree-close targets. |
| Reconciliation | Immediately running reconcile after a successful handoff produces no handoff-related changes; rebuilding generated mirrors does not change the graph or receipt. |

The strongest property is: every eligible pre-transaction `D → S` has exactly its specified post-transaction disposition, and a failed operation has no user-visible partial success. Compare full snapshots, not just transfer counts.

## 8. Requirement adjustments and rollout

These are deliberate recommendations beyond the initial request:

1. **Rename the modifier to `transfer_dependents`.** This resolves direction ambiguity while keeping the proposed string-or-object structure.
2. **Interpret “any dependencies” as open, explicitly authored incoming edges.** Preserve closed history and project containment; indirect residents follow their project owner's rewritten edge. Do not move S's own prerequisites.
3. **One recipient per source per draft.** Refuse fan-out and same-draft retirement chains in v1. This avoids order-dependent routing and silently strengthening prerequisites from one condition to many.
4. **Require an open destination whenever edges actually move.** Existing link-only/zero-move historical cases retain ordinary rules. This prevents a handoff from silently behaving like a release.
5. **Make safe coverage and a source receipt part of success.** No close-then-best-effort-repair fallback. An affected protected or uncertain edge is an explicit refusal.
6. **Keep transfer one-time and explicit.** No retrospective migration, persistent forwarding, or automatic transfer-back on reopen/unlink.
7. **Use the shared Rust transaction for the new Obsidian path.** On mobile or with an unavailable/incompatible backend, disable the consequential action with a specific explanation. Never fall back to ordinary closure. Existing plain labels can retain their current supported behavior.

Ship compatible core/config parsing and shared fixtures first, then the Obsidian renderer/adapter and Mac preview support, then enable the three entries in chezmoi. Old versions currently reject object entries instead of recognizing their closing labels [C7, P1]: that is safer than silently closing without transfer, but temporarily makes those labels inert. Coordinate deployment and present a clear update notice. A new plugin must additionally refuse transfer when its backend lacks the capability; additive JSON alone is not a capability handshake.

Do not retrospectively retarget existing completed/cancelled tasks when the config changes. Do not opt `duplicate of` into the new behavior in this change: it is a plausible later choice, but the user specifically named three labels. Leave merge/successor policies as they are.

The work spans bob-cli, bob-plugins, bob-mac-capture, and chezmoi. Product contracts need coordinated updates in task-relations, task-dependencies/managed-line registry, configuration, and client protocol docs. Implementation must follow the repositories' normal checks, plugin deployment via `bob plugins sync`, compiled Mac validation and exact-SHA CI, and the daily bob-cli release train. This report neither changes versions/changelogs nor prescribes a separate release mechanism.

## Evidence and limits

Local primary sources were read from the current workspace or repositories opened through `sase repo open`. No live vault audit was performed. The exact number or distribution of affected dependencies in Bryan's vault is unknown. UI treatments are design proposals, not screenshots of a shipped interface. The eight specification-model checks are analytical validation only. No unrelated prior research artifacts or peer reports were consulted.

Repository revisions:

- **bob-cli:** `84f1793ac31687fa8417a268647ca0813a28ec43`.
- **bob-plugins:** `749e4eee5cf29f9498e24e155ee8aaa167f453a6`.
- **bob-mac-capture:** `187e6fcbcf142a005f02cd0719d0189aafd635dc`.
- **chezmoi:** `2d83acdd6cc292f2e2f7803136ac04b224e8b2b2`.

Source index (paths relative to the named repository at the revision above):

| ID | Source and inspected anchors |
| --- | --- |
| C1 | bob-cli `docs/task-dependencies.md`: §§2–5 canonical storage/projection/status; §2.4 registry; §14 frozen BLOCKS and `freed` rendering, beginning line 5153. |
| C2 | bob-cli `docs/task-relations.md`: §17 cancel labels; §18 CP3–CP7 completion direction, transaction differences, verdicts, UX, compatibility; §21 merge labels. Particularly lines 1630–1775. |
| C3 | bob-cli `docs/task-merge.md`: §§1–3 disposition table and offers; §§5–7 refusals, idempotency, write order. |
| C4 | bob-cli `src/native/task_merge/retirement.rs`: `find_open_dependents` (127), `validate_repoint_cycles` (219), `repoint_dependents` (257), projection loop (379), `apply_retirement` (1772). |
| C5 | bob-cli `src/native/capture/relations_close.rs`: `collect_closing_edges`, `group_closing_edges`, `plan_item_relations`; `relations_complete.rs` and `relations_cancel.rs`: per-source close planning and conflict checks. |
| C6 | bob-cli `src/native/capture/batch.rs`: `BatchReadGuards` and merge scan/read guards; `src/native/capture/commit.rs`: `commit_capture_batch` (61), `write_staged_files_guarded` (258). |
| C7 | bob-cli `src/native/config/relations.rs`: `CancelLabel`/`CompleteLabel`, `RelationsConfig`, effect lookup, overlap handling, `parse_effect_labels` (312). |
| C8 | bob-cli `src/native/task_status_hooks/mod.rs`: `merge_dependency_edges` (335), production explicit/project graph adapter. |
| C9 | bob-cli `src/native/vault_rewrite/mod.rs` and `recovery.rs`: transaction/read-guard/intent-journal and recovery machinery. |
| P1 | bob-plugins `plugins/bob-navigation-hotkeys/src/022-relations-close-labels.js`: cached string-only parsing and four-list overlap policy; `241-relation-cancel-effects.js`, `242-relation-complete-effects.js`. |
| P2 | bob-plugins `plugins/bob-ledger-tools/src/174-plugin-task-merge-api.js`: Rust subprocess preview/apply, schema checks, desktop gating; navigation `429a-relation-merge-commit.js`; ordinary close composition in `596-relation-cancel-compose.js` and `597-relation-complete-compose.js`. |
| M1 | bob-mac-capture `Sources/CaptureCore/CaptureRelationshipPresentation.swift`; `CaptureModels.swift` (`CaptureRelationComplete`, optional decode fields); `Sources/BobMacCapture/CapturePanelModel.swift` relation cue/picker integration. |
| H1 | chezmoi `home/dot_config/bob/config.yml`: `relations` at lines 182–205, existing four configured lists. |

External sources were checked on 2026-11-30: the official [Linear issue-properties documentation](https://linear.app/docs/issue-property), [Serde enum representations](https://serde.rs/enum-representations.html), and [Serde container attributes](https://serde.rs/container-attrs.html). They inform limited comparisons/parser choices; the concrete Bob design rests primarily on the local contracts and code.

## Recommended solution

**Add `transfer_dependents: true` to structured entries in the existing cancel/complete lists, and enable it for `superseded by`, `implemented by`, and `verified by`.** Treat each use as one explicit close-and-handoff transaction: redirect open incoming dependencies to one valid destination before closing the source, validate the complete proposed graph, and refuse partial coverage. Keep the source's own prerequisites and closed history intact.

**Make the result visible with a dated, expandable DEPENDENCY HANDOFF receipt listing every moved dependent.** Update BLOCKS while the source is still open, show the destination and remaining wait in previews, and report actual recoveries separately. Share the planner with merge's retargeting primitive, route the new multi-note Obsidian path through Rust, and keep Mac presentation driven by bob's JSON. This delivers the intended convenience without hiding who still owes what.
