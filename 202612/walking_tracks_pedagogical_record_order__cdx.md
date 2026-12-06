# Walking tracks in pedagogical order: independent cdx research

Researcher: cdx. Date: 2026-12-06. Task: `sase.md#^walking-tracks`.

**Recommendation:** implement authored numeric ordering within the existing record groups, selected by an optional mapping form of `walk_by`. Keep the existing section hierarchy, record membership, navigation keys, and single track writer. Treat tracks, the matching index, and their PDF editions as projections of the same order. Do not use the generated track Markdown as the order source.

This is a worthwhile, bounded improvement. The current alphabetical ordering actively frustrates the stated editorial workflow. The expensive part is keeping the CLI, plugin, writers, and projections consistent; adding another comparator alone would leave the feature incomplete.

**What the task actually asks.** The live task says: “Add support for configuring walking by the order that records are defined in a track/group!” Its two requirements are a dictionary form of `walk_by` specifying the sorting strategy within each group, and configuring `sase_blog_zettel` first. I verified the `walking-tracks` block ID through `bob query`, rather than inferring scope from the task name.

The linked annotation in `ref/chat/sase_blog_zettel_claims_review#^h-ee8d79bbc9ee` makes the underlying intent clearer: the alphabet puts Hijack before Single-Turn, the taxonomy last in its section, and the gates in an unhelpful sequence. Bryan’s comment is “Add support for walking tracks by pedagogy!” This was read with `bob ref show ... -c -f markdown`. It is prior input explicitly linked by the task, not another report from this swarm.

The subject is therefore **ordering records inside a group**, not changing which track `[n` opens, replacing sibling rings with depth-first traversal, or adding a review queue.

**Evidence and limits.** I independently inspected bob-cli at `01e231ad757df617145a914e08a20d40c1a95070`, bob-plugins at `7416cbfd5d0e99103fd268d84341a2add144ebc4`, audited project decisions, and live read-only vault query/album-report results. I consulted no peer report or peer chat. Public references below were checked on the research date. This is a design investigation: no product or vault edits, test-suite execution, benchmark, or interactive Obsidian acceptance run was performed. The installed CLI’s live report and the inspected source checkout are separately identified evidence; I did not establish that their binaries share an exact build SHA.

The live album has **72 records, 15 occupied section groups, and nine nested section choices**. All 72 stored walk lines report `current`; this is an unmet ordering requirement, not a broken sync. Its configuration is `walk_by: section`, `index_group_by: section`, no `index_by`, and three declared fields: `status`, `claim`, `section`. There is no existing sequence field. The `turn` group has eight records and starts with `agent_hijack`; `turn_session_clan_tribe` comes last. The five-record `gate` group starts with `a_gate_is_an_or_of_ands`. These observations corroborate the linked annotation using current data.

**Rules the design should preserve.** The governing decisions are:

- `decisions:album-tracks-are-stored-projections`: tracks are stored, read-only projections; `bob albums sync` is their single writer. Capture and record updates do not write track pages.
- `decisions:album-subtracks-nest-by-choice-parent`: choice parents define the recursive outline. Records retain flat choice keys; parent chapters place their own records before descendant sections; track `[n`/`]n` navigation remains a sibling ring.
- `decisions:tree-notes-walk-sibling-rings`: other note families have an established navigation meaning. This task gives no reason to alter it.

The existing [record-walk contract](https://github.com/bobs-org/bob-cli/blob/01e231ad757df617145a914e08a20d40c1a95070/docs/records.md#record-walk) also requires every album record to appear once, group jumps to land on occupied group heads, and damaged walk lines to be reported without overwriting authored content. Pedagogical sorting should preserve those invariants.

**Where order currently comes from.** The following are the implementation points that materially affect the recommendation. Paths are repository-relative and the source links pin the inspected revisions.

| Component | Observed behavior | Consequence |
|---|---|---|
| [Album declaration](https://github.com/bobs-org/bob-cli/blob/01e231ad757df617145a914e08a20d40c1a95070/src/native/albums/mod.rs) | `walk_by` normalizes to `Option<String>`; a mapping is currently invalid. | The parser needs a normalized policy, not a special case in rendering. |
| [Walk projection](https://github.com/bobs-org/bob-cli/blob/01e231ad757df617145a914e08a20d40c1a95070/src/native/albums/walk.rs#L208) | `project_walk_with_outline` buckets by section outline, then calls `title_order` inside every bucket and the trailing needs group. | This is the principal place to introduce the selected within-group comparator. |
| [Track membership](https://github.com/bobs-org/bob-cli/blob/01e231ad757df617145a914e08a20d40c1a95070/src/native/albums/tracks.rs#L227) | Membership receives the canonical walk order and sorts direct/inclusive members by that position. | Tracks already have a useful dependency on record ordering. Preserve it. |
| [Index grouping](https://github.com/bobs-org/bob-cli/blob/01e231ad757df617145a914e08a20d40c1a95070/src/native/albums/grouping.rs#L512) | `finish_group` sorts by title, or uses `index_by` subgroups when a group exceeds 12 records and has enough distinct values. | Changing the walk alone will not change the index; large groups can also silently defeat the intended sequence. |
| [Record update integration](https://github.com/bobs-org/bob-cli/blob/01e231ad757df617145a914e08a20d40c1a95070/src/native/records/cli.rs#L2750) | Existing record updates trigger walk repairs when effective group membership changes. | A rank edit within the same group needs an additional trigger. |
| [Album update planning](https://github.com/bobs-org/bob-cli/blob/01e231ad757df617145a914e08a20d40c1a95070/src/native/albums/update/plan.rs#L352) | Walk replan decisions compare the selected field, outline order, and title. | Sort-policy edits and relevant sort-field changes must join the dependency set. |
| [Plugin walk model](https://github.com/bobs-org/bob-plugins/blob/7416cbfd5d0e99103fd268d84341a2add144ebc4/plugins/bob-ledger-tools/src/242t-plugin-record-walk-model.js#L61) | JavaScript separately computes title ordering and checks stored neighbours against it. | A Rust-only change can leave the rail claiming “syncing” and group heads disagreeing. |
| [Edition loading](https://github.com/bobs-org/bob-cli/blob/01e231ad757df617145a914e08a20d40c1a95070/src/native/highlights_ref/note_snapshot/album.rs#L640) | Album editions use index grouping; track editions also obtain canonical walk order. | Validate album and track PDF projections separately. |

There is another subtle repair hazard in `walk.rs`: radius planning computes a new projection and independently computes the old projection to decide which canonical lines differ. Both sides must receive the same selected policy. Updating just the new path would misclassify the affected neighbours.

**Is this the right product idea?** Yes, if it stays an editorial sequencing feature. It enables walking an explanation in a useful order without distorting titles, filenames, or section membership. The existing album schema and record field editor make a small implementation feasible.

However, the phrase “order that records are defined” is ambiguous. Records are separate files; filesystem enumeration and creation time do not encode teaching order. Track bodies and `[!records]` callouts are generated. Reading those outputs back as configuration introduces a circular dependency and collides with their edit protection. The source of truth needs to be explicit.

The feature also solves only local ordering. A prerequisite in another section still depends on section/choice order, and rank 10 under a child section must not leap ahead of the parent’s own records. Keep those existing structural rules. Do not build a prerequisite graph, topological sorter, multiple competing walks, or automated pedagogy inference into this task.

One caution is scope: an editor can arrange the article’s contents immediately without waiting for this software change. The annotation is evidence that reusable walks would help, not evidence that blog writing should stop until Bob has a general-purpose sequencing system.

**Alternatives considered.**

| Approach | Advantages | Costs and judgment |
|---|---|---|
| Optional numeric field on each record | Existing typed data, validation and record editing; renames keep the value; changing one position usually edits one source record. | Numbers are less visual than moving a list row. Best first implementation. |
| Explicit per-group ordered record-link lists in the album | Easy to read an entire sequence and rearrange it in one place; closest literal interpretation of “defined order.” | Adds another identity/reference structure, stale and duplicate entries, membership mismatches, rename handling, and a shared editing hotspot. Good fallback if numeric editing proves too awkward. |
| Order of links in `sase_blog_contents` | Could reuse an existing editorial outline. | Requires a deliberately bounded source block and rules for prose links, repeats, omitted records, moves, and source dependencies. An importer could seed ranks; parsing arbitrary prose on every sync is too much coupling. |
| Reorder generated track text | Direct manipulation in the view being read. | Conflicts with the accepted ownership model and edit protection. A future UI could translate drag operations into rank changes, but must not make the projection itself authoritative. |
| Prefix titles/filenames, use creation dates, or build a generic sort language | Little new UI, or maximal flexibility. | Prefixes pollute identity/presentation; dates encode chronology; a generic language adds unrelated product surface. None is justified here. |

If an ordered-list alternative is chosen later, use a YAML sequence, not mapping-key order, to represent the explicit record sequence. YAML defines sequences as ordered and mappings as unordered. Bob intentionally has its own declaration-order contract for choices; there is no need to add another portability dependency for records. [YAML 1.2.2 representation model](https://yaml.org/spec/1.2.2/#3211-nodes).

**Proposed configuration and exact semantics.** Retain the scalar shorthand byte-for-byte for existing albums. Accept a mapping with a grouping field and one small sorting policy:

```yaml
# Proposed opt-in spelling, replacing the existing scalar walk_by:
walk_by:
  field: section
  sort:
    field: sequence

index_group_by: section

record:
  # Keep the existing noun, dated_notes, and other fields.
  fields:
    # Keep status, claim, and section unchanged; add:
    sequence:
      label: Sequence
      description: Reading position within this section; smaller numbers come first, and blank means not yet sequenced.
      values: number
      min: 0
      required: false
```

This is proposed syntax, not a currently supported command/configuration. An omitted `sort`, or `sort: title`, means the existing title/path comparator. `{field: sequence}` selects a declared, scalar numeric record field, ascending. V1 does not need configurable direction, null placement, arbitrary expressions, locale collation, per-group overrides, or arrays of sort clauses. A structural representation leaves space to extend later without committing to those features now.

The numeric field is ordinary album data, not a globally reserved property. An album can choose another name. For this first album, use `sequence` with no default; a default of zero would silently put every new capture at the front. Obsidian supports integer and decimal number properties, while its standard properties editor does not support nested properties, so the album mapping needs Source mode or Bob’s schema UI. [Obsidian properties documentation](https://obsidian.md/help/properties).

Order each direct group using this tuple:

```text
(has no valid rank, numeric rank, lowercase title, full vault-relative path)
```

Apply the first component so valid ranks precede absent/invalid ranks; compare the numeric component only when both are valid. Normalize equal numeric values, including signed zero, as ties. Use Bob’s existing finite-decimal validation, not JavaScript coercion (`Number(null)` and `Number("")` must not become valid ranks). Lists, booleans, nonfinite values, out-of-bound values, and malformed values never acquire a valid position. Keep the existing Unicode scalar title/path tiebreaker on both Rust and JavaScript sides.

Missing rank is normal: the record appears at the end of its group in title/path order. Invalid authored rank gets a diagnostic and the same trailing placement. Duplicate valid ranks are allowed and deterministic; no automatic renumbering or mandatory uniqueness constraint. A moved record retains its rank and is compared within its new section. The rank’s meaning is local to the current group; editorial review after a section move remains the author’s job.

Use 10, 20, 30 initially. Insert 15 between 10 and 20. Renumber a crowded section explicitly when convenient; no fractional-indexing service, CRDT, background normalization, or global renumber pass is needed for a 72-record collection.

Illustrative sequence, **not a claim that these ranks already exist or that all eight records have been reviewed**:

| Record in `turn` | Proposed rank | Reason |
|---|---:|---|
| `turn_session_clan_tribe` | 10 | Establish the terms. |
| `agents_are_single_turn` | 20 | Explain the basic execution unit. |
| `agent_hijack` | 30 | Introduce an operation that depends on that model. |

Completing the migration means making intentional choices for the remaining records too. Alphabetical enumeration must not be mistaken for a pedagogical seed just because it produces numbers.

**Requirement adjustments I recommend explicitly.**

1. **Replace “order defined in a track” with “authored order of records within a group.”** Records hold the ranks; generated tracks display them. This preserves the single-writer decision.
2. **Add consistency across projections.** When the index heading field equals the walk grouping field and numeric sorting is selected, its direct records must follow the same sequence, including its PDF edition. Tracks use that order within their existing chapter structure. Other indexes keep their existing behavior.
3. **Make sequence optional and new records visible.** Unranked records remain in the walk at the end of their group. No filtering by rank, status, or “placed” state is part of this task.
4. **Bound V1 to title order and one numeric field.** This meets the actual need without creating a general sorting framework or requiring drag-and-drop.
5. **Specify invalid-policy behavior.** For a malformed new mapping or nonexistent/ineligible numeric sort field, report the error and hold the album’s order-dependent generated writes. Do not silently regenerate an intentionally ordered album alphabetically. Keep legacy invalid-scalar fallback behavior compatible. Invalid individual values remain recoverable as described above.
6. **Include an actual initial editorial pass.** Adding a mapping while leaving every rank blank is plumbing completion, not completion of the first use case. Agree on and apply an initial sequence for each populated section, preferably from an independently checked contents outline if it is authoritative. This research did not inspect the full prose outline or determine all 72 ranks.

The second adjustment requires an explicit priority rule for `index_by`. On an opted-in index matching the walk group, numeric sequence should win; suppress the existing automatic `index_by` subdivisions and report an explanatory configuration finding if necessary. Otherwise a section crossing the 12-record threshold can suddenly stop matching the walk. This does not affect the observed first album, which has no `index_by`. Legacy title-order indexes retain their existing subdivision behavior.

Tracks for a different field, such as `status`, should retain their current membership/chapter rules and consume the canonical album walk rank for their direct records. Do not promise an arbitrary cross-field chapter traversal will equal the whole album walk; its own hierarchy still constrains presentation.

**Implementation shape and rollout risks.** Introduce one normalized Rust walk policy, conceptually `WalkSpec { group_field, member_order: Title | NumericField(key) }`, and pass it through the shared album walk projection. Reuse the numeric schema validator. Reuse the resulting position map for tracks and, where grouping matches, index/edition member ordering. Do not put a second rank parser in the Markdown renderer.

Extend update planning, not just reading. `bob records update` and capture updates affecting the selected rank must compute changed neighbours in the same guarded transaction as the source-record/index edit. Compare effective order inputs so an unrelated field change does not become a full walk repair. Inserting/moving one record in a ring changes the record and at most its old/new neighbours; a policy change or broad reordering may legitimately affect the whole album. Retain all preimage checks, membership checks, rollback behavior, and damaged-line protection. Record writers continue to leave track generation to `bob albums sync`.

Album schema changes require corresponding integration with `walk_by.set`, `field.remove`, and field-kind/list edits. Current [protocol parsing](https://github.com/bobs-org/bob-cli/blob/01e231ad757df617145a914e08a20d40c1a95070/src/native/albums/update/protocol.rs#L756) accepts only `field: string|null` and rejects additional keys. Preserve that operation’s legacy meaning; add an explicit sort-policy operation or an optional sort member with precisely specified preservation semantics. A schema UI grouping toggle must not silently erase a configured sort. Referenced rank fields should not be removed or made ineligible without first changing the policy. Undo must restore the exact authored scalar/mapping span, including comments.

The [schema fingerprint](https://github.com/bobs-org/bob-cli/blob/01e231ad757df617145a914e08a20d40c1a95070/src/native/albums/report.rs#L668) currently binds the grouping key. Bind the normalized sort policy too. Preserve the existing fingerprint for legacy/default-title policies; equivalent scalar and explicit-title forms should normalize identically. An in-flight schema edit must become stale when the sort policy changes.

For public JSON, keep `walk_by` as its existing effective `string|null`. Add a normalized `walk_sort` field and an advertised capability, for example `record_walk_sort_v1`. Replacing the existing JSON member with a string-or-object union would unnecessarily break header/schema clients that explicitly test for strings. Inspect report validation, cached model signatures and freshness subscriptions, not just the visible controls.

For V1, extend the existing pure JavaScript walk model to match the normalized policy using shared test vectors. This is a controlled extension of the current architecture, not a recommendation to add a CLI subprocess per navigation key. The model must use current local rank values, hide/refuse computed positions while the report/policy is unavailable or stale, and resume only when its stored-neighbour checks agree. A later move to CLI-authoritative cached projections could remove duplicated computation, but requires its own freshness design and should not block this task.

Deploy compatible CLI readers/writers and plugins on every host **before** activating the mapping in the synced vault. The inspected old CLI treats a mapping as invalid and falls back to title order; an old nightly sync could therefore undo the intended order. A new capability flag cannot make an already-installed old binary understand that warning. Follow the existing daily release train and verify the actual binaries before opt-in; do not bypass it by hand-editing package versions.

Keep the editing experience small: ordinary Record Card editing for `sequence`, a schema summary of the selected sort, and preservation of the policy in existing schema operations. Full drag reordering can come later if editing ranks is demonstrably burdensome. This feature needs no Mac Capture UI redesign; ensure any existing record capture/update path passes the new field through the normal writer contract.

**Validation that would make this reviewable.** Extend the existing shared `tests/fixtures/record_walk/vectors.json` and the plugin copy consumed by `scripts/test-ledger-tools-record-walk.cjs`. The important tests assert externally meaningful behavior across consumers:

- Scalar legacy albums and explicit title policies retain order, canonical lines, and compatible fingerprints; a second sync writes nothing.
- Numeric order really compares numbers (2 before 10), handles zero and decimals, places absent/invalid ranks last, and breaks duplicate ties identically in Rust and JavaScript.
- Nested sections keep parent-own-before-child order; every source record appears exactly once in the album walk; missing group values remain in the trailing needs group; empty groups are skipped.
- The same fixtures produce matching walk lines, group heads, rail positions, matching index order, stored chapter order, and album/track edition order. Include a 13-record group with `index_by` to exercise the threshold.
- A rank edit changes the right neighbour lines immediately; unrelated record edits do not repair the whole walk. Capture batch overlays, create, delete, rename, and section moves remain coherent.
- Policy changes are guarded and undoable; invalid mappings hold affected projections; a referenced numeric field cannot be invalidated silently; concurrent source edits abort cleanly.
- Missing capability, stale cached policy, locally edited rank, and a completed refresh transition behave honestly in the plugin. No per-key CLI work is introduced.

Before the first real migration, preview the album/record changes and projected order. For this album, the observable result should include a deliberately chosen first record for all 15 groups, consistent group jumps, and the taxonomy/basic-unit/advanced-operation sequence verified in the `turn` chapter. Re-run sync to prove idempotence. Do not rewrite `sase_blog_contents` prose as a side effect; separately reconcile any manually authored outline with the chosen sequence.

**Recommended solution.** Proceed with the task as a modest extension of record ordering: optional per-record numeric `sequence`, a backward-compatible mapping form of `walk_by`, and one explicitly specified ordering policy reused across walk lines, matching indexes, tracks, plugin navigation, and editions. Preserve generated-track ownership and existing hierarchy. Upgrade all writers before opting in, then make a real editorial sequencing pass over `sase_blog_zettel`. Revisit centralized ordered lists only if the rank-editing workflow proves too cumbersome; do not begin with generated-track parsing or a general-purpose sorting language.
