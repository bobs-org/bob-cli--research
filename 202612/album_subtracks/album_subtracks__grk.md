# Album subtracks: a choice tree on top of stored tracks

> **Research query:** How should Bob add support for "album subtracks" (the
> `^album-subtracks` task in `~/bob/bob.md`) so the feature is intuitive, reliable,
> and beautiful? Critique the plan — is it a good idea, and would a different
> approach be better? — call out any justified requirement adjustments, and end
> with a recommended solution.

## Bottom line

**Build it.** The request is the missing half of album tracks. Tracks already give
you one readable document per *choice*. Subtracks give you one readable document
per *chapter*: a parent choice that owns other choices of the same field, with
those children living as real track pages under the parent and also appearing as
chapters inside the parent's generated file.

The first use-case is exactly right. `sase_blog_zettel` is an outline-shaped album:
66 zettels, 16 `section` values, `walk_by: section`, `index_group_by: section`.
The zettel *SASE is many abstractions* already says the quiet part out loud — "The
sub-sections below each describe one of these abstractions" — while those
"sub-sections" are still sibling `section` values. Subtracks are how that sentence
becomes structure.

The plan as written is a good idea with four load-bearing clarifications. Get
those wrong and the feature fights the track contract that just shipped
(`decisions:album-tracks-are-stored-projections`). Get them right and every flat
album keeps today's bytes, paths, walk, and card.

> Ship subtracks as **the same stored Album Track species**, nested by a
> **parent pointer on the choice** (same field, scalar Choices only). Identity
> stays `(album, field, key)`. Roots keep today's path
> `<album>/tracks/<field>/<key>.md`. A child lives in the parent's folder-note
> directory, `<album>/tracks/<field>/<parent>/<key>.md`, while the parent page
> keeps its original file — the same `note.md` + `note/` pattern the vault
> already uses for every album. `bob albums sync` remains the only writer.
> Records keep one choice key. The parent page inlines descendant chapters.
> `[n` becomes the sibling ring; `[N` stays the field jump.

![Root tracks keep today's path. A child moves into the parent folder-note directory while the parent page stays put.](album_subtracks__grk_assets/path_layout.png)

*Figure 1. Where a nested track lives. Today's `what.md` and `macros.md` are
siblings under `tracks/section/`. Once `macros` names `what` as parent, `what.md`
stays and `macros.md` moves into `tracks/section/what/`. Source:
`album_subtracks__grk_assets/path_layout.mmd`, Mermaid CLI 12.0.0 under the
Highlights PDF config (SVG 572 × 953 px, fit 93.7%).*

## Critique of the plan

The six bullets in `^album-subtracks` are a sound product brief. They are not yet
a design. Read against the live track contract, four of them need tightening and
one of them would hurt if taken literally.

| # | As written | Verdict |
| --- | --- | --- |
| 1 | Any choice can name another choice of that field as a parent | **Keep**, and make it the whole schema model. Parent is a property of the *choice*, in the album's `values:` mapping. |
| 2 | Files of the form `<album>/tracks/<parent_track>/<track>.md` | **Keep the folder-note shape; keep the field in the path.** The example drops `<field>/`. That collides across fields and moves every existing root. See [A2](#requirement-adjustments). |
| 3 | All subtracks rendered in the parent track's generated file | **Keep, as inlined chapters.** The parent is still one stored projection. Immediate children become H2 chapters; their records become H3; deeper descendants nest until H6. See [A6](#requirement-adjustments). |
| 4 | New glossary term "album subtrack" (aka "subtrack") | **Keep.** A subtrack is an Album Track whose choice has a parent. Same `type: "[[track]]"`, same writer, same Track Card. |
| 5 | First use-case: `sase_blog_zettel` `section` | **Keep**, as a vault edit after the engine. Do not hardcode this tree in bob-cli. |
| 6 | Recursive nesting | **Keep, with a depth cap of 4** and a heading budget of H6. |

Would I take a different approach? I considered four, and I would not ship any of
them as v1.

| Approach | Why it loses |
| --- | --- |
| **Path keys** (`section: what/macros`) | Rewrites every record, capture draft, Base filter, and track filename. Choice keys are identity (`choice.set` already refuses renames in `src/native/albums/update/ops.rs`). |
| **A second `subsection` field** | Cannot recurse. Splits `walk_by` / `index_group_by` across two fields. The outline is one taxonomy. |
| **Record-to-record parents** | Mixes items with the outline. A zettel is a claim; a section is a chapter. The tree belongs on the schema. |
| **Flat files, tree only in render** | Simpler sync, no moves. The file explorer stays a flat list of 16 sections, and the Track Card cannot recover ancestry from the path (it is local-first: `249ze-track-card-model.js` parses identity from the path before the report). Nested paths *are* the local-first encoding. |

The folder-note path is the approach I would take even if the task had not
sketched it. The vault already has 40 `note.md` + `note/` pairs, including every
album (`sase_blog_zettel.md` beside `sase_blog_zettel/`). A parent track beside
its children is the same shape one directory deeper.

## Evidence from the vault and the code

Measured 2026-12-05 against `~/bob` and bob-cli master in this workspace, plus
bob-plugins `sase/repos/linked/bob-plugins`.

### The first-use album is an outline that cannot say so

`sase_blog_zettel.md` declares 16 `section` values, all required, all scalar.
`walk_by` and `index_group_by` are both `section`. All 66 zettels have a
section. Counts:

| Section key | Label | Zettels |
| --- | --- | ---: |
| `intro` | 🪝 Intro | 3 |
| `what` | 🧱 What is SASE? | 6 |
| `macros` | 📜 Prompt language (macros) | 6 |
| `the_agent_cli` | 🤖 Agent CLIs | 4 |
| `memory` | 🧠 Memory | 3 |
| `turn` | 🔁 Turn < Session < Clan < Tribe | 8 |
| `gate` | 🚦 Gates | 2 |
| `plan` | 🎨 Artifacts | 6 |
| `project` | 💾 VCS | 4 |
| `tools` | 🛠️ Tools + Compute | 2 |
| `automation` | ⚙️ Config, Plugins, and Services | 4 |
| `how_i_use_sase` | 🔍 How I use SASE | 2 |
| `not_ready` | 🛑 Why SASE is still NOT ready? | 1 |
| `slop` | 🗑️ Defining "AI Slop" | 2 |
| `future` | 🔮 Future Work | 9 |
| `close` | 🏁 Conclusion | 4 |

The `[!records]` index is already a paper outline. It is a *flat* paper outline.
Nesting `macros`…`automation` under `what` (the reading of "the sub-sections
below") would make `what.md` a 45-zettel chapter: 6 of its own, 39 nested. At
current body sizes that is still a small Markdown file — the album-tracks
research measured the whole vault's record bodies at ~41 KB, and this album has
only grown in count, not in bulk.

Status on this album stays flat. `seed` / `draft` / `ready` are a workflow, not
an outline. Subtracks are for Choices fields that already want `walk_by`.

### Tracks today are a three-segment identity

Verified:

| Fact | Where | Consequence |
| --- | --- | --- |
| Canonical path is `<stem>/tracks/<field>/<key>.md` | `src/native/albums/tracks.rs` `track_path` | Nested children need a new path helper. Roots must keep this function's result. |
| Scanners already accept deeper `tracks/` paths | `tracks.rs` test `eat/tracks/a/b/c.md`; `is_album_tracks_path` matches any path under `<stem>/tracks/` | Nested files stay out of stats, capture, notebooks, and prose walkers on day one. |
| Track Card identity requires **exactly four** path segments | `bob-plugins` `249ze-track-card-model.js` `trackCardParsePath` (`parts.length !== 4`) | Nested pages **do not mount a Track Card** until the parser accepts an ancestor chain. This is the same-epic plugin gate, not a follow-up. |
| Before the first album report, only four-segment paths count as tracks | `241l-plugin-album-data.js` `albumIsTrackPath` (`return parts.length === 4` when `stems.size === 0`) | Widen this to `>= 4` in the same plugin change so a nested file is never mistaken for a member. |
| Choice schema is `key: label` strings only | `src/native/records/schema.rs` `parse_field_kind`; `RecordChoice { value, label }` | A parent pointer requires mapping-form values (`label` + `parent`) while keeping the string shorthand. |
| `choice.set` allows only `label` and `emoji` | `albums/update/ops.rs` `ALLOWED: &["label", "emoji"]`; unknown keys refuse | Schema Card parent is a protocol extension of `choice.set`, capability-gated. |
| Choice keys never rename | `choice_rename_prohibited` | Parent is not identity. Reparenting moves the *file*, never the record's stored key. |
| 72 live track files, all four segments | vault glob `*/tracks/**/*.md` | No nested tracks exist yet. Reparenting `macros` is one create + one bob-owned delete. |
| 40 folder-notes already in the vault | `sase_blog_zettel.md` + `sase_blog_zettel/`, `eat.md` + `eat/`, … | `what.md` + `what/` is a familiar shape, not a new filesystem trick. |
| Excluded-files regex `/^[^/]+\/tracks\//` | `docs/records.md` | Nested paths stay excluded from search. No regex change. |
| Walk line is a flat field ring | `track_render.rs` `render_track_walk_line` | Nested tracks need a sibling ring and a parent hub. Flat fields keep today's ring. |
| JSON `items[]` is field + value + path + count | `tracks_sync.rs` `to_json` | `parent`, `children`, `depth`, `tree_count` are additive. Keep `album_tracks_v1`; add `album_subtracks_v1` so the plugin knows it can nest and send `parent`. |
| Capture never writes tracks | `decisions:album-tracks-are-stored-projections`, `decisions:capture-keystrokes-have-latency-budgets` | Subtracks add zero capture grammar. `Name @sase_blog_zettel/` with `- section:: macros` stays. |

`decisions:cabinets-absorb-catalogs-at-render-time` still governs the stored
`[!track]` header and any new `[!subtrack]` chapter callout: the bytes stay
bob's; the card hides them only while it owns the page.

`decisions:tree-notes-walk-sibling-rings` is the walk analog. Areas and projects
already walk sibling rings under a parent, with `[N` touring families. Tracks
should steal the sibling ring for `[n` and **keep today's `[N` as the field
jump**, because eat's three status tracks still need `[N` to leave `status` for
`category`. Changing `[N` to "next root" would break every flat album.

## The architecture decision

Three questions decide the design. The rest is rendering.

### 1. Where does the parent pointer live?

On the **choice**, in the album schema.

![Parent is a schema property of the choice. Records keep one section key and join exactly one leaf track; the parent inlines that leaf as a chapter.](album_subtracks__grk_assets/choice_tree.png)

*Figure 2. The outline and the zettel are different objects. `macros.parent:
what` is schema. `section: macros` on a zettel is membership. The leaf track
holds exact members; the parent track inlines those members as a chapter.
Source: `album_subtracks__grk_assets/choice_tree.mmd` (SVG 482 × 652 px, fit
100%).*

A zettel in *Prompt language* stays `section: macros`. It does not also store
`what`. Ancestor membership is derived at render time. That keeps capture, Bases
(`note.section == "macros"`), and `bob records update` unchanged.

YAML form, mixed with today's shorthand:

```yaml
section:
  required: true
  values:
    intro: 🪝 Intro
    what: 🧱 What is SASE?
    macros:
      label: 📜 Prompt language (macros)
      parent: what
```

String form stays for choices with no parent. Mapping form is required once a
choice names a parent (or, later, any other per-choice key). Compacting back to
a string when `parent` is cleared keeps the schema pretty.

Validation, all at schema parse and again at `choice.set`:

- `parent` names another key of the **same** field.
- Self-parent refuses.
- Cycles refuse (union-find over the parent map).
- Unknown parent: warn `album_choice_parent_missing`, treat the choice as a
  root so the album still loads.
- List Choices fields refuse `parent` in v1 (`adventures.slot` is already an
  overlapping membership; a tree on top of a list is a second overlapping
  model).
- Depth greater than 4: warn `album_choice_parent_deep`, ignore that parent.

A dangling parent after the parent choice is removed promotes children to roots
and moves their files back to `<field>/<key>.md`. `choice.remove` of a parent
that still has children refuses with a count ("choice is a parent of N
subtracks"), matching today's used-removal refusals.

### 2. Where does the file live?

Folder-note under the field. Figure 1 is the whole rule.

- Root: `<album>/tracks/<field>/<key>.md` — **today's path, stable**.
- Child: `<album>/tracks/<field>/<ancestor…>/<key>.md`.
- Recursive: `tracks/section/what/macros/alternations.md` with parent page
  `tracks/section/what/macros.md`.

Read the task's `<parent_track>` as the existing track identity *including the
field*: `section/what`, not `what`. Dropping the field would move all 72 live
tracks and collide the moment two fields share a key.

Reparenting is a rare schema event, like deleting a choice. Sync deletes the
bob-owned file at the old path (trailer proves Bob wrote it) and creates the
new path in the same guarded transaction that already plans track creates,
updates, and bob-owned deletes (`docs/records.md` Album tracks). An
`album_track_edited` file at the old path stays: it becomes an
`album_track_orphan` until Bryan deletes it.

Obsidian, Git, and this vault already coexist `foo.md` with `foo/`. The Track
Card parses ancestry from the extra path segments, which is what local-first
identity needs when the report is cold.

### 3. What does the parent page contain?

One stored document you can read, yank, grep, and hand to `bob ref create`.

![A parent track page is a header, then its own records as H2s, then each child as an H2 chapter with a subtrack callout and the child's records as H3s.](album_subtracks__grk_assets/parent_page.png)

*Figure 3. Parent page composition. Own records keep today's H2 + meta line.
Each child is an H2 wikilink to its own track page, a `[!subtrack]` callout, and
that child's exact-match records as H3 (the same projection engine, one heading
level deeper). Source: `album_subtracks__grk_assets/parent_page.mmd` (SVG 378 ×
590 px, fit 100%).*

Tally on a parent: **6 here · 39 nested** (exact + descendants), with the
membership sentence "whose Section is 🧱 What is SASE? or a subsection of it."
A parent with children is never the empty-track teaching page, even if it has
zero exact members.

Inline **all descendants**, not only immediate children. The task says "all
subtracks." For the first-use tree that is one level; the heading rule already
recurses (child H2 / grandchild H3 / …) and stops at H6, after which remaining
descendants are catalog rows with a teaching line. At 66 zettels this is cheap.
`bob ref create` of `what.md` then prints the chapter.

The Records cabinet lists only exact-match record H2s (the ones whose next line
is the `↗` meta line). Chapter H2s belong in a **Subtracks** reading of the
Tracks cabinet: immediate children, nested, with tree counts. Mixing them into
Records would make "SASE is many abstractions" and "📜 Prompt language" look
like the same kind of row.

## Requirement adjustments

Called out explicitly; each row changes the task as written.

| # | As written | Adjusted to | Why |
| --- | --- | --- | --- |
| **A1** | Any choice can name a parent | Any choice of a **scalar Choices** field. List fields stay flat in v1. Status-like workflow fields *may* nest but should not; the engine does not special-case them. | `adventures.slot` is already multi-membership. The first use-case is scalar `section`. |
| **A2** | `<album>/tracks/<parent_track>/<track>.md` and parent at `<album>/tracks/<parent_track>.md` | `<album>/tracks/<field>/<parent>/<key>.md` and parent at `<album>/tracks/<field>/<parent>.md`. Field stays in the path. Roots keep today's three-segment identity after `tracks/`. | Path-canonical identity (`glossary:album-track`). Cross-field collisions. 72 files would otherwise move for no gain. |
| **A3** | *(unspecified: schema shape)* | Per-choice `parent:` on a mapping-form value; string shorthand unchanged. `choice.set` grows `parent` (empty string clears). | One pointer, one writer, Schema Card can send it. Nested YAML `children:` maps duplicate declaration order. |
| **A4** | Recursive nesting | Recurse with **depth cap 4** (root + 3). Heading inline cap H6. | Paper outlines are two or three levels. Unbounded paths and headings are how this gets ugly. |
| **A5** | *(unspecified: record membership)* | A record joins **exactly one** track: its stored choice. Ancestors **inline** that track as a chapter. Records do not store ancestor keys. | Capture, Bases, and `bob records` stay. Derived ancestor membership lives in the projection. |
| **A6** | "Rendered appropriately" in the parent file | Full descendant inline: own records as H2, child chapters as H2 + `[!subtrack]` + child records as H3, deeper until H6. | A chapter you cannot read on the parent page is only a catalog. Stored projections exist so Source mode, Vim, grep, and `bob ref create` see the same document. |
| **A7** | *(unspecified: walk)* | `[n` / `]n` walk the **sibling ring** (same parent; roots under the field). `[N` / `]N` stay the **field jump**. Nested walk-line hub is the parent track; roots keep the album hub. Record `walk_by` and `index_group_by` become DFS / nested groups of the choice tree; flat fields byte-identical. | `decisions:tree-notes-walk-sibling-rings` for `[n`. Eat's `[N` from `status/liked` must still enter `category`. |
| **A8** | *(unspecified: plugin)* | Track Card path parser accepts `>= 4` segments (`field = parts[2]`, `value = last`, `ancestors = middle`). Same epic, before the vault tree edit. | `trackCardParsePath` currently returns null on a five-segment path. Nested pages would fail open to native Properties. |
| **A9** | Glossary term | Keep, plus a decision record (the parent-pointer + folder-note + inline choice is planning-time law: `decisions:decision-rules-are-read-at-planning-time`) and a `docs/records.md` § Album subtracks. Memory via `/sase_memory_write`. | The next planner must not re-litigate stored-vs-painted, and must not drop the field from the path. |
| **A10** | First use-case on `sase_blog_zettel` | Engine ships with **zero parents = today's behavior**. Vault edit of `section` parents is a last phase, after CLI + plugin. Suggested tree below is a Bryan call. | bob-cli must not own a blog outline. |

## Recommended design

### Identity

A file is a track when the whole tuple holds: `<album>.md` is a valid root
album, `<field>` is a tracked Choices field, `<key>` is a declared path-safe
choice, and the file sits at the folder-note path for that choice's ancestor
chain. Bob owns exactly those paths. Anything else under `tracks/` is an
orphan, deleted only when its trailer proves Bob wrote it.

Frontmatter stays today's keys, plus optional `track_parent` on nested pages
(the parent choice key). Roots omit it. `type: "[[track]]"`, `parent:` (the
album), `album:`, `track_field`, `track_value` unchanged. The card can mount
from path + frontmatter with a cold report.

Keep `TRACK_VERSION` at 1. Byte diff already marks pages stale; the next sync
rewrites walk lines and parent inlines. Same trick used when `parent:` (the
album) was added to track frontmatter.

### Schema and Schema Card

Engine first: YAML `parent:` on mapping-form choices.

Then `choice.set` accepts `parent` next to `label` / `emoji`. Empty string
clears. The Schema Card choice stage gains a parent picker: the other scalar
choices of this field, excluding self and descendants, with a "top-level"
clear. `=` on a track still opens the Schema Card at this field; from a
subtrack that is the natural place to reparent.

Capability `album_subtracks_v1` on `bob albums list`. Old plugin never sends
`parent` (old bob would refuse the unknown set key). New plugin sends it only
when the capability is present (`decisions:bob-cli-releases-ride-a-daily-train`
makes that skew routine). No `!` on the list JSON; `choice.set` documentation
grows additively.

### Projection

`project_track_membership` still keys exact members. A new pure function
`choice_tree(field) -> { parent, children, depth, ancestors }` feeds:

- `track_path` with the ancestor chain
- parent-page inlining
- sibling walk rings
- nested `[!records]` groups
- DFS `walk_by`
- JSON `items[]`

`render_track` takes the tree. For a leaf, bytes match today except the walk
line (sibling ring + parent hub when nested). For a parent, after own members,
each child subtree is emitted as in Figure 3. Share `albums::projection` for
record bodies; heading demotion already exists (`track_render.rs` H1/H2 → H3,
capped at H6). Child-chapter records start one level deeper than own records.

`[!subtrack]` is a new stored callout type, absorbed at render time like
`[!track]`. Fail open: Source mode, mobile, GitHub, and PDF show the chapter
breaks as Markdown.

### Walk and index

Tracks:

- `[n` / `]n`: previous / next sibling under the same parent, wrapping. On a
  flat field this *is* today's field ring.
- `[N` / `]N`: first track of the previous / next tracked field, wrapping
  across the album's fields — **today, unchanged**.
- Nested walk line: `‹ sibling · ↑ parent · sibling ›`.
- Root walk line: `‹ sibling · ↑ album · sibling ›` (today).

Records, when `walk_by` names a field that has any parent:

- Groups follow DFS: a parent's records, then each child's subtree, in
  declaration order among siblings.
- `[n` on a zettel therefore reads the blog in outline order.
- Flat fields: today's grouping, byte-identical index and walk lines.

`[n` on a *track* does not DFS into children. That matches tree notes: you walk
siblings and drill in from the catalog. Reading the whole chapter happens **on
the parent page**, which is the point of inlining.

### Cabinets and card

Track Card:

- Kicker stays `TRACK · Album · Field`. A nested page adds the parent label as
  a crumb on the dek, linking the parent track.
- Tile tab offset uses **sibling index**, not the flat field index, so a
  nested ring still has five quantized stops.
- Records cabinet (`-2`): exact members only.
- Tracks cabinet (`-1`): nested. Current choice filled; children indented
  under parents; empty choices dashed, as today.
- `＋ <Noun>` still seeds `section:: macros` (the page's own key).
- `=` still opens Schema at the field.

Album Card Tracks cabinet: the same nested chip tree. Schema cabinet choice
chips nest the same way. Records index group headings for a tracked field
already grow a hover `↗` to the track; nested groups point at the nested path.

### First-use tree (Bryan call)

Suggested `section` parents for `sase_blog_zettel`, from the album's own
outline and the "sub-sections below" claim. Roots in declaration order:

```
intro
what
  macros
  the_agent_cli
  memory
  turn
  gate
  plan
  project
  tools
  automation
how_i_use_sase
not_ready
slop
future
close
```

`what.md` becomes the 45-zettel chapter of the abstractions. `slop` stays a
sibling of `not_ready` until Bryan nests it. `status` stays flat. This YAML
edit is the last phase, after the Track Card parses five-segment paths.

### Phasing

One epic, CLI first, plugin second, vault last. No Cargo.toml version bump
(`decisions:bob-cli-releases-ride-a-daily-train`).

1. **Schema.** Mapping-form choices, `parent` validation, tests. Invalid
   parents warn; the album still loads.
2. **Track writer.** Ancestor paths, folder-note creates, bob-owned deletes on
   reparent, parent-page inline, `[!subtrack]`, sibling walk lines, additive
   JSON + `album_subtracks_v1`. Flat albums: golden-file no-ops.
3. **Index and record walk.** Nested `[!records]` groups; DFS `walk_by` when
   the field has any parent.
4. **Plugin.** Path parser `>= 4`, nested Tracks cabinet, Records cabinet
   filter, dek crumb, `[!subtrack]` absorption, Schema Card parent picker
   behind the capability.
5. **Docs + glossary + decision.** `docs/records.md` § Album subtracks,
   `docs/reference/glossary.md`, plugin track-card / albums pages, memory
   strands via `/sase_memory_write`.
6. **Vault.** Confirm the tree, set `parent:` on `sase_blog_zettel` `section`,
   `bob albums sync`, read `what.md` end to end, `bob ref create` that track.

Capture, Mac Capture, and `bob records` stay out of the epic.

## Glossary draft

**Album Subtrack** (aka subtrack)

An [[album-track]] whose choice names another choice of the same field as
parent. It is the same stored, Bob-owned, read-only page: `type: "[[track]]"`,
`bob albums sync` as the only writer, framed by a [[track-card]]. Identity is
still `(album, field, key)`. The parent pointer lives on the choice in the
album schema, never on the record. A record whose field equals this key joins
this page as an exact member; ancestor pages inline it as a chapter.

The file sits at `<album>/tracks/<field>/<ancestor…>/<key>.md`. The parent page
keeps `<album>/tracks/<field>/<parent>.md` and gains a folder-note directory of
the same stem for its children, the way an [[album-note]] sits beside its
record folder. `[n` / `]n` walk siblings under that parent; `[N` / `]N` still
jump tracked fields. Nested recursively up to four levels.

An Album Subtrack is not a new note type, a second schema field, a
record-to-record parent, or a music subtrack. See [[album-track]],
[[track-card]], [[album-note]], and [[link-walk]].

## Decision draft

**Album Subtracks Nest By Choice Parent And Folder-Note Path**
(`album-subtracks-nest-by-choice-parent`)

**Applies to.** bob-cli albums, bob-plugins Track Card and Album Card, and the
Bob vault.

**Claim.** Subtracks are Album Tracks whose scalar Choices value names another
value of the same field as parent. Roots keep `<album>/tracks/<field>/<key>.md`.
Children live in the parent's folder-note directory. Records keep one choice
key. The parent page inlines descendant chapters. `bob albums sync` is the only
writer.

**Why.** The stored parent page is the chapter you can read with plugins off.
Folder-notes match albums. Exact membership keeps capture and Bases. Rejected
alternatives: dropping the field from the path; path-shaped choice keys; a
second subsection field; record-to-record parents; render-only trees with flat
files; list-field parents in v1.

**Cost.** Reparenting moves a file. The Track Card must parse variable-depth
paths. Parent pages duplicate descendant bytes the way tracks already duplicate
records.

**Reopens when.** Write-back editing of a chapter is wanted; list-field trees
are wanted; or depth-4 outlines appear in a live album.

**Evidence.** This report; `decisions:album-tracks-are-stored-projections`;
`plan:202612/album_tracks.md` (the species this extends).

## Open questions for Bryan

1. **The first-use tree.** Is `macros`…`automation` under `what`, with `intro` /
   `how_i_use_sase` / `not_ready` / `slop` / `future` / `close` as roots, the
   outline you want? Nesting `slop` under `not_ready` is the one close call.
2. **Inline depth.** I recommend inlining all descendants on the parent (H6
   cap). Immediate-children-only would make a later grandchild invisible on
   `what.md`.
3. **Schema Card in this epic.** YAML `parent:` is enough to land the zettel
   tree. I still want the parent picker in the same epic, because reparenting
   from `=` is the intuitive gesture once more than one album uses this.

If those three go as recommended, the design above is what I would implement.

## Sources

- Task: `~/bob/bob.md` `^album-subtracks` (created 2026-12-05).
- Album: `~/bob/sase_blog_zettel.md` and 66 records under `sase_blog_zettel/`.
- Live tracks: 72 files, all `<album>/tracks/<field>/<key>.md`.
- bob-cli: `src/native/albums/tracks.rs`, `track_render.rs`, `tracks_sync.rs`,
  `src/native/records/schema.rs`, `src/native/albums/update/{ops,protocol}.rs`,
  `docs/records.md` § Album tracks.
- bob-plugins: `249ze-track-card-model.js`, `241l-plugin-album-data.js`,
  `docs/track-card.md`, `docs/albums.md`.
- Decisions read: `album-tracks-are-stored-projections`,
  `cabinets-absorb-catalogs-at-render-time`, `tree-notes-walk-sibling-rings`,
  `bob-cli-releases-ride-a-daily-train`, `capture-keystrokes-have-latency-budgets`,
  `mac-capture-is-a-thin-client`, `decision-rules-are-read-at-planning-time`,
  `vault-root-is-path-canonical`.
- Prior research (independent, earlier swarms):
  `research:202612/album_track_notes/album_track_notes.md`,
  `research:202612/track_card/track_card.md`,
  `research:202612/album_reading_editions/album_reading_editions.md`.
- Figures rendered with `@mermaid-js/mermaid-cli@12.0.0` under the Highlights
  PDF config.
