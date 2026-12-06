# Ordering records inside album walk groups (`^walking-tracks`)

*Researcher: cld · 2026-12-06 · task `sase.md#^walking-tracks`*

## Summary

**Recommendation.** Do it, but change what gets built. Records do not have a "defined"
order anywhere today, so the real design decision is **where the order is authored**.
The dict shape of `walk_by` is a minor syntax choice. I recommend:

1. A **declared Number field on each record** (for the zettel album, `seq`) holds the
   order. Hugo's `weight` and Jekyll's `sort_by` work the same way.
2. A **flat sibling selector key**, `walk_order_by: seq`, sits beside `walk_by: section`.
   This replaces the requested dict-shaped `walk_by`; the reasons are in §5.1.
3. Inside every walk group, records sort by that number. Records without a number come
   after the numbered ones, and title order breaks ties, as it does today. Tracks
   already inherit walk order, so **tracks, the `[!records]` index (when
   `index_group_by` equals `walk_by`), and PDF editions all follow with no extra
   configuration.**
4. Ship the bob-cli and bob-plugins changes in the same window. Gate them on a new
   `record_walk_order_v1` capability. Pilot on `sase_blog_zettel` only after every host
   reports that capability, which is the rollout the subtracks work used.

The work is moderate. bob-cli needs one comparator, one selector key, one
`albums update` op, one record-update radius rule, a report key, docs, and tests.
bob-plugins needs one comparator in its walk mirror, a capability gate, and shared
vectors. Nothing new is stored except the per-record numbers.

---

## 1. What the task asks

> Add support for configuring walking by the order that records are defined in a
> track/group!
> - We should allow `walk_by` to accept a dict that specifies the sorting strategy used
>   for records all within the same group.
> - The [[sase_blog_zettel]] album should be configured as our first use-case for this.

The task comes from the claims-review highlight `^h-ee8d79bbc9ee` ("the alphabetical
walk-order trap"): *`walk_by: section` sorts records alphabetically within each section,
and `sase_blog_contents.md` inherited that order (hijack before single-turn; the
taxonomy record last in its own section; gates reversed). Sequence every link in the
contents file by pedagogy, not alphabet.* Bryan's comment on it was "Add support for
walking tracks by pedagogy!"

## 2. How ordering works today (verified in code)

| Surface | Where order comes from | Code |
|---|---|---|
| Record walk lines (`]n`, stored ‹ › arms) | Group order = declared choices (outline pre-order when nested); **inside a group, `title_order`** (lowercase title, then path). With no `walk_by`, one flat title ring. | `src/native/albums/walk.rs` `project_walk_with_outline` (title sorts at ~L228/L234), `title_ring` |
| Album Track pages (chapters) | Members sorted by their **position in the album walk**, falling back to title order | `src/native/albums/tracks.rs:223` `project_track_membership`; `tracks_sync.rs:312` passes `album_walk_order` |
| `[!records]` index | Each group goes through `finish_group`: title order, or `index_by` subgroups when a group has more than 12 members. Docs promise that when `index_group_by` names the walk field, "the index order is exactly the `]n` walk order". | `src/native/albums/grouping.rs:515` |
| PDF editions | Member order follows the index callout (`edition_order`); track memberships use `album_walk_order` | `src/native/highlights_ref/note_snapshot/album.rs:872,915` |
| Obsidian rail ("N of M", group position, `]N` heads) | **A JS copy of the walk order** in bob-plugins: title sort, then bucket by choice. The copy and bob are checked against the same vectors file (`tests/fixtures/record_walk/vectors.json`). | `plugins/bob-ledger-tools/src/242t-plugin-record-walk-model.js` `recordWalkGroupProjection` |
| Record update radius | A walk is replanned only when the record's effective `walk_by` group changes | `src/native/records/cli.rs:2825` `walk_membership_changed` |
| `walk_by` parsing | `frontmatter_selector` accepts **only a string**. Any mapping parses as `Invalid`, which raises the `album_walk_by_invalid` finding and falls back to the flat title ring. | `src/native/albums/mod.rs:1109`, `:1141` |
| Report contract | `walk_by` is a string or `null`. The plugin checks `typeof entry.walk_by === "string"`. | `241u-plugin-album-header-model.js:260`, `242t-…:62` |
| Plugin auto-sync | Any frontmatter change on a record member schedules a sync (3 s debounce). Album-note changes trigger a sync only for a fixed key list, which leaves out `walk_by` and `index_group_by`. | `241l-plugin-album-data.js:523-668` |

**Key consequence:** a walk-level order already flows into tracks and PDF editions. No
separate "track order" needs configuring, so the task's "track/group" wording collapses
to *order within a walk group*.

## 3. Evidence from the vault: the harm is real

- The **🏁 Conclusion** track (`sase_blog_zettel/tracks/section/close.md`) currently
  reads *Optimal Experience → **Out of Tokens (the CTA)** → SWEs Only Build Factories
  Now → Tree Shaker*. The review asks for *swes_only_build_factories_now →
  tree_shaker_not_a_jelly_maker → out_of_tokens*. Alphabetical order puts the call to
  action second.
- In 🔁 Turn, alphabetical order starts with `agent_hijack` and ends with the taxonomy
  record `turn_session_clan_tribe`, which is backwards for teaching.
- **Creation order would not help.** 32 of the 72 zettels were created on 2026-12-03 and
  2026-12-04, in bulk. Sorting by `created` is not a stand-in for teaching order.
- `sase_blog_contents.md` still lists its `→` links alphabetically. It copied the
  album's order.

## 4. Is this a good idea?

**Yes, and it matters more than "walking" suggests.** Track pages are stored chapters
and PDF editions are reader-facing. Any album with a narrative (a blog post, a course, a
recipe sequence, a reading list) is wrong in alphabetical order. The feature is general;
the zettel album is just the first case.

My critique of the plan as written:

1. **The underspecified part is "defined".** Records are separate files, and nothing
   declares their order. The task doesn't say where a person would author that order.
   That choice decides how complex the feature is and how well it holds up, so §6
   evaluates it directly.
2. **Tracks cannot be the authoring surface.** "Defined in a track" would mean making
   track pages writable. That contradicts `decisions:album-tracks-are-stored-projections`
   (one writer; it reopens only when write-back editing is wanted).
3. **The order must be shared, not walk-only.**
   `decisions:album-subtracks-nest-by-choice-parent` records that the outline gives "a
   single structure to … record ordering, track paths, nested chapter pages, indexes,
   and PDF editions." A within-group order should keep that property: the walk, the
   tracks, the index when `index_group_by` equals `walk_by`, and editions should all
   agree.
4. **The dict shape adds cost for no gain.** See §5.1.
5. **There are now two orders to maintain.** `sase_blog_contents.md` (owned prose) will
   keep its own order. That's acceptable only if one order is designated canonical. I
   recommend the album's order while the post is in triage and dictation. Treat the
   spine's `→` link lists as scaffolding that prose replaces. An agent can regenerate
   them from the walk once, rather than sequencing both by hand.
6. **For this album the payoff has a time limit.** Once zettels are `placed`, Bryan edits
   the article, not the zettel. Order matters most during triage and dictation, which is
   now. That argues for a small v1, not a reorder UI.

## 5. Requirement adjustments (deliberate deviations)

### 5.1 ⚠️ Changed: use a flat `walk_order_by` key instead of a dict-shaped `walk_by`

Requested:

```yaml
walk_by:
  field: section
  order_by: seq
```

Recommended:

```yaml
walk_by: section
walk_order_by: seq
index_group_by: section
```

Why:

- **It matches the existing convention.** Every album selector is a flat top-level field
  key: `walk_by`, `index_by`, `index_group_by`, `index_facets`. bob already has a
  parser and finding machinery for exactly this shape (`FrontmatterSelector` and
  `effective_selector`), so `walk_order_by` reuses it as is.
- **Older hosts fail more gently.** An older bob reads a mapping-valued `walk_by` as
  `Invalid`. It reports a finding and **flattens the whole walk** to title order,
  rewriting up to all 72 walk lines, and a newer host then flips them back. An unknown
  sibling key is simply ignored: the grouped walk survives, only order within groups
  regresses, and no false finding appears. The rollout gate (§8) still applies, but
  the failure mode is smaller.
- **The JSON contract stays stable.** The report's `walk_by` stays a string, so the
  plugin header, walk model, and Schema Card keep working unchanged. Add
  `walk_order_by` as a new additive key.
- **Existing edits keep working.** The Schema Card's `w` key sends
  `walk_by.set {field|null}`, and the YAML-span rewrite in `update/spans.rs` replaces
  the `walk_by` entry. With a dict, toggling or unsetting the grouping would silently
  drop the order setting. With a sibling key, the two settings are edited
  independently.
- **It also works without grouping.** `walk_order_by` without `walk_by` orders the
  flat ring, with no special case.

If Bryan prefers the dict for its look, it can work: keep the report's `walk_by` a
string, teach `walk_by.set` to keep `order_by`, and accept the louder failure on older
hosts. I wouldn't spend complexity on it.

### 5.2 ⚠️ Narrowed: the "sorting strategy" is a declared Number field

- **v1 value:** a declared, single-value **Number** field (`FieldKind::Number` exists,
  stored as f64). Sort ascending; records with no value or an invalid one come last;
  ties fall back to `title_order`. Jekyll's `sort_by` treats documents missing the key
  the same way.
- **Room to grow:** `created` and `title` are reserved identity field names
  (`IDENTITY_FIELD_NAMES`), so the key can later accept `walk_order_by: created` or
  `title` as built-in strategies without colliding with a field. Date fields, or
  choice-declared order such as "anchors before folds", are single-comparator
  additions. Leave them out until an album needs them.
- **Not in v1:** an explicit ordered list in the album, ordering taken from a structure
  note, and descending order (§6).

### 5.3 ⚠️ Made explicit: scope across surfaces

The comparator applies to:

- the walk, both grouped and flat;
- tracks, automatically, because they sort by walk position;
- the `[!records]` index **only when `index_group_by` is the walk field**, which keeps
  the documented "index order is exactly the `]n` walk order" rule (inside `index_by`
  subgroups, the subgroup order still wins);
- PDF editions, through the surfaces above.

Index groups on other fields keep title order.

### 5.4 ➕ Added: the plugin is in scope

Without plugin changes, the stored `‹ ›` arms (bob's order) and the rail's "N of M",
group position, and `]N` heads (the JS copy) disagree. The plugin copy needs the same
comparator, the shared vectors need an ordered case, and the plugin should mark grouping
unavailable when the album sets `walk_order_by` but the report lacks
`record_walk_order_v1`. The existing `RECORD_WALK_GROUP_CAPABILITY` gate works the same
way.

### 5.5 ➕ Added: the pilot includes the zettel order itself

The capability isn't the deliverable; a correctly sequenced album is. The pilot should
propose a per-section order (an agent can draft it from the claims review) for Bryan to
approve, then write the numbers.

### 5.6 ➖ Deferred: reorder UI and batch renumbering

No `bob records reorder` command and no Track Card move-up/down in v1. Groups hold 1 to
10 records. Gaps of 10 make inserts a one-field edit, and partial ranking already helps,
because ranking only a section's lead record moves it to the front. Revisit when gaps
run out or large reshuffles become painful.

## 6. Where should the order live? (the real decision)

| Option | How you reorder | Robustness | Sync freshness | Fit | Verdict |
|---|---|---|---|---|---|
| **A. Number field on each record** (`seq`; like Hugo `weight` or Jekyll `sort_by`) | Edit one property: Record Card `=`, Obsidian Properties, `bob records update --set seq=25` | High. Order travels with the record across renames and section moves; it never refers to another file | Already covered: any record frontmatter change auto-syncs | Records stay the source of truth for facts about themselves; Number kind exists; churn stays ≤5 walk lines per move | **Recommend** |
| **B. Explicit list in album frontmatter** (Jekyll collection `order:`, Longform `scenes:`) | Move one line | Medium. Stem lists break on rename and go stale on delete, so bob would need list maintenance and findings | The plugin's album fingerprint must add the key | Puts record data inside the schema; the album YAML is already long and edited through guarded ops | Plausible v2 if Bryan wants a single reorder surface. Even then, a Track Card UI that writes A's numbers is better |
| **C. Order of first link in a structure note** (e.g. `sase_blog_contents`) | Move `→` lines in prose (best ergonomics) | Low. Prose changes; links disappear as zettels become `placed`, so the order silently decays | **None today.** The plugin never watches prose notes, so walk lines and tracks stay stale until nightly sync | Every walk planner (sync, `records new` radius, update radius, show) gains a cross-note input, and track staleness gains another dependency | Reject for v1. It's the most appealing on paper and the most fragile in this codebase |
| **D. Authorable track pages** | Reorder sections in the track | n/a | n/a | Violates `decisions:album-tracks-are-stored-projections` | Reject |
| **E. `created` order** | Not reorderable | High | n/a | Data shows bulk creation (§3) | Reject for this use; could be a later reserved strategy |

Option A has two real costs:

- **Renumbering.** Use gaps of 10 and decimals as an escape hatch (f64). Groups are
  small.
- **Reordering touches several records.** Each touch is one guarded update. Seeding the
  pilot (about 50 records in sections where alphabetical order is wrong) produces that
  many scoped vault commits. That's acceptable; if it isn't, it's the signal to build the
  deferred batch command.

## 7. Recommended design

### 7.1 Vault shape (pilot)

```yaml
# sase_blog_zettel.md (excerpt)
record:
  fields:
    seq:
      values: number          # docs/records.md: `values: number`; finite int or decimal
      min: 0
      description: Reading position within its section; lower reads first; number in steps of 10.
walk_by: section
walk_order_by: seq
index_group_by: section
```

```yaml
# sase_blog_zettel/out_of_tokens.md
section: close
seq: 30
```

The field gets a description because `decisions:album-fields-carry-descriptions`
requires one on every new field. "Numbers need a unit" is satisfied by "position, steps
of 10". Use `bob albums update` `field.add` so the description is enforced.

### 7.2 Semantics

```
within-group order  = (ranked before unranked)
                    → seq ascending (f64::total_cmp; non-finite = unranked)
                    → title_order (lowercase title → vault path)
group order         = unchanged (declared / outline pre-order, ⚠️ Needs <field> last)
```

- Numbers only matter within a group; per-section numbering (10, 20, 30, …) is the
  recommended convention.
- An invalid `seq` value is already a `bob records check` finding; the walk treats it as
  unranked and never damages a walk line.
- The churn contract holds. Moving a record within its group removes it from one slot and
  inserts it into another (two neighbours each) plus itself, so at most 5 lines, the
  same as a cross-group move today.

### 7.3 bob-cli touchpoints

1. **Declaration** (`albums/mod.rs`): parse `walk_order_by` with `frontmatter_selector`
   and validate with a variant of `effective_selector`. Findings:
   `album_walk_order_by_invalid`, `album_walk_order_by_unknown`, and
   `album_walk_order_by_not_number` (warnings that fall back to title order, the same as
   `walk_by`). Store it as `walk_order_by: Option<String>` beside `walk_by`.
2. **Comparator** (`albums/grouping.rs`): add `member_order(order_field) -> impl Fn` and
   keep `title_order` as the tiebreak. Read the value from `GroupingRecord.fields`,
   whose Scalar text parses to f64.
3. **Walk** (`albums/walk.rs`): `project_walk_with_outline` and `title_ring` use the
   comparator. `album_walk_projection` passes the declaration's order field. Tracks need
   no change.
4. **Index** (`grouping.rs` `finish_group` and `index_headings`): use the comparator
   when the heading field equals the walk field; otherwise keep title order.
5. **Record update radius** (`records/cli.rs` `walk_membership_changed`): also return
   true when the order field's parsed value changes. Capture and `records new` radius
   planning already compare canonical lines, but test it.
6. **Album fingerprint**: include `walk_order_by` only when it is set, the same as
   `walk_by`, so albums without it keep their exact fingerprint.
7. **`bob albums update`**: add a `walk_order_by.set {field|null}` op with an inverse,
   mirroring `walk_by.set` in `update/ops.rs`, `spans.rs`, and `protocol.rs`. Guard
   `field.remove` and kind changes on the selected order field, the same as the walk
   field ("cannot be removed until unset").
8. **Report and JSON** (`albums/report.rs`, `records/show.rs`): add `walk_order_by` (a
   key or `null`) per album, `walk.order_by`, and the capability
   `record_walk_order_v1`. Leave `walk_by` unchanged. All changes are additive, so no
   `!` (`decisions:bob-cli-releases-ride-a-daily-train`; never edit `Cargo.toml` or
   `CHANGELOG.md`).
9. **Tests**:
   - Extend `tests/fixtures/record_walk/vectors.json` with an `ordered` case (ranked,
     unranked, tie, invalid, nested outline).
   - Extend the proptests so the ring is still a cycle, groups stay contiguous, and a
     moved number changes at most 5 lines.
   - Check that track member order equals walk order.
   - Check that the index equals the walk when `index_group_by` equals `walk_by`.
   - Check the op round-trip and its inverse.
   - Check a live-vault `bob albums sync -d` shows zero diff while no album sets the key.
10. **Docs**: in `docs/records.md`, update the "Record walk" order bullet, the JSON
    section, and the op table. Also update `docs/reference/vault-format.md` and the CLI
    reference. Use `/sase_memory_write` to update the `glossary:record-note` walk
    sentence and to propose a new decision record ("Album walks order records by a
    declared number field"), citing this report.

Read the `cli_rules` reference memory (via `/sase_memory_read`) before adding the op.

### 7.4 bob-plugins touchpoints

1. `242t-plugin-record-walk-model.js`: make `recordWalkGroupProjection` (and the flat
   path) sort by the order field read from member frontmatter, then by title. Read
   `walk_order_by` from the album report.
2. Gate on capability: if the album frontmatter has `walk_order_by` and the report lacks
   `record_walk_order_v1`, mark the order unavailable, as the existing group gate does,
   rather than painting wrong positions.
3. Copy the new vectors into `plugins/bob-ledger-tools/scripts/fixtures/record_walk/` and
   extend `test-ledger-tools-record-walk*.cjs`.
4. Album fingerprint: add `walk_order_by` to `albumFrontmatterFingerprint` and
   `albumFingerprintNeedsSync` so hand edits of the album key auto-sync. Record `seq`
   edits already sync.
5. Optional, later: show `walk_order_by` read-only in the Schema Card; add an `o` toggle
   and a Track Card reorder once the deferred UI is wanted.

Deploy with `bob plugins sync` after the change lands. Mac Capture needs no change.

## 8. Rollout and pilot (reusing the subtracks recipe)

1. Land the bob-cli phase while **no album sets `walk_order_by`**. Prove a live-vault
   `bob albums sync -d` on `~/bob` reports zero changes.
2. Land the bob-plugins phase and run `bob plugins sync`.
3. **Check hosts.** Read the `tailnet` reference memory. On apollo, athena, and the Mac,
   `bob albums list -f json` must list `record_walk_order_v1`, and the plugins must be
   deployed. If any host lags, hand a polling wait to `/sase_monitor` and don't touch
   the vault.
4. **Schema.** Send one `bob albums update sase_blog_zettel` envelope with `field.add seq`
   (including the description) and `walk_order_by.set seq`. Run a dry run first.
5. **Order proposal.** An agent drafts a per-section sequence and puts it to Bryan as a
   gate, then writes `seq` with `bob records update`. Starting points from the review:
   - 🏁 `swes_only_build_factories_now` 10 → `tree_shaker_not_a_jelly_maker` 20 →
     `out_of_tokens` 30. `optimal_experience_…` moves to design principles anyway.
   - 🔁 `turn_session_clan_tribe` 10 → `agents_are_single_turn` 20 → … →
     `agent_hijack` late.
   - 🚦 order the gate records foundational-first, to undo "gates reversed".
   Sections where alphabetical order is already right can stay unranked.
6. **Verify.** `bob albums sync` must leave a byte-identical second run, and the track
   chapters (e.g. `tracks/section/close.md`) must read in the new order. Optionally,
   have an agent regenerate the `→` link lists in `sase_blog_contents.md` from the walk
   once, with Bryan's approval, because it's owned prose.

## 9. Risks and open questions

- **Version skew** is the main operational risk. The capability gate and the "every host
  first" rule handle it, and the flat key keeps the blast radius smaller (§5.1).
- **Two orders** (album and spine) can drift. Mitigate by naming the album canonical
  during triage (§4.5).
- **The `index_by` interaction**: a group with more than 12 members uses subgroups, which
  override member order. That already conflicts with the "index equals walk" promise
  today and doesn't affect this album (no `index_by`), but document it.
- **Open question for Bryan:** is `seq` the right field name? `order` and `rank` work
  too; none are reserved. And should unranked records come *before* ranked ones
  instead? I recommend after, matching Jekyll and making "new captures land at the end".

## 10. Side findings (not verified as bugs)

- The plugin's album-note sync fingerprint (`241l-plugin-album-data.js:523-648`) leaves
  out `walk_by` and `index_group_by`. A hand edit of either key in the album YAML may not
  schedule an auto-sync; edits through the Schema Card op run their own apply. Worth a
  quick check when touching that function for §7.4.4. I didn't file a bead, to avoid
  duplicates across the swarm.

## 11. Recommended solution

Build **per-record ordinal ordering** selected by a **flat `walk_order_by: <number
field>` key**. Inside each walk group (or the flat ring), sort by the number, put
unranked records last, and break ties with today's title/path order. Apply the same
comparator to the index when `index_group_by` equals `walk_by`; tracks and PDF editions
inherit it automatically. Ship bob-cli (selector, comparator, radius rule, the
`walk_order_by.set` op, `record_walk_order_v1` in the report, docs and tests) together
with the bob-plugins copy, capability gate, and shared vectors. Pilot on
`sase_blog_zettel` only after every host reports the capability: add a described `seq`
Number field, set `walk_order_by: seq`, and write an order Bryan approves, starting with
🏁 Conclusion, 🔁 Turn, and 🚦 Gates. Defer explicit order lists, structure-note
ordering, `created` order, and reorder UI until a real album needs them.

Governing decisions: `decisions:album-subtracks-nest-by-choice-parent`,
`decisions:album-tracks-are-stored-projections`,
`decisions:album-fields-carry-descriptions`,
`decisions:bob-cli-releases-ride-a-daily-train`,
`decisions:prose-notes-are-owned-prose` (this is why the spine is not used as an order
source and why bob doesn't rewrite it).

## Sources

- Vault: `~/bob/sase.md#^walking-tracks`;
  `~/bob/ref/chat/sase_blog_zettel_claims_review.md#^h-ee8d79bbc9ee`;
  `~/bob/sase_blog_zettel.md`; `~/bob/sase_blog_zettel/tracks/section/close.md`;
  `~/bob/sase_blog_contents.md`.
- bob-cli: `docs/records.md` ("Record walk"); the source files cited in §2.
- bob-plugins: `plugins/bob-ledger-tools/src/242t-plugin-record-walk-model.js`,
  `241l-plugin-album-data.js`, `241m-plugin-album-data-service.js`,
  `241yg-plugin-album-schema-walk-by.js`, `docs/albums.md`.
- Plan artifact: `plan:202612/album_subtracks.md` (rollout and pilot recipe).
- Prior art:
  [Jekyll collections — `sort_by` and manual `order`](https://jekyllrb.com/docs/collections/);
  [Hugo front matter `weight`](https://www.gohugo.io/content/front-matter);
  [Hugo `ByWeight`](https://gohugo.io/methods/pages/byweight/);
  [Longform plugin (scene order in index `scenes:` array)](https://community.obsidian.md/plugins/longform);
  [Longform multiple-scene projects doc](https://raw.githubusercontent.com/kevboh/longform/main/docs/MULTIPLE_SCENE_PROJECTS.md).
