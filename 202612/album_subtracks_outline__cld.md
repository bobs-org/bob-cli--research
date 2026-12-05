# Album subtracks: turning a flat choice list into an outline you can read

_Researcher: cld · 2026-12-05 · Task: `bob#^album-subtracks`_

## TL;DR

**Verdict: yes, build it.** It needs a few changes to the requirements, called out in
§6. The feature is small if the outline is stored once, in the right place, and every
other surface reads it from there.

The recommendation in one paragraph:

> A choice may name an earlier choice of the same field as its `parent`. To do that, its
> label becomes a two-key mapping, `{label, parent}`. **The YAML order of a field's choices
> is the outline order.** Each child is declared inside its parent's block, so the
> outline is always a valid depth-first (pre-)order. Every walk, index, ring, and picker
> that already uses declared order stays correct without changes. Subtracks live at
> `<album>/tracks/<field>/<ancestor keys…>/<key>.md`, next to their parent's page. **A
> parent track is a chapter.** It renders its own records, then each subtrack as a
> section with that subtrack's records one heading level deeper, recursively. So
> `tracks/section/what.md` reads as the whole "What is SASE?" part of the post. The
> `[n` / `]n` ring stays the whole field in outline order (book order). `↑` and
> `parent:` always point to the page one level up. Only single-value Choices fields can
> nest. A malformed outline holds that field's tracks, so a typo never moves files. Albums
> without parents render byte-for-byte as they do today.

For the first use case this changes one YAML block in `sase_blog_zettel.md`. The next
sync makes one commit: 9 subtrack pages move under `what/`, `what.md` grows from 6
zettels to 45, and one neighbour's walk line changes. That adds about 21 KB to 223 KB of
tracks (+9%).

---

## 1. What was asked, and the evidence behind it

From `~/bob/bob.md` `^album-subtracks`:

1. Any choice should be able to name another choice of the same field as its parent.
2. Subtracks are rendered at `~/bob/<album>/tracks/<parent_track>/<track>.md`.
3. The parent track's generated file (`…/tracks/<parent_track>.md`) renders all of its
   subtracks "appropriately".
4. A new glossary term, "album subtrack" (aka "subtrack").
5. First use case: the `section` field of `[[sase_blog_zettel]]`, to organize
   sub-sections.
6. Subtracks nest recursively.

The vault already shows the need. Today `sase_blog_zettel/tracks/section/what.md` holds 6
zettels. One of them, *SASE is many abstractions*, has the claim **"The sub-sections
below each describe one of these abstractions."** There are no sub-sections below. The 9
abstraction sections (`macros`, `the_agent_cli`, `memory`, `turn`, `gate`, `plan`,
`project`, `tools`, `automation`) are flat siblings of `what`. The YAML hints at the
outline only through ordering: they are declared right after `what`. The author wrote the
outline down, but the data model can't hold it.

## 2. Is this a good idea? (critique)

**Yes, for three reasons.**

- **It turns tracks into a drafting surface.** Tracks were built so you could "read one
  slice of an album as one beautiful page" (`plan:202612/album_tracks.md`). A blog post
  has chapters with sections. A flat track can show one section but not a chapter.
  Subtracks let `what.md` become the draft of a whole part of the post, in order. Nothing
  else in Bob does that.
- **The cost lands where the machinery already exists.** `bob albums sync` already scans
  `tracks/` recursively (`tracks_sync.rs` `scan_track_directory`). It already guards
  creation of nested parent directories, and it already deletes bob-written orphans with
  a preimage guard. A re-parent is therefore a create plus a guarded delete that the
  transaction already supports.
- **The first use case is real and needs nothing new.** The existing YAML order of
  `section` is already a valid outline (§7). Adding parents changes no walk order and no
  index order.

**Where I push back:**

- **The nested file paths are the least valuable part and the most costly.** The value
  is in the parent page and the outline. The paths are cosmetic: they show the outline
  in the file explorer and on GitHub. But they make a choice's page move whenever its
  parent changes, so links that other notes hold to the old path break. They also force
  path-parsing changes in three plugin modules. I keep them because you asked for them
  and the cost is moderate (§5.4). This is the first thing I would reverse if re-parent
  link breakage starts to bite.
- **Don't let the hierarchy spread to tallies and grouping in v1.** "Any choice can have
  a parent" includes `status`. Rolling status counts up a tree, nesting the
  `[!records]` index, and nesting the PDF edition's chapters are all reasonable. They
  are also separate contracts with their own plugin recognizers. v1 should change track
  pages and nothing else that is visible (§9).
- **Keep complexity in check.** The albums module is already about 28k lines. The design
  below avoids a second ordering system on purpose. Outline order *is* declared order,
  enforced by validation, so no consumer needs to learn tree sorting.

**Alternatives I rejected:**

| Alternative | Why not |
| --- | --- |
| A second field (`subsection`) beside `section` | No containment, so subsection values aren't scoped to a section. You enter data twice, and there is no chapter page. |
| Path-encoded keys (`what/macros`) | Changes the stored record value, breaks the path-safe key rule (`/`), and means re-parenting rewrites every record. |
| A nested YAML tree (`what: {label, values: {macros: …}}`) | Order is correct by construction, but every flat `values[key]` lookup breaks (plugins read labels from frontmatter), `bob albums update` span edits get much harder, and re-parenting becomes a cut-and-paste of a block instead of editing one word. |
| The outline lives in a prose note that zettels link into | The walk, index, tracks, and pickers all need the outline. A link field can't mint tracks, and it moves the taxonomy out of the schema that owns it. |
| Flat files plus `parent:` frontmatter only | A strong runner-up (§5.4). It keeps paths stable when re-parenting, but loses the visible outline you asked for. |

## 3. What exists today (verified)

| Fact | Where | Why it matters |
| --- | --- | --- |
| Choices are `values: {key: label}`. A non-string label is a schema **error** (`InvalidChoice`), and unknown field keys are rejected. | `src/native/records/schema.rs` `parse_field_kind`, `reject_unknown_keys`, `FIELD_KEYS` | Any in-schema syntax fails closed on an older bob (§5.10). |
| `RecordChoice { value, label }`. Consumers iterate `FieldKind::Choices` in declared order. | `schema.rs:561+` | Making declared order *the* outline keeps every consumer correct. |
| Top-level album keys (`walk_by`, `index_group_by`, `tracks`) are parsed one by one. Unknown top-level keys are ignored. | `albums/mod.rs` `parse_album_declaration`, `parse_tracks_selection` | A top-level syntax would be ignored by an old bob, which would then churn files (§5.1). |
| An invalid `tracks:` **holds** the album's tracks: no creates, updates, or deletes. | `albums/mod.rs`, `docs/records.md` "Album tracks" | The precedent for "a typo never moves a page". |
| Track path is `<stem>/tracks/<field>/<key>.md`. The `is_album_tracks_path` predicate matches anything under `<stem>/tracks/`. | `albums/tracks.rs` `track_path`, `is_album_tracks_path` | Scanner exclusions already cover nested pages. |
| The track tree scan is recursive. Creation guards walk up through nested directories to `tracks/`. | `albums/tracks_sync.rs:491–600` | Nested writes and orphan deletes already work. |
| The walk line is `‹ prev · ↑ album · next ›`. The ring is all choices of the field, wrapping. | `track_render.rs` `render_track_walk_line` | Only the `↑` arm and nested paths change. |
| Body headings demote by one: H1/H2→H3 … H5→H6, H6→bold. | `track_render.rs` `demote_and_neutralize` | Generalizes to a depth offset (§5.5). |
| Trailer is `bob:track v1`. Any other version classifies as `edited` (never written) or, for an orphan, as hand-made. The `parent` commit kept v1 for exactly this reason. | `track_render.rs` `classify_track`, `classify_orphan`; commit `2448cc67` | Subtracks must stay on **v1**. A version bump would freeze every existing page as `edited`. |
| Tracks gained `parent: "[[album]]"` yesterday. Note snapshots hop through `album:`, not `parent:`. | commit `2448cc67`, `note_snapshot/classify.rs` | A subtrack can point `parent` at its parent track without breaking attribution. |
| Plugin track recognizers require **exactly 4 path segments**. | bob-plugins `249ze-track-card-model.js` `trackCardParsePath`, `296l-plugin-nav-groups-track.js` regex, `241l-plugin-album-data.js` `albumIsTrackPath` (shape rule before the first report) | Until the plugin learns depth, nested pages fail open: no card, stored header visible. That is safe but plain. |
| `trackCardLocalValueLabel` already accepts `values[key].label` as well as a string. | bob-plugins `249ze-track-card-model.js:149–158` | The mapping form is already tolerated where the card reads labels locally. |
| Size: 72 track pages, 222,933 bytes. Section tracks are 35,888 bytes. The 9 would-be subtracks are 20,658 bytes. | measured in `~/bob` | Copying the subtree into `what.md` costs about 21 KB, far below the 5 MB reopen line in `decisions:album-tracks-are-stored-projections`. |

## 4. Governing decisions

- `decisions:album-tracks-are-stored-projections`: subtracks are tracks. They are stored,
  owned by Bob, and read-only, and `bob albums sync` is their only writer. Capture and
  `bob records` never write them. Parent pages store their subtree; nothing is painted
  in at render time.
- `decisions:tree-notes-walk-sibling-rings-and-tour-their-parents`: the precedent for
  tree-shaped notes. **I deliberately depart from it** for `]n` (§5.6) and say why. Its
  rule that "the rail is the card's floor" still applies.
- `decisions:cabinets-absorb-catalogs-at-render-time`: the Track Card's Records and Tracks
  cabinets may draw the outline. The stored bytes stay Bob's, and nothing hides without
  a working card.
- `decisions:capture-keystrokes-have-latency-budgets`: capture never renders or reads
  tracks. The optional completion detail (phase 3) uses the schema that is already
  parsed, with a bench before and after.
- `decisions:mac-capture-is-a-thin-client`: Mac Capture needs no change.
- `decisions:hidden-walk-marks-refresh-on-show`: lazy refresh stays as it is.
- `decisions:reference-ids-follow-file-stems` and `decisions:vault-root-is-path-canonical`:
  keys are identity and paths are canonical. A subtrack's identity is still its choice
  key. Its path now also encodes its ancestors, which is the trade-off in §5.4.
- `decisions:bob-cli-releases-ride-a-daily-train`: every CLI and JSON change here is
  additive, so no `!`. There are no `Cargo.toml` or `CHANGELOG.md` edits.

## 5. Design questions, options, and choices

### 5.1 Where does a choice's parent live?

| Option | Shape | Old bob on another host | Plugins | Verdict |
| --- | --- | --- | --- | --- |
| **A. Mapping-form choice** | `macros: {label: 📜 …, parent: what}` | Rejects the schema (`InvalidChoice`). The album is held and capture refuses: **fails closed**. | The card already reads `.label`. Schema JSON adds `parent`. | **Chosen** |
| B. Field-level `parents:` map | `section: {values: {…}, parents: {macros: what}}` | Rejects the unknown field key, so it also fails closed. | Unaffected | Separates a choice from its parent and repeats keys. |
| C. Top-level album key | `outline: {section: {macros: what}}` | **Ignored.** The old bob renders flat, deletes the nested pages, and recreates flat ones. **Churns** on every sync until all hosts upgrade. | Unaffected | Rejected: during version skew it fails open into churn. |
| D. Nested YAML tree | `what: {label, values: {macros: …}}` | Fails closed | Every `values[key]` lookup breaks | Rejected (§2) |

A matches the task's wording, "a choice specifies its parent", word for word. It keeps
the flat key namespace that record values already use, and its fail-closed behaviour is
the safer one. It also gives choices a natural place for later metadata, such as a
per-choice summary.

**Grammar.** A choice entry is either `key: <label string>` (unchanged) or
`key: {label: <string>, parent: <key>}`. `label` is required. `parent` is optional and
names another key of the same field. Any other key is a schema error, which matches the
schema's existing strictness. Bob's writers emit block style. Hand-written flow style is
accepted, but labels containing commas must be quoted in flow style. The schema semantic
digest (`field_kind_semantic_json`) includes `parent` **only when present**, so albums
without parents keep their digests.

### 5.2 Ordering: the outline is the declared order

**Rule:** a choice with a parent is declared inside its parent's block: after the parent,
and before the next choice that is not a descendant of that parent. So the YAML order of
a field is always a valid pre-order of its outline.

**Check:** one pass with a stack. A top-level choice resets the stack to itself. A child
pops the stack until its parent is on top, then pushes itself. If the parent is never on
the stack, the outline is invalid. Self-parents and cycles can't happen, because a
parent must already be open above its child.

**Why it matters:** every surface that already uses declared order stays correct with no
changes:

- the record walk (`walk::project_walk`);
- `index_group_by` headings;
- the track ring;
- the PDF edition's chapter order;
- capture completion order;
- the Schema Card and Record Card pickers.

The YAML also reads as the outline.

**Error example:**

```text
warning album_choice_parent_invalid  sase_blog_zettel.md:34  record.fields.section.values.memory.parent
  memory's parent `what` is not open here: declare memory directly under what's block
  (after what or one of its subtracks), or change its parent.
  Section tracks are held until this is fixed.
```

### 5.3 Which fields can nest?

**Single-value Choices fields only (`list: false`).** This is the same test as `walk_by`
and `index_group_by`. On a list field, one record can sit in two subtrees, so a parent
page would render it twice, or need a "see above" rule that adds machinery the first use
case doesn't need. A `parent` on a list field raises `album_choice_parent_invalid` ("parents
need a single-value choices field") and holds that field's tracks. That is
explicit, never a silent no-op. List-field outlines can be a follow-up with a defined
dedupe rule (first occurrence in outline order renders; later ones are a one-line
cross-reference).

### 5.4 File layout

```text
sase_blog_zettel/tracks/section/
  intro.md
  what.md                ← the chapter: 6 own zettels + 9 sections (45 zettels)
  what/
    macros.md            ← subtrack (depth 1)
    the_agent_cli.md
    memory.md
    memory/…             ← depth 2 would go here, recursively
    turn.md  gate.md  plan.md  project.md  tools.md  automation.md
  how_i_use_sase.md
  not_ready.md  slop.md  future.md  close.md
```

The path is `<album>/tracks/<field>/<k1>/…/<k_{n-1}>/<k_n>.md`. I read your
`<parent_track>` as "the parent track's path without `.md`". That path keeps the
`<field>` segment, because an album can track several fields.

- **Unique.** Choice keys are unique per field, so a path is unique. The existing
  key-safety rules (64 bytes, reserved characters, ASCII case twins) apply to every
  segment.
- **Re-parenting moves a page and its subtree.** Sync writes the new paths and deletes the
  old bob-written paths in the same guarded transaction. A hand-edited old page stays
  where it is and raises `album_track_orphan`.
  - **Recommendation:** sync also removes `tracks/` directories that the move leaves
    empty. Git doesn't carry empty directories, so leaving them would make hosts
    disagree.
- **Cost, stated plainly.** A link from a hand-written note to a moved subtrack breaks.
  Bob's own links (walk lines, section links) are regenerated in the same sync. In
  hand-written notes, link to the record or the album rather than a track. Link repair on
  move is a **non-goal** for v1.
- **Runner-up.** Flat files (`tracks/section/macros.md` with `parent: [[…/what]]`) never
  move and need no plugin path changes. If re-parent breakage bites, switching to them is
  essentially a change to `track_path` plus the plugin recognizers. I'd record that as
  the decision's "reopens when".

### 5.5 What a parent page renders: the chapter

| Option | Reads as | Verdict |
| --- | --- | --- |
| Links only: own records plus a list of subtracks with counts | A table of contents. You click through 9 pages to read the chapter. | Too thin. `]n` already does this. |
| **Full nesting: own records, then each subtrack as a section with its records one level deeper, recursively** | **The chapter: the actual draft of "What is SASE?" in order** | **Chosen** |
| Both: a stored contents list in the header, plus full nesting | Duplicates the Outline pane and needs a new header grammar for the card to recognize | Use the Track Card's cabinets instead (§8, phase 2) |

**Membership is inclusive.** A parent page contains every record whose value is the
parent or any descendant. Its tally counts all of them.

**Order:** the parent's own records come first (album walk order), then each child in
declared order, each laid out the same way. With `walk_by` on the same field, **a parent
page reads exactly like pressing `]n` from its first record**. That is a nice invariant
to pin in a test.

**Heading levels follow the outline.** Let `k` be how far below the page a record's track
sits: 0 for the page's own records, 1 for its children, and so on.

- A subtrack section heading is `H(1+k)` for `k ≥ 1`.
- A record heading is `H(2+k)`.
- A record body heading of level `L` becomes `H(max(L,2)+1+k)`.
- Anything past H6 becomes a bold paragraph.

When `k = 0` this is exactly today's rule, so **leaf pages and fields without parents are
byte-identical** (no churn).

| k | Section | Record | Body `##` (e.g. `## Notes`) |
| --- | --- | --- | --- |
| 0 (own) | n/a | H2 | H3 |
| 1 | H2 | H3 | H4 |
| 2 | H3 | H4 | H5 |
| 3 | H4 | H5 | H6 |
| 4 | H5 | H6 | bold |

Deep outlines degrade to bold paragraphs. They never break. The Obsidian Outline pane and
the PDF bookmarks from `bob ref create` become a real tree.

**Section block.** It mirrors the record block, so the page uses one visual language:

```markdown
## 📜 Prompt language (macros)

[[sase_blog_zettel/tracks/section/what/macros|↓ Section]] · 6 zettels · 🌱 6 seed

### Agent Control Flow

[[sase_blog_zettel/agent_control_flow|↗ Zettel]] · 🌱 Seed · Added 2026-11-20

> [!quote] Claim
> Agent control-flow (i.e. coordination with other agents) should be able to be …
```

- `↗ <Record label>` already means "open the source". `↓ <Field label>` means "open this
  section's own page". It pairs with the `↑` arm on that page.
- The field label (`Section`, `Category`) speaks the album's own words, the same way
  `↗ Zettel` does.
- An empty subtrack still gets its section: `↓ Section · No zettels yet`. In a draft
  outline, an empty section shows what is still to write.
- The tally reuses `index::tally_text`.

**Header sentence on a parent page:** "Every zettel in [[sase_blog_zettel|SASE Blog
Zettel]] whose Section is 🧱 What is SASE? **or nested under it**." A leaf keeps today's
wording.

### 5.6 Walk line, ring, and `↑`

- **The ring is the whole field in outline (book) order, wrapping.** This is today's ring;
  only the paths change. `]n` from *What is SASE?* goes to *Prompt language*, then *Agent
  CLIs* … *Config*, then *How I use SASE*. You read the post page by page.
- **`↑` is always the page one level up:** the parent track for a subtrack, and the album
  for a top-level track. Frontmatter `parent` is the same link. Invariant: **`↑` ==
  `parent:`**. That holds for records and albums too.
- `[N` / `]N` keep jumping between tracked fields.

**Why I depart from `decisions:tree-notes-walk-sibling-rings`.** That decision makes `]n`
a sibling ring under one parent, which suits areas and projects you browse. Tracks are
for reading, and a sibling ring would wrap *Config* back to *Prompt language* instead of
moving on to the next part of the post. The structure is still reachable: `↑` goes up a
level, and the Tracks cabinet (phase 2) shows siblings as a tree. The walk line keeps its
fixed three-arm grammar, even when `‹` and `↑` both point to the parent (as on a first
child). Predictable beats clever here.

### 5.7 Subtrack frontmatter

```yaml
---
parent: "[[sase_blog_zettel/tracks/section/what]]"   # the parent track, exact path
type: "[[track]]"
album: "[[sase_blog_zettel]]"
track_field: section
track_value: macros
title: 📜 Prompt language (macros)
aliases:
  - SASE Blog Zettel · Section · 📜 Prompt language (macros)
---
```

- **No new keys.** The ancestor chain is in the path, and `parent` names the parent page.
  The card's path-versus-frontmatter check extends naturally: `parent` must equal the
  path-derived parent track.
- `album:` stays the identity hop for note-snapshot attribution, which already reads it.
- Pointing `parent` at the track rather than the album also keeps subtracks out of
  anything that treats `parent: [[album]]` as album membership.

### 5.8 Counts and JSON (all additive)

`bob albums list|check -f json`:

- **Capability:** `album_subtracks_v1`.
- **`tracks.items[]`** gains:
  - `parent`: a key, or `null`;
  - `depth`: 0 for top-level;
  - `direct`: records whose value is exactly this key.

  `count` keeps its documented meaning, "the page's member count", which is now inclusive.
  So an older plugin shows a full chip for a parent whose own records are empty, never a
  misleading dashed one. `latest` and `breakdown` cover the page's members too. Items stay
  in declared (= outline) order, and `path` is the nested path. The plugin's ring and
  rail, which walk `items[].path`, therefore get the right order for free.
- **`tracks.fields[]`** gains `subtracks`: the number of nested tracks in the field.
- **Schema JSON** (the `fields[].values[]` rows the Record Card reads) gains `parent`
  when it is set.
- **New finding:** `album_choice_parent_invalid` (warning; holds that field's tracks).
  The message says which case applies: unknown parent, parent not open (an ordering
  problem), or a list field.

### 5.9 Failure modes

| Situation | Behaviour |
| --- | --- |
| Malformed choice mapping (missing `label`, non-string `parent`, unknown key) | Schema error, as for a non-string label today. The album is invalid and its tracks are held. |
| Unknown parent, parent not open, or parent on a list field | `album_choice_parent_invalid` warning. **That field's tracks are held.** Walk, index, and capture are unaffected, because order is still declared order. |
| A parent choice is deleted while children still name it | Unknown parent, so the field is held. No burst of moves. |
| A child is re-parented | New pages are created and old bob-written pages deleted, all guarded. Emptied directories are removed. |
| A parent page was edited by hand | It stays `edited`. Its subtrack pages are still written. |
| Outline deeper than H6 allows | Headings become bold paragraphs. Files still work at any depth. |

### 5.10 Rollout across hosts

An older bob reads mapping-form choices as a schema error. On a host that hasn't
upgraded, `sase_blog_zettel` is then held: no sync writes, and capture to
`@sase_blog_zettel/` and `bob records` refuse with the schema error. Nothing is corrupted
or churned.

**Caution, same shape as `bob albums tidy`:** add the first `parent:` only after every
host that runs bob (athena, apollo, and the Mac's capture bob) has the release.

Keep `TRACK_VERSION` at 1. A version bump would make the new bob classify every existing
page as `edited`, the same trap commit `2448cc67` avoided.

## 6. Changes I'm making to the requirements

1. **R2, path:** `<album>/tracks/<field>/<ancestors…>/<key>.md`. The `<field>` segment
   stays, and `<parent_track>` is read as the parent page's path without `.md`.
2. **R1, "any choice … as a parent", gains an ordering rule:** a choice must be declared
   inside its parent's block in the YAML. This rules out cycles by construction, makes
   the YAML read as the outline, and means no consumer needs tree sorting. A violation
   holds that field's tracks, with a message that says how to fix it.
3. **R1 is narrowed to single-value Choices fields** for v1, the same test as `walk_by`.
   List-field parents warn and hold. A follow-up can add them with a defined dedupe rule.
4. **R3, "rendered appropriately", means full nesting.** The parent page contains its
   whole subtree, with heading levels that follow the outline. Not just a list of links.
5. **New: `]n` stays book order across the whole field, and `↑` goes to the parent
   track.** I'm not adopting the tree-notes sibling ring (§5.6).
6. **New: a subtrack's `parent:` is its parent track,** not the album. `↑` and `parent`
   always agree.
7. **New: the hierarchy affects track pages only in v1.** Album tallies, the `[!records]`
   index, record walk lines, and the PDF edition are unchanged. They stay correct because
   order is still declared order, and they get nesting in phase 3.
8. **New: rollout caution.** Every host upgrades before the first `parent:` is written.

## 7. Worked example: `sase_blog_zettel`

**The YAML change.** Order is unchanged, because today's order is already a valid outline:

```yaml
    section:
      required: true
      values:
        intro: 🪝 Intro
        what: 🧱 What is SASE?
        macros:
          label: 📜 Prompt language (macros)
          parent: what
        the_agent_cli:
          label: 🤖 Agent CLIs
          parent: what
        memory:
          label: 🧠 Memory
          parent: what
        turn:
          label: 🔁 Turn < Session < Clan < Tribe
          parent: what
        gate:
          label: 🚦 Gates
          parent: what
        plan:
          label: 🎨 Artifacts
          parent: what
        project:
          label: 💾 VCS
          parent: what
        tools:
          label: 🛠️ Tools + Compute
          parent: what
        automation:
          label: ⚙️ Config, Plugins, and Services
          parent: what
        how_i_use_sase: 🔍 How I use SASE
        not_ready: 🛑 Why SASE is still NOT ready?
        slop: 🗑️ Defining "AI Slop"          # candidate: parent: not_ready? (your call)
        future: 🔮 Future Work
        close: 🏁 Conclusion
```

**What the next `bob albums sync` does,** all in one `albums: sync (N notes)` commit:

- creates 9 pages under `section/what/`;
- deletes the 9 flat pages, which are bob-written and preimage-guarded;
- rewrites `what.md`, which grows from 6 to 45 zettels;
- rewrites `how_i_use_sase.md`, because its `‹` arm now points to `what/automation`.

Record walk lines, the `[!records]` index, the status tracks, and every other album stay
byte-identical.

**The top of `what.md`:**

```markdown
[[sase_blog_zettel/tracks/section/intro|‹ 🪝 Intro]] · [[sase_blog_zettel|↑ SASE Blog Zettel]] · [[sase_blog_zettel/tracks/section/what/macros|📜 Prompt language (macros) ›]]

> [!track] 45 zettels · 🌱 45 seed
> Every zettel in [[sase_blog_zettel|SASE Blog Zettel]] whose Section is 🧱 What is SASE? or nested under it.
> Generated by `bob albums sync` — edit the zettels, not this page.

## Breadth and Depth
…(6 own zettels at H2, exactly as today)…

## SASE is many abstractions

[[sase_blog_zettel/sase_is_many_abstractions|↗ Zettel]] · 🌱 Seed · Added 2026-11-16

> [!quote] Claim
> SASE is an aggregate of useful abstractions. The sub-sections below each describe one of these abstractions.

…

## 📜 Prompt language (macros)

[[sase_blog_zettel/tracks/section/what/macros|↓ Section]] · 6 zettels · 🌱 6 seed

### Agent Control Flow
…
## 🤖 Agent CLIs

[[sase_blog_zettel/tracks/section/what/the_agent_cli|↓ Section]] · 4 zettels · 🌱 4 seed
…
```

"The sub-sections below" now really are below.

**The header of `what/macros.md`:**

```markdown
[[sase_blog_zettel/tracks/section/what|‹ 🧱 What is SASE?]] · [[sase_blog_zettel/tracks/section/what|↑ 🧱 What is SASE?]] · [[sase_blog_zettel/tracks/section/what/the_agent_cli|🤖 Agent CLIs ›]]

> [!track] 6 zettels · 🌱 6 seed
> Every zettel in [[sase_blog_zettel|SASE Blog Zettel]] whose Section is 📜 Prompt language (macros).
> Generated by `bob albums sync` — edit the zettels, not this page.
```

## 8. Making it beautiful in Obsidian (bob-plugins)

The stored page already reads cleanly in Source mode, on GitHub, and in a PDF. The card
adds the following:

- **Divider tile with a sub-tab.** A subtrack's divider gains a second, smaller tab
  offset under the first, like a binder's sub-divider. That way the form, not just the
  hue, says "subtrack" in grayscale and forced-colors.
- **Kicker breadcrumb:** `TRACK · SASE Blog Zettel · Section › 🧱 What is SASE?`. Each
  crumb links, and only the album crumb truncates (today's rule).
- **The Records cabinet becomes an outline.** Section rows (identified by the `↓` meta
  line) carry their record rows indented below. A click scrolls to that exact heading.
  `↗` stays on records only.
- **The Tracks cabinet is a tree:** indentation and inclusive counts, with the current
  choice and its ancestors filled in the album hue. A chip is dashed only when the whole
  subtree is empty.
- **Rail:** `SASE Blog Zettel · Section › What is SASE? · 3 of 16`. It follows the report's
  outline-ordered items, so the step order needs no new logic.
- **Recognizers:**
  - `trackCardParsePath`, the nav-groups regex, and `albumIsTrackPath`'s pre-report shape
    rule accept ≥ 4 segments, with every segment after the field being a key.
  - The header recognizer accepts "or nested under it" and an `↑ <parent label>` arm
    that points to the parent track.

Until this ships, nested pages fail open: native Properties and the stored header show,
which is correct but plain. The parent page's card also fails open on the new sentence.
That is safe, but I'd ship phases 1 and 2 in one epic with one real-Obsidian acceptance
run.

## 9. Phased plan

**Phase 1 — bob-cli (the contract).**

- `schema.rs`: `RecordChoice.parent: Option<String>`. Parse the mapping form strictly.
  The semantic digest includes `parent` only when present.
- `albums/mod.rs`: the outline check from §5.2 and the list-field check. Add
  `album_choice_parent_invalid` and hold the affected field.
- `tracks.rs`: nested `track_path(stem, field, &chain)`. Membership becomes inclusive,
  with a direct count and depth. Add `album_subtracks_v1` and the JSON additions.
- `track_render.rs`:
  - depth-offset heading demotion and the section block;
  - the `↑` arm and `parent:` point to the parent track;
  - the "or nested under it" sentence.
- `tracks_sync.rs`: remove emptied `tracks/` subdirectories inside the guarded
  transaction.
- `albums update`: mapping-form choices must **refuse safely** (clear message, no
  corruption) for relabel, remove, and reorder. Full support comes in phase 3. This is
  the one place I couldn't verify today's behaviour, so it needs an explicit test.
- **Tests:**
  - golden files for a parent page and a subtrack;
  - a property test that albums without parents render byte-identically;
  - a re-parent move;
  - invalid-outline holds;
  - depth clamping;
  - "parent page == `]n` order";
  - `render(tidy(x)) == render(x)` still holds.
- **Docs:** a "Album subtracks" subsection in `docs/records.md` (anatomy, rules, rollout
  caution) and an updated `bob albums sync` long help. Memory work per §10, done through
  `/sase_memory_write` with your approval.

**Phase 2 — bob-plugins (the Track Card).** Everything in §8, plus extending
`scripts/obsidian-track-ui-e2e.cjs` with a nested fixture: a parent page with sections,
a depth-2 subtrack, `]n` across depth, `↑`, and the outline in the Records cabinet.

**Phase 3 — the outline everywhere else (separate contracts).**

- `[!records]` index nesting for an `index_group_by` field with parents, plus the Album
  Card recognizer;
- the Record Card track chip with a breadcrumb;
- capture completion detail (`in 🧱 What is SASE?`), benched;
- Schema Card "Parent" picker and a `bob albums update` `choice.parent.set` op;
- nested chapters in the album PDF edition;
- list-field outlines with the dedupe rule.

## 10. Memory

**Glossary draft for a new "Album Subtrack" strand (aka subtrack):**

> An Album Subtrack is an [[album-track]] whose choice names another choice of the same
> single-value Choices field as its `parent` in the album schema
> (`key: {label: …, parent: <key>}`). It lives in its parent track's folder, at
> `<album>/tracks/<field>/<ancestor keys…>/<key>.md`, beside the parent page. Subtracks
> nest recursively. A field's choices form an outline whose order is the declared order,
> so each choice is declared inside its parent's block. A **parent track** is a chapter:
> it renders its own records, then each subtrack as a section with that subtrack's
> records one heading level deeper, so the page reads the whole subtree in `]n` order. A
> subtrack's `parent:` and its walk line's `↑` name its parent track. `[n` / `]n` step
> through the whole field in outline order. `bob albums sync` writes subtracks like any
> track, and re-parenting a choice moves its page. An invalid outline holds the field's
> tracks. Not a record, a nested record folder, a sub-album, an index group, or a list
> field. See [[album-track]], [[album-note]], [[track-card]].

**Also:**

- Amend `glossary:album-track`: the path now includes ancestors, and `↑` / `parent` name
  the parent page.
- Mint a decision record, **"Album Subtracks Follow The Declared Outline"**:
  - **Claim:** parent-on-choice, declared order is the outline, parent pages store their
    subtree, book-order ring.
  - **Rejected:** a top-level map (churn under version skew), a nested YAML tree, links
    only, sibling rings.
  - **Cost:** re-parent moves pages; parent pages duplicate record bytes.
  - **Reopens when:** re-parent link breakage, after which flat paths take over; or
    list-field outlines are needed.

## 11. Risks

| Risk | Mitigation |
| --- | --- |
| Version skew across hosts | Fails closed (§5.10). The documented "upgrade first" caution. |
| Re-parenting breaks hand-written links to a subtrack | Documented as a non-goal. Flat paths are the recorded fallback. |
| Parent pages duplicate record bytes | +21 KB for the first use case. Proportional to depth × records, and far below the 5 MB reopen line. |
| Deep outlines run out of heading levels | Clamp to bold paragraphs. Files work at any depth. |
| Older plugin misreads section H2s as records in the Records cabinet | Harmless: it scrolls to the heading. Ship phases 1 and 2 together. |
| `bob albums update` on mapping-form choices | A safe-refusal test is required in phase 1. |
| Empty directories after a move | Removed in the same transaction. |

## 12. Open questions for you

1. Should `slop` be a subtrack of `not_ready`? Your claims suggest it might. This is
   purely a data choice.
2. Is the `↓ Section` caption under each section heading right, or would you prefer
   `↓ Subtrack`? I recommend the field label, because it uses the album's own words.
3. Is it fine for `[!records]` index nesting to wait for phase 3? The album note keeps
   its flat section groups until then, in the same order.

## 13. Recommended solution

Ship **phases 1 and 2 as one epic:**

- **Schema:** mapping-form choices `{label, parent}` on single-value Choices fields. The
  declared YAML order is the outline, checked in one stack pass. A bad outline holds
  only that field's tracks, with a teaching message.
- **Files:** `<album>/tracks/<field>/<ancestors…>/<key>.md`, written only by
  `bob albums sync`, still `bob:track v1`. Re-parenting is a guarded move, and emptied
  directories are cleaned up.
- **Pages:** leaf pages are unchanged. A **parent page is the chapter:** its own records,
  then each subtrack as a section block with `↓ <Field>` and a tally, and records one
  heading level deeper, recursively, clamped at H6. Header: "… or nested under it".
- **Navigation:** the `]n` ring stays the whole field in book order. `↑` and `parent:`
  always name the page one level up.
- **JSON:** additive only. Add `album_subtracks_v1`; per item add `parent`, `depth`,
  `direct`, and an inclusive `count`; per choice add `parent` in the schema JSON.
- **Obsidian:** the sub-tab divider, kicker breadcrumb, outline Records cabinet, tree
  Tracks cabinet, rail breadcrumb, and recognizers for nested paths.
- **Memory:** the "Album Subtrack" glossary strand, the `album-track` amendment, and the
  "Album Subtracks Follow The Declared Outline" decision record, all with your approval.
- **Rollout:** upgrade every host, then add `parent: what` to the nine abstraction
  sections. "The sub-sections below" will then be below.
