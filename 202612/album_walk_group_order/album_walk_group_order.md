# Within-group record order for album walks (`^walking-tracks`) — consolidated report

> **Research query:** What is the best way to implement the `^walking-tracks` task in
> `~/bob/sase.md`, is the plan a good idea, and would a different approach be better?
> Clearly call out any justified requirement adjustments and end with a recommended
> solution.

![Infographic summarizing the recommended design for within-group record order in album walks](album_walk_group_order_infographic.png)

## Bottom line

**Build it — but not as the task spells it.** All five researchers independently
confirmed the defect is real and worth a general fix, and all five rejected at least
one part of the task as written. The consolidated recommendation:

1. **Keep `walk_by` a scalar string forever.** Do not accept a dict (requirement
   adjustment [ADJ-1](#explicit-requirement-adjustments) below). Add an additive
   sibling key instead ([why](#dict-or-sibling-key)).
2. **Author the order as album-owned per-group stem lists** (`walk_order:` map on the
   album note), not as a numeric field on each record and not in generated track
   files. Listed stems sort first in list order; unlisted members append in today's
   title order; drift warns and is ignored, never held
   ([trade-offs](#where-the-authored-order-lives)).
3. **Route one comparator through the shared member-order pipeline** so walk lines,
   `]n`/`[N` navigation, stored track chapters, the `[!records]` index (when
   `index_group_by` names the walk field), and PDF editions all agree — a walk-only
   change would recreate the exact inheritance bug that poisoned
   `sase_blog_contents.md` ([bob-cli touchpoints](#bob-cli-touchpoints)).
4. **Ship bob-cli and bob-plugins together, gated on a new capability**
   (`record_walk_order_v1`), and opt the vault in only after every host reports it
   ([bob-plugins touchpoints](#bob-plugins-touchpoints)).
5. **Pilot incrementally on `sase_blog_zettel`:** curate only the trap groups (`turn`,
   `gate`, `close`, optionally `intro`/`what`), seeded from the claims review and
   approved by Bryan; leave the rest on title order while anchor/fold triage is in
   flight. In parallel — and without waiting for any code — hand-sequence
   `sase_blog_contents.md` by pedagogy, which is what the motivating highlight
   literally asked for ([rollout and pilot](#rollout-and-pilot)).

## The task and the defect

### The task as written

**Task:** `~/bob/sase.md#^walking-tracks` — "Add support for configuring walking by
the order that records are defined in a track/group!" Sub-requirements: (R1) let
`walk_by` accept a dict naming the within-group sorting strategy; (R2) configure
`sase_blog_zettel` as the first use case.

### The defect (unanimous, verified)

The task's bookmark points into `ref/chat/sase_blog_zettel_claims_review`; the
substantive highlight says: *"`walk_by: section` sorts records alphabetically within
each section, and `sase_blog_contents.md` inherited that order (hijack before
single-turn; the taxonomy record last in its own section; gates reversed). Sequence
every link in the contents file by pedagogy, not alphabet."* Bryan's comment: *"Add
support for walking tracks by pedagogy!"* (mus: the anchor cited on the task,
`^h-ee8d79bbc9ee`, is the highlights-end marker; the trap itself is
`^h-885b5f248b23`. The quoted text is the same either way.)

Verified against the live vault and source:

- `walk_by: section` groups the 72 zettels in outline pre-order correctly; *inside*
  each group `project_walk_with_outline` hardcodes `title_order` (lowercase title,
  then path). The same comparator fills the `[!records]` index (`finish_group`),
  track membership (`project_track_membership` sorts by `album_walk_order` position),
  and album/track PDF editions.
- The 8-record `turn` group heads at `agent_hijack` and buries the taxonomy record
  `turn_session_clan_tribe` last — backwards for teaching. The `close` chapter reads
  *Optimal Experience → Out of Tokens (the CTA) → SWEs Only Build Factories → Tree
  Shaker*; the review wants the CTA last.
- **No inferred strategy produces pedagogy.** cld and gem independently checked
  `created`: 32 of 72 zettels were bulk-created on Dec 3–4, and `close` by creation
  date puts the CTA *first*. The records carry no field whose sort yields teaching
  order. The order must be authored somewhere — that is the real design decision.
- The harm generalizes: any narrative album (a post, a talk, a curriculum) is wrong
  alphabetically, while `eat` (107 records) and `adventures` (28) *need* title order,
  so the default must not change (grk: "Default `title` is load-bearing").

## Consensus across all five reports

- **Generated tracks cannot be the order source.** They are stored, read-only
  projections with one writer, `bob albums sync`
  (`decisions:album-tracks-are-stored-projections`); track member order *is* the walk
  order, so "walk follows track" is circular. "Defined in a track/group" must be read
  as "authored per group," not "edit the track file."
- **`sase_blog_contents.md` link order cannot drive the walk.** It is owned prose
  (`decisions:prose-notes-are-owned-prose`), lists a subset, and self-destructs as
  zettels become `placed`. The dependency arrow stays album → projections; the spine
  is re-sequenced editorially.
- **The fix must cover all projections, not just `]n`.** docs/records.md already
  promises "with `walk_by` naming the same field, the index order is exactly the `]n`
  walk order"; `decisions:album-subtracks-nest-by-choice-parent` claims one structure
  for record ordering, tracks, indexes, and editions. One comparator, many consumers.
- **Fail-soft, partial, total.** Unlisted/unranked records stay in the walk (appended
  in title order, which is also where new captures land); invalid configuration warns
  and falls back; the ring stays complete; group order, parent-own-before-child, and
  the trailing needs group are untouched. (cdx dissents in one spot: a malformed
  policy should *hold* order-dependent writes rather than silently regenerate
  alphabetically. House convention for `walk_by` is warn-and-fall-back; I side with
  the majority — fail-soft, loud finding — since with a sibling key the fallback keeps
  grouping and only relaxes within-group order.)
- **bob-plugins is mandatory scope.** The JS walk model recomputes order locally with
  a hardcoded title sort and compares stored `‹ ›` arms against it; any
  non-alphabetical walk line locks every Record Card rail into `"syncing"`
  (`neighbors_mismatch`), disables `[N`/`]N`, and loops sync scheduling. Verified.
- **Multi-host rollout gate.** Walk lines are *stored*; an un-upgraded host's nightly
  sync rewrites them back. Land CLI + plugins everywhere, verify the capability on
  apollo/athena/mac, then opt the album in.
- **Release discipline.** With the sibling-key design everything is additive: JSON
  `walk_by` stays `string | null`, new keys and a capability are added, so **no `!`
  marker** is needed (mus's `!` recommendation applied to the dict form). Never edit
  `Cargo.toml`/`CHANGELOG.md`; ride the daily train
  (`decisions:bob-cli-releases-ride-a-daily-train`).
- **Tests via the shared vectors.** Extend `tests/fixtures/record_walk/vectors.json`
  and the plugin copy so Rust and JS provably sort identically; prove byte-identical
  sync for every album that doesn't opt in.

For an album that authors `walk_order`, [the plugin custom-order gate diagram](#figure-plugin-custom-order-gate) contrasts today's title-only check, which loops through syncing, with the proposed plugin's capability check before list ordering.

<div id="figure-plugin-custom-order-gate">

```mermaid
---
title: "Custom order: current loop and proposed gate"
accTitle: "Current sync loop and proposed capability gate"
accDescr: "For an album with custom walk order, the old plugin repeatedly compares title order against stored neighbors. The proposed plugin checks capability support and uses list ordering, or marks order unavailable."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 140
---
flowchart LR
  subgraph OLD["Current plugin"]
    direction TB
    CHECK["`**Title-only check**<br/>Stored custom neighbors`"]
    SYNCING["`**Syncing**<br/>Navigation disabled`"]
    RETRY["`**Sync request**<br/>Recheck title order`"]
    CHECK -->|"neighbors mismatch"| SYNCING
    SYNCING -->|"schedules"| RETRY
    RETRY -->|"rechecks"| CHECK
  end
  subgraph NEW["Proposed plugin"]
    direction TB
    GATE{{"`**Capability present?**`"}}
    UNAVAILABLE["`**Unavailable**<br/>No mismatch loop`"]
    ORDER["`**List ordering**<br/>Same fallback as CLI`"]
    GATE -.->|"No"| UNAVAILABLE
    GATE -.->|"Yes"| ORDER
  end
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class CHECK,SYNCING,RETRY risk
  class GATE,UNAVAILABLE decision
  class ORDER outcome
  class GATE,UNAVAILABLE,ORDER proposed
  style OLD fill:none,stroke:#C0392B
  style NEW fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

*Custom ordering traps the old plugin in sync retries; the proposed plugin gates on record_walk_order_v1 and matches the command-line title fallback.*

</div>

## Where the reports disagreed

### Dict or sibling key

**Disagreement 1: dict `walk_by` vs sibling key → sibling key.**

The task asks for a dict. cdx designed a mapping form; mus recommended a dict only
"because the task asks" and offered siblings as equal; cld, grk, and gem rejected the
dict with codebase-verified hazards, which I re-confirmed:

- **Destructive old-host downgrade.** `frontmatter_selector` decodes only strings; a
  mapping is `Invalid` → `album_walk_by_invalid` → the whole walk **flattens to one
  alphabetical ring**, rewriting up to all 72 stored walk lines on the next nightly
  sync from any un-upgraded host. An unknown *sibling* key is simply ignored: grouping
  survives and only within-group order temporarily reverts (still line churn — hence
  the host gate — but structurally non-destructive).
- **JSON contract.** ~8 plugin modules test `typeof album.walk_by === "string"`.
  Keeping `walk_by` scalar means zero breaking change.
- **Span/ops machinery.** Schema Card `w` sends `walk_by.set {field|null}` and the
  YAML span rewrite assumes a scalar line; a dict means multi-line span surgery and a
  real risk of `w` wiping curated order. With siblings, `walk_by.set` is untouched.
- **House style.** Every album selector is a flat top-level key (`walk_by`,
  `index_by`, `index_group_by`, `index_facets`, `tracks`), and `index_by` activates by
  presence — a presence-activated `walk_order` matches the established grammar.

This is **requirement adjustment [ADJ-1](#explicit-requirement-adjustments)**: R1 is
satisfied in spirit (a configurable within-group strategy) but not in letter (no
dict). If Bryan insists on the dict spelling, mus/cdx show it can work — but it buys
nothing except matching the task's phrasing, and it costs the four items above.

### Where the authored order lives

**Disagreement 2: where the authored order lives → album-owned per-group stem lists.**

The swarm's real split. cdx and cld want an optional numeric field on each record
(`seq`/`sequence`, like Hugo's `weight`); grk, mus, and gem want explicit per-group
stem lists on the album note. Honest trade-offs:

| | Numeric field on records (cdx, cld) | Per-group stem lists on album (grk, mus, gem) |
|---|---|---|
| Edit a section's sequence | Touch N record files (or N guarded updates); numbers are less visual | One file; whole sequence visible; move a line |
| Rename a record | Order travels with it — zero drift | List entry goes stale → warn + title fallback |
| Seed the pilot | ~50 guarded record writes | One guarded album edit |
| Record Cards / PDFs / meta | A `Sequence: 30` property on every card | Records stay clean |
| Conceptual owner | Order as an intrinsic record fact | Order as a relational property of the group's argument |
| Reuses existing machinery | Number fields, `effective_selector`, record auto-sync | New map parser, drift findings, fingerprint entry |
| New-capture behavior | Unranked → end of group | Unlisted → end of group (same) |

**Resolution: stem lists win for this product.** Pedagogical sequence is a property of
a section's argument, not a fact about one zettel; the editing surface that matters is
"see and rearrange the whole chapter in one place"; the pilot is one album edit
instead of fifty record writes; and the records (which are destined to become blog
prose) stay unpolluted. The rename cost is real but small — renames are rare, drift
warns loudly and degrades to title order, and (gem) accepting optional wikilink
spellings in lists would let Obsidian rename-tracking mitigate it. Decisive for me:
cld's own report concedes numbers are "less visual" and that a future reorder UI
should *write the authored structure anyway* — and gem shows that if a data album ever
wants field-based sorting (`amount desc`, `used_on desc`), that lands later as an
additive strategy value or a generalized `record_order` key **without** reopening this
design. The numeric-field camp's best arguments (drift-free renames, existing
machinery) do not outweigh the use case actually in front of us.

## Explicit requirement adjustments

1. **ADJ-1 — No dict `walk_by`.** `walk_by` stays a scalar string permanently; the
   configurable strategy arrives as additive sibling YAML (`walk_order`, later
   optionally `walk_sort`). Deviates from the task's R1 letter for the four verified
   reasons [above](#dict-or-sibling-key).
2. **ADJ-2 — "Defined in a track" → "authored on the album note, per group."**
   Generated tracks and the prose spine are consumers, never sources.
3. **ADJ-3 — Scope widened from "walking" to shared member order.** Walk lines, track
   chapters, matching `[!records]` index, and PDF editions move together. A walk-only
   change would leave the index/PDF alphabetical and reseed the contents-file trap.
4. **ADJ-4 — Plugin scope added.** bob-plugins' JS walk model and album-note sync
   fingerprint must change in the same window, or the walk rail locks into "syncing"
   and hand edits to the new key never auto-sync (both verified; see
   [bob-plugins touchpoints](#bob-plugins-touchpoints)).
5. **ADJ-5 — v1 strategy narrowed to explicit lists + title fallback.** No `created`,
   no field sorts, no direction, no reorder UI, no new update-envelope ops. Each is a
   later additive extension; none is needed by the first use case.
6. **ADJ-6 — First use case narrowed and made real.** "Configure the album" means
   curated lists for the trap groups with an actual approved editorial sequence — not
   a 72-stem playlist while all 72 records are still seeds, and not plumbing with
   every list empty. Walk order is also not the spine: folds read inside a host
   anchor's beat; the walk cannot and should not express fold embedding (mus).

## Recommended design

### Vault shape for the pilot

```yaml
# sase_blog_zettel.md — walk_by and index_group_by unchanged
walk_by: section
index_group_by: section
walk_order:            # presence activates curated within-group order
  turn:
    - turn_session_clan_tribe      # taxonomy first, not last
    - agents_are_single_turn
    - finalizers
    - the_fork_macro
    - agent_hijack
  gate:
    - plan_mode_is_a_gate
    - a_gate_never_blocks_an_agent # (illustrative; Bryan approves the real lists)
  close:
    - swes_only_build_factories_now
    - tree_shaker_not_a_jelly_maker
    - out_of_tokens                # CTA last
```

Lists are **seeds from the claims review, not the editorial last word** — the pilot
step puts the proposed sequence to Bryan as a gate before writing. Partial lists are
first-class: unlisted groups and unlisted members keep title order, so `eat`,
`adventures`, and every unconfigured album keep today's bytes and fingerprints.

### Semantics

- Group order, outline pre-order, empty-group skipping, and the trailing
  `⚠️ Needs <field>` group are unchanged; `walk_order` never reorders groups and
  **never moves membership** — a stem whose live `walk_by` value is another group
  warns and is ignored (that is how a list cannot secretly re-section a record).
- Within a listed group: listed members first, by list position; then unlisted members
  in `title_order`; dedupe duplicate stems (first wins, warn); unknown stems warn and
  are skipped. Findings (fail-soft, never holding): `album_walk_order_invalid`,
  `album_walk_order_group_unknown`, `album_walk_order_record_unknown`,
  `album_walk_order_record_wrong_group`, `album_walk_order_record_duplicate`,
  `album_walk_order_without_walk_by`.
- New captures append to their group's tail — no amber Album Card for the normal case
  (gem's "unlisted records emit no warning" rule).
- Accept bare stems; optionally also normalize wikilink spellings to stems (gem) so
  authors can opt into rename tracking.

### bob-cli touchpoints

1. Parse `walk_order` beside `walk_by` in `AlbumDeclaration`
   (`src/native/albums/mod.rs`) from its own YAML span; do not overload
   `frontmatter_selector` (it is a field-name decoder — grk).
2. One comparator (e.g. a small `member_order` helper) replaces the `title_order`
   call sites that define canonical member sequence: `walk.rs`
   (`project_walk_with_outline`, `title_ring`), `grouping.rs` (`finish_group`, and the
   ungrouped fallback), and the edition fallback in
   `highlights_ref/note_snapshot/album.rs`. Tracks follow for free via
   `album_walk_order`. The index applies it only when the heading field equals the
   walk field (preserving the documented parity rule); `index_by` subgroups keep their
   existing override (document it; zettel has no `index_by`).
3. **Radius:** generalize `walk_membership_changed` (`records/cli.rs:2825`) to
   compare the projected walk order before/after the overlay, not just the group
   value — this uniformly covers section moves, renames, and any future sort fields,
   and (cdx) both the old- and new-projection sides of radius repair planning must
   receive the same policy or neighbour diffs misclassify.
4. **Fingerprint:** hash the canonical `walk_order` map only when present; absent
   keeps today's fingerprint byte-identical.
5. **Ops/guards (YAML-first v1, no new ops):** `walk_by.set` unchanged;
   `walk_by.set null` leaves `walk_order` in place but inert with the
   `…_without_walk_by` finding (simplest honest behavior; an op that clears both can
   come with the UI later); `field.remove` on the walk field keeps its existing
   guard; a removed choice still listed in `walk_order` degrades to the
   `group_unknown` warning.
6. **JSON (additive):** `walk_by` unchanged; add `walk_order: object|null` per album;
   `walk.order` / `walk.groups[].head` reflect the new ring; append capability
   `record_walk_order_v1`.
7. **Docs/tests:** docs/records.md Record-walk and schema sections,
   vault-format reference, glossary walk one-liners (via `/sase_memory_write`), plus a
   decision-record candidate once adopted. Extend
   `tests/fixtures/record_walk/vectors.json` (partial list, unknown/duplicate/
   wrong-group stems, nested outline, needs-last), proptests (ring cycle, contiguous
   groups), track-order-equals-walk-order, index-equals-walk-when-fields-match, and a
   live-vault `bob albums sync -d` zero-diff check while nothing opts in. Read
   `cli_rules` and `docs` reference memory before the implementation plan.

### bob-plugins touchpoints

1. `242t-plugin-record-walk-model.js`: apply list positions read from the album
   note's local frontmatter (fresh via metadataCache, matching the model's
   local-compute architecture), title fallback identical to Rust, shared vectors
   copied. Gate: if the album authors `walk_order` and the report lacks
   `record_walk_order_v1`, mark order unavailable (mirroring
   `RECORD_WALK_GROUP_CAPABILITY`) instead of looping `neighbors_mismatch`. gem's
   bigger idea — trusting `albumReport.walk.order` outright and deleting the JS
   comparator — is attractive but changes the freshness model; defer it to its own
   task (cdx's caution) rather than coupling it to this one.
2. `241l-plugin-album-data.js`: add `walk_by`, `index_group_by`, `tracks`, and
   `walk_order` to `albumFrontmatterFingerprint` / `albumFingerprintNeedsSync` — the
   album-note branch today compares a fixed list that omits all of them (verified),
   so hand edits in Source mode would otherwise never auto-sync. This fixes a
   pre-existing gap at the same time.
3. Build, `npm test`, `bob plugins sync`. Mac Capture is unaffected.

### Rollout and pilot

1. Land bob-cli while no album sets `walk_order`; prove live-vault sync is a zero
   diff; ride the release train (no `!` — the change is additive).
2. Land bob-plugins; `bob plugins sync`.
3. Verify `record_walk_order_v1` and deployed plugins on apollo, athena, and the Mac
   (tailnet memory) before touching the vault; the first opt-in sync may legitimately
   rewrite up to all 72 walk lines plus tracks and the index in one scoped commit —
   expected, once.
4. **Step 0, in parallel, no code:** hand-sequence `sase_blog_contents.md` by
   pedagogy per the review. It unblocks the post immediately and becomes the
   reference the lists encode.
5. Pilot: one guarded album edit adding `walk_order` for `turn`, `gate`, `close`
   (plus `intro`/`what` if wanted), sequence approved by Bryan via a gate; sync;
   verify the Turn track H2 order, group heads, `]n` neighbours, index parity, eat's
   coffee head still `787_coffee`, and a byte-identical second sync.
6. Extend lists group-by-group as anchor/fold triage stabilizes each chapter; defer
   a reorder UI until editing lists in YAML demonstrably hurts.

## Risks and open questions for Bryan

- **Naming:** `walk_order` (this report), `walk_sort: explicit` + `walk_order` (grk),
  or a generalized `record_order` (gem)? I recommend plain `walk_order` now;
  `record_order`-style field sorting can supersede it additively if data albums ever
  file the need.
- **Timing:** gem's caution stands — all 72 zettels are seeds and the contents file
  can be fixed by hand today. The feature is still justified (tracks, `]n`, index,
  and PDF editions would otherwise keep teaching Hijack first, and the next
  reconcile-from-album pass would re-copy the trap), but
  [Step 0](#rollout-and-pilot) must not wait for it.
- **Inter-group order is a different, shipped knob.** The review's "Turn before
  Macros" is `choice.move` on `section`; `walk_order` must not pretend to fix it.
  Likewise moving `optimal_experience_not_optimal_performance` out of `close` is a
  record `section` edit, not ordering.
- **Stale lists on rename/delete** degrade loudly to title order — acceptable; watch
  whether it annoys in practice.
- **Two orders exist during drafting** (album ring vs spine prose). Name the album
  canonical during triage; the spine's `→` lists are scaffolding that prose replaces
  (cld).

## Errata on the individual reports

- gem cites `decisions:corpus-before-mechanism`; no such record exists in the
  112-record roster (checked 2026-12-06). The argument it decorated (YAML-first, defer
  UI) stands on its own and the other reports reach it independently.
- mus is right that the task's bookmark anchor is the highlights-end marker
  (`^h-ee8d79bbc9ee`), not the trap highlight (`^h-885b5f248b23`); the other reports
  quoted the correct text regardless.
- cld's §10 "side finding" (album-note sync fingerprint omits top-level walk keys) is
  confirmed by my read of `241l` — it is a real gap and is folded into scope
  [above](#bob-plugins-touchpoints).
- cdx's and gem's worked sequences (ranks / 72-stem playlist) are illustrations, not
  reviewed editorial order; the pilot treats all such lists as proposals for Bryan.

## Governing decisions

`decisions:album-tracks-are-stored-projections`,
`decisions:album-subtracks-nest-by-choice-parent`,
`decisions:tree-notes-walk-sibling-rings` (contrast),
`decisions:album-fields-carry-descriptions` (if any new field is ever declared),
`decisions:prose-notes-are-owned-prose`,
`decisions:bob-cli-releases-ride-a-daily-train`,
`decisions:decision-rules-are-read-at-planning-time`.

## Inputs and lead verification

- **Lead researcher:** consolidation of five independent swarm reports (`__cdx`,
  `__cld`, `__grk`, `__mus`, `__gem`, in this directory) plus the lead's own
  verification pass. Date: 2026-12-06.
- **Lead verification:** I independently re-checked every load-bearing code claim the
  reports disagree on or depend on: `src/native/albums/walk.rs` (hardcoded
  `title_order` at lines 228/234/345), `src/native/albums/mod.rs`
  (`frontmatter_selector` rejects any mapping as `FrontmatterSelector::Invalid` →
  `album_walk_by_invalid`), `src/native/records/cli.rs:2825`
  (`walk_membership_changed` compares only group values), bob-plugins
  `242t-plugin-record-walk-model.js` (local `recordWalkTitleOrder` sort;
  `neighbors_mismatch` → `"syncing"`; `RECORD_WALK_GROUP_CAPABILITY` gate), bob-plugins
  `241l-plugin-album-data.js:634-649` (the album-note sync decision compares a fixed
  key list that omits `walk_by`, `index_group_by`, `tracks`, and any new top-level
  key — `contentKey` is only consulted for member records), the live
  `~/bob/sase_blog_zettel.md` (72 records, all `status: seed`, `walk_by: section`,
  `index_group_by: section`, no `index_by`), and the decisions roster (112 records).
