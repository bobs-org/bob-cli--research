# Album Subtracks: Design, Critique, and Implementation Recommendation

> **Research question:** How should Bob add recursive **Album Subtracks** (choices specifying another choice in the same field as a `parent`, nested subtrack files, parent-track rendering of subtracks, a new glossary term, and `sase_blog_zettel`'s `section` field as the first use-case) so the feature is intuitive, reliable, and beautiful? Is the plan sound, what alternatives exist, and which requirements should be adjusted?

## Executive summary and verdict

**Verdict: Yes — build Album Subtracks.** Hierarchical choices with recursive stored subtracks fill a genuine architectural gap in Bob's album model and cleanly resolve the outline-structure dilemma that the 2026-11-16 `sase_blog_zettel_section_schema` research could only work around.

Today, `sase_blog_zettel.md` models a two-level blog outline (`sase_blog_contents.md`) as 16 flat `section` choices. Opening `sase_blog_zettel/tracks/section/what.md` shows only its 6 overview zettels (one of which literally reads *"The sub-sections below each describe one of these abstractions"*) and stops abruptly—forcing you to hop manually across 9 separate flat files. Adding `parent:` to choice entries solves this **without touching a single record note**: records still store flat scalar keys (`section: gate`), reparenting is a one-line album schema edit, and contradictory `(section, subsection)` pairs remain structurally impossible.

### Recommended solution in six pillars

1. **Polymorphic choice entries in YAML (`string | { label, parent }`).** Top-level choices keep today's concise `key: Label` syntax (`100%` backward-compatible); child choices declare `key: { label: "...", parent: <sibling_or_ancestor_key> }` (flow or block). Keys stay flat and unique per field, records stay untouched, and canonical tree ordering is **depth-first pre-order** preserving YAML declaration order among siblings.
2. **Nested canonical paths under `<field>/`:** `<album>/tracks/<field>/<ancestor_1>/.../<parent>/<key>.md` (e.g., `sase_blog_zettel/tracks/section/what/gate.md`). Subtracks stay `type: "[[track]]"`—not a separate note species—with `parent:` linking to their immediate parent track, `album:` linking to the album, and `track_parent:` naming the parent choice key.
3. **Hybrid chapter rendering in parent tracks:** A parent track renders a rollup `[!track]` header, a compact nested `[!subtracks]` overview callout, its direct records at H2, and then every subtrack recursively inline at depth-shifted headings (`## Subtrack` → `### Record` → `#### Body`, clamping cleanly at H6 → bold) with an unambiguous `[[...|↗ Subtrack]]` meta line. Source mode, GitHub, and Highlights PDF get a complete, self-contained chapter; Obsidian absorbs the header and `[!subtracks]` overview into Track Card cabinets.
4. **Sibling-ring navigation + outline family tour** (aligning with `decisions:tree-notes-walk-sibling-rings`): `]n` / `[n` step through siblings sharing the same parent (`Intro` ↔ `What is SASE?` ↔ `How I use SASE` at top level; `Turn` ↔ `Gates` ↔ `Artifacts` inside `what`), `↑` climbs to the immediate parent track (or album for root tracks), and `]N` / `[N` tour every occupied track family across the album in outline order—rescuing singleton subtracks like `not_ready/slop.md` while remaining identical to today on flat albums.
5. **Cohesive, beautiful Obsidian UX:** Ancestor breadcrumb kicker on Track Card, a new absorbed **Subtracks** cabinet (`-3`) with scroll-to-inline + `↗` open-file controls, grouped outline rows in the **Records** cabinet (`-2`), an indented tree view in the **Tracks** cabinet (`-1`) for hierarchical fields (while flat fields remain compact chip rows), distinct album-hue chapter banners for inline subtracks, and nested `[!records]` index headings when `index_group_by` targets a hierarchical field.
6. **Additive contracts and strict safety guards:** Add `"album_subtracks_v1"` alongside `"album_tracks_v1"` in `bob albums list -f json`, keep `schema_fingerprint` byte-identical for flat schemas, guard `choice.remove` against deleting parents with children, preserve `parent` across `bob albums update` / Schema Card edits, forbid `.md`-suffixed choice keys in track paths, and deduplicate rollup counts for `list: true` fields.

---

## Critique: is this a good idea?

### Why it earns its complexity

1. **Directly completes the 2026-11-16 `section` architecture.** In `sase_blog_zettel_section_schema`, four of five researchers rejected a second `subsection` field (because Bob cannot enforce dependent enums, allowing invalid pairs like `section: demos` + `subsection: gate`) and rejected hierarchy-prefixed keys (`what_gate`, because Bob refuses key renames when an outline reorganizes). Parent-linked choices give you genuine multi-level hierarchy while keeping every record's stored value a single flat concept slug (`section: gate`). Moving `gate` under another section—or un-nesting `slop`—edits one line in `sase_blog_zettel.md` and touches **0 of 66 zettels**.
2. **Honors `decisions:album-tracks-are-stored-projections`.** That decision rejected membership-callout-only track pages because they *"leave the record bodies scattered instead of making one readable chapter."* On `sase_blog_zettel`, `what.md` (6 overview zettels) and `not_ready.md` (1 zettel) are *not* readable chapters without their subsections (39 and 2 zettels respectively). Recursive inline rendering makes `what.md` the complete *What is SASE?* chapter while keeping `what/gate.md` a laser-focused view of *Gates* alone.
3. **Generalizes beyond one album.** Any taxonomy field with natural parent/child buckets benefits immediately: restaurant cuisines (`asian` → `ramen`, `sushi`, `thai`), adventure regions/categories, book/course outlines (`part` → `chapter` → `section`), or reference topics. Albums that never set `parent:` pay **zero** visual, syntactic, or byte cost.
4. **Live vault volume stays tiny.** Measured on `~/bob` today (2026-12-05), all 72 generated track files across all 6 tracked albums total **217.7 KB** (`222,933` bytes); `sase_blog_zettel/tracks/` accounts for 22 files and **64.1 KB** (`65,601` bytes). Inlining `what`'s 9 subsections (`~20.5 KB`) and `not_ready`'s 1 subsection (`~1.5 KB`) adds **~22 KB**—bringing the entire vault's track footprint to `~240 KB`, less than **5%** of the `5 MB` reopen bar in `decisions:album-tracks-are-stored-projections`.

### Real risks, hidden traps, and how the design absorbs them

| Risk / trap | Concrete codebase evidence | How this design absorbs it |
| --- | --- | --- |
| **Missing `<field>/` in nested path** | Tracks already live at `<album>/tracks/<field>/<key>.md` (`src/native/albums/tracks.rs:235`). Dropping `<field>` collides across fields (`status` vs `section`). | Generalize canonical path to `<album>/tracks/<field>/<ancestors...>/<key>.md` (**Adjustment A1**). |
| **File vs. directory path collision on `.md` keys** | `track_key_is_path_safe` (`tracks.rs:74-126`) permits internal dots. A field with keys `foo` (file `foo.md`) and `foo.md` as a parent (dir `foo.md/`) collides on disk. | Reject choice keys ending in `.md` (case-insensitive) in `track_key_is_path_safe`, and treat any descendant of a path-unsafe ancestor as path-unsafe (**Adjustment A5**). |
| **Six hardcoded 4-segment path checks in `bob-plugins`** | Exact 4-segment splits/regexes live in `249ze-track-card-model.js:36`, `249zf0-track-card-header-region.js:321`, `241l-plugin-album-data.js:408`, `296l-plugin-nav-groups-track.js:9`, `641-album-record-link-guard.js:43`, and `551-plugin-album-schema-fallback.js:153`. | Generalize all six to `parts.length >= 4` with `ancestors = parts.slice(3, -1)` and `value = last.replace(/\.md$/i, "")`. (`bob-cli`'s `is_album_tracks_path` and Obsidian's `/^[^/]+\/tracks\//` exclusion regex already match arbitrary depth.) |
| **`bob albums update` silently clobbering `parent:` or orphaning children** | `src/native/albums/update/ops.rs` writes `choice.set` as a plain string scalar and allows `choice.remove` whenever `count == 0`. | Update `ops.rs` + `spans.rs` in Phase 1 to preserve `parent` on `choice.set`, support `parent` in `choice.add`/`choice.set`, and refuse `choice.remove` when any child references that choice (`choice_has_children`) (**Adjustment A5**). |
| **External wikilink churn on reparenting** | Because `src/native/vault_links.rs:23-46` isolates tracks from bare-name resolution, manual links to `[[sase_blog_zettel/tracks/section/gate]]` break if `gate` moves to `what/gate`. | Accepted trade-off: track pages are derived projections (most navigation flows through Album/Track/Record Cards and generated walk lines, all of which stay in sync automatically). `bob albums sync` deletes the old Bob-owned path and creates the new path atomically in one commit while leaving hand-edited files untouched (`album_track_orphan`). |
| **`H2` ambiguity & heading-depth ceiling (`H1`–`H6`)** | `trackCardMemberRows` (`249ze:664`), `trackHeaderBodyStyleLines` (`249zf0:84`), and `trackCardOpenRecordTarget` (`249zg:31`) assume every `H2` is a record section. Recursive nesting also shifts headings deeper. | Identify record vs. subtrack headings by their immediately following meta link (`↗ <Noun>` vs. `↗ Subtrack`), shift heading levels by relative depth `d`, and clamp gracefully to `**bold**` past `H6`. |
| **`list: true` parent+child duplication** | On a list-valued Choices field, one record can hold both `parent` and `child` (or two sibling children), double-counting rollups and colliding `[^stem-1]` footnotes in the parent track. | Compute rollup `count`, `breakdown`, and `latest` over **deduplicated** records across the subtree, and namespace footnotes with section-scoped prefixes when a record renders more than once in the same file. |
| **Scope creep / productive procrastination** | `sase_blog_zettel` has 66 seed zettels and `0` drafted prose sections; `sase_blog.md` still has an open `^merge-vcs-tools` task. Over-engineering drag-to-reparent Schema Card UI up front delays both shipping and writing. | Ship a crisp, clean 4-phase rollout where Phase 1 (`bob-cli` core + `sase_blog_zettel.md`) and Phase 2 (`bob-plugins` Track Card + cabinets + nav) deliver 95% of the value immediately, while advanced Schema Card reparenting UI and Highlights `-S` subtree filtering stay cleanly decoupled in later phases. |

### Alternatives considered and rejected

| Alternative | Why rejected |
| --- | --- |
| **Nested YAML `children:` tree inside `values:`** | Indentation explodes (`18+` spaces at depth 3), YAML no longer guarantees cross-branch key uniqueness, `bob albums update` (`spans.rs`, `restore.spans`, `line_by_path`) would require a ground-up rewrite, and local-first `values[key]` lookups break. |
| **Sibling `parents:` map on the field (`parents: { gate: what }`)** | Splits one choice's definition across two disconnected YAML regions; hurts readability and makes deleting a choice in Source mode prone to dangling parent entries. |
| **Slash-encoded choice keys (`what/gate`)** | Bakes mutable outline hierarchy into immutable record keys; reparenting would require migrating every record note and violates `track_key_is_path_safe`. |
| **Flat track paths (`tracks/<field>/<key>.md`) for subtracks** | Preserves static paths on reparenting, *but* rejects Bryan's explicit filesystem requirement, hides outline structure in Obsidian's File Explorer, and prevents local-first Track Card from deriving ancestor breadcrumbs from the path before the report loads. |
| **Summary-links-only parent tracks (no inline record bodies)** | Violates `decisions:album-tracks-are-stored-projections`'s chapter goal: opening `what.md` or `not_ready.md` would still leave record bodies scattered across child files, and pure container parents (0 direct records) would render no record content at all. |
| **Separate `type: "[[subtrack]]"` note species** | Duplicates note types, card registration, cabinet config keys (`cabinets.subtrack.*`), and `highlights_ref` classification for something that is structurally an Album Track with a parent (just as subprojects remain `type: "[[project]]"`). |
| **Flat pre-order `]n` / `[n` ring across all depths** | Pressing `]n` on `what.md` (which already rendered all 9 subsections inline) would land on `what/macros.md`—forcing 10 keystrokes to reach the next top-level chapter `how_i_use_sase.md`. Sibling rings match `decisions:tree-notes-walk-sibling-rings` and make chapter browsing natural. |

---

## Requirement adjustments called out

Every adjustment below modifies or sharpens one of the six bullets in `~/bob/bob.md` (`^album-subtracks`, lines 72–78):

| ID | Task requirement (`^album-subtracks`) | Recommended adjustment | Justification |
| --- | --- | --- | --- |
| **A1** | Render subtracks at `~/bob/<album>/tracks/<parent_track>/<track>.md` | Keep `<field>/` and include the full ancestor chain: `~/bob/<album>/tracks/<field>/<ancestor_1>/.../<parent>/<key>.md` (e.g., `sase_blog_zettel/tracks/section/what/gate.md`). | Existing tracks live under `<album>/tracks/<field>/<key>.md`. Dropping `<field>` causes cross-field collisions (`status` vs `section`). Including full ancestors supports recursive nesting cleanly and enables local-first breadcrumb derivation. |
| **A2** | Add glossary term for "album subtrack" (aka "subtrack") | Keep `type: "[[track]]"` on subtrack files; point `parent:` to the immediate parent track (`"[[<album>/tracks/<field>/...]]"`), keep `album: "[[<album>]]"`, and add `track_parent: <parent_key>`. | Matches Bob's existing tree species (`project`, `area`, `prose`), keeps one Track Card and one `cabinets.track.*` namespace, and keeps `highlights_ref` album-parent lookup working via `album:`. |
| **A3** | Render all subtracks appropriately in the parent track's generated file | Use **hybrid chapter rendering**: rollup `[!track]` tally + nested `[!subtracks]` overview callout (absorbed into a **Subtracks** cabinet in Obsidian) + direct records at H2 + recursive inline subtrack sections (`## Subtrack`, `↗ Subtrack` meta, `###` child records, clamping at H6 → bold). | Satisfies both scanability (instant TOC / cabinet jump) and chapter readability (`decisions:album-tracks-are-stored-projections`) across Obsidian, Source mode, GitHub, and PDF. |
| **A4** | *(Implicit)* Track navigation (`]n`/`[n`, `↑`, `]N`/`[N`) | Use **sibling rings** under each parent (`]n`/`[n`), immediate parent on `↑`, and an **outline-ordered family tour** on `]N`/`[N` (stepping across root fields and parent subtrack rings). | Mirrors `decisions:tree-notes-walk-sibling-rings`, prevents `]n` on a parent chapter from stepping into its own already-inlined subsections, rescues singleton subtracks (`not_ready/slop.md`), and stays identical on flat albums. |
| **A5** | *(Implicit)* Schema mutation and path safety | (1) `choice.remove` refuses deleting choices that have children (`choice_has_children`); (2) `choice.set`/`choice.add` preserve and edit `parent` in `bob albums update`; (3) `track_key_is_path_safe` rejects `.md`-suffixed keys; (4) `list: true` rollups deduplicate records. | Prevents data loss when using the Schema Card on a hierarchical album, prevents `<key>.md` file/directory collisions on disk, and prevents double-counted tallies on list fields. |
| **A6** | Organize `sase_blog_zettel`'s `section` sub-sections appropriately | Propagate canonical pre-order DFS to `walk_by` and capture completion, and nest `[!records]` index headings when `index_group_by` targets a hierarchical field (Phase 3). | Makes `sase_blog_zettel.md` itself—which already sets `walk_by: section` and `index_group_by: section`—visually reflect the same hierarchy as `tracks/section/`. |

---

## Complete design: intuitive, reliable, and beautiful

### 1. Schema syntax, validation, and canonical ordering

#### YAML declaration (`record.fields.<field>.values`)

Each entry under `values:` in a `Choices` field accepts either the existing string shorthand or a two-key mapping (`label` required, `parent` optional):

```yaml
    section:
      required: true
      values:
        intro: 🪝 Intro
        what: 🧱 What is SASE?
        macros: { label: "📜 Prompt language (macros)", parent: what }
        the_agent_cli: { label: "🤖 Agent CLIs", parent: what }
        memory: { label: "🧠 Memory", parent: what }
        turn: { label: "🔁 Turn < Session < Clan < Tribe", parent: what }
        gate: { label: "🚦 Gates", parent: what }
        plan: { label: "🎨 Artifacts", parent: what }
        project: { label: "💾 VCS", parent: what }
        tools: { label: "🛠️ Tools + Compute", parent: what }
        automation: { label: "⚙️ Config, Plugins, and Services", parent: what }
        how_i_use_sase: 🔍 How I use SASE
        not_ready: 🛑 Why SASE is still NOT ready?
        slop: { label: '🗑️ Defining "AI Slop"', parent: not_ready }
        future: 🔮 Future Work
        close: 🏁 Conclusion
```

Block mapping form is equally valid:

```yaml
        hijack:
          label: 🪂 Agent Hijack
          parent: turn
```

**Why this syntax wins:**
- Every existing flat album and every top-level choice stays untouched (`key: Label`).
- `RecordChoice` in `src/native/records/schema.rs:605` grows by one field: `pub(crate) parent: Option<String>`.
- `validate_nested_mapping` in `src/native/albums/update/spans.rs:359-373` already validates both flow mappings and block mappings under `record:`.
- `trackCardLocalValueLabel` in `bob-plugins/plugins/bob-ledger-tools/src/249ze-track-card-model.js:156` already reads `candidate?.label`!

#### Validation rules (`src/native/records/schema.rs`)

All structural checks run inside `parse_field_kind`, producing line-accurate `album_schema_invalid` (`RecordDiagnosticCode::InvalidChoice`) diagnostics:

1. **Allowed mapping keys:** Strictly `["label", "parent"]`. Reject any unknown key.
2. **`label`:** Required non-empty string (trimmed non-empty).
3. **`parent`:** Optional; when present, must be a non-empty string (never `null`, boolean, number, or sequence).
4. **Same-field existence:** `parent` must name another declared choice key in the same field's `values:` map. Report valid choice keys in suggestions on mismatch.
5. **No self-parent:** `choice.parent != Some(choice.value)`.
6. **Acyclic forest:** Walk every choice's ancestor chain with a visited set; reject cycles with the exact cycle path (e.g., `a → b → a`).
7. **Depth sanity bound:** Allow arbitrary finite nesting up to a generous safety cap of **16 levels** (preventing OS path-length blowup while never constraining real outlines).
8. **Track path safety (`src/native/albums/tracks.rs:74`):** Extend `track_key_is_path_safe` to:
   - Reject keys ending in `.md` (ASCII case-insensitive), preventing `<key>.md` file vs `<key.md>/` directory collisions;
   - Require every ancestor in the choice's parent chain to also be path-safe (if an ancestor is skipped with `album_track_key_unsafe`, its descendants cannot mint nested track paths and emit `album_track_key_unsafe` naming the unsafe ancestor).
9. **Backward-compatible `schema_fingerprint` (`src/native/records/schema.rs:506`):**
   - Emit `[choice.value, choice.label]` when `choice.parent.is_none()` (preserving exact existing fingerprints on all flat albums);
   - Emit `[choice.value, choice.label, parent]` when `choice.parent` is `Some(parent)` so reparenting always changes `schema_fingerprint` for optimistic concurrency (`bob albums update` and `bob records show`).

#### Canonical ordering: pre-order DFS

Define one pure helper, `ordered_choice_tree(choices: &[RecordChoice]) -> Vec<ChoiceNode>`, shared across tracks, `walk_by`, `[!records]`, reports, and capture completion:

- Roots (`parent == None`) appear in YAML declaration order.
- Immediately after each node `P`, its direct children (`parent == Some(P)`) appear in their YAML declaration order, recursively.
- Each `ChoiceNode` carries `value`, `label`, `parent`, `ancestors: Vec<String>` (root → immediate parent), `depth: usize`, and `children: Vec<String>`.
- When choices are authored in outline order (the normal case), pre-order DFS equals YAML declaration order. If a user appends a new subtrack at the bottom of `values:`, it still renders cleanly under its parent rather than scattering across the outline.

---

### 2. Stored file paths, frontmatter, and Markdown anatomy

#### Canonical path

```text
Root track (depth 0):  <album>/tracks/<field>/<key>.md
Subtrack   (depth ≥ 1): <album>/tracks/<field>/<ancestor_1>/.../<parent>/<key>.md
```

Examples for `sase_blog_zettel`:
- `sase_blog_zettel/tracks/section/what.md`
- `sase_blog_zettel/tracks/section/what/gate.md`
- `sase_blog_zettel/tracks/section/what/turn/hijack.md` (recursive depth 2)

On POSIX, APFS, and NTFS, `what.md` (regular file) and `what/` (directory) have distinct basenames and coexist cleanly in `tracks/section/`.

#### Frontmatter

Top-level tracks remain **byte-identical** in frontmatter (`parent`, `type`, `album`, `track_field`, `track_value`, `title`, `aliases`). Subtracks link `parent` to their immediate parent track, keep `album` pointing to the root album, add `track_parent`, and include the ancestor chain in `aliases` using `›`:

```yaml
---
parent: "[[sase_blog_zettel/tracks/section/what]]"
type: "[[track]]"
album: "[[sase_blog_zettel]]"
track_field: section
track_value: gate
track_parent: what
title: 🚦 Gates
aliases:
  - SASE Blog Zettel · Section · 🧱 What is SASE? › 🚦 Gates
---
```

- `TRACK_CARD_MANAGED_KEYS` adds `track_parent: true` (read-only in Property Editor and Properties cabinet).
- `highlights_ref/note_snapshot/classify.rs:617` resolves default parents from `album:`, so PDF snapshots of subtracks continue to inherit the album's parent project (`sase_blog`) unchanged.
- `vault_links.rs:23-34` uses `is_album_tracks_path` (which already matches arbitrary depth under `<stem>/tracks/…`), so subtracks remain resolvable by exact path without stealing bare-name links like `[[gate]]` or `[[memory]]`.

#### Stored Markdown anatomy of a parent track (`what.md`)

```markdown
---
parent: "[[sase_blog_zettel]]"
type: "[[track]]"
album: "[[sase_blog_zettel]]"
track_field: section
track_value: what
title: 🧱 What is SASE?
aliases:
  - SASE Blog Zettel · Section · 🧱 What is SASE?
---

[[sase_blog_zettel/tracks/section/intro|‹ 🪝 Intro]] · [[sase_blog_zettel|↑ SASE Blog Zettel]] · [[sase_blog_zettel/tracks/section/how_i_use_sase|🔍 How I use SASE ›]]

> [!track] 45 zettels · 6 direct · 9 subtracks · 🌱 45 seed
> Every zettel in [[sase_blog_zettel|SASE Blog Zettel]] whose Section is 🧱 What is SASE? or one of its subtracks.
> Generated by `bob albums sync` — edit the zettels, not this page.

> [!subtracks] 9 subtracks · 39 zettels
> - [[sase_blog_zettel/tracks/section/what/macros|📜 Prompt language (macros)]] · 6 zettels
> - [[sase_blog_zettel/tracks/section/what/the_agent_cli|🤖 Agent CLIs]] · 4 zettels
> - [[sase_blog_zettel/tracks/section/what/memory|🧠 Memory]] · 3 zettels
> - [[sase_blog_zettel/tracks/section/what/turn|🔁 Turn \< Session \< Clan \< Tribe]] · 8 zettels
> - [[sase_blog_zettel/tracks/section/what/gate|🚦 Gates]] · 2 zettels
> - [[sase_blog_zettel/tracks/section/what/plan|🎨 Artifacts]] · 6 zettels
> - [[sase_blog_zettel/tracks/section/what/project|💾 VCS]] · 4 zettels
> - [[sase_blog_zettel/tracks/section/what/tools|🛠️ Tools + Compute]] · 2 zettels
> - [[sase_blog_zettel/tracks/section/what/automation|⚙️ Config, Plugins, and Services]] · 4 zettels

## Breadth and Depth

[[sase_blog_zettel/breadth_and_depth|↗ Zettel]] · 🌱 Seed · Added 2026-12-03

> [!quote] Claim
> I have taken a breadth-first approach with SASE, exploring whichever areas of agentic development that I had use for at the time, but a little attention goes a long ways nowadays.

## 📜 Prompt language (macros)

[[sase_blog_zettel/tracks/section/what/macros|↗ Subtrack]] · 6 zettels · 🌱 6 seed

### Agent Control Flow

[[sase_blog_zettel/agent_control_flow|↗ Zettel]] · 🌱 Seed · Added 2026-12-04

> [!quote] Claim
> Agent control-flow (i.e. coordination with other agents) should be able to be specified deterministicly in the prompts used to launch those agents.
<!-- bob:track v1 sha256:... -->
```

And a leaf subtrack (`sase_blog_zettel/tracks/section/what/gate.md`):

```markdown
---
parent: "[[sase_blog_zettel/tracks/section/what]]"
type: "[[track]]"
album: "[[sase_blog_zettel]]"
track_field: section
track_value: gate
track_parent: what
title: 🚦 Gates
aliases:
  - SASE Blog Zettel · Section · 🧱 What is SASE? › 🚦 Gates
---

[[sase_blog_zettel/tracks/section/what/turn|‹ 🔁 Turn \< Session \< Clan \< Tribe]] · [[sase_blog_zettel/tracks/section/what|↑ 🧱 What is SASE?]] · [[sase_blog_zettel/tracks/section/what/plan|🎨 Artifacts ›]]

> [!track] 2 zettels · 🌱 2 seed
> Every zettel in [[sase_blog_zettel|SASE Blog Zettel]] whose Section is 🚦 Gates (under [[sase_blog_zettel/tracks/section/what|🧱 What is SASE?]]).
> Generated by `bob albums sync` — edit the zettels, not this page.

## A Gate Never Blocks an Agent

[[sase_blog_zettel/a_gate_never_blocks_an_agent|↗ Zettel]] · 🌱 Seed · Added 2026-12-03
...
<!-- bob:track v1 sha256:... -->
```

<div id="figure-parent-track-anatomy">

```mermaid
---
title: "How do stored parent-track blocks map to Track Card?"
accTitle: "Stored parent-track Markdown blocks mapped to Obsidian Track Card elements"
accDescr: "A parent track stores frontmatter, a sibling walk line plus track callout, a subtracks overview callout, direct H2 records, and depth-shifted inline subtrack sections. Obsidian absorbs the header and subtracks callout into Track Card cabinets."
config:
  layout: dagre
  flowchart:
    rankSpacing: 14
    nodeSpacing: 18
    wrappingWidth: 210
---
flowchart LR
  subgraph STORED["Stored Markdown"]
    direction TB
    FM["`**Frontmatter**<br/>parent, album, track_parent`"]
    HDR["`**Header**<br/>Walk line + [!track]`"]
    SUBC["`**Overview**<br/>[!subtracks] list`"]
    BODY_S["`**Body sections**<br/>Direct H2 + subtracks`"]
  end
  subgraph OBS["Obsidian Track Card"]
    direction TB
    CARD["`**Card head + rail**<br/>Ancestor kicker, rollup dek`"]
    CAB["`**Subtracks cabinet**<br/>Jump inline or open file`"]
    STYLED["`**Styled chapter**<br/>Record hairlines + dividers`"]
  end
  FM -.->|"Properties -0"| CARD
  HDR -.->|"absorbed"| CARD
  SUBC -.->|"absorbed"| CAB
  BODY_S -.->|"indexed + styled"| STYLED
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FM,HDR,SUBC,BODY_S focus
  class CARD,CAB,STYLED outcome
  class SUBC,CAB proposed
  style STORED fill:none,stroke:#3B78C2
  style OBS fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_A parent track stores a self-contained chapter for Source, GitHub, and PDF while Obsidian absorbs its header and `[!subtracks]` overview into Track Card cabinets._

</div>

#### Exact rules for every corner case

- **Recursive heading-level formula** (relative depth $d \ge 0$, where $d = 0$ is the page's own track, $d = 1$ is a direct child subtrack, $d = 2$ is a grandchild, …):
  - Subtrack heading ($d \ge 1$): ATX level $\min(1 + d, 6)$ (i.e., $d=1 \to \text{H2}$, $d=2 \to \text{H3}$, $d=3 \to \text{H4}$, $d=4 \to \text{H5}$, $d \ge 5 \to \text{H6}$).
  - Record title heading (at depth $d$): ATX level $2 + d$ when $2 + d \le 6$ ($d=0 \to \text{H2}$, …, $d=4 \to \text{H6}$), and `**Title**` when $d \ge 5$.
  - Record body heading of original level $L \in \{1..6\}$ inside a record at depth $d$: original H1/H2 maps to $3 + d$; original H3–H5 maps to $L + 1 + d$; anything $> 6$ (or original H6) maps to `**Title**`. At $d = 0$, this matches `demoted_heading` (`track_render.rs:515`) identically.
- **Nested `[!subtracks]` callout:** Present *only* when the track has at least one child subtrack. Lists all descendant subtracks in pre-order DFS with 2-space Markdown list indentation per relative depth (`> - [[...|Label]] · N zettels`, `>   - [[...|Grandchild]] · M zettels`). Header title: `K subtracks · M zettels` (singular `1 subtrack` when `K = 1`; `K` counts all descendant subtracks, `M` counts unique records across descendant subtracks).
- **Pure container parent (0 direct records, $> 0$ subtrack records):**
  - `[!track]` title: `39 zettels · 9 subtracks · 🌱 39 seed` (omits `0 direct`).
  - **Not** treated as empty: `isEmpty` is `total_count === 0`, never `direct_count === 0`.
- **Empty subtrack inside a populated parent:**
  - Appears in `[!subtracks]` as `· 0 zettels` and renders a clean 2-line stub in the parent body (`## 🆕 Draft Sub` + `[[...|↗ Subtrack]] · No zettels yet`) so missing outline coverage stays visible without verbose empty-track instructions.
- **All-empty parent (0 direct and 0 across all subtracks):**
  - `[!track]` title: `No zettels yet · 2 subtracks`, keeps the empty-track teaching sentence, renders `[!subtracks]`, and renders the compact stubs below.
- **`list: true` fields with parent + child on the same record:**
  - Rollup `count`, `breakdown`, and `latest` deduplicate records by `record.path` across the subtree.
  - Inside the rendered body, each record appears under the subtrack(s) it belongs to; if a record appears more than once in the same parent file, footnote namespacing uses `[^<subtrack_key>-<member_stem>-<id>]` to prevent colliding Markdown footnote definitions.
- **Keep `TRACK_VERSION = 1`:** Existing signed flat tracks (e.g., `tracks/section/gate.md`) automatically classify as Bob-owned orphans (`classify_orphan == true`) when reparented under `what`, so `bob albums sync` deletes the old flat path, creates `tracks/section/what/gate.md`, updates `what.md`, and prunes emptied directories in **one atomic, guarded Git commit**. Any hand-edited track file still fails `classify_orphan` and is preserved untouched (`album_track_orphan`).

---

### 3. Navigation and link walks (`]n` / `[n`, `↑`, `]N` / `[N`)

Mirroring `decisions:tree-notes-walk-sibling-rings`, hierarchical tracks walk **sibling rings** under their immediate parent and tour all occupied track families on `]N` / `[N`:

<div id="figure-track-navigation">

```mermaid
---
title: "How do track navigation keys move across a choice tree?"
accTitle: "Track and subtrack navigation routing"
accDescr: "Bracket n steps siblings under one parent; shifted N tours all sibling rings in outline order; the up hub climbs to the parent track on a subtrack or the album note on a root track."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 170
---
flowchart TD
  Q1{{"`**Which key?**`"}}
  Q2{{"`**Has parent?**`"}}
  SIB["`**Sibling ring**<br/>Same-parent choices`"]
  TOUR["`**Family tour**<br/>Fields and subtrack<br/>rings in outline order`"]
  ALBUM["`**Album note**<br/>Root album hub`"]
  PARENT["`**Parent track**<br/>Parent chapter file`"]
  Q1 -->|"]n / [n"| SIB
  Q1 -->|"]N / [N"| TOUR
  Q1 -->|"Up hub"| Q2
  Q2 -->|"No"| ALBUM
  Q2 -->|"Yes"| PARENT
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class Q1,Q2 decision
  class SIB,ALBUM focus
  class TOUR,PARENT outcome
  class TOUR,PARENT proposed
```

_Sibling rings let `]n` browse peer chapters or peer subsections, `↑` climbs one tree level, and `]N` tours every field and subtrack family in outline order._

</div>

Worked trace on `sase_blog_zettel`:

- **On `tracks/section/what.md` (depth 0):**
  - Sibling ring (6 root sections): `Intro` ← **`What is SASE?`** → `How I use SASE` (`2 of 6`, wrapping).
  - `↑` hub: `[[sase_blog_zettel|↑ SASE Blog Zettel]]`.
  - `]N` / `[N` family tour (4 families in outline order): **`Section`** (`intro`) → **`Section › 🧱 What is SASE?`** (`what/macros`) → **`Section › 🛑 Why SASE is still NOT ready?`** (`not_ready/slop`) → **`Status`** (`status/seed`).
- **On `tracks/section/what/gate.md` (depth 1):**
  - Sibling ring (9 subsections of `what`): `Turn` ← **`Gates`** → `Artifacts` (`5 of 9`, wrapping).
  - `↑` hub: `[[sase_blog_zettel/tracks/section/what|↑ 🧱 What is SASE?]]`.
  - `[N` climbs/steps to **`Section`** (`intro`); `]N` steps to **`Section › 🛑 Why SASE is still NOT ready?`** (`not_ready/slop`).
- **On `tracks/section/not_ready/slop.md` (singleton child):**
  - Sibling ring has size `1`: hub-only walk line `[[sase_blog_zettel/tracks/section/not_ready|↑ 🛑 Why SASE is still NOT ready?]]`, rail shows `1 of 1`.
  - `]N` rescues the singleton by jumping to **`Status`** (`seed`); `[N` jumps to **`Section › 🧱 What is SASE?`** (`what/macros`).
- **On any flat album (`eat`, `movies`, `adventures`, `subscriptions`):**
  - Every tracked field has only its root family, so walk lines, `]n`/`[n`, `↑`, and `]N`/`[N` are **100% identical** to today.

**Local-first header recognition (`249zf0-track-card-header-region.js`):**
Because the path itself encodes `<stem>/tracks/<field>/<ancestors...>/<value>.md`, the local recognizer computes the exact expected hub target (`ancestors.length === 0 ? stem : "${stem}/tracks/${field}/${ancestors.join('/')}"`) and the exact expected arm prefix (`"${stem}/tracks/${field}/${ancestors.length ? ancestors.join('/') + '/' : ''}"`) without waiting for `bob albums list`—preserving the Track Card's local-first ownership guarantee.

---

### 4. Obsidian UI: making it genuinely beautiful

#### Track Card head, kicker, dek, and divider tile

- **Kicker:** Extends `TRACK · 📇 <Album> · <Field>` with clickable ancestor track links:
  - Root track (`what.md`): `TRACK · 📇 SASE Blog Zettel · Section`
  - Depth-1 subtrack (`what/gate.md`): `TRACK · 📇 SASE Blog Zettel · Section · 🧱 What is SASE?`
  - Depth-2+ subtrack (`what/turn/hijack.md`): `TRACK · 📇 SASE Blog Zettel · Section · 🧱 What is SASE? · 🔁 Turn…` (on narrow panes, intermediate ancestors collapse to `…` with full path in tooltip, keeping `<Album>` and the immediate parent always visible and clickable).
  - Because the path encodes ancestor keys (`["what"]`), local-first painting resolves each ancestor's display label directly from the album note's cached `frontmatter.record.fields[field].values[ancestor]` before the report loads!
- **Divider tile tab stop:** Quantized over the track's own **sibling ring** (`2 of 6` on `what.md`, `5 of 9` on `what/gate.md`).
- **Dek chips (parent track):** `45 of 66 zettels · 6 direct · 9 subtracks · 🌱 45 seed · newest Dec 5` + provenance slot (`◇ Generated`). Clicking `9 subtracks` toggles the **Subtracks** cabinet in place.
- **Header actions:** Unchanged and immediately intuitive: `＋ Zettel` seeds `Name @sase_blog_zettel/\n- section:: gate` (still the flat choice key!), and `⊞ Schema` opens the album Schema Card at the `section` field.

#### New `Subtracks` cabinet + upgraded `Records` and `Tracks` cabinets

Following `decisions:cabinets-absorb-catalogs-at-render-time` and `240wa-plugin-cabinet-model.js`:

1. **`Subtracks` cabinet (rank `48`, keycap `-3` on parent tracks; absent on leaf tracks):**
   - Absorbs the stored `[!subtracks]` callout in Reading view and Live Preview (with the same fail-open checks as `[!track]`).
   - Closed header summary: `9 subtracks · 39 zettels` (closed by default on Track Cards, ignoring broad `all` thresholds; explicit opt-in via `cabinets.track.subtracks: open | { open_up_to: N }`).
   - Open body: indented tree of descendant subtracks with member counts (empty subtracks muted/dashed). Clicking a subtrack label scrolls directly to its inline heading in the current page; clicking the trailing `↗` opens that subtrack's standalone `.md` page (Mod-click opens in a new tab).
2. **`Records` cabinet (`-2` on Track Card):**
   - Replaces the flat `level === 2` scan (`249ze:664`) with meta-link classification: a heading followed by a `<album>/<stem>` link (not under `/tracks/`) is a record; a heading followed by a `<album>/tracks/...` link is a subtrack group header.
   - Displays direct records first, then compact subtrack group headers (indented by depth) with their member records nested below—each row scrolling to its exact section and carrying `↗` to open the source record.
   - `trackCardOpenRecordTarget` (`249zg:24-77`) uses the same meta-link classifier so **Open track record at this section** and the first-edit notice's **Open `<Record>`** button work at every nesting depth (`H2`, `H3`, `H4`…).
3. **`Tracks` cabinet (`-1` on Album Card and Track Card):**
   - Flat fields (`Status`, `eat.category`, `adventures.slot`): unchanged compact inline chip strip.
   - Hierarchical fields (`Section`): renders each root track with its rollup count, and tucks its child subtracks directly beneath on a subtle album-hue left guide rail (`↳`):

```text
Section
  🪝 Intro 3
  🧱 What is SASE? 45 (6 direct)
    ├─ 📜 Prompt language (macros) 6  ·  🤖 Agent CLIs 4  ·  🧠 Memory 3
    │  🔁 Turn < Session < Clan < Tribe 8  ·  🚦 Gates 2  ·  🎨 Artifacts 6
    │  💾 VCS 4  ·  🛠️ Tools + Compute 2  ·  ⚙️ Config, Plugins, and Services 4
  🔍 How I use SASE 2
  🛑 Why SASE is still NOT ready? 3 (1 direct)
    └─ 🗑️ Defining "AI Slop" 2
  🔮 Future Work 9
  🏁 Conclusion 4
Status
  🌱 Seed 66  ✍️ Draft 0  ✅ Ready 0  📌 Placed 0  ⏭️ Later 0  ✂️ Cut 0
```

   - The current track wears the filled album-hue `is-current` chip; its ancestor chips wear a subtle outline trail (`.is-ancestor`) so your location in the outline is legible at a glance.

#### Scoped chapter typography (`styles.css` + `trackHeaderBodyStyleLines`)

- **Direct and nested record headings** keep today's quiet styling (`.bob-track-card-record-heading`: thin hairline rule, muted metadata line, 2px album-hue bar on the featured `Claim` quote).
- **Inline subtrack headings** receive `.bob-track-card-subtrack-heading`: a richer chapter divider (2px tinted top rule in album hue + soft surface tint or left accent pill) paired with a `.bob-track-card-subtrack-meta` strip showing the `↗ Subtrack` link and tally. At depth 2+, the banner scales down cleanly in visual weight so chapter > section > subsection reads with genuine typographic hierarchy.

#### Album `[!records]` index, Record Card, Schema Card, and Mac Capture

- **Album `[!records]` index (`src/native/albums/index.rs` + `241s-plugin-album-records-dom.js`):** When `index_group_by` names a hierarchical field (like `section` on `sase_blog_zettel.md`), nest occupied child groups as indented list items under their parent group, displaying the subtree rollup count on each parent (`- **🧱 What is SASE?** · 45`, with direct zettels followed by `- **📜 Prompt language (macros)** · 6`, etc.). A parent with 0 direct records and occupied subtracks still renders as a parent heading. `241s` recurses into nested group `<li>`s so every level gets its own fold chevron and `↗` track-jump button. Flat albums produce byte-identical output.
- **Record Card (`242i`, `242o`, `242q`):**
  - Choice chips on the Record Card already resolve their track link from `item.path` (`242i:512`), so clicking `🚦 Gates` on a zettel automatically jumps to `sase_blog_zettel/tracks/section/what/gate.md#<Record Title>`. Add full ancestor path to the chip tooltip (`🧱 What is SASE? › 🚦 Gates`).
  - In the Record Card's inline Choices picker (`242q`), render choices in canonical pre-order DFS with subtle depth indentation (`12px × depth`), and match filter text against both the choice label/key and ancestor labels (typing `what` or `gate` finds `🚦 Gates`).
- **Schema Card & `bob albums update`:**
  - Phase 1 (mandatory for safety): `ops.rs` and `spans.rs` preserve `parent` on `choice.set` label/emoji edits, accept optional `"parent": string | null` on `choice.add` and `choice.set` (with full cycle/existence validation and undo `inverse_ops`), emit concise `key: Label` when `parent` is unset, and refuse `choice.remove` with `choice_has_children` whenever any other choice references it as parent.
  - Phase 4 (optional UI polish): Show nested choice chips in the Album Card Schema cabinet and add a Parent selector inside the Schema Card's choice edit stage.
- **Capture completion & Bob Mac Capture (`src/native/capture_complete/records.rs`):**
  - Return choice candidates in canonical pre-order DFS.
  - Add optional `parent` / ancestor detail metadata (decoded via `decodeIfPresent` in Swift per `decisions:mac-capture-is-a-thin-client`), and include ancestor labels in candidate match filtering. Zero capture syntax changes, zero keystroke-latency regression (`decisions:capture-keystrokes-have-latency-budgets`).

---

### 5. Additive JSON contract (`bob albums list -f json`)

Add `"album_subtracks_v1"` to top-level `capabilities[]` alongside `"album_tracks_v1"`. Every new property is strictly additive (no breaking contract change under `decisions:bob-cli-releases-ride-a-daily-train`):

- **`albums[].fields[].choices[]`** (and `bob records show -f json`):
  - Keep `value`, `label`, and `count` (direct record count, preserving `choice.remove` and Schema Card semantics).
  - Add `parent: string | null`, `depth: usize`, `total_count: usize` (deduplicated subtree record count).
- **`albums[].tracks.fields[]`**:
  - Add `hierarchical: bool` (true iff at least one choice in that field sets `parent`).
- **`albums[].tracks.items[]`** (ordered in canonical pre-order DFS within each field):
  - `count`: total **unique** records rendered on this track page (matching `[!track]`, `breakdown`, `latest`, and empty detection—so pure container parents with 0 direct records and 39 descendant records report `count: 39`, not `0`).
  - Add:
    - `direct_count: usize`
    - `parent: string | null`
    - `parent_path: string | null`
    - `ancestors: Vec<String>`
    - `depth: usize`
    - `children: Vec<String>` (direct child choice keys in declared order)
    - `subtrack_count: usize` (total descendant subtracks)

---

### 6. First use-case: `~/bob/sase_blog_zettel.md`

Only lines `31–39` and `42` of `~/bob/sase_blog_zettel.md` change (adding `parent: what` to the 9 abstractions subsections matching `### 1.1`–`### 1.9` in `sase_blog_contents.md`, and `parent: not_ready` to `slop` matching `### 3.1`). **Zero** of the 66 zettel files in `~/bob/sase_blog_zettel/` need any edit.

Running `bob albums sync` atomically transforms `~/bob/sase_blog_zettel/tracks/section/` into:

```text
sase_blog_zettel/tracks/section/
├── intro.md                   (3 zettels)
├── what.md                    (45 zettels: 6 direct · 9 subtracks)
├── what/
│   ├── macros.md              (6 zettels)
│   ├── the_agent_cli.md       (4 zettels)
│   ├── memory.md              (3 zettels)
│   ├── turn.md                (8 zettels)
│   ├── gate.md                (2 zettels)
│   ├── plan.md                (6 zettels)
│   ├── project.md             (4 zettels)
│   ├── tools.md               (2 zettels)
│   └── automation.md          (4 zettels)
├── how_i_use_sase.md          (2 zettels)
├── not_ready.md               (3 zettels: 1 direct · 1 subtrack)
├── not_ready/
│   └── slop.md                (2 zettels)
├── future.md                  (9 zettels)
└── close.md                   (4 zettels)
```

*Note on `^merge-vcs-tools` (`~/bob/sase_blog.md:33`):* When Bryan merges `project` (`💾 VCS`) and `tools` (`🛠️ Tools + Compute`), both live under `parent: what` and store flat keys—so retagging the 2 `tools` zettels to `project` and removing `tools` works cleanly without touching any directory structure manually (`bob albums sync` deletes `what/tools.md` and refreshes `what/project.md` and `what.md`).

---

### 7. Proposed glossary term: `Album Subtrack`

When implementing, add this strand via `/sase_memory_write` at `sase/memory/glossary/album-subtrack.md` (and add cross-links in `album-track.md`, `track-card.md`, and `cabinet.md`):

> # Album Subtrack
>
> aka subtrack, subtrack file
>
> An [[album-track]] whose declared choice specifies another choice of the same Choices
> field as its `parent`. Its canonical path nests under its ancestor chain at
> `<album>/tracks/<field>/<ancestor_1>/.../<parent>/<key>.md`, supporting recursive
> nesting to arbitrary finite depth.
>
> A subtrack is declared inside the album's `record.fields.<field>.values` mapping using
> `{ label: "...", parent: <key> }`. Choice keys remain unique across the field and
> [[record-note]]s still store only the flat choice key (never a slash path), so
> reparenting a choice never edits record files.
>
> Every parent track renders its direct records followed recursively by its subtracks in
> outline order (pre-order depth-first, preserving YAML declaration order among
> siblings), led by a rollup `[!track]` tally and a nested `[!subtracks]` overview
> callout. Each subtrack also exists as its own standalone track page with
> `type: "[[track]]"`, `parent` linking to its immediate parent track, `album` linking to
> the album, and `track_parent` naming the parent choice key. `bob albums sync` remains
> the sole writer.
>
> In Obsidian, a [[track-card]] frames both parent tracks and subtracks, adding ancestor
> links to the kicker and absorbing `[!subtracks]` into a Subtracks [[cabinet]]. `[n` /
> `]n` walk the sibling ring under the same parent, `↑` climbs to the parent track (or
> album for a root track), and `[N` / `]N` tour the album's track families in outline
> order.
>
> An Album Subtrack is not a separate note type (`type` stays `[[track]]`), not a second
> `subsection` record field, not an `index_by` subgroup, and not a nested record folder.
> See [[album-track]], [[album-note]], [[record-note]], [[track-card]], [[cabinet]], and
> [[link-walk]].

---

## Recommended phased implementation plan

| Phase | Repo | Scope & key files | Key verification checks |
| --- | --- | --- | --- |
| **Phase 1: Core schema, tracks, sync & update safety** | `bob-cli` | `src/native/records/schema.rs` (polymorphic choice parsing, DAG/cycle/self-parent/depth validation, backward-compatible `schema_fingerprint`, `schema_json`); `src/native/albums/tracks.rs` (tree helper, pre-order DFS, nested `track_path`, `.md` collision guard, deduplicated subtree membership); `src/native/albums/track_render.rs` (`parent`/`track_parent`/`aliases`, sibling walk line, rollup `[!track]`, `[!subtracks]` overview, recursive depth-shifted body rendering, `list: true` footnote scoping); `src/native/albums/tracks_sync.rs` & `report.rs` (`album_subtracks_v1` + additive JSON); `src/native/albums/update/{protocol,ops,spans}.rs` (`parent` preservation & editing, `choice_has_children` refusal); `src/native/albums/walk.rs` & `capture_complete/records.rs` (canonical pre-order DFS); `docs/records.md`. | Unit & integration tests: 3-level recursive nesting (`what/turn/hijack`), cycle/self-parent/unknown-parent diagnostics, `.md` key collision guard, reparent-in-one-sync atomic delete+create+prune (and preservation of hand-edited orphans), pure-container parent (0 direct, >0 children), `list: true` parent+child dedup, `bob albums update` preserving/changing/unsetting `parent` + Undo, flat-album zero-diff regression. |
| **Phase 2: Track Card, cabinets, navigation & styling** | `bob-plugins` | Generalize all 6 path parsers (`249ze`, `249zf0`, `241l`, `296l`, `641`, `551`) to depth $\ge 4$; `249ze` / `249zf1` (ancestor kicker crumbs, rollup dek, `track_parent` managed key, sibling-ring tab stop); `249zf0` (local-first walk-line parent verification, `[!subtracks]` absorption, meta-link record vs. subtrack body styling); new `Subtracks` cabinet (`240wa`, `240wn`, new provider); `241te` & `249zg` (meta-link record/subtrack rows and `open-track-record` at any depth); `241tf` (hierarchical tree view in Tracks cabinet); `296l` (sibling-ring + outline family tour `]n`/`]N`); `styles.css`; `docs/track-card.md`, `docs/cabinets.md`, `docs/bob-navigation-hotkeys.md`. | Unit tests for all path parsers, local-first header/subtracks absorption, sibling-ring & singleton `]N` rescue; real-Obsidian CDP E2E (`scripts/obsidian-track-ui-e2e.cjs`) covering parent track (`what.md`), leaf subtrack (`what/gate.md`), depth-2 recursive subtrack, singleton (`not_ready/slop.md`), light/dark screenshots, and zero vault mutation. |
| **Phase 3: Nested `[!records]` index, Record Card picker, glossary & first use-case** | `bob-cli`, `bob-plugins`, `~/bob` | `src/native/albums/{grouping,index}.rs` + `bob-plugins/241s` (nested `[!records]` group headings & recursive folds/jumps); `242q`/`242o` (indented choices stage + ancestor filter); `sase/memory/glossary/album-subtrack.md` (+ cross-links in `album-track`, `track-card`, `cabinet`) and new `decisions:` record via `/sase_memory_write`; edit `~/bob/sase_blog_zettel.md` `section` choices and run `bob albums sync`. | `bob albums check` + `bob records check zettel` exit 0 with 0 errors/warnings; `sase_blog_zettel/tracks/section/` matches target tree; `sase_blog_zettel.md` `[!records]` nests cleanly under `what` and `not_ready`; zero edits to `sase_blog_zettel/*.md` record files. |
| **Phase 4: Optional polish (deferrable)** | `bob-plugins`, `bob-mac-capture`, `bob-cli` | Schema Card UI parent selector in choice edit stage; Mac Capture optional ancestor subtitle (`decodeIfPresent`); `bob highlights create <album> -S <parent>` matching descendant choices. | Schema writer E2E, Mac Capture CI gate (`scripts/dev/macos-ci-check`), album-edition snapshot tests. |

---

## Sources and verification evidence

- **Task & live vault (read-only inspection, 2026-12-05):**
  - `~/bob/bob.md:72-78` (`^album-subtracks` task requirements)
  - `~/bob/sase_blog_zettel.md` (66 zettels, 16 `section` choices, `walk_by: section`, `index_group_by: section`)
  - `~/bob/sase_blog_contents.md` (current 6-section / 10-subsection post outline)
  - `~/bob/sase_blog.md:33` (`^merge-vcs-tools` task)
  - `~/bob/sase_blog_zettel/tracks/section/{what,gate}.md` and live vault track measurements (`72` files, `222,933` bytes / `217.7 KB` across 6 tracked albums; `sase_blog_zettel`: `22` files, `64.1 KB`)
  - `~/bob/.bob/ref-sources/chat/sase_blog_zettel_section_schema--de523bacf7fa/source.md` (2026-11-16 consolidated section schema research)
- **SASE governing memory (audited `sase memory read`):**
  - `decisions:album-tracks-are-stored-projections`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:tree-notes-walk-sibling-rings`, `decisions:mac-capture-is-a-thin-client`, `decisions:bob-cli-releases-ride-a-daily-train`, `decisions:capture-keystrokes-have-latency-budgets`
  - `glossary:album-track`, `glossary:track-card`, `glossary:album-card`, `glossary:album-note`, `glossary:cabinet`, `glossary:link-walk`
  - `cli_rules.md`, `docs.md`
- **`bob-cli` source & docs inspected:**
  - `docs/records.md`, `docs/reference/cli/albums.md`, `docs/reference/plugins/albums.md`, `docs/reference/plugins/record-card.md`
  - `src/native/records/schema.rs`, `src/native/records/fingerprint.rs`, `src/native/records/check.rs`
  - `src/native/albums/{mod,tracks,track_render,tracks_sync,grouping,index,walk,sync,report,projection}.rs`
  - `src/native/albums/update/{protocol,ops,spans}.rs`
  - `src/native/host_catalog/txn.rs`, `src/native/vault_links.rs`, `src/native/capture_complete/records.rs`, `src/native/highlights_ref/note_snapshot/{album_projection,classify}.rs`
- **`bob-plugins` & `bob-mac-capture` inspected (via `sase repo open`):**
  - `bob-plugins/docs/{track-card,cabinets,bob-navigation-hotkeys}.md`
  - `bob-plugins/plugins/bob-ledger-tools/src/{240wa,241l,241r,241s,241tb,241te,241tf,241w,242i,242o,242q,249ze,249zf0,249zf1,249zg,296l}*.js`
  - `bob-plugins/plugins/bob-navigation-hotkeys/src/{551-plugin-album-schema-fallback,641-album-record-link-guard}.js`
  - `bob-mac-capture/Sources/BobMacCapture/RecordCardView.swift`
- **Mermaid figure verification:** Both figures rendered and visually inspected via `@mermaid-js/mermaid-cli@12.0.0` under the Highlights PDF-mirroring strict neutral config: Figure 1 (`677.4 × 500 px`, fit `96.4%`) and Figure 2 (`793.2 × 540 px`, fit `82.3%`), both well above the `75%` floor.
