# Walking tracks: configuring within-group record order (`^walking-tracks`)

- Researcher: `mus` (independent swarm member; did not consult peer `__cdx` / `__cld` / `__grk` / `__gem` reports)
- Date: 2026-12-06 (UTC)
- Question: how should `^walking-tracks` in `~/bob/sase.md` be implemented? Is it a good idea? What adjustments are justified? What is the recommended solution?
- Task text under review:
  - `Add support for configuring walking by the order that records are defined in a track/group!`
  - `We should allow walk_by to accept a dict that specifies the sorting strategy used for records all within the same group.`
  - `The [[sase_blog_zettel]] album should be configured as our first use-case for this.`
- Inspiration link on the task: `[[ref/chat/sase_blog_zettel_claims_review#^h-ee8d79bbc9ee]]` (note: that anchor is the `highlights:end` marker; the substantive trap is `^h-885b5f248b23`, quoted below).

## TL;DR / recommended solution

Yes, build it — but not as an underspecified `walk_by`-becomes-a-dict change, and not as "track order drives the walk" (which is circular today).

Recommended shape:

1. Keep `walk_by: <field>` working byte-for-byte as today (string shorthand, default within-group order `title`).
2. Add an additive, optional dict form with exactly two keys:

```yaml
walk_by:
  field: section
  within: title
```

`within` names the within-group sorting strategy. Ship only `title` (current behavior, the default) plus one new strategy in v1: `manual` with an explicit per-group order map. Do not ship `track`, `contents`, `created`, or `contents-file` strategies in v1.

Concretely, v1 supports:

```yaml
walk_by:
  field: section
  within: manual
walk_order:
  turn:
    - turn_session_clan_tribe
    - agents_are_single_turn
    - agent_hijack
    - finalizers
    # ... unlisted members fall back to title order, appended after listed ones
```

Alternatively, if the team prefers to keep `walk_by` a pure scalar (smaller parser diff), use a sibling key `walk_within` / `walk_order` instead of a dict. The semantics below are identical either way; the dict-vs-sibling choice is a migration/compat tradeoff, not a semantic one. I recommend the dict because the task explicitly asks for it and because it keeps field selection and within-group strategy in one place, but I call out the sibling-key alternative as equally valid and cheaper to parse (see §8, adjustment A3).

3. First use-case is `sase_blog_zettel` (`~/bob/sase_blog_zettel.md`, currently `walk_by: section`, `index_group_by: section`), but scope the manual order to the groups where pedagogy actually matters today (`what` subtracks, `turn`, `gate`, and the top-level spine groups), and leave seed-heavy groups on `title` until anchor/fold triage settles. Do not attempt to sequence all 72 seeds pedagogically in one pass.
4. Define that the walk is the canonical order: record walk lines, `bob records show` group membership, `bob albums list` walk `order`/`groups`, track chapter member order (`src/native/albums/tracks.rs` follows `walk_order`), and the `[!records]` index when `index_group_by == walk_by.field` all follow the same within-group order. This is already true for `title`; preserve the invariant for `manual` rather than forking a walk-only order.
5. Gate the work as a contract change: fingerprint covers the normalized `within` + `walk_order` semantics, `walk_by.set` accepts the new shape additively, JSON gains effective `walk_within`/`walk_order` fields without removing `walk_by`, capabilities gain a new token (e.g. `record_walk_within_v1`), `just docs-gen` + `just docs-check` pass, and the change lands through the daily release train with a `!` marker per `decisions:bob-cli-releases-ride-a-daily-train`. No `Cargo.toml` / `CHANGELOG.md` edits by the agent.

Why not the alternatives: a bare "follow the track file" rule is circular (tracks are derived from the walk today); a "follow `sase_blog_contents.md`" rule couples a Bob-owned album to an authored prose note that lists only a subset (anchors, not all 72 seeds/folds) and would violate `decisions:album-tracks-are-stored-projections` single-writer rule; a per-record `seq` field distributes 72 edits and pollutes the record schema for a presentation concern; doing nothing leaves the exact alphabetical trap the claims review identified (`^h-885b5f248b23`) in place for the flagship album.

## 1. What the task is really asking

### 1.1 The two sub-bullets

The `^walking-tracks` task in `~/bob/sase.md` (lines ~104–107) has two requirements:

- R1: `walk_by` accepts a dict specifying the sorting strategy for records within the same group.
- R2: `sase_blog_zettel` becomes the first configured consumer.

The title adds a third, vaguer phrase: "configuring walking by the order that records are defined in a track/group". "Defined in a track/group" is ambiguous. It could mean any of:

- (a) the order records appear in the generated track chapter file (`<album>/tracks/<field>/…/<key>.md`);
- (b) the order choices are declared in the album schema (already the group order, not the within-group order);
- (c) an explicit per-group member list authored somewhere (album frontmatter, track file, or contents file);
- (d) the link order in `sase_blog_contents.md`.

Only (c) is implementable without a cycle or a cross-file ownership violation, as §5 explains. The plan should be tightened to say (c) explicitly. That is adjustment A1 below.

### 1.2 The motivating defect (real, confirmed)

`~/bob/ref/chat/sase_blog_zettel_claims_review.md` `^h-885b5f248b23` (gem):

> walk_by: section sorts records alphabetically within each section, and sase_blog_contents.md inherited that order (hijack before single-turn; the taxonomy record last in its own section; gates reversed). Sequence every link in the contents file by pedagogy, not alphabet.

Verified against the current vault:

- `~/bob/sase_blog_zettel.md` sets `walk_by: section` and `index_group_by: section`. Its `section` field has top-level choices (`intro`, `what`, `how_i_use_sase`, `not_ready`, `future`, `close`, …) with nine children parented under `what` (`macros`, `the_agent_cli`, `memory`, `turn`, `gate`, `plan`, `project`, `automation`, `tui`).
- Within-group order today is `title_order` in `src/native/albums/grouping.rs:646-654`: lowercase title, tie-broken by path. Group order is outline pre-order (declared order for flat fields); see `bucket_choice_members_in_outline_order` (`grouping.rs:413+`) and `project_walk_with_outline` (`src/native/albums/walk.rs:208-315`), which sorts each bucket's members by `title_order`.
- `~/bob/sase_blog_contents.md` (a `type: [[prose]]` note, manually authored, not generated) currently mirrors alphabetical order in the cited spots: `Agent Hijack` before `Agents Are Single-Turn` before `Finalizers` … with `Turn, Session, Clan, Tribe` (the taxonomy record) last in `### 1.4`; `### 1.5 Gates` lists only two of the five gate records (anchors, not folds); `### 1.7 Agent Workbench` lists `Every Command Is a Record` fifth although a pedagogical spine would likely introduce it earlier. The full 72-record `## Records` index in `sase_blog_zettel.md` shows the same alphabetical within-group pattern (e.g. `Breadth and Depth`, `Mayor vs Cockpit`, … `Why a TUI?` under `🧱 What is SASE?`).
- Track membership follows the walk: `project_track_membership` in `src/native/albums/tracks.rs:212-307` builds a `position` map from `walk_order` (the `walk::project_walk` slot order) and sorts members by it, falling back to `title_order`. So changing the walk changes track chapters too — a desirable invariant to preserve, not fork.

So the defect is real and the task points at the right layer (the walk), but the task's proposed mechanism ("dict", "track/group order") needs pinning down.

## 2. Current architecture (what exists today)

### 2.1 `walk_by` is a string field selector

- Declaration: `AlbumDeclaration.walk_by: Option<String>` plus `walk_by_authored: bool` (`src/native/albums/mod.rs:105-124`).
- Parsing: `frontmatter_selector(&frontmatter, "walk_by")` (`mod.rs:216-219`) decodes only the `walk_by:` span; `valid_name()` accepts only a non-empty single-line string (`mod.rs:1078-1149`). Any mapping/blank/multiline value is `FrontmatterSelector::Invalid` and warns `album_walk_by_invalid` (`mod.rs:335-342`). Effective selection requires a declared single-value (`list: false`) `Choices` field, else `None` plus `album_walk_by_not_choices` / `album_walk_field_unknown`-family findings via `effective_selector` (`mod.rs:416-422` and following).
- Semantics: `walk_field()` (`src/native/albums/walk.rs:182-195`) returns the field or `None` (flat title ring). `project_walk_with_outline` buckets records by choice in outline pre-order, sorts within each bucket by `title_order`, appends a trailing needs group (`needs_group_label`), and emits `WalkSlot`s with `prev`/`next` ring links plus per-slot `WalkSlotGroup` (`field`, `value`, `label`, `index`/`count`, `position`/`size`, `prev_group`/`next_group`) (`walk.rs:208-315`). `album_walk_projection` is documented as the canonical member order that "track membership and album walk pages use" (`walk.rs:317+`).
- Fingerprint: the schema fingerprint hashes the effective `walk_by` key among other semantic content; an unset `walk_by` retains the original fingerprint (`docs/records.md:526-531`).
- Reports: `bob albums list -f json` emits `walk_by` plus a `walk` object (`state`, `total`, `order: [stem…]`, `groups`, `counts`) and capabilities including `record_walk_v1`, `record_walk_groups_v1`, `album_tracks_v1`, `album_subtracks_v1` (`docs/records.md:502-517`; `src/native/albums/report.rs:306-307`; `src/native/albums/sync.rs:208-209`).
- Update protocol: `bob albums update` envelope op `walk_by.set` carries `field: string|null` (`src/native/albums/update/protocol.rs:120-128,188,535,756-770`; `ops.rs:290-303,573-617`; `run.rs:417-419`; `spans.rs:156,1430,1570,2141+`). Docs: `docs/records.md:621-627,650` and CLI help in `src/native/albums/cli.rs:216`.

### 2.2 `index_group_by` is the sibling selector

`index_group_by` names the `[!records]` index heading field with the same eligibility test as `walk_by` (`docs/records.md:84-106`). Flat fields keep declared choice order; outlined fields use pre-order; missing/malformed values fall to the trailing `⚠️ Needs <field>` group. Crucially: "With `walk_by` naming the same field, the index order is exactly the `]n` walk order" (`docs/records.md:105-106`). Any within-group strategy change must decide whether the index follows it when the fields coincide (recommendation: yes, preserve the invariant).

### 2.3 Tracks are stored projections with one writer

Per `decisions:album-tracks-are-stored-projections` and `decisions:album-subtracks-nest-by-choice-parent`:

- `bob albums sync` is the one writer of track pages (`<album>/tracks/<field>/<ancestors…>/<key>.md`) and of record walk lines / `[!records]` indexes / owner catalogs. Capture and `bob records` never write tracks.
- Choice `parent` defines one recursive outline shared by tracks, record order, indexes, and PDF editions. Parent tracks render full chapters: own records first, then each subtrack as a `↓ <Field>` section one heading deeper (`docs/reference/cli/albums.md:172-175`; `src/native/albums/track_render.rs:70,268,378`).
- `[n` / `]n` walk sibling rings under one parent; `↑` climbs; `[N` / `]N` jump between group heads (glossary `Link Walk`; `Record Note` strand: "the walk follows the album's title order, or with `walk_by` set, the field's choice groups in outline pre-order").
- Tree-note walks (areas/projects/notebooks/prose) are derived sibling rings that tour parents in outline order and write nothing (`decisions:tree-notes-walk-sibling-rings`). Record walks differ: they store a Bob-owned walk line per record (position rendered live, never stored as progress; see `Record Note` strand), but the order itself is still derived from declaration + records, not hand-edited per record.

Implication: any new within-group order source must remain an input to `bob albums sync`, not a hand-edit to generated pages, or it violates the single-writer rule.

### 2.4 `sase_blog_zettel` today

- Album note `~/bob/sase_blog_zettel.md`: `walk_by: section`, `index_group_by: section`, `record.noun: zettel`, `dated_notes: true`, fields `status` (seed/anchor/fold/placed/later/cut), `claim`, `section` (required, outlined under `what`). 72 records, currently all `🌱 Seed` per the index tally.
- Spine note `~/bob/sase_blog_contents.md`: prose note with `→ [[sase_blog_zettel/…]]` links grouped under `## 1. What is SASE?` / `### 1.1 …` headings. Manually authored; not generated; currently lists a subset in at least one section (gates: 2 of 5) and alphabetical order elsewhere.
- Triage state: anchor/fold triage is still in flight (see `202612/sase_blog_zettel_anchor_fold_triage/` prior research — listed by filename only, not opened — and `sase_blog.md` tasks). Most records are still seeds. Pedagogical order for seeds is inherently unstable: triage will reassign anchors vs folds vs later/cut, and folds read inside a host anchor's beat rather than as independent walk steps.

## 3. Critique: is this a good idea?

### 3.1 Yes — the defect is real and the walk is the right layer

Alphabetical within-group order is a fine default for reference albums (e.g. `eat.md` with `walk_by: category`), but it is the wrong narrative order for a book-like album whose track chapters must read as chapters. The claims review is right that pedagogy, not alphabet, should sequence the zettel spine, and since tracks derive from the walk, fixing the walk fixes tracks, walk lines, `[n`/`]n`, and the index in one move. A one-album manual hack (reordering only `sase_blog_contents.md`) would leave track chapters, walk lines, and the index alphabetical — the trap would persist everywhere except one prose file. So a generic within-group strategy mechanism is justified, not gold-plating, provided it stays narrow.

### 3.2 But the plan as written has five gaps

1. **Vague dict contract.** "A dict that specifies the sorting strategy" names neither keys nor values nor defaults nor fallbacks. Is it `{field, within}`? `{field, order}`? `{field, strategy, order}`? What happens to the string form, the fingerprint, `walk_by.set`, JSON, capabilities, and older bobs that still parse `walk_by` as a string? Without answers, two swarm members could implement incompatible shapes. The plan must pick one shape and its compat story (adjustments A2–A4).
2. **"Track/group order" is circular or cross-owned.** If "the order records are defined in a track" means the generated track file's order, that order is derived from the walk today (`tracks.rs` position map), so "walk follows track follows walk" is a cycle. Breaking it requires a new manual order input anyway. If it means `sase_blog_contents.md` link order, that file is authored prose listing a subset (anchors), not the full 72-record ring including folds/seeds/needs; deriving the walk from it inverts ownership (prose note becomes album config) and breaks the single-writer rule. The plan should say explicitly: the manual order lives in the album note (or the update envelope), and tracks/contents follow the walk, not the reverse (adjustment A1).
3. **Walk ≠ spine.** The walk visits every record in a group (including seeds, folds, needs); the spine (`sase_blog_contents.md`) sequences placed anchors for the v1 draft. Folds share their host's `section` but narratively belong inside the host's beat. A within-group walk order cannot express "fold reads inside host" — nor should it. Conflating the two will produce a walk that is neither a good ring nor a good book. The plan should scope v1 to sequencing walk/track/index order and leave spine composition (anchor selection, fold embedding, close sequences like `swes_only_build_factories_now → tree_shaker_not_a_jelly_maker → out_of_tokens`) to the prose note (adjustment A5).
4. **Premature for 72 seeds.** Sequencing all groups pedagogically before anchor/fold triage settles guarantees rework: every `seed → anchor/fold/placed/later/cut` transition potentially reorders its group. The plan should sequence incrementally (adjustment A6).
5. **Missing governed-domain obligations.** Walk/review, tracks, capture-adjacent JSON, and releases are all governed. The plan cites no decisions, names no `!` contract break, no fingerprint/capability/docs/test story, and no plugin impact (`bob-navigation-hotkeys`, Track Card, walker footer, card rail all consume the same order via `bob walks` / walk lines / `records show`). Per `decisions:decision-rules-are-read-at-planning-time`, researchers consult the roster before recommending (done here), and planners must cite governing records. The final plan must cite `decisions:album-tracks-are-stored-projections`, `decisions:album-subtracks-nest-by-choice-parent`, `decisions:tree-notes-walk-sibling-rings` (contrast), `decisions:bob-cli-releases-ride-a-daily-train`, plus `cli_rules.md` and `docs.md` obligations (adjustment A7).

### 3.3 Would I take a different approach?

I would not replace the dict idea. I would narrow it and pair it with a no-code first step:

- **Step 0 (no code, this week):** manually sequence `sase_blog_contents.md` by pedagogy per `^h-885b5f248b23`, without touching the walk. This unblocks the post draft immediately and creates the pedagogical reference the manual walk order will later encode.
- **Step 1 (code, minimal):** implement `within: title | manual` only, with `manual` as an explicit per-group stem list and title fallback. Defer `created`, `stem`, `track`, and `contents` strategies until a second album needs them. The deferred strategies are all expressible later as new `within` values without breaking the v1 shape.
- **Alternative I considered and rejected:** per-record numeric `seq`/`order` field. It is more familiar (like `weight` in static sites) but requires a new record field kind or convention, 72 record edits for the first use-case, `bob records update` plumbing, and index/track/fingerprint coverage for a new field — a larger blast radius than one album-frontmatter map for the same expressive power. Revisit only if multiple albums need cross-group global sequencing (they don't today; groups are the unit).
- **Alternative I considered and rejected:** deriving walk order from `sase_blog_contents.md` link order. Tempting because the spine already exists, but it covers a subset, lives in a prose note with its own lifecycle, and would make two writers (human prose edits + `albums sync`) contend over one derived order. Keep the dependency arrow pointing one way: walk → tracks; spine reads the walk/tracks for reference but remains authored.

## 4. Options considered

| Option | Shape | Pros | Cons | Verdict |
|---|---|---|---|---|
| A. `walk_by` dict with `within` strategy (recommended v1) | `walk_by: {field, within}` + `walk_order:` map for `manual` | One place; preserves string shorthand; walk→tracks→index invariant holds; single writer (`albums sync`); fingerprintable | Parser must accept scalar-or-mapping; `walk_by.set` grows; needs capability bump | Ship v1 with `title` + `manual` only |
| B. Sibling keys, `walk_by` stays scalar | `walk_by: section` + `walk_within: manual` + `walk_order:` | Smallest parser diff; no scalar-or-mapping ambiguity; older bobs ignore unknown keys more gracefully | Two keys to keep consistent; slightly more frontmatter sprawl | Acceptable fallback if dict parsing proves risky; same semantics as A |
| C. Per-record `seq` field | New numeric field; sort by `(seq, title)` | Familiar; global order across groups possible; record-level tooling exists | 72 edits for first use; schema/validation/index/track/fingerprint blast radius; pollutes records with presentation data | Defer; revisit for cross-group needs |
| D. Contents-file order drives walk | Walk follows `→` link order in `sase_blog_contents.md` | Spine already exists; no album-frontmatter lists | Subset (anchors only); folds/seeds/needs undefined; inverts ownership; violates single-writer; prose churn rewrites walk lines | Reject |
| E. Track-file order drives walk | Walk follows generated `tracks/…md` order | "Records defined in a track" read literally | Circular (tracks derive from walk today); hand-editing generated pages violates stored-projection rule | Reject as stated; keep arrow walk→tracks |
| F. Manual contents only, no code | Reorder prose links; leave walk alphabetical | Zero contract change; unblocks draft today | Trap persists in walk lines, `[n`/`]n`, track chapters, index | Do as Step 0, not as the whole fix |

## 5. Detailed semantics for the recommended v1

### 5.1 YAML shape (adjustment A2)

```yaml
# Today's form keeps working, meaning within: title.
walk_by: section

# New form. Both keys are required when walk_by is a mapping.
walk_by:
  field: section
  within: title   # or: manual

# Only meaningful when within: manual. Maps group value -> ordered stem list.
walk_order:
  turn:
    - turn_session_clan_tribe
    - agents_are_single_turn
    - agent_hijack
    - finalizers
  gate:
    - a_gate_is_an_or_of_ands
    - a_gate_never_blocks_an_agent
    - gate_answers_carry_inputs
```

Rules:

- `field` obeys today's eligibility (declared single-value `Choices`), with today's findings when unknown/not-choices/invalid.
- `within` defaults to `title` when absent (so `{field: section}` ≡ `section` ≡ today's bytes). Unknown `within` values warn and fall back to `title` (new finding code, e.g. `album_walk_within_invalid`); they never hold the walk.
- `walk_order` keys are group values (choice keys) of the walk field; values are ordered record stems (folder stem without extension). Stems are validated: unknown stems warn and are ignored; duplicate stems warn and dedupe (first wins); stems belonging to a different group warn and are ignored (records do not move across groups via `walk_order` — group membership stays choice-derived per `album-subtracks-nest-by-choice-parent`).
- Within each group: listed stems first in listed order, then all unlisted members in `title_order`, then (unchanged) the trailing needs group last. This makes partial lists safe during triage churn: adding a seed without editing `walk_order` appends it alphabetically after the curated prefix rather than holding the walk.
- Outline interaction: group order stays outline pre-order (roots and children in YAML order; `bucket_choice_members_in_outline_order`). `walk_order` never reorders groups, only members within one group. Needs group stays last.
- `index_group_by` interaction: when `index_group_by` names the same field, the `[!records]` index uses the same within-group order (preserving today's "index order is exactly the `]n` walk order" invariant). When the fields differ, each uses its own rule (`index_group_by` remains declared-order/title as today; a future change could accept the same `within` treatment, but v1 should not fork it).
- Tracks: `project_track_membership` already sorts by walk position; no change needed beyond feeding it the new walk order. Parent-chapter assembly (own records first, then subtracks) is unchanged.

### 5.2 Why `manual` + title-fallback (not strict)

A strict mode (unlisted records error or hold the walk) would make every new `bob records new` or capture-created zettel block the walk until someone curates `walk_order`. For an album adding seeds weekly, that is the wrong default. Title-fallback keeps the walk total and ring complete at all times, matches today's "empty groups omitted, needs last" behavior, and confines curation to groups where pedagogy matters.

### 5.3 What v1 explicitly does not do

- No cross-group moves, no fold-embedding, no anchor-only views. Folds remain full walk members in their `section` group; the spine decides embedding.
- No `within: created|stem|track|contents` in v1. Each is a later additive `within` value if a second album demonstrates need.
- No change to group order, outline semantics, `tracks:` selection, `index_by` subgroups, or tree-note walks.

## 6. Contract, compat, and governed-domain obligations (adjustment A7)

- **Releases:** mark the change with `!` in the commit subject(s) (CLI and/or JSON contract). Do not edit `Cargo.toml` versions or `CHANGELOG.md` (per `decisions:bob-cli-releases-ride-a-daily-train` and `gotchas.md`; `sase/memory/gotchas.md` restates the train rule).
- **Back-compat:** string `walk_by` reads identically on old and new bobs. New dict form on an old bob parses as `FrontmatterSelector::Invalid` → `album_walk_by_invalid` + flat-title fallback (safe, noisy). Document this skew window; the subtracks decision already notes "all hosts must understand the additive schema before nested parents are written" — the same caution applies here. Gate writing `walk_order` until hosts are current if mixed-version syncs matter.
- **Fingerprint:** extend the schema fingerprint's semantic content to include normalized `within` + `walk_order` (sorted/case-preserving as authored for `walk_order` lists; `within` defaulted). YAML formatting/source lines stay excluded, as today.
- **JSON:** keep `walk_by` as the effective field key (or null). Add effective `walk_within` (default `title`) and effective `walk_order` (normalized map, possibly empty) alongside it; never remove or repurpose `walk_by`. `bob records show -f json` group membership/prev/next must reflect the new order; `bob albums list` walk `order`/`groups` likewise. Add a capability token (e.g. `record_walk_within_v1`) next to `record_walk_v1` / `record_walk_groups_v1` (`report.rs`, `sync.rs`) so plugins and scripts can gate.
- **CLI:** `walk_by.set` must accept the new shape additively. Minimal approach: `{"op":"walk_by.set","field":"section"}` unchanged for the common case; add optional `within` and `order` inputs for the dict form, with today's `field: null` unset clearing `walk_by` (and, specify explicitly, `walk_order` — decide whether unset clears both; recommend yes, with the inverse restoring both spans). Keep options alphabetical, long+short per `cli_rules.md`; `just docs-gen` must regenerate help.
- **Plugins:** `bob-navigation-hotkeys` (`[n`/`]n`/`[N`/`]N`/`↑`), Track Card, walker footer / card rail resolve through the same walk (walk lines + `bob walks` / `records show`). No plugin protocol change is expected if the walk lines and JSON carry the new order, but the plan must name a plugin smoke (open a reordered group, step `[n`/`]n`/`[N`/`]N`, confirm `↑`) and confirm generated track chapters match.
- **Docs:** `docs/records.md` (Albums grouping/`walk_by`/`index_group_by`, Updating-an-album ops table, fingerprint, JSON envelope), `docs/reference/cli/albums.md` (`walk_by.set` help), `docs/reference/json-outputs.md` (new fields + capability), and the vault-format reference if it documents `walk_by`. Run `just docs-check`. Mounted sibling docs stay owned by their repos.
- **Tests:** extend `tests/cli/albums*.rs`, `tests/cli/records.rs`, `tests/fixtures/record_walk/vectors.json` (within-group vectors for `manual` incl. partial lists, unknown/duplicate/cross-group stems, needs-last, outline pre-order preservation), plus track-membership tests in `tracks.rs` (`members_follow_walk_order_not_title_order`, `track_members_follow_outline_preorder_walk`) and update-envelope round-trip tests (`protocol.rs`, `spans.rs`, `ops.rs`). Existing tests stay unmodified in expectation except where the new default must equal today's bytes (prove with byte-identical assertions for string-form albums).

## 7. First use-case scoping (`sase_blog_zettel`, adjustment A6)

Do not sequence all 72 seeds at once. Recommended increment:

1. **Step 0 (no code):** reorder `~/bob/sase_blog_contents.md` links by pedagogy per the claims review; keep the walk alphabetical. This is also the reference order the later `walk_order` map will encode, so review it as prose first.
2. **Step 1 (code lands, album edit small):** set `walk_by: {field: section, within: manual}` with `walk_order` entries only for the groups whose pedagogy is already stable (suggested: `turn` taxonomy-first, `gate` OR-of-ANDs-first, `what` own-records before subtracks is already guaranteed by chapter assembly — only within-group lists needed). Leave all other groups to title-fallback. Verify `bob albums sync` diff, track chapters, `[n`/`]n`, and the `[!records]` index.
3. **Step 2 (after anchor/fold triage):** extend `walk_order` group by group as each group's anchor set stabilizes; folds keep their host's `section` and ride the group's order (no special-casing in v1).
4. Explicitly out of scope for the album edit: changing `section` choice parents, renaming stems (breaks links), moving folds across sections to fake narrative embedding, or editing generated track files by hand.

## 8. Adjustments to the requirements (explicit call-outs)

- **A1 — Pin down "track/group order".** Replace with: "an explicit per-group member order authored in the album note (`walk_order`), consumed by the walk; tracks and the index follow the walk." Reject track-file-driven and contents-file-driven order in v1 for the cycle/ownership reasons in §3.2(2)/§4 D–E.
- **A2 — Pin down the dict shape.** `walk_by: {field, within}` with `within: title | manual` in v1, plus top-level `walk_order: {<group>: [<stem>…]}`. `within` absent means `title`. This is the smallest shape satisfying R1.
- **A3 — Allow the sibling-key fallback.** If scalar-or-mapping parsing or `walk_by.set` compat proves costly, ship identical semantics as `walk_by` (scalar, unchanged) + `walk_within` + `walk_order` instead. The recommendation (dict) and the fallback (siblings) are semantically interchangeable; the plan should name which one it ships and why.
- **A4 — Preserve the string form forever.** Today's `walk_by: section` must remain valid with today's bytes (hidden-alias principle from `cli_rules.md` applied to config: never hard-rename; no silent behavior change for existing albums like `eat.md` / `adventures.md`).
- **A5 — Scope the walk to rings, not the spine.** The walk orders every record in a group; the spine (`sase_blog_contents.md`) composes anchors and embeds folds. Do not require the walk to express fold-embedding or anchor-only views in v1.
- **A6 — Sequence incrementally.** First use-case covers stable groups only; seed-heavy groups stay on title-fallback until triage settles. "Configure the album as first use-case" does not mean "hand-sequence all 72 in the landing commit."
- **A7 — Add the governed-domain checklist.** Cite `decisions:album-tracks-are-stored-projections`, `decisions:album-subtracks-nest-by-choice-parent`, `decisions:tree-notes-walk-sibling-rings` (contrast: record walks store Bob-owned lines, tree walks store nothing), `decisions:bob-cli-releases-ride-a-daily-train` (`!`, no version/CHANGELOG edits), `decisions:decision-rules-are-read-at-planning-time`; follow `cli_rules.md` (help, sorting, aliases, no `bob capture` subcommands) and `docs.md` (`just docs-gen` / `just docs-check`, typed pages, short README front door).

## 9. Verification plan (for the implementing plan)

- Unit: `title_order` unchanged; new within-group comparator with fixtures (partial list, unknown/duplicate/cross-group stems, needs-last, case/path tiebreaks, outline pre-order intact).
- CLI: `bob albums check/list -f json` shows effective `walk_within`/`walk_order`, new capability, stable fingerprint for string-form albums, changed fingerprint for dict-form; `bob albums update` envelope with new `within`/`order` round-trips with correct inverse; `field: null` clears both keys per spec.
- Sync: `bob albums sync` (and `--dry-run`) replans only differing walk lines; outline-neutral tidy replans nothing (existing invariant in `docs/records.md:624-627`); damaged albums/lines hold as today.
- Vault: on a fixture album plus on `sase_blog_zettel`, confirm record walk lines, `[n`/`]n`/`[N`/`]N`/`↑`, track chapters (own-first then subtracks), and `[!records]` index all agree; confirm `eat.md` / `adventures.md` sync byte-identical.
- Plugins/docs: Track Card + nav-hotkey smoke; `just docs-gen` + `just docs-check`; full relevant test files unmodified in pass criteria (no `-k` narrowing, no skipped tests).

## 10. Open questions for the planner

1. Dict (`walk_by:` mapping) or sibling keys (`walk_within`/`walk_order`)? Preference stated (dict per task), but the plan should commit after checking `frontmatter_selector` span-repair complexity (`mod.rs:1108-1149`) and old-bob fallback behavior.
2. Does `walk_by.set field: null` clear `walk_order`, or does `walk_order` need its own op? Recommend clearing both with a restoring inverse, but the envelope spec must say so.
3. Should `index_group_by` gain the same `within` treatment when it names a different field than the walk? Recommend no in v1.
4. Exact JSON field names and capability token (`walk_within`? `within`? `record_walk_within_v1`?). Any name works if `docs/reference/json-outputs.md` and plugin consumers agree.
5. What is the mixed-version host story for writing `walk_order` to `sase_blog_zettel.md` (which syncs across apollo/athena/mac)?

## 11. Evidence index (selected)

- Task: `~/bob/sase.md` `^walking-tracks` (+ `^ref-sase-blog-zettel-claims-review` dependency context).
- Inspiration: `~/bob/ref/chat/sase_blog_zettel_claims_review.md` `^h-885b5f248b23` (trap) and `^h-ee8d79bbc9ee` (highlights end marker cited on the task).
- Album + spine: `~/bob/sase_blog_zettel.md` (72 zettels, `walk_by: section`, `index_group_by: section`, outlined `section` with nine `parent: what` children); `~/bob/sase_blog_contents.md` (manual `→` spine); `~/bob/sase_blog_zettel/` records; `~/bob/sase_blog.md` (triage/project context); `~/bob/bob.md` `^album-subtracks` (subtracks shipped, first use-case was subtracks for this album's `section`).
- Walk implementation: `src/native/albums/walk.rs` (`walk_field`, `project_walk`, `project_walk_with_outline`, `WalkSlot`/`WalkGroup`/`WalkProjection`, `album_walk_projection`); `src/native/albums/grouping.rs` (`title_order:646`, `bucket_choice_members:373`, `bucket_choice_members_in_outline_order:413`, index subgroup/title/created helpers, `tests/fixtures/record_walk/vectors.json` via `walk.rs:922`).
- Declaration/parsing: `src/native/albums/mod.rs` (`AlbumDeclaration.walk_by/walk_by_authored:119-124`, `TrackSelection`, `OutlineStatus`, `parse_album_declaration:180+`, `frontmatter_selector:1119+`, `effective_selector`, findings `album_walk_by_invalid` / `album_walk_by_not_choices`, fingerprint-adjacent tests `1775+`).
- Tracks: `src/native/albums/tracks.rs` (`project_track_membership:212-307` position-from-walk + `title_order` fallback; preorder tests `939+`, `1036+`); `src/native/albums/track_render.rs` (sibling ring `268`, child pages `378`, walk-subtree test `2023`).
- Update envelope: `src/native/albums/update/{mod.rs:13,protocol.rs:120-770,ops.rs:290-617,run.rs:417-419,spans.rs:156-2283}`; CLI help `src/native/albums/cli.rs:216`.
- Reports/sync: `src/native/albums/report.rs:306-307`, `src/native/albums/sync.rs:208-209`; tests `tests/cli/albums.rs` (`walk_by_groups_the_report_independently_of_the_index:1457`, zettel assertions `1519`, invalid `1571-1593`), `tests/cli/albums_sync.rs` (`1194-1302`, "index order is exactly the `]n` walk"), `tests/cli/albums_update.rs`, `tests/cli/records.rs`, `tests/cli/capture/record.rs`.
- Docs: `docs/records.md` (grouping `79-106`, sync `183-202`, walk lines `231-266`, tidy `435-458`, reports/fingerprint `502-532`, update envelope `584-706`), `docs/reference/cli/albums.md` (`22,172-175,208,246`), `docs/reference/json-outputs.md` (`113-116,188-203,432`), `docs/reference/vault-format.md`, `docs/reference/glossary.md`.
- Memory (read via `sase memory read`, not opened directly): roster `decisions` (consulted before recommending); strands `glossary:Link Walk`, `glossary:Album Track`, `glossary:Record Note` (+ linked `Capture`, `Notebook`, `Task Type`, `Root Parent`, `Cabinet`, `Pomodoro` context); notes `cli_rules.md`, `docs.md`; webs `decisions` records `album-subtracks-nest-by-choice-parent`, `album-tracks-are-stored-projections`, `tree-notes-walk-sibling-rings`, `decision-rules-are-read-at-planning-time`; `gotchas.md` release-train rule.
- Prior research directories listed by filename only to avoid peer-report contact (e.g. `202612/sase_blog_zettel_anchor_fold_triage/`, `202612/track_card/`, `202612/album_subtrack_hierarchy/`); no peer `__cdx/__cld/__grk/__gem` contents were opened for this report.
