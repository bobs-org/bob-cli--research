# Album Subtracks — Design Research (`__mus`)

*Researcher: mus (5-researcher swarm, independent report). Source task:
`^album-subtracks` in `~/bob/bob.md`. First use-case: `section` field of the
`sase_blog_zettel` album.*

## TL;DR (recommended solution)

Ship subtracks as **hierarchy metadata on scalar `Choices` values with flat
stored paths**. Concretely:

1. **Schema:** a choice value may name one `parent` choice **in the same
   field**. String form (`key: Label`) stays a root; mapping form
   (`key: {label, parent}`) opts into hierarchy. Same-field only, DAG
   validated (unknown parent / self-parent / cycle refused), scalar
   (`list: false`) fields only for v1.
2. **Paths:** keep today's canonical layout unchanged:
   `<album>/tracks/<field>/<key>.md` for every track, leaf or parent. Do
   **not** adopt the proposed `tracks/<parent_track>/<track>.md` nesting in
   v1 — it collides with its own parent file on any POSIX filesystem (a
   parent is both a page and a directory prefix) and forces a breaking link
   migration to `index.md` style paths.
3. **Membership:** direct-match only (a record joins exactly the track whose
   key it carries, as today). Parent pages do **not** duplicate child bodies;
   they gain a `## Subtracks` section (children in declared order, each with
   count + link + one-line label) and child pages gain a breadcrumb walk
   line (`parent · album · sibling ring`). Tallies stay honest, bytes stay
   linear, and the `album-tracks-are-stored-projections` cost ceiling (~5 MB
   reopen threshold) is not touched.
4. **Walk/index:** traverse hierarchy depth-first pre-order (parent group,
   then its children, recursively) for `walk_by` and for `index_group_by`
   when it names the same field. Flat albums are byte-identical.
5. **Tooling:** extend `bob albums update` (`choice.add` gains optional
   `parent`; `choice.set` gains `parent` in `set`/`unset`), include parents
   in the schema fingerprint, add findings codes, keep `bob albums sync` the
   sole writer. No capture-grammar change; no `!` breaking marker needed
   (purely additive).
6. **Pilot:** one field only — `sase_blog_zettel.section` — with max depth 2
   and a concrete editorial mapping proposed below. Write the glossary term
   first, then schema, then render, then Track Card framing as a follow-up.

The rest of this report justifies each choice, critiques the six task
bullets, and names what I changed and why.

## 1. Context (what exists today)

- **Album Track** (glossary `glossary:track`, `docs/records.md` §"Album
  tracks"): stored Bob-owned read-only page at
  `<album>/tracks/<field>/<key>.md`. `<field>`/`<key>` are schema keys.
  `tracks:` selects fields (absent/`true` = all `Choices` fields in schema
  order; list = named subset in schema order; `false` = off). Every
  path-safe declared choice gets a page even when empty. One writer:
  `bob albums sync` (`decisions:album-tracks-are-stored-projections`).
- **Choice model** (`src/native/records/schema.rs`): `RecordChoice { value,
  label }` only — no parent, no nesting. Parsed from `values:` mappings of
  `key: label` strings. Validation is per-scalar exact match
  (`validate_scalar`), membership is direct (`record_joins_track` in
  `src/native/albums/tracks.rs`).
- **Paths** (`track_path`, `is_album_tracks_path*`,
  `is_album_tracks_*_in_vault`): exactly `<stem>/tracks/…`; walkers prune
  whole `tracks/` subtrees; snapshot/exclusion regex
  `/^[^/]+\/tracks\//` keeps generated pages out of search/graph.
- **Render** (`track_render.rs` v1 + `sha256` trailer, link-blind digest):
  frontmatter (`parent`, `type: [[track]]`, `album`, `track_field`,
  `track_value`, `title`, alias), walk line (prev/next declared choice +
  album hub), `[!track]` 3-line callout, per-member H2 sections in album
  walk order. Ring navigation `[n`/`]n` steps choices of one field;
  `[N`/`]N` jump across fields.
- **Grouping/walk** (`grouping.rs`, `walk.rs`, `docs/records.md` §"Record
  walk"): `walk_by` must name a declared single-value (`list: false`)
  `Choices` field; members group in declared choice order, then title order;
  trailing `⚠️ Needs <field>` group. `index_group_by` (same eligibility
  test) overrides index headings. `sase_blog_zettel` already pairs
  `walk_by: section` + `index_group_by: section` with `section` scalar +
  required — the ideal pilot shape.
- **Pilot data**: `sase_blog_zettel` has 16 `section` choices, 66 zettels,
  `status` all-`🌱 Seed`. Largest sections: `future` 9, `turn` 8,
  `what/macros/plan` 6 each. Track pages live at
  `sase_blog_zettel/tracks/section/<key>.md` (16 files). Example parent
  candidate: `turn` ("🔁 Turn < Session < Clan < Tribe", 8 records) could
  parent finer-grained children; `plan` ("🎨 Artifacts", 6) likewise. The
  current `automation` track page already shows the render shape (title,
  ring, callout, H2-per-member, quote, trailer).

## 2. Critique of the plan (bullet by bullet)

The task's six sub-bullets, in order:

1. **"Any choice should be able to specify another choice for that field as
   a parent!"** — *Right constraint, keep it.* Same-field-only parenting is
   the correct scope: cross-field parents would entangle independent
   `tracks:` selections, the `[N`/`]N` field-jump contract, and per-field
   `breakdown` semantics. Adjustment: restrict to **scalar** choices fields
   in v1 (see §4). List-field parents create ambiguous multi-membership
   (a record carrying two children of different parents joins what?) and
   `walk_by`/`index_group_by` already refuse list fields — consistency
   argues for the same gate.
2. **`tracks/<parent_track>/<track>.md` nested files** — *Do not build as
   specified.* Two defects: (a) it drops `<field>`, so two fields with the
   same choice key collide and every existing `[[<album>/tracks/<field>/…]]`
   link (generated walk lines, user-authored links, `track-card` entry
   points, `is_album_tracks_path` predicates, `tracks_sync` guards) needs a
   migration; (b) worse, it is **unimplementable without moving the parent
   page**: `tracks/section/turn.md` (file) vs `tracks/section/turn/`
   (directory) cannot coexist. The task's own next bullet cites the parent
   page as `tracks/<parent_track>.md` — i.e. the design wants the parent to
   be *both* addressable file and container. POSIX forbids it. The standard
   repair (`turn.md` → `turn/index.md`) breaks every inbound link and
   changes the `album_tracks_v1` report contract — a `!`-marked breaking
   change on the daily release train for filesystem-tree aesthetics alone.
   Adjustment: keep flat paths; express hierarchy in frontmatter + render
   (§5). Revisit nested presentation only as a later, explicitly breaking
   proposal with a link-rewrite migration.
3. **"All subtracks of a track should be rendered appropriately in the
   parent track's generated file"** — *Yes, but "appropriately" must mean
   summaries, not bodies.* Duplicating child bodies into the parent
   (roll-up) reintroduces exactly the cost the stored-projection decision
   prices: duplicated bytes, ~5 MB reopen threshold, search duplication,
   stale-window widening. A `future`-with-children page embedding 9+ bodies
   is also ugly to read. Adjustment: parent renders a `## Subtracks`
   section — one row per direct child in declared order (link, label,
   count, `latest`, one-line `also …` peek) — and keeps its own direct
   members as today. Child full bodies live only on child pages.
4. **Glossary term** — *Yes, and write it first.* The term is the cheapest
   design lock-in: it forces the membership question (direct vs transitive),
   the path question, and the depth question into one paragraph reviewers
   can reject. Draft in §8.
5. **Pilot on `sase_blog_zettel.section`** — *Good pilot, wrong framing.*
   "Organizing all sub-sections" suggests wholesale restructure; the pilot
   should be one **depth-2** split of at most two large sections, leaving
   the other 14 untouched, so walk/index churn stays reviewable (today a
   `walk_by` regroup rewrites up to M lines; hierarchy changes have the
   same blast radius). Propose the concrete split in §7 rather than
   "all sub-sections".
6. **"Nested recursively"** — *Support arbitrary depth in the model,
   cap practice at 2–3 and validate cycles.* Unbounded recursion in render
   (breadcrumb chains, pre-order traversal) is fine; unbounded depth in
   *editorial practice* produces file-explorer soup and unreadable
   breadcrumbs. The model should accept any depth (refuse only cycles +
   self-parent + unknown parent), while docs recommend ≤2 for the pilot
   and ≤3 generally. No separate depth-limit validator in v1 — guidance,
   not a finding.

**Is this a good idea at all?** Yes — with the adjustments above. The
underlying need is real: 16 flat sections with 6–9 records each is already
at the edge of outline readability, and the `turn`/`plan`/`automation`
sections visibly want sub-structure (the recent `merge-vcs-tools`,
`merge-service-plugins` tasks are manual hierarchy maintenance the schema
should own). Alternatives I considered and rejected:

- **A second field (e.g. `subsection`) + convention.** Splits one
  taxonomy across two capture slots (`- section:: … - subsection:: …`),
  doubles `tracks:` pages, and leaves the pairing unenforced (orphan
  subsections with no parent). Parent pointers keep one slot and enforce
  the tree.
- **Notebooks for sub-sections.** Wrong type: notebooks hold note bullets,
  never records; they cannot mint tracks, join walks, or validate capture.
- **Dataview/Bases dynamic trees.** Rejected by the stored-projection
  decision (portable bytes, one writer, edit guards); dynamic queries also
  break GitHub/PDF/source-mode reading.
- **Nested directories with `index.md`.** Beautiful explorer tree, but
  breaking migration (§2) for no membership gain. Defer.

## 3. Schema design (the one decision that matters)

**Back-compatible extension.** Today `values:` maps `key: "label"`. Allow
each entry to alternatively be a mapping:

```yaml
section:
  values:
    turn: 🔁 Turn < Session < Clan < Tribe
    agent_hijack:
      label: 🕵️ Agent Hijack
      parent: turn
```

Rules:

- `label` required (non-empty string, same rules as today); `parent`
  optional (non-empty string naming another declared key **in the same
  field**).
- Unknown `parent` → finding + refuse (`album_choice_parent_unknown`);
  `parent` naming self or forming a cycle → refuse
  (`album_choice_parent_cycle`); `parent` on a `list: true` field → refuse
  or warn in v1 (`album_choice_parent_needs_scalar`) — I recommend **refuse
  (error)**, matching `walk_by`/`index_group_by` ineligibility handling
  which falls back but warns; for schema-authoring time, an error with a
  fix hint is kinder than a silently flattened tree.
- Extra keys inside the mapping → `InvalidChoice` (typo-catching).
- Ordering: YAML mapping order stays declaration order; children do not
  need to follow parents textually (resolve after full parse so forward
  references work).
- `bob albums update`: `choice.add` accepts optional `parent`;
  `choice.set` accepts `parent` under `set`/`unset` (unset reparents
  children? No — refuse `choice.remove` / `choice.set parent` while
  children exist unless the envelope reparents them in the same batch;
  same-batch reparenting allowed, mirroring `field.remove` usage-proof
  semantics). Fingerprint hashes `(value, label, parent)` triples in order.
- `bob records show` / `list` field shape: add `parent` (or `null`) per
  choice entry — additive JSON, no capability bump needed; document it.

Why mapping-form rather than a separate top-level `parents:` map: locality
(the tree is visible where the labels are), one ordering source, and the
update envelope already addresses choices by `(field, value)` so
`choice.set {parent}` is natural. A sidecar map would need its own ordering
and removal semantics.

## 4. Why scalar-only for v1

`walk_by` and `index_group_by` both require `list: false` today, and the
pilot field is scalar. List-field hierarchy would need answers to: does a
record with two children in different subtrees join both parents? Both
grandparents? What does the parent tally count (records or memberships)?
What does `also …` show? Each answer forks the render contract. Scalar
keeps today's invariant — *every member appears once per field* — intact
under pre-order traversal. Gate list-field parents with a clear error and a
"remove `list: true` or drop `parent`" hint; lift later if a real list use
appears.

## 5. Paths and rendering (flat + explicit)

**Paths:** no change. `track_path(stem, field, key)` stays
`<stem>/tracks/<field>/<key>.md` for roots and children alike. Consequences
loved by reviewers: zero link migration, `is_album_tracks_*` predicates
untouched, orphan/edited classification untouched, exclusion regex
untouched, `album_tracks_v1` capability untouched, no `!` marker.

**Frontmatter (additive, two keys):**

```yaml
track_parent: "[[sase_blog_zettel/tracks/section/turn]]"  # or null on roots
track_children:
  - "[[sase_blog_zettel/tracks/section/agent_hijack]]"
```

Hmm — full vault-relative link strings vs bare keys? Bare keys
(`track_parent: agent_hijack`) are cheaper and unambiguous given
`track_field` is already present; but links are greppable and survive
field renames less confusingly. I recommend **bare keys**
(`track_parent: <key> | null`, `track_children: [<key>…]` in declared
order) — the page already carries `album` + `track_field`, so the triple
resolves. Keep the human alias line as-is.

**Walk line (child):** replace the flat sibling ring with a scoped ring:

```
[[…/turn|‹ Turn …]] · [[sase_blog_zettel|↑ SASE Blog Zettel]] · [[…/sibling|Next ›]]
```

i.e. `parent · album-hub · next-sibling`, with prev-sibling as the left
arm — plus an explicit `↑ parent` affordance. Roots keep today's ring
among root choices of the field (children excluded from the root ring so
`[n`/`]n` never surprises). Single-child edge: left arm parent, right arm
parent (mirrors today's M==1/M==2 rules at each level).

**`[!track]` callout:** append one line on parents:
`> Has N subtracks: [[…|A]] (a), [[…|B]] (b).` and on children prepend the
breadcrumb to the membership sentence (`… whose Section is X, under
[[…|Parent]].`). Empty-parent instruction (today's capture teaching) should
mention that assigning the parent value directly is allowed but children
are the norm — one clause, not a new paragraph.

**`## Subtracks` section (parents only, after the callout, before member
H2s):** per direct child in declared order:

```md
## Subtracks

- [[…/agent_hijack|🕵️ Agent Hijack]] — 3 zettels · latest 2026-12-04
```

No bodies, no quotes, no featured fields here. Grandchildren are not
listed (one level per page; depth emerges by following links — the same
discipline as `## Albums` owner catalogs, which list one level with
`> - 🧩 [[project]]` groups).

**Digest:** trailer stays `bob:track v1` — content changed but the
*contract* (link-blind sha over preceding bytes) is unchanged; pages
simply go stale once and resync. Bump to v2 only if the classifier needs
to distinguish pre-hierarchy renders for `stale` vs `edited` precision;
I don't think it does (any hierarchy edit already stales every affected
page via content comparison).

## 6. Walk, index, grouping, navigation

- **Walk order** (`walk.rs`): with hierarchy on the `walk_by` field, emit
  pre-order: for each root in declared order, the root's direct members
  (title order), then recurse into each child (its members, then *its*
  children). Records with a child value appear under the child only — never
  duplicated under the parent. `⚠️ Needs <field>` trails as today.
  Flat fields: byte-identical output (no new code path taken when no
  choice has a parent).
- **Index** (`grouping.rs` + `index_group_by`): same pre-order for
  headings when the heading field has hierarchy; child headings render
  nested one level (e.g. `###` under the parent's `##`, or indented
  bullet groups matching current index style — follow whichever the index
  emitter already uses for `index_by` subgroups; do not invent a third
  heading idiom). Tallies count direct members per heading; add a
  parenthesized transitive count only if it fits the existing tally idiom
  (`· 8 (12 with subtracks)`?) — I lean **against** transitive tallies in
  v1: they complicate the `needs_status` sentence and the owner-catalog
  chip. Keep direct counts; the `## Subtracks` rows already show child
  counts.
- **Track `breakdown`** (status groups per track page): unchanged
  (status-field grouping is orthogonal; a child page for a `section` value
  still breaks down by `status` as today).
- **Navigation:** `[n`/`]n` follow the scoped ring (§5); document that
  children are skipped at root level. Plugin Track Card: breadcrumb row
  (`Album › Parent › Self`) + subtrack list; file under
  bob-plugins track-card work, not bob-cli.
- **Churn:** hierarchy edits (reparent, add/remove child) replan walk
  lines like `choice.move` does today (up to M). Acceptable; dry-run
  previews already cover this.

## 7. Pilot: `sase_blog_zettel.section`

Do not "organize all sub-sections" at once. Minimal beautiful pilot:

- Add ≤3 children under **one** parent. Best candidate: `turn` (8
  records, thematically tight — hijack/finalizers/fork/multi-provider
  all describe turn/session mechanics) or `plan` (6 records about
  artifacts). Example (illustrative, Bryan to ratify):
  `turn` parents `agent_hijack`, `finalizers`, `the_fork_macro`? Or keep
  `turn` intact and split `future` (9 records, the noisiest section) into
  `future` + children like `agent_archive`, `remote_machines`, `evals`?
  `future` is the better pilot: it is the least-ordered section and
  mistakes cost nothing (all `🌱 Seed`, nothing placed).
- Keep depth 2, keep the other 15 roots flat, keep `walk_by` +
  `index_group_by` on `section`. Verify: `bob albums check` clean,
  `bob albums sync -d` diff reviewable (<10 walk lines + 3 new track
  pages + 1 parent rewrite), Track Card renders breadcrumb, search
  exclusion still hides all pages, PDF clean.
- Editorial follow-up (not schema): merge/rename tasks
  (`merge-vcs-tools`, `merge-service-plugins`) show section taxonomy is
  already churning — do the subtrack pilot *after* those merges land so
  the tree isn't born stale.

## 8. Draft glossary term (proposed)

> **Album Subtrack** (*aka* subtrack) — An Album Track whose schema choice
> names a `parent` choice in the same scalar `Choices` field. Its stored
> page lives at the usual track path
> (`<album>/tracks/<field>/<key>.md`); hierarchy is declared in the schema
> and rendered in the pages, not in the directory tree. The parent page
> lists its direct subtracks in a `## Subtracks` section; the child page
> links up to its parent and rings with its siblings. A record belongs to
> exactly the track whose key it carries — parent pages never duplicate
> child bodies. Cycles, self-parents, unknown parents, and parents on
> list-fields are refused. Depth is unbounded in the model; two to three
> levels is the documented practice. See Album Track, Record Note, Link
> Walk.

## 9. Contract & compat checklist

- `docs/records.md` §"Album tracks": document `parent`, scalar-only gate,
  flat paths, `## Subtracks`, scoped rings, pre-order walk/index.
- `docs/reference/glossary.md`: add term above (regenerate via docs-gen).
- `docs/reference/cli/albums.md` + `docs/reference/json-outputs.md`:
  additive `parent`/`track_parent`/`track_children` fields; findings
  codes `album_choice_parent_unknown`, `album_choice_parent_cycle`,
  `album_choice_parent_needs_scalar` (naming follows existing
  `album_*` prefix convention).
- `bob albums update` envelope: `choice.add{parent?}`,
  `choice.set{set.parent?, unset:[…parent…]}`; fingerprint includes
  parents; inverse ops restore them.
- No `Cargo.toml`/`CHANGELOG.md` edits (release train); no `!` marker
  (additive under flat paths; nested paths would have required one).
- Findings severities: unknown/cycle = error (blocks sync writes like
  other schema-invalid states → tracks held); list-field parent = error
  in v1 with fix hint.
- Guards: hierarchy edits join the existing sync transaction (album
  preimage + record bodies + track-dir membership); hand-`edited` pages
  still left intact; Bob-owned obsolete pages still deleted by trailer
  proof.

## 10. Verification plan (for the implementing plan)

1. Unit: schema parse (string vs mapping form, forward refs, unknown /
   self / cycle / list-field / extra-key refusals); fingerprint includes
   parents; `project_track_membership` unchanged (direct match); pre-order
   walk/index golden tests incl. empty-child and needs-group positions.
2. Golden render: parent with 2 children + child page (frontmatter,
   scoped ring, callout line, `## Subtracks`, trailer digest stable).
3. E2E on a scratch vault (`BOB_DIR` temp): create album, add hierarchy
   via update envelope, sync, assert flat paths, `check` clean, second
   sync no-op, hand-edit a child → `edited` + left intact, delete child
   page → regenerated.
4. Pilot dry-run on real vault: `bob albums sync -d` for
   `sase_blog_zettel` only; eyeball Track Card + PDF + search exclusion.
5. Full gate: `just check` (repo's configured gate) before handoff.

## 11. What I'd change about the request (explicit adjustments)

1. **Path scheme** `tracks/<parent>/<child>.md` → **flat
   `tracks/<field>/<key>.md`** for all tracks (§2, §5). Reason:
   filesystem collision + breaking link migration for zero membership
   gain.
2. **"Any choice … parent"** → **scalar-fields-only in v1** (§4). Reason:
   list-field multi-membership has no agreed semantics yet.
3. **"Rendered appropriately in the parent"** → **summaries, not bodies**
   (§2.3). Reason: stored-projection byte/duplication budget + reading
   beauty.
4. **"All sub-sections" pilot** → **one parent, ≤3 children, depth 2**
   (§7). Reason: reviewable churn on a live outline.
5. **"Nested recursively"** → **unbounded model, ≤3 documented practice,
   cycles refused** (§2.6). Reason: recursion in data, restraint in
   editorial practice.
6. **No transitive membership counts in tallies v1** (§6). Reason: keeps
   `needs_status`, owner chips, and `album_tracks_v1` untouched.

## 12. Open questions for Bryan (not blockers)

- Which `section` parent/children for the pilot (`turn` vs `future`)?
- Should the root ring skip children (recommended) or interleave them
  pre-order (simpler `[n`/`]n` mental model, noisier root traversal)?
- Future nested-explorer presentation (`index.md` migration) — worth a
  breaking proposal later, or is flat + breadcrumbs beautiful enough?
