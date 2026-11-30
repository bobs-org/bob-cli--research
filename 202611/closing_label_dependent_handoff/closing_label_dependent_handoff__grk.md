# Closing-label handoff: move dependents with superseded / verified / implemented

> **Research query.** Add a configurable behavior to relation labels that are
> already `cancel_labels` or `complete_labels`, so that committing the label
> hands off (moves) task dependencies on the source to the destination. Lead
> the config schema, including whether `cancel_labels` / `complete_labels`
> should accept complex values such as `{ label: "verified by", transfer_deps:
> true }`. First use-cases: `superseded by`, `verified by`, and `implemented
> by`. Make the moved dependencies unmistakable on the completed or cancelled
> source. Critique the plan, call out justified requirement adjustments, and
> recommend a solution that is intuitive, reliable, and beautiful.

**Researcher.** `grk` (independent swarm report).
**Date.** 2026-11-30.
**Scope.** Research only. No bob-cli, plugin, chezmoi, vault, or memory
files were changed. This file is the deliverable.

**Prior research consulted (unrelated earlier swarms, not this one).**
`research:202610/cancel_labels_for_task_relations/`,
`research:202610/task_dep_link_depends_on_line/`,
`research:202610/unblocked_successor_links_on_close/`,
`research:202610/successor_pull_in_offers/`,
`research:202611/starts_after_relation/`.

**Primary evidence in this repo.**
`docs/task-relations.md` §§1–2, 4, 17–18, 20–21;
`docs/task-merge.md` §§1–2, 10–11 (MG5–MG9);
`docs/task-dependencies.md` §14 (frozen BLOCKS);
`docs/reference/configuration.md` `relations.*`;
`src/native/config/relations.rs` (`parse_effect_labels` strings only);
`src/native/task_merge/retirement.rs` (`repoint_dependents`,
`validate_repoint_cycles`, `stage_task_provenance`);
`src/native/capture/relations_cancel.rs`, `relations_complete.rs`,
`relations_close.rs`;
chezmoi `home/dot_config/bob/config.yml` `relations:`;
decisions `task-deps-are-depends-on-links`, `unblocked-tasks-are-offered`,
`unblocked-tasks-resurface-as-ticklers`, `mac-capture-is-a-thin-client`,
`relation-label-hide-is-suggestions-only`,
`relation-label-rename-rewrites-history`.

**Figures.** Mermaid CLI `@mermaid-js/mermaid-cli@12.0.0`. Measured fit
against the 652.8 × 892.8 px PDF box:

| Figure | Size | Fit |
| --- | ---: | ---: |
| [Per-dependent routing](#figure-dependent-routing) | 706.74 × 872 px | 92.4% |
| [Config schema choice](#figure-schema-choice) | 728.564 × 540 px | 89.6% |

---

## Bottom line

**Build it. Treat handoff as a modifier on a closing label, not a fifth
exclusive effect, and reuse merge's dependent re-point writer with a
gentler cycle rule.**

The request is the missing half of closing labels. Today `S superseded by
T` cancels S and **releases** everyone who waited on S, even though T is
the work that replaced it (`docs/task-relations.md` CL4: "no successor
offers and no dependency transfer"). That false unblock was accepted in
October because one live vault chain would have cycled
(`research:202610/cancel_labels_for_task_relations/`). The right fix is
not "never transfer." It is **transfer the acyclic inbound edges, skip
the cyclic ones, and recover those.** Merge already rewrites Depends-On
links (`docs/task-merge.md` MG5) and refuses a cyclic batch (MG7). Close
labels should share that rewriter and **skip** a cyclic dependent instead
of refusing the close.

Do **not** put objects inside `cancel_labels` / `complete_labels` as the
primary schema. Those lists are string lists whose parser currently skips
mappings (`src/native/config/relations.rs` `parse_effect_labels`; vector
`duplicate of: true` is invalid). Handoff composes with cancel or
complete, so it cannot join the four exclusive effect lists. Add a
sibling string list `relations.handoff_labels`. Chezmoi lists the three
requested keys there and leaves `duplicate of` as cancel-only.

The beautiful object is one new historical child on S, in the same family
as BLOCKS, that names who moved and where they went:

```markdown
- [x] #task Ship the retry policy [completion:: 2026-11-30] ^retry
  - ⛓ **HANDED OFF:** [[announce#^post]] • [[docs#^writeup]] → [[qa#^verify]]
  - 🪢 **LINKS:** verified by [[qa#^verify]]
```

Frozen BLOCKS cannot carry this. On a closed owner it already means "was
blocking, then released" (`docs/task-dependencies.md` §14, BR10). Handoff
must look different from a release.

---

## 1. Is this a good idea?

**Yes, with a narrower graph rewrite than "move every dependency" and a
stricter schema than complex values in the existing lists.**

### 1.1 Why yes

Closing labels already fuse a relation write with a status write. The
status half is finished. The graph half is the remaining lie: "S is
replaced by T" still unblocks everyone who needed S's outcome.

That lie is in the contract. Cancel-label commits recover dependents and
stamp `[unblocked:: today]` (`docs/task-relations.md` CL4 step 4;
`decisions:unblocked-tasks-resurface-as-ticklers`). Complete-label
commits do the same, then offer those recovered tasks as successors
(CP4; `decisions:unblocked-tasks-are-offered`). For `duplicate of` that
is often correct: the worse copy dies, and waiters are free to proceed
or to discover they already wait on the survivor. For `superseded by`,
`implemented by`, and `verified by`, the waiters still need the
replacement, the implementation, or the verification.

Merge already does the graph rewrite the request describes, for inbound
edges only:

> Open tasks that depend on S (other than T) … Resolved Depends-On links
> to any source are replaced with T and deduplicated … Re-pointing
> happens before the cancel, so cancel recovery never releases them.
> (`docs/task-merge.md` §2)

> S's own open prerequisites: Not transferred.
> (`docs/task-merge.md` §2)

The request's "dependencies on the source task" is this inbound set:
tasks whose Depends-On line names S. Merge's human copy is already the
right sentence: `⛓ “D” now waits on “T”`.

Industry analogs split the same way the four Bob effect lists already
split:

- **GitHub "Duplicate of #N"** closes without moving blockers. That is
  today's cancel label, and it should stay the `duplicate of` behavior.
- **Linear merge-duplicate** folds identity into the survivor, including
  relationships. That is Bob merge (`merged into`), which also copies
  notes into T.
- **GitHub `Fixes #N` / `Closes #N`** completes N because the PR
  implemented it. Bob's `implemented by` is that fuse. GitHub does not
  move N's blockers onto the PR; Bob can, because Depends-On is
  first-class vault state (`decisions:task-deps-are-depends-on-links`).

The use-cases Bryan named sit between "close and release" and "merge and
copy notes." They close S and keep T as the thing the graph waits on,
without turning S's notes into T's requirements.

### 1.2 Why a naive reading is dangerous

October's cancel-label research rejected transfer for a reason that is
still in the vault history. `^v1-draft` depended on "Write introduction";
the replacement `^intro-v1` depended on `^v1-draft`. Re-pointing the
draft onto the replacement would have created a two-task cycle. Standard
recovery was the correct close for that chain
(`research:202610/cancel_labels_for_task_relations/`, figure
"Transferring the full draft's prerequisite…").

Merge's answer to that graph is to refuse the whole operation
(`merge_dependency_cycle`, MG7). That is right for merge: you are folding
identity into T, and a cycle would make T wait on itself. It is wrong for
a closing label. Bryan is trying to retire S in favor of T. A cyclic
waiter should be **released**, as today, while the acyclic waiters move.

A second trap is **outgoing** prerequisites: S's own Depends-On line.
Merge leaves those on S as history (`prerequisites_left[]`, MG9). Moving
them onto T would silently give T work S had not finished, including
prerequisites T already completed or does not need. The request's
wording, "dependencies **on** the source," is inbound. Keep it that way.

A third trap is **auto-linking**. Complete labels currently offer
recovered dependents. After a handoff those dependents stay Blocked on
T, so they must not appear as `hand_off` offers. Bob must not auto-link
T either (`decisions:unblocked-tasks-are-offered`). Offer T in S's
Pomodoro slot when S had a live link, the same way merge offers T
(MG12). A pick is still required.

A fourth trap is **nav JS**. Cancel and complete labels today write S's
note in the Obsidian transaction and recover as a follow-up. Handoff
rewrites other notes' Depends-On lines **before** the close (merge MG9:
no transient unblock). That is a vault-wide staged batch. Capture
already has one. Nav must not grow a second graph engine. Merge labels
already commit through `bob task merge`. Handoff-enabled closes from the
Links stage should go through bob the same way.

### 1.3 Would I take a different approach?

I would **not** make `superseded by` a merge label. Merge copies notes
and cancels. Supersession is a replacement pointer, not an outline fold.

I would **not** hard-code the three labels. Empty default, chezmoi
opt-in, same as the other effect lists.

I would **not** open a generic relation-effects engine. Handoff is one
boolean modifier on an existing close. A second modifier later can
promote the schema; one boolean does not.

I would **not** put `{ label, transfer_deps }` objects in
`cancel_labels`. See [§3](#3-config-schema).

The approach I recommend is the request, with the graph and the schema
tightened: inbound only, cycle-skip, sibling string list, HANDED OFF
line, T offered and never auto-linked, Rust as the only rewriter.

---

## 2. What the system does today

### 2.1 Four exclusive effect lists, all strings

`RelationsConfig` holds `cancel_labels`, `complete_labels`,
`merge_labels`, and `successor_labels` as `Vec<CancelLabel>` of
`{key, name}` (`src/native/config/relations.rs`). One normalized key
may appear in at most one list; overlap drops the key from every list
and warns. That is `LabelEffect::{Cancel, Complete, Merge, Successor}`.

`parse_effect_labels` requires a YAML sequence of strings. A mapping
entry warns `expected a string; skipping`. The fixture
`- duplicate of: true` is **invalid** today, not a boolean option.
A non-sequence value warns and disables that list. Problems never
become `ConfigError`. Hide is suggestions-only
(`decisions:relation-label-hide-is-suggestions-only`).

Chezmoi currently:

```yaml
relations:
  cancel_labels:
    - duplicate of
    - superseded by
  complete_labels:
    - implemented by
    - verified by
  successor_labels:
    - starts after
  merge_labels: [merged into]
```

(`home/dot_config/bob/config.yml`.) bob's built-in default for every
list is `[]`.

### 2.2 Closing labels close S and release waiters

A cancel label cancels the **source** exactly as Task Card Cancel would
(CL1–CL4). Recovery unblocks S's dependents. There are no successor
offers and **no dependency transfer**.

A complete label marks the source Done exactly as `!` / Ctrl+Enter
would (CP1–CP4). Recovery unblocks dependents and offers them.

Both fire once, at an explicit add or relabel-into. Reconcile, rename,
hand edits, unlink, and reopen never close or reopen because of a
label.

### 2.3 Merge already hands off inbound dependents

Merge is the fourth exclusive effect. Committing `merged into` copies
S's notes into T, cancels S, re-points open dependents to T, and offers
T in S's Pomodoro slot. Provenance on S is `🪢 **LINKS:** merged into
[[T]]`. Command output names `dependents_repointed[]` as `⛓ “D” now
waits on “T”`. Merge **strips** S's BLOCKS of the moved dependents
(`remove_blocks_entry` in `retirement.rs`). The moved set is **not**
durable on S; it lives in the command result. That is the visibility
gap this feature must not copy.

Cycle: refuse the batch. T depending on S: leave that edge, then
cancel recovery may unblock T (MG6). S's prerequisites: left on S.
`starts after` successors of S: untouched, warned.

Write order: T, then dependents, then daily, then S. Re-point lands
before cancel so recovery never sees the old edges (MG9).

### 2.4 Depends-On is the only dependency store; BLOCKS freezes on close

`decisions:task-deps-are-depends-on-links`: the managed Depends-On line
is the source of truth; `[dependsOn::]` is derived; BLOCKS is a
generated mirror, never read back.

On a **closed** owner, BLOCKS is frozen history. Reconcile never
touches it (BR10). Chips say `🧱 was blocking`. That past-tense line
is how a normal cancel or complete already records who used to wait on
S **and were released**. It cannot also mean "these now wait on T."

### 2.5 JSON and clients

`cancels_source` / `completes_source` / `merges_source` /
`offers_source` are additive, omitted when false, `schema_version: 1`
(`src/native/capture_parse.rs` `CaptureParseSpan`;
`docs/task-relations.md` CL7, CP7). Mac Capture renders bob-authored
flags and strings (`decisions:mac-capture-is-a-thin-client`). Nav has
its own JS planners for cancel and complete, and shared vector tables
copied from bob-cli.

---

## 3. Config schema

<div id="figure-schema-choice">

![Where the handoff flag should live in config](schema_choice.png)

Rendered size: 728.564 × 540 px; fit scale: 89.6%.

_Handoff composes with cancel or complete, so it is not a fifth exclusive
effect. Existing label lists stay strings. A sibling `handoff_labels`
list is the recommended home._

</div>

### 3.1 Why not a fifth exclusive list

The user wants `superseded by` to **cancel and** hand off, and
`verified by` / `implemented by` to **complete and** hand off. Under
the one-effect-per-label rule, a fifth list `handoff_labels` used as an
exclusive `LabelEffect::Handoff` would drop those keys from cancel and
complete. They would hand off without closing, or close without handing
off. Handoff is a **modifier** on a closing effect.

`merge_labels` already implies handoff. A key in both `handoff_labels`
and `merge_labels` is redundant; warn and keep merge (merge's rewriter
already runs).

### 3.2 Why not objects in `cancel_labels` / `complete_labels`

The requested shape:

```yaml
complete_labels:
  - { label: "verified by", transfer_deps: true }
```

or the YAML-idiomatic cousin:

```yaml
complete_labels:
  - verified by:
      transfer_deps: true
```

Both are mixed-type lists. Bob has none today. The current parser
skips every mapping, and the vector suite treats `- duplicate of: true`
as an invalid entry that does **not** cancel. Accepting mappings would
silently start applying those entries. Fail-toward-fewer for the **new**
behavior would still change the **old** skip rule.

The explicit `{ label, transfer_deps }` form also reserves `label` as a
field name. A relation labelled `label` becomes ambiguous. The one-key
mapping form uses the relation text as the YAML key, which is fine for
`superseded by` (spaces are legal keys) and worse for tooling that
expects homogeneous lists.

Co-location is the real argument for mixed items: rename and chezmoi
edits touch one entry. That is not enough to become the first mixed
list in `config.yml` for a single boolean.

### 3.3 Recommended schema

Keep the four effect lists as string lists. Add a sibling string list
that is **not** part of the exclusive-overlap rule:

```yaml
relations:
  cancel_labels:
    - duplicate of
    - superseded by
  complete_labels:
    - implemented by
    - verified by
  successor_labels:
    - starts after
  merge_labels: [merged into]
  # Committing a cancel or complete label in this list re-points the
  # source's open dependents onto the destination before the close.
  # Names that are not a cancel or complete label warn and do nothing.
  # Empty hands off nothing. `duplicate of` stays cancel-only.
  handoff_labels:
    - superseded by
    - implemented by
    - verified by
```

Matching uses `relation_label_key`, same as the other lists. Default
`[]`. Invalid entries warn and skip. A name that is not an effective
cancel or complete key warns
`relations: “{label}” is in handoff_labels but is not a cancel or complete label in {path}; handing off nothing for it`
and is dropped from the handoff set. Hide does not disable. bob never
edits `config.yml`. `bob relations rename` into or out of a handoff
label warns to update `relations.handoff_labels`, matching CL6 / CP6
rename copy.

`RelationsConfig` gains `handoff_labels: Vec<CancelLabel>` (or a key
set) plus `fn handoffs_deps(&self, key: &str) -> bool` that is true
only when `close_effect(key)` is Cancel or Complete **and** the key is
in the handoff set.

JSON, additive, omitted when false:

- catalog / `capture-complete` rows: `handoffs_deps: true`
- `capture-parse` relation_label spans: `handoffs_deps: true`
- `bob relations list` header: `· N handoff`; top-level `handoff_labels?`
  count

This is not a CLI contract break. Strings still parse. New key is
ignored by older bob (unknown mapping keys in `relations:` are already
tolerated; only known keys are read). Chezmoi lands last, after clients
can show the cue, same rollout as cancel labels.

### 3.4 Acceptable alternative

If Bryan wants the flag next to the label at all costs, accept **strings
or one-key mappings** in the existing lists:

```yaml
cancel_labels:
  - duplicate of
  - superseded by:
      handoff: true
```

Value must be a mapping of known keys. `true` / `false` / a scalar warns
and registers the label **without** handoff (fail toward fewer extra
effects). Unknown option keys warn and ignore. Do **not** also accept
`{ label, transfer_deps }` — one mapping shape.

I would still ship the sibling list. Promote to per-label options only
when a second modifier exists.

### 3.5 Naming

Call the boolean and the list **handoff**, not `transfer_deps`. Merge
and capture already say "now waits on," "re-point," and `hand_off` (the
successor-offer group for direct dependents). The user said "handed
off (i.e. moved to)." Config keys in this block are already
`cancel_labels`, `complete_labels`, `linked_from_lines`. `handoff_labels`
sits in that family. Call the rename out as [A5](#8-requirement-adjustments).

---

## 4. Graph semantics

<div id="figure-dependent-routing">

![Per-dependent routing for a closing-label handoff](dependent_routing.png)

Rendered size: 706.74 × 872 px; fit scale: 92.4%.

_Each open task that depends on the source is left, skipped and recovered,
or re-pointed to the destination. The destination recovers; a cycle or
unsafe rewrite skips that dependent; otherwise the edge moves before the
source closes._

</div>

### 4.1 What moves

**Inbound only.** Direct open dependents of S: accepted Depends-On
links that resolve to S, including a `^prj` that lists S, and inherited
project dependents the way merge's production graph already finds them
(MG5). Implicit residents blocked only by `#prj_is_blocked` are **not**
converted into Depends-On links on T. Completing or cancelling a `^prj`
still leaves its open residents open (existing `^prj` suffix copy).

**Not moved:** S's own prerequisites; `starts after` successors of S;
mentions; labelled relations other than the closing edge; closed
dependents; archive (`done/`) targets.

### 4.2 Per-dependent rule

For each open dependent D of S, when the committed edge is a
handoff-enabled cancel or complete label to T:

| D | Action |
| --- | --- |
| D is T | Leave D → S. Close S. T may recover (merge MG6). |
| Re-pointing D → T would cycle | Skip. Close S. D recovers. Warn. |
| D has no block id, or the Depends-On line cannot be rewritten safely | Skip. Warn. Close still happens. (Merge refuses the batch; close labels must not.) |
| Unresolved or ambiguous link on D | Keep that link byte-for-byte (merge's rule). Re-point the resolved S links. |
| Otherwise | Replace resolved S links with T, dedupe, rebuild `[dependsOn::]`, move the BLOCKS mirror from S to T, absorb plain LINKS between D and T (MG21). |

One handoff destination per source per commit. Two transfer-enabled
edges from S to two different targets in one item refuse
`relation_handoff_ambiguous_target`. Two edges to the same T are one
handoff.

Idempotency: `Unchanged` re-add does nothing. Relabel into a handoff
label on an already-closed S is `already_closed` / link only, no second
handoff. Relabel away never moves edges back.

### 4.3 Cycle skip, not cycle refuse

This is the load-bearing difference from merge, and the answer to
October's counterexample. In that chain, `^v1-draft` would skip (cycle
through T) and recover; any unrelated waiter on "Write introduction"
would move onto `^intro-v1`. The close still lands.

Extract `repoint_dependents` / `validate_repoint_cycles` from
`task_merge/retirement.rs` into a shared module (for example
`task_dependencies::handoff`) with `CycleMode::Refuse` (merge) and
`CycleMode::Skip` (closing labels). One rewriter, two policies.

### 4.4 Write order

Same as merge MG9, because the failure mode is the same:

1. T (mint `[id::]` if a re-point needs it).
2. Dependents' Depends-On lines and BLOCKS mirrors.
3. S: HANDED OFF line, LINKS add/relabel, then the close
   (`[-]`/`[x]`, prune, recovery of **non-re-pointed** dependents).
4. Daily note prune / Task Link retirement as the existing close
   already does.

Recovery after the re-point must not see D → S for handed-off Ds, so it
does not stamp `[unblocked::]` on them and does not offer them as
`hand_off` successors.

### 4.5 Offers

When at least one dependent was handed off, or when S lost a live
Pomodoro link, **offer T once** in S's slot if T can hold a link (open,
not Blocked, no live link today). Reuse group `hand_off` with an
additive field `handed_off_from` (S's key), mirroring merge's
`merged_from`. Nothing is preselected. `plan.link_unblocked: false`
suppresses the offer and still runs the graph rewrite.

Skipped (recovered) dependents keep today's complete-label offers when
the close is a complete. Cancel still does not offer recovered
dependents.

---

## 5. Provenance on the source

The request: make it very clear **on the completed or cancelled source
task** which dependencies were moved to the destination.

### 5.1 Why frozen BLOCKS is the wrong surface

After a normal cancel, S's BLOCKS line freezes with the old dependents
and chips say `🧱 was blocking` (BR10). Those dependents were
**released**. After a handoff, the same bytes would mean they **moved
to T**. One line, two meanings. Merge currently deletes S's BLOCKS of
moved dependents, so S has no on-note record at all.

LINKS already names T (`superseded by [[T]]`). That names the
replacement, not the waiters.

A reserved extra relation `handed off [[D]]` per dependent would
pollute the label catalog, create N LINKED FROM mirrors, and still not
put T on the same line as the Ds.

Command output (`⛓ “D” now waits on “T”`) is required and not
sufficient. The user asked for the **task**.

### 5.2 The HANDED OFF line

New closed-registry historical child, sibling of BLOCKS, never read as
dependency input, never regenerated by reconcile:

```text
<indent>- ⛓ **HANDED OFF:** <D-link> • <D-link> • … → <T-link>
```

- Glyph `⛓` (U+26D3, no VS16), matching merge's dependency copy.
  Depends-On stays `⛓️` (U+26D3 U+FE0F). BLOCKS readers already treat
  `⛓` as a BLOCKS **emoji** variant only when the label is BLOCKS /
  BLOCKING; the label here is `HANDED OFF`, so cross-parse returns
  not-a-line (the same LK19 / BK20 pattern).
- Slot: after BLOCKS (or after Depends-On when BLOCKS was deleted),
  before LINKS. Amend `docs/task-relations.md` §4 and
  `docs/reference/vault-format.md` closed registry.
- Empty: omit the line. No placeholder.
- Writer: canonical links, ` • ` between Ds, ` → ` before T.
- Reader tolerance: `->`, `now wait on`; separator variants as BLOCKS.
- Malformed (no arrow, right-hand side not one link, prose): leave
  untouched, warn `malformed_handed_off_line`.
- Reconcile never rewrites a well-formed line. Hand edits stay.
  Reopening S leaves the line as history; a new handoff on a later
  close appends a second line only if we later allow that (v1: already
  closed means no second handoff).

After a full handoff:

```markdown
- [x] #task Ship the retry policy [completion:: 2026-11-30] ^retry
  - ⛓ **HANDED OFF:** [[announce#^post]] • [[docs#^writeup]] → [[qa#^verify]]
  - 🪢 **LINKS:** verified by [[qa#^verify]]
```

After a mixed close (one waiter cycled, one moved):

```markdown
- [-] #task Write introduction [cancelled:: 2026-11-30] ^write-introduction
  - 🧱 **BLOCKS:** [[#^v1-draft]]
  - ⛓ **HANDED OFF:** [[#^unrelated-waiter]] → [[#^intro-v1]]
  - 🪢 **LINKS:** superseded by [[#^intro-v1]]
```

Frozen BLOCKS = released. HANDED OFF = moved. Adjacent LINKS = why.
That is the readable tombstone.

Chips: a frozen, navigation-only family, no ×. Header `⛓ handed off →
T`. Click opens the named task. Meaning does not depend on color
(existing ⊘ / ✓ / ⛓ vocabulary).

### 5.3 Preview and result copy

Extend the existing consequence strips. `{D}` / `{T}` are titles.

| Where | Text |
| --- | --- |
| Nav / Mac strip (handoff, N = 1) | `⛓ “{D}” will wait on “{T}”` |
| Nav / Mac strip (N ≥ 2) | `⛓ {N} dependents now wait on “{T}”` |
| Cycle skip | `⚠ “{D}” stays; moving it onto “{T}” would cycle` |
| Capture row | `⛓ “{D}” now waits on “{T}”` (merge's sentence, byte-identical) |
| Dry run | `would wait` |
| Catalog row | `⛓ hands off dependents` beside `⊘ cancels` / `✓ completes` |
| Return hint | `↵ link, hand off & cancel` / `↵ link, hand off & complete` |

JSON on `relation_cancels[]` / `relation_completes[]`, omitted when
empty: `dependents_repointed[]`, `dependents_skipped[]` (cycle or
unsafe), `prerequisites_left[]`, using the merge row shape
`{path, line, source, target, dependency}`.

---

## 6. Architecture and rollout

Three layers, same split as CL8:

1. **Policy.** `close_effect(key)` plus `handoffs_deps(key)`.
2. **Pure plan.** Edge delta + snapshots → re-point set, skips,
   HANDED OFF bytes, close, prune, recovery of leftovers, offers of T,
   refusals.
3. **Existing writers.** Depends-On rewriter (shared with merge),
   relation writer, `task_cancel` / `task_complete` close, capture
   staged batch.

**Capture (CLI and Mac)** composes the plan in
`plan_relation_cancels` / `plan_relation_completes` **before** the
close, in the same all-or-nothing batch. Mac still decides nothing.

**Nav.** When the chosen label has `handoffs_deps`, the Links /
Linked-from commit goes through bob (preview JSON + apply), the way
merge labels commit through `bob task merge`. The JS planner must not
re-point Depends-On lines. When the label is a closing label **without**
handoff (`duplicate of`), today's local S-note write plus follow-up
recovery stays.

**Vectors.** New sections in `tests/fixtures/task_cancel/vectors.json`
and `tests/fixtures/relation_complete/vectors.json` for config, rule,
and bytes; a shared `handoff` section that both engines copy, like
merge's MG5–MG9. bob-plugins copies byte-for-byte. bob-cli is
authoritative.

**Docs.** `docs/task-relations.md` new §22-adjacent subsection (or §23)
cited from CL4 / CP4; `docs/reference/configuration.md` new row;
`docs/task-dependencies.md` a short "close-label handoff" pointer to
the merge rewriter; `docs/task-merge.md` note that close-label handoff
shares the rewriter with `CycleMode::Skip`. Decision record at planning
time (`decisions:decision-rules-are-read-at-planning-time`): closing-label
handoff is a commit-time graph rewrite of inbound Depends-On edges.

**Chezmoi last**, after capture, nav, and Mac can show `handoffs_deps`
and the ⛓ strip. Older Mac + new config is the same class of bug
cancel labels already designed out: structured warning on the success
card, config lands after the cue.

**No `!` CLI break.** Additive JSON, omitted when false. New config
key. The HANDED OFF line is a vault-format addition; readers that do
not know it leave it as an ordinary child (reconcile must be taught
not-a-BLOCKS / not-a-LINKS in the same change).

---

## 7. First chezmoi enablement

Enable handoff on the three requested labels only:

| Label | Effect list | `handoff_labels` | Why |
| --- | --- | --- | --- |
| `superseded by` | cancel | yes | Replacement work; waiters should wait on T. |
| `implemented by` | complete | yes | The implementation is what waiters needed. |
| `verified by` | complete | yes | Requested. Weakest of the three: sometimes verification is extra QA and waiters could proceed. Watch the first week; dropping the key is the escape hatch. |
| `duplicate of` | cancel | **no** | GitHub-style close-as-duplicate. October cycle evidence. Release waiters. |
| `merged into` | merge | n/a | Merge already re-points. Do not dual-list. |
| `starts after` | successor | no | Offers, never a close, never a graph rewrite. |

`verified by` stays in the first cut because Bryan named it. The
sibling list makes removing it a one-key chezmoi edit with no parser
change.

---

## 8. Requirement adjustments

Every adjustment, called out explicitly:

- **A1 [CLARIFIED]**
  - *As requested:* "any task dependencies on the source task should be
    handed off to the destination"
  - *Adjusted to:* **Inbound open dependents only**: rewrite accepted
    Depends-On links that resolve to S so they resolve to T. S's own
    prerequisites stay on S as history (`prerequisites_left[]`).
  - *Why:* "Dependencies on S" are waiters. Merge already draws this
    line. Moving S's prerequisites onto T would silently enlarge T.

- **A2 [REPLACED schema]**
  - *As requested:* complex values in `cancel_labels` /
    `complete_labels`, e.g. `{ label: "verified by", transfer_deps: true }`
  - *Adjusted to:* sibling string list `relations.handoff_labels`.
    Effect lists stay strings. Handoff is a modifier, not a
    `LabelEffect`.
  - *Why:* [§3](#3-config-schema). Mixed lists would be the first in
    bob config and would change the current "skip mappings" rule.

- **A3 [RENAMED]**
  - *As requested:* `transfer_deps`
  - *Adjusted to:* `handoff` / `handoff_labels` / `handoffs_deps`
  - *Why:* Matches merge copy, the `hand_off` offer group, and "handed
    off."

- **A4 [ADDED]**
  - *As requested:* (cycle / failure behavior unspecified)
  - *Adjusted to:* **Skip** a dependent that would cycle or cannot be
    rewritten; still close S; recover the skipped waiter. Refuse only
    an ambiguous two-target handoff from one source in one commit.
    Merge continues to refuse cyclic batches.
  - *Why:* October's `^v1-draft` / `^intro-v1` chain. Refusing the
    close is worse than recovering the cyclic waiter.

- **A5 [ADDED]**
  - *As requested:* (visibility on S)
  - *Adjusted to:* new historical child `⛓ **HANDED OFF:** Ds → T`,
    closed registry, never generated, never a dependency input. Frozen
    BLOCKS stays the release record.
  - *Why:* Frozen BLOCKS already means "was blocking, then released."

- **A6 [ADDED]**
  - *As requested:* (offers unspecified)
  - *Adjusted to:* do not offer handed-off dependents (they are still
    Blocked on T). Offer T in S's Pomodoro slot when S had a live
    link and T can hold one. Never auto-link
    (`decisions:unblocked-tasks-are-offered`).
  - *Why:* Complete labels' current `hand_off` offers would otherwise
    vanish into a hole, and auto-linking T would violate the successor
    decision.

- **A7 [ADDED]**
  - *As requested:* (all closing labels equally?)
  - *Adjusted to:* first chezmoi enablement is `superseded by`,
    `implemented by`, `verified by`. **`duplicate of` stays
    cancel-only.**
  - *Why:* Duplicate-close-and-release is the industry default and the
    October cycle case.

- **A8 [ADDED]**
  - *As requested:* (nav / capture unspecified)
  - *Adjusted to:* one Rust rewriter. Capture stages it in the existing
    batch. Nav handoff-enabled commits go through bob, like merge
    labels. Duplicate-of cancels may stay on the JS close path.
  - *Why:* Engine drift was the original cancel-label risk. Vault-wide
    Depends-On rewrites cannot be a second JS implementation.
    `decisions:mac-capture-is-a-thin-client`.

- **A9 [KEPT]**
  - Commit-time only, explicit add or relabel-into, never reconcile,
    never rename, never unlink-reopen. Same as CL1 / CP1.

---

## 9. Alternatives rejected

- **Objects in `cancel_labels` / `complete_labels` as the primary
  schema.** First mixed list; changes skip-mapping; two mapping shapes
  in the wild. See §3.2.
- **Fifth exclusive `LabelEffect::Handoff`.** Cannot compose with
  cancel or complete.
- **Always-on for the three labels, hardcoded in bob.** Breaks empty
  default and other vaults.
- **Use `merge_labels` for these three.** Copies notes, always
  cancels, refuses cycles as a batch. Wrong outline operation.
- **Transfer S's own prerequisites onto T.** Silent scope creep on T.
- **Refuse the close on any cycle.** Punishes the October chain.
- **Auto-link T.** Violates `unblocked-tasks-are-offered`.
- **Record the move only in command output.** Fails "on the source
  task."
- **Reuse frozen BLOCKS as the move record.** Collides with release
  history.
- **N `handed off [[D]]` relations.** Catalog pollution; T is not on
  the same line.
- **Cancel Log for cancel and Work Log for complete.** Two drawers for
  one event; Work Log is work performed; complete labels currently
  write neither.
- **Nav JS re-point.** Second graph engine, follow-up writes after S
  is already closed (transient unblock, MG9).
- **Generic relation-effects engine.** One boolean. Reopen when a
  second modifier exists; then `label_options:` is the promotion path.

---

## 10. Recommended solution

Ship **closing-label handoff** as follows.

1. **Config.** `relations.handoff_labels: []` by default. Chezmoi:

   ```yaml
   handoff_labels:
     - superseded by
     - implemented by
     - verified by
   ```

   `duplicate of` stays out. Parser, warnings, hide, and rename match
   the other label lists. `handoffs_deps` is a modifier on an effective
   cancel or complete key.

2. **Gesture.** Same explicit writers as CL1 / CP1: capture `~` /
   `~~`, Links / Linked-from, counted batches, on add or relabel-into
   only.

3. **Graph.** Shared `repoint_dependents` with `CycleMode::Skip`.
   Inbound open dependents only. Re-point before close. Skip cycles
   and unsafe rewrites; recover those. Absorb plain links (MG21).
   Mint T's `[id::]` when needed.

4. **Tombstone.** Write `⛓ **HANDED OFF:** [[D]] • … → [[T]]` on S.
   Delete S's live BLOCKS of moved Ds. Leave frozen BLOCKS only for
   skipped (released) Ds. LINKS still carries the closing label.

5. **Offers.** Offer T in S's slot; never auto-link; do not offer
   handed-off dependents. Skipped recovered dependents keep complete's
   existing offers.

6. **Cue.** ⛓ on the catalog row, the live strip, and the capture
   result, always naming T and the waiters. Return hint names the
   close **and** the handoff.

7. **Authority.** Rust plan + capture batch. Nav handoff commits
   through bob. Mac renders bob's flags. Shared vectors. Chezmoi last.

8. **Follow-up (not this feature).** Teach merge to write the same
   HANDED OFF line so merge tombstones match. Out of scope for the
   first close-label cut.

That is intuitive (the label that already means "T is the real work"
keeps the graph waiting on T), reliable (one rewriter, skip instead of
refuse, commit-time only, no auto-link), and beautiful (one historical
line on S that a human can read without the command output).
