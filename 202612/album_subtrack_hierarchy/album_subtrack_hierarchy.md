# Album subtracks: a choice outline with chapter pages

> **Research query:** Lead the design for adding "album subtracks" (the `^album-subtracks`
> task in `~/bob/bob.md`) so the feature is intuitive, reliable, and beautiful: what is the
> best way to implement it, is the plan a good idea, and would a different approach be
> better? Call out any justified requirement adjustments and end with a recommended solution.

![Album subtracks infographic: put the outline in the schema (macros names what as parent; records keep their exact keys, so reparenting edits no records); make the parent a chapter (6 here + 39 nested = 45 zettels, own records first, built from source records); navigate at one level with sibling rings and an up link; roll out safely (CLI + plugins, upgrade every host, then add parent pointers; an invalid outline holds that field's tracks)](album_subtrack_hierarchy_infographic.png)

## Bottom line

**Build it.** [All five researchers independently said yes](#where-all-five-reports-agree), and the first use-case
proves the need: `sase_blog_zettel` is an outline-shaped album (66 zettels, 16
`section` choices, `walk_by: section`, `index_group_by: section`) whose zettel
*SASE is many abstractions* literally says "The sub-sections below each describe one
of these abstractions" — while those nine sub-sections are flat siblings the data
model cannot nest. Subtracks are how that sentence becomes structure, and they turn
tracks from one-slice pages into a real drafting surface: `what.md` becomes the whole
"What is SASE?" chapter of the post.

The [consolidated recommendation](#consolidated-design) in one paragraph:

> A choice of a **single-value Choices field** may name another choice of the same
> field as its `parent`, by widening its label to a mapping:
> `key: {label: <string>, parent: <key>}`. Records keep their exact flat key
> (`section: macros`) — the hierarchy lives only in the album schema, so reparenting
> never edits a record. Subtracks are the **same stored Album Track species** (same
> `type: "[[track]]"`, same `bob:track v1` trailer, same single writer
> `bob albums sync`), living at `<album>/tracks/<field>/<ancestors…>/<key>.md` beside
> their parent's page — the `note.md` + `note/` folder-note shape the vault already
> uses everywhere. A **parent page is a chapter**: its own records first, then each
> subtrack as a section one heading level deeper, recursively, clamped at H6.
> `[n`/`]n` walk the sibling ring under one parent, `↑` and frontmatter `parent:`
> always name the page one level up, and `[N`/`]N` keep jumping tracked fields. A
> malformed outline **holds that field's tracks** — a typo never moves a file — and
> albums without parents render byte-for-byte as today.

![Where a nested track lives: today what.md and macros.md are siblings under tracks/section/; once macros names what as parent, what.md stays put, gains a what/ children folder, and macros.md moves once into it.](album_subtracks__grk_assets/path_layout.png)

*Figure 1 (carried from the grk report). Where a nested track lives. The parent page
keeps its path and gains a sibling children folder; only the reparented child moves,
once. Source: `album_subtracks__grk_assets/path_layout.mmd`, rendered with Mermaid
CLI 12.0.0 under the Highlights PDF config (SVG 572 × 953 px, fit 93.7%).*

![The outline and the zettel are different objects: macros.parent: what is schema; section: macros on a zettel is membership; the leaf track holds exact members and the parent track inlines them as a chapter.](album_subtracks__grk_assets/choice_tree.png)

*Figure 2 (carried from the grk report). Where the parent pointer lives. The outline
nests in the schema; the record keeps one flat key; ancestor membership is derived at
projection time. Source: `album_subtracks__grk_assets/choice_tree.mmd` (SVG 482 ×
652 px, fit 100%).*

## Explicit requirement adjustments

| # | Task requirement | Adjusted to | Why |
| --- | --- | --- | --- |
| 1 | `~/bob/<album>/tracks/<parent_track>/<track>.md` | Keep the `<field>` segment: `<album>/tracks/<field>/<ancestors…>/<key>.md`; `<parent_track>` read as the parent's track path without `.md` | Cross-field key collisions; 72 existing files keep their paths (unanimous) |
| 2 | "Any choice" can take a parent | Single-value Choices fields only in v1; one parent, same field, no cycles; list fields refuse with a teaching message | Same eligibility test as `walk_by`; list membership needs a dedupe rule nobody needs yet (4/5; cdx's design is the recorded follow-up) |
| 3 | Subtracks "rendered appropriately" in the parent file | Full recursive chapter: own records, then each subtrack as a section one level deeper, H6-clamped, assembled from source records only | The stored-projection decision's chapter rationale; +21 KB measured cost vs. the 5 MB bar (4/5 against summaries-only) |
| 4 | Recursive nesting | Kept; safety cap 16 levels, headings clamp H6 → bold, docs recommend 2–3 | Markdown has six heading levels (CommonMark, cdx); real outlines are shallow |
| 5 | *(new)* Ordering | One canonical pre-order DFS from declared order, forward references legal; authoring convention: declare children under parents | Natural appends must not hold tracks; the YAML should still read as the outline (synthesis of cld vs. the rest) |
| 6 | *(new)* Navigation | `[n`/`]n` sibling ring; `↑ == parent:` one level up; `[N`/`]N` unchanged | `decisions:tree-notes-walk-sibling-rings`; root ring + inlined chapters already read in book order without duplication |
| 7 | *(new)* v1 blast radius | Track pages only; index/walk nesting, Schema Card picker, PDF chapters are phase 3 | Each is a separate recognizer contract (cld); v1 stays reviewable |
| 8 | *(new)* Rollout | All hosts upgrade before the first `parent:` is written | Mapping-form choices fail closed on old bob (verified); holds are safe but annoying |
| 9 | *(new)* Accepted cost | Hand-written links to a reparented subtrack break; link repair is a non-goal; flat paths are the recorded fallback | The one real cost of the nested layout Bryan asked for, stated plainly (cdx's concern, honored in the decision record) |

## Where all five reports agree

These points had unanimous (or near-unanimous) independent support and should be
treated as settled:

1. **The feature is worth building**, and `sase_blog_zettel.section` is the right
   pilot. gem traced it back further: the 2026-11-16 `sase_blog_zettel_section_schema`
   research already rejected a second `subsection` field (unenforceable dependent
   enums) and hierarchy-prefixed keys (`what_gate`; keys never rename) — parent
   pointers are the missing third option that research couldn't yet reach for.
2. **The parent lives on the choice, in the album schema** — mapping-form
   `{label, parent}` beside today's `key: label` shorthand. All five independently
   converged on this exact shape and rejected the same alternatives: a nested YAML
   tree (breaks every flat `values[key]` lookup and span editing), a sidecar
   `parents:` map (splits one fact across two YAML regions), path-encoded keys
   (`what/macros` — rewrites records, violates key safety), a second field, and
   record-to-record parents.
3. **Fail-closed rollout.** The current parser requires every choice label to be a
   string (verified: `parse_field_kind` raises `InvalidChoice` — "choice label …
   must be a string"). An old bob reading a mapping-form choice rejects the schema,
   holds the album, and refuses capture to it — it never churns or corrupts. cld
   additionally showed why a top-level album key would be *worse*: unknown top-level
   keys are ignored, so an old bob would silently delete nested pages and recreate
   flat ones on every sync. Consequence (unanimous): **every host upgrades before the
   first `parent:` is written** to a live album.
4. **Keep the `<field>` path segment.** The task's example
   (`tracks/<parent_track>/<track>.md`) drops it; all five restored it. Different
   fields can share a choice key, and dropping it would move all 72 existing track
   files for nothing.
5. **Records never change.** A zettel stores exactly one flat choice key; ancestors
   are derived. Reparenting the outline touches zero record files. Capture grammar,
   Bases filters, and `bob records` are untouched.
6. **Scalar (`list: false`) fields only in v1** — the same eligibility test as
   `walk_by`/`index_group_by`. List-field outlines need a dedupe/placement rule
   (cdx designed one — deepest-assigned-choice placement with cross-reference
   links — which is the recorded follow-up if a real list use appears).
7. **`TRACK_VERSION` stays 1** and the trailer scheme is untouched. A version bump
   would freeze every existing page as `edited` — the exact trap commit `2448cc67`
   avoided when `parent:` was added to track frontmatter. Pages go stale once and
   resync.
8. **All JSON/CLI changes are additive** — new `album_subtracks_v1` capability, new
   per-item fields — so no `!` marker and no release-train exception
   (`decisions:bob-cli-releases-ride-a-daily-train`).
9. **One writer, one transaction.** `bob albums sync` remains the only writer
   (`decisions:album-tracks-are-stored-projections`); reparents ride the existing
   guarded create + preimage-guarded delete; hand-edited pages stay put as orphans;
   capture and `bob records` never generate tracks.

For the fail-closed rollout point, [the old-client safety diagram](#figure-old-client-safety) contrasts the two schema placements: a mapping-form choice makes old bob hold the album, while an ignored top-level key would recreate flat pages.

<div id="figure-old-client-safety">

```mermaid
---
title: "Why does the schema form matter on old clients?"
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TD
  subgraph CHOICE["Proposed: hierarchy on the choice"]
    direction TB
    MAP["`**Mapping-form choice**<br/>Label and parent together`"]
    REJECT["`**Schema rejected**<br/>Old parser requires string labels`"]
    HOLD["`**Album held**<br/>Capture refused`"]
    MAP -.->|"old bob parses"| REJECT
    REJECT -->|"blocks album use"| HOLD
  end
  subgraph TOP["Rejected: top-level outline key"]
    direction TB
    KEY["`**Top-level outline key**<br/>Hierarchy outside the choice`"]
    IGNORE["`**Key ignored**<br/>Old parser skips unknown keys`"]
    FLAT["`**Flat pages recreated**<br/>Nested pages deleted each sync`"]
    KEY -.->|"old bob parses"| IGNORE
    IGNORE -->|"syncs as flat"| FLAT
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class MAP focus
  class MAP proposed
  class REJECT,HOLD outcome
  class KEY,IGNORE,FLAT risk
  style CHOICE fill:none,stroke:#3B78C2
  style TOP fill:none,stroke:#C0392B
```

_Mapping-form choices make old clients hold the album instead of flattening it; upgrade every host before writing parent pointers._

</div>

## The contested calls and how I ruled

The swarm split 3–2 or 4–1 on four real design questions. I verified the disputed
facts directly before ruling.

### Nested paths versus flat paths

Ruling → **nested, as Bryan asked**.

cld, grk, and gem chose nested folder-note paths
(`tracks/<field>/<ancestors…>/<key>.md`); cdx recommended flat stable paths with
nested as an accept-with-costs alternative; mus argued flat was *mandatory* because
"`turn.md` (file) vs `turn/` (directory) cannot coexist — POSIX forbids it."

**mus's blocking claim is factually wrong.** `foo.md` and `foo/` are distinct
directory entries; I verified `~/bob/sase_blog_zettel.md` and `~/bob/sase_blog_zettel/`
coexisting right now, and grk counted 40 such folder-note pairs across the vault —
including every album. The parent page never moves; it gains a sibling directory
(Figure 1). With that claim removed, the flat-path case reduces to cdx's genuine
concern: **reparenting moves a subtrack's file, so hand-authored links to it break.**

That cost is real but small and bounded: all 72 existing tracks are roots and keep
their paths forever; only an explicitly reparented subtree moves, once, with every
generated link (walk lines, section links, cards) regenerated in the same sync. In
exchange, nested paths deliver what Bryan explicitly asked for, show the outline in
the file explorer and on GitHub, and — grk's strongest point — give the Track Card its
**local-first ancestor breadcrumb**: the plugin parses identity from the path before
any report loads, and a flat path simply cannot encode ancestry. Ruling: nested paths,
with the documented convention *link to the record or the album from hand-written
notes, not to a track*, and **flat paths recorded as the decision's fallback**
("reopens when" reparent link breakage bites in practice). Sync also removes
directories a move empties (git won't carry them, so hosts would otherwise disagree —
cld).

### Full chapter versus summary links

Ruling on parent page content → **full chapter**.

cdx, cld, grk, and gem all render the complete subtree in the parent page; mus argued
for a `## Subtracks` link list only, citing byte duplication. The duplication cost is
measured and trivial: inlining the pilot's nine subsections adds **~21 KB** to a
~223 KB track corpus (+9%), under 5% of the 5 MB reopen bar in
`decisions:album-tracks-are-stored-projections`. And gem surfaced the decisive
precedent: that decision *already rejected* membership-callout-only pages because
they "leave the record bodies scattered instead of making one readable chapter."
Summary-only parents would re-litigate a settled decision. Ruling: a parent page is
the chapter — own records first, then each subtrack as a section with its records one
level deeper, recursively — **assembled fresh from source records by the one writer,
never by concatenating child files** (cdx's important hygiene rule: an edited or
stale child page can never contaminate its parent).

I also rule **against gem's stored `[!subtracks]` overview callout in v1** (cld's
argument wins): the heading tree is already the TOC — GitHub renders an outline from
headings, Obsidian's Outline pane becomes a real tree, and PDF bookmarks nest — while
a stored callout adds a second header grammar every recognizer must learn. The
in-Obsidian outline navigation belongs to the Track Card's cabinets ([phase 2](#phasing)), which
may build it from the report and headings without new stored bytes.

### Sibling ring versus whole-field book order

Ruling for the `]n` ring → **sibling ring**.

cld alone proposed keeping `]n` as the whole field in pre-order ("read the post page
by page"); cdx, grk, mus, and gem chose sibling rings per
`decisions:tree-notes-walk-sibling-rings`. The consolidation resolves this cleanly:
**once parent pages inline their subtrees, the root sibling ring already reads the
whole post in book order with no duplication** — `]n` from `what.md` (which contains
all 45 zettels of its subtree) goes straight to `how_i_use_sase.md`. cld's book-order
ring would instead re-read content: `what.md` (45 zettels including macros) followed
by `macros.md` (the same 6 again). Ruling: `[n`/`]n` walk siblings under one parent,
wrapping; on flat fields this *is* today's ring, byte-identical. `↑` — and frontmatter
`parent:` — always name the page one level up (parent track, or the album for roots):
one invariant, `↑ == parent:`, that holds for records, tracks, and albums alike.
`[N`/`]N` **stay the tracked-field jump unchanged** (grk: eat's `status` → `category`
jump must survive); gem's "family tour" variant is recorded as an option if deep
outlines ever make field jumps feel coarse. [The sibling-reading diagram](#figure-sibling-reading) shows where `]n` lands after `what.md` under each ring: the next root chapter, or the six Macros zettels that chapter already contains.

<div id="figure-sibling-reading">

```mermaid
---
title: "Why skip descendants after reading a chapter?"
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 20
    wrappingWidth: 220
---
flowchart TD
  subgraph SIBLINGS["Proposed: next root sibling"]
    direction TB
    PWHAT["`**What is SASE?**<br/>45 zettels, including Macros`"]
    PHOW["`**How I use SASE**<br/>Next chapter`"]
    PWHAT -.->|"next with ]n"| PHOW
  end
  subgraph FIELD["Rejected: next in whole-field order"]
    direction TB
    RWHAT["`**What is SASE?**<br/>45 zettels, including Macros`"]
    RMACROS["`**Macros**<br/>The same 6 zettels again`"]
    RWHAT -.->|"next with ]n"| RMACROS
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class PWHAT,RWHAT focus
  class PHOW outcome
  class RMACROS risk
  class PWHAT,PHOW proposed
  style SIBLINGS fill:none,stroke:#3B78C2
  style FIELD fill:none,stroke:#C0392B
```

_In this next-page excerpt, sibling navigation continues the post; whole-field navigation rereads six Macros zettels already in the chapter._

</div>

### Strict declaration rule versus computed pre-order

Ruling on outline ordering → **computed, with a convention**.

cld requires each child to be declared textually inside its parent's block, so YAML
order *is* the outline (cycles impossible by construction, every declared-order
consumer stays correct with zero code). cdx, mus, and gem resolve parents after full
parse, allowing forward references, and compute a canonical pre-order. cld's rule is
elegant but brittle where it hurts: appending a new choice at the bottom of `values:`
with a `parent:` — the most natural edit there is — would *hold the field's tracks*
as an ordering violation. Ruling: **parse leniently (forward references legal),
derive one canonical pre-order DFS** — roots in declared order, each node's children
in declared order, iterative traversal with cycle detection (cdx: don't trust
recursive input to be shallow) — in one shared helper that feeds track paths,
rendering, rings, JSON item order, and later the walk and index. Adopt cld's insight
as the **authoring convention**: write children under their parents so the YAML reads
as the outline (the pilot YAML already does), and let diagnostics suggest it.

### Smaller splits ruled quickly

- **Invalid parent handling:** grk proposed warn-and-treat-as-root; cld, cdx, and mus
  hold the field's tracks. **Hold.** Silently flattening a typo'd outline moves files;
  "a typo never moves a page" is the existing `tracks:` precedent and the right
  promise. Diagnostics name the key path, the case (unknown parent, self-parent,
  cycle with its full chain, list field, cross-field), and the fix; other fields and
  albums stay live.
- **Depth cap:** grk said 4, gem 16, mus unbounded-with-guidance. **Safety cap 16**
  (protects path length, never constrains a real outline), headings clamp at H6 →
  bold (existing precedent), docs recommend 2–3 levels. A hard cap of 4 would turn an
  editorial preference into a refusal.
- **Section meta-line glyph:** gem reuses `↗ Subtrack`; cld mints `↓ <Field label>`.
  **`↓` with the field label** — `↗` already means exactly "open the source record"
  and is the one signal source-navigation keys off; sections deserve a visibly
  different verb, and the field label speaks the album's own words. What plugins
  *classify* by is the meta-link **target** (under `…/tracks/` = section; a record
  path = record) — gem's classifier, robust to any glyph, replacing today's fragile
  "every H2 is a record" scan. This answers cdx's provenance-marker concern without a
  new comment grammar; if duplicate titles ever defeat target-based classification,
  cdx's explicit section-provenance markers are the recorded escalation.
- **Pilot shape:** cdx, cld, grk, and gem all nest the nine abstraction sections
  under `what`; mus alone wanted a smaller one-parent trial. The majority pilot is
  already small, reversible (delete nine `parent:` lines and resync), and is the
  actual outline the blog post wants. Adopted.

## Consolidated design

### Schema and validation

```yaml
    section:
      required: true
      values:
        intro: 🪝 Intro
        what: 🧱 What is SASE?
        macros:
          label: 📜 Prompt language (macros)
          parent: what
        # … the other seven abstraction sections, parent: what …
        how_i_use_sase: 🔍 How I use SASE
```

- A choice entry is `key: <label>` (unchanged) or `key: {label, parent}`; `label`
  required, `parent` optional, any other key refused (typo-catching, matching the
  schema's existing strictness). Block or flow style; writers emit block style; a
  choice whose `parent` is cleared compacts back to the string form.
- `RecordChoice` gains `parent: Option<String>`; normalize both forms and derive the
  ordered tree (`key`, `label`, `parent`, `ancestors`, `depth`, `children`,
  pre-order position) once per schema.
- Refusals that hold the field's tracks: unknown/cross-field/self parent, cycles
  (report the full chain), `parent` on a `list: true` field, non-string parent,
  depth > 16. Removing a choice that has children refuses with a count, even at zero
  direct records (cdx; and gem verified today's `choice.remove` would happily orphan
  children).
- **Path-safety addition (gem's catch, adopted):** reject choice keys ending in
  `.md` case-insensitively in `track_key_is_path_safe` — a parent key `foo.md` would
  mint file `foo.md` *and* directory `foo.md/`, the one genuine collision — and treat
  descendants of a path-unsafe ancestor as path-unsafe.
- Semantic schema digest includes `parent` **only when present**, so every flat
  album's fingerprint is byte-stable (cld, gem independently).
- A parented choice can still receive records directly — no forced "General" child
  (cdx). An empty subtrack is legal and renders as a visible stub (an outline shows
  what is still to write — cld).

### Paths, frontmatter, sync

- Root: `<album>/tracks/<field>/<key>.md` — today's path, stable forever.
  Child: `<album>/tracks/<field>/<ancestor…>/<key>.md`.
- Identity stays `(album, field, key)`; the path encodes, never defines, ancestry.
  Existing key-safety rules apply per segment. Scanners already accept nested
  `tracks/` depth; the search-exclusion regex needs no change (grk verified).
- Subtrack frontmatter: `parent:` names the **parent track** (for roots, the album —
  unchanged), `album:` stays the identity hop for attribution, `track_field` /
  `track_value` unchanged, plus `track_parent: <key>` so a cold card needs no path
  parsing (gem), and the alias gains the ancestor chain with `›`.
- Reparent = guarded create at the new path + preimage-guarded delete of the
  bob-written old path + rewrite of affected parents and ring neighbours, in one
  sync transaction; emptied directories removed in the same transaction. Hand-edited
  pages never move — they stay as `album_track_orphan` until Bryan deals with them.
- Repeated sync is deterministic: unchanged inputs produce no writes; flat albums are
  **byte-identical** (pin with a golden/property test — cld).

[The guarded-reparent diagram](#figure-guarded-reparent) traces each branch of a proposed reparent: an invalid outline holds tracks, a hand-edited old page stays an orphan, and a bob-written one moves in one sync transaction.

<div id="figure-guarded-reparent">

```mermaid
---
title: "What protects track files during a proposed reparent?"
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TD
  VALID{{"`**Valid parent outline?**`"}}
  HOLD["`**Hold this field's tracks**<br/>Other fields and albums stay live`"]
  EDITED{{"`**Old page hand-edited?**`"}}
  ORPHAN["`**Keep old page**<br/>Retain as album_track_orphan`"]
  MOVE["`**Guarded sync transaction**<br/>Create new; guard old-path deletion`"]
  VALID -.->|"No"| HOLD
  VALID -.->|"Yes"| EDITED
  EDITED -.->|"Yes"| ORPHAN
  EDITED -.->|"No: bob-written"| MOVE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class VALID,EDITED decision
  class HOLD,ORPHAN muted
  class MOVE outcome
  class VALID,EDITED,HOLD,ORPHAN,MOVE proposed
```

_Invalid outlines hold tracks; edited old pages remain orphans; bob-written old pages move through a guarded sync transaction._

</div>

### Parent-page rendering

Let `k` be a record's track depth below the page (0 = the page's own records):

| k | Section heading | Record heading | Record body `##` |
| --- | --- | --- | --- |
| 0 (own) | — | H2 | H3 |
| 1 | H2 | H3 | H4 |
| 2 | H3 | H4 | H5 |
| 3 | H4 | H5 | H6 |
| 4+ | H5/H6 | H6/bold | bold |

At `k = 0` this is exactly today's rule, so leaf pages and flat albums don't churn.
Each section block mirrors the record block's visual language:

```markdown
## 📜 Prompt language (macros)

[[sase_blog_zettel/tracks/section/what/macros|↓ Section]] · 6 zettels · 🌱 6 seed
```

- Membership is inclusive: a parent page contains every record whose value is the
  choice or any descendant, in pre-order (own records first, album walk order within
  a bucket). With `walk_by` on the same field, a parent page reads exactly like
  pressing `]n` from its first record — a testable invariant (cld).
- Parent `[!track]` callout: `45 zettels · 6 here, 39 in subtracks · 🌱 45 seed`,
  membership sentence "… whose Section is 🧱 What is SASE? **or nested under it**";
  a parent with children is never the empty-track teaching page even at zero direct
  records; an all-empty parent keeps the teaching sentence plus its section stubs
  (gem's empty-state matrix).
- Empty subtrack inside a populated parent: a two-line stub
  (`## <label>` + `↓ Section · No zettels yet`), visible but quiet.
- Hierarchy stays visually quiet (cdx): one album hue — not a color per depth —
  human labels everywhere, keys only in tooltips, full reading width, no nested
  bordered cards.

### Navigation

- `[n`/`]n`: sibling ring under one parent, wrapping; flat fields identical to today.
- `↑` and `parent:`: the page one level up; singleton rings degrade to a hub-only
  walk line (today's M==1 rule, per level).
- `[N`/`]N`: tracked-field jump, unchanged.
- Record walk and `[!records]` index: nested pre-order grouping ships as **phase 3**;
  v1 keeps today's declared-order grouping, which coincides with the outline when
  the YAML follows the authoring convention (the pilot's already does).

### JSON (all additive)

- Capability `album_subtracks_v1` beside `album_tracks_v1`.
- `tracks.items[]` (pre-order within each field): add `parent`, `depth`, `direct`,
  `ancestors`, `children`; `count` keeps its documented meaning — "the page's member
  count" — which becomes inclusive, so an old plugin shows a full chip for a
  container parent rather than a misleading dashed empty one (cld's compatibility
  argument; gem concurs).
- `tracks.fields[]`: add `hierarchical`/`subtracks` summary; schema JSON
  (`fields[].values[]`) gains `parent` when set.
- New finding code `album_choice_parent_invalid` (warning; holds that field's
  tracks), message naming which case applies.

### bob-plugins (same epic, before the vault edit)

gem enumerated **six** modules that hard-code the four-segment track path —
`249ze-track-card-model.js`, `249zf0-track-card-header-region.js`,
`241l-plugin-album-data.js`, `296l-plugin-nav-groups-track.js`,
`641-album-record-link-guard.js`, `551-plugin-album-schema-fallback.js` — all
generalize to `parts.length >= 4` with `ancestors = parts.slice(3, -1)`. Until then,
nested pages fail open to the stored header and native Properties: safe but plain,
which is why phases 1 and 2 ship as one epic with one real-Obsidian acceptance run.

- Records cabinet and `open-track-record`: classify headings by meta-link target
  (record vs. `…/tracks/…`), killing the "every H2 is a record" assumption at every
  depth.
- Kicker grows clickable ancestor crumbs (`TRACK · 📇 SASE Blog Zettel · Section ·
  🧱 What is SASE?`), middle crumbs ellipsize on narrow panes; labels resolve
  local-first from the album note's cached schema (gem).
- Tracks cabinet renders the choice tree: indentation, inclusive counts, current
  choice and ancestors in the album hue, a chip dashed only when its whole subtree
  is empty; divider tile gains grk/cld's sub-tab offset quantized over the sibling
  ring, so form — not just hue — says "subtrack" in grayscale.
- `＋ <Noun>` seeds the page's own exact key; `=` still opens the Schema Card at the
  field.

### Editing, capture, Mac

- Phase 1 safety (gem's finding, mandatory): `bob albums update` must **preserve**
  `parent` through `choice.set` label/emoji edits (verified: `choice.set` today
  accepts only label/emoji and rewrites the entry) and **refuse** `choice.remove`
  while children reference the choice. Full parent editing (`choice.add {parent}`,
  `choice.set {parent}` with cycle/descendant exclusion, Schema Card parent picker
  with previewed reparent naming old/new breadcrumb, descendants moved, pages
  touched) is phase 3; the pilot needs only the YAML.
- Capture: **zero grammar changes**. Completion may show breadcrumb context
  (`in 🧱 What is SASE?`) from the already-parsed schema, benched before/after per
  `decisions:capture-keystrokes-have-latency-budgets`. Mac Capture: no required
  change (`decisions:mac-capture-is-a-thin-client`); optional ancestor subtitle via
  `decodeIfPresent` later.

### Phasing

1. **bob-cli core** — schema parse + validation + holds, ordered-tree helper, nested
   `track_path`, inclusive membership + direct counts, chapter rendering, sibling
   walk lines, empty-dir cleanup, additive JSON + capability, update-op safety
   refusals, docs (`docs/records.md` § Album subtracks + sync long help). Tests:
   golden parent/child pages, flat-album byte-identity property, reparent move,
   invalid-outline holds, depth clamping, "parent page == `]n` order",
   `render(tidy(x)) == render(x)`.
2. **bob-plugins** — the six parsers, cabinets, kicker, meta-link classification,
   nested fixture in `scripts/obsidian-track-ui-e2e.cjs` (parent page, depth-2
   subtrack, singleton ring, light/dark, zero vault mutation).
3. **Outline everywhere else** — nested `[!records]` index + Album Card recognizer,
   DFS `walk_by`, Record Card breadcrumb chip + indented picker, Schema Card parent
   picker + update envelope `parent` ops, capture completion detail, PDF edition
   chapters, list-field outlines with cdx's placement rule if ever wanted.
4. **Vault** — after every host (athena, apollo, the Mac's capture bob) runs the
   release: [add the nine `parent: what` lines](#the-pilot-in-concrete-terms), sync, read `what.md` end to end,
   `bob ref create` the chapter.

## The pilot in concrete terms

One YAML edit to `~/bob/sase_blog_zettel.md` — nine choices gain `parent: what`
(order unchanged; today's declaration order is already a valid outline). The next
`bob albums sync` makes one commit:

- creates 9 pages under `tracks/section/what/`;
- deletes the 9 flat pages (bob-written, preimage-guarded);
- rewrites `what.md`: 6 → 45 zettels, the full "What is SASE?" chapter —
  "the sub-sections below" finally *are* below;
- rewrites one ring neighbour's walk line.

Everything else — record walk lines, the `[!records]` index, status tracks, every
other album — stays byte-identical. Cost: ~21 KB (+9% of the track corpus).
Rollback: delete nine lines, resync. Optional depth-2 demonstration (cdx): add a
`memory_webs` child under `memory` and move the one matching zettel — a
zero-ambiguity recursive example, to be judged as writing structure, not applied
automatically. Whether `slop` nests under `not_ready` is a pure data call for Bryan
(three reports flagged it; the zettels suggest yes).

Afterwards, judge with real writing tasks (cdx's test): read the whole chapter, jump
to Memory, edit a source zettel, reparent, undo, confirm a saved link still opens.
gem also noted the pending `^merge-vcs-tools` section merge works *more* cleanly
post-hierarchy: retag two zettels, remove the `tools` choice, and sync deletes
`what/tools.md` and refreshes the chapter — no manual file surgery.

## Risks

| Risk | Mitigation |
| --- | --- |
| Version skew across hosts | Fail-closed schema (verified); documented upgrade-first rollout |
| Reparent breaks hand-written subtrack links | Documented non-goal; link to records/albums instead; flat paths recorded as fallback |
| Byte duplication in parents | ~21 KB pilot, linear in depth × bodies; 5 MB reopen bar stands |
| Old plugin misreads a parent page | Nested pages fail open (no card) until phase 2; sections misread as records are the real hazard → ship phases 1+2 together |
| `albums update` clobbers `parent` or orphans children | Phase 1 preserve + refuse tests (gem found both live today) |
| Deep outlines exhaust headings | H6 → bold clamp; never a failure |
| `.md`-suffixed key collides file vs. directory | Key-safety refusal (gem) |
| Taxonomy churn while zettels are still seeds | Pilot is nine lines, reversible; do it after the pending section merges if preferred (mus's caution, Bryan's timing call) |

## Open questions for Bryan

1. **`slop` under `not_ready`?** Purely a data choice; the zettel claims suggest yes.
2. **Section caption wording:** `↓ Section` (field label — [recommended](#smaller-splits-ruled-quickly), the album's
   own words) or `↓ Subtrack`?
3. **Index nesting timing:** fine for the `[!records]` index to stay flat (same
   order) until [phase 3](#phasing)?
4. **Pilot timing:** before or after the `^merge-vcs-tools` / `^merge-service-plugins`
   section merges? (Either works; gem showed the merge is [cleaner post-hierarchy](#the-pilot-in-concrete-terms).)

## Memory work (via `/sase_memory_write`, with Bryan's approval)

**Glossary strand — Album Subtrack** (aka subtrack), merged draft:

> An Album Subtrack is an [[album-track]] whose choice names another choice of the
> same single-value Choices field as its `parent` in the album schema
> (`key: {label, parent}`). It is the same stored, Bob-owned, read-only species —
> `type: "[[track]]"`, `bob:track v1`, `bob albums sync` the only writer — living in
> its parent track's folder at `<album>/tracks/<field>/<ancestor keys…>/<key>.md`,
> the folder-note shape albums already use. Identity stays `(album, field, key)`;
> records keep their exact flat choice value, never an ancestor list, so reparenting
> a choice never edits a record. Subtracks nest recursively. A **parent track is a
> chapter**: its own records, then each subtrack as a section with that subtrack's
> records one heading level deeper, so the page reads its whole subtree in walk
> order. A subtrack's `parent:` and its walk line's `↑` name its parent track;
> `[n`/`]n` walk siblings under one parent; `[N`/`]N` still jump tracked fields. An
> invalid outline holds the field's tracks — a typo never moves a page. Not a record,
> a sub-album, a nested record folder, an index group, a list-field value, or a music
> subtrack. See [[album-track]], [[album-note]], [[record-note]], [[track-card]],
> [[link-walk]].

Also: amend [[album-track]] (ancestor paths, `↑`/`parent` semantics, inclusive
parent membership) and mint a decision record, **"Album Subtracks Nest By Choice
Parent And Render Chapters"** — claim: parent-on-choice, folder-note paths with the
field segment, exact record values, chapter parents, sibling rings, holds on invalid
outlines, one writer; rejected: flat subtrack paths, summary-only parents,
path-shaped keys, a second field, record parents, render-only trees, top-level
outline keys (version-skew churn); costs: reparents move files and break hand links,
parents duplicate descendant bytes; reopens when: link breakage bites (→ flat paths),
list-field outlines are wanted, or chapter write-back is wanted.

## Evidence and provenance

_Consolidated report · lead researcher, 2026-12-05 · Task: `bob#^album-subtracks`._

_Inputs: five independent swarm reports — [cdx](album_subtrack_hierarchy__cdx.md),
[cld](album_subtrack_hierarchy__cld.md), [grk](album_subtrack_hierarchy__grk.md),
[mus](album_subtrack_hierarchy__mus.md), [gem](album_subtrack_hierarchy__gem.md) —
plus the lead's own code and vault verification of every load-bearing claim the
reports disagreed on._

**Lead verification performed for this consolidation** (bob-cli master in this
workspace; `~/bob` read-only, 2026-12-05):

- `~/bob/sase_blog_zettel.md` + `~/bob/sase_blog_zettel/` coexist (folder-note
  pairs are routine) — **disproves** [mus's POSIX-collision argument](#nested-paths-versus-flat-paths) for flat paths.
- `src/native/albums/tracks.rs:235` — `track_path` is `<stem>/tracks/<field>/<key>.md`;
  `is_album_tracks_path` matches any depth under `tracks/`.
- `src/native/records/schema.rs` `parse_field_kind` — non-string choice labels raise
  `InvalidChoice` ("choice label … must be a string"): mapping-form choices fail
  closed on old bob.
- `src/native/albums/update/ops.rs:1673` — `choice.set requires set with label
  and/or emoji`; `apply_choice_remove` exists with no child awareness: gem's update
  safety findings confirmed.
- `src/native/albums/tidy.rs` — `bob albums tidy` exists (title normalization only;
  not a schema reorderer).
- Pilot schema read directly: 16 `section` choices, `required: true`, scalar;
  `walk_by: section`, `index_group_by: section`; 66 zettels, all `🌱 Seed`.

**What each report uniquely contributed** (all five consulted the decisions roster
and governing records independently):

- **cdx** — stable-identity analysis; direct vs. subtree count formalism
  (`D(c)`/`S(c)`/union semantics, with the SKOS direct-edge/closure precedent); the
  list-field placement rule (recorded follow-up); never-assemble-from-child-files
  hygiene; external grounding (CommonMark H1–H6, WAI disclosure navigation, Obsidian
  nested-property limits); the acceptance-evidence matrix; concept rendering of
  branch/child pages.
- **cld** — declared-order-is-the-outline insight (adopted as convention); the
  fail-closed vs. silently-ignored schema-placement analysis (option C churn); byte
  measurements (+21 KB / +9%); the heading-depth table; `↓ <Field>` meta line and
  `↑ == parent:` invariant; `TRACK_VERSION` stays 1 via the `2448cc67` precedent;
  empty-directory cleanup; the hold-don't-flatten failure table; the phased plan
  shape and rollout caution.
- **grk** — the folder-note precedent (40 live pairs) and both carried figures; the
  `[N` field-jump preservation argument; sibling-index tile tab; four-segment parser
  findings; the same-species identity argument (no new note type); decision-record
  draft; `6 here · 39 nested` tally language.
- **mus** — the strongest cost scrutiny (duplication, stale windows, churn blast
  radius); scoped-ring edge cases; the fullest `bob albums update` envelope design;
  the caution on pilot timing. Its two central claims (POSIX collision; summaries-
  only parents) were rejected on verified evidence.
- **gem** — the six plugin path parsers enumerated by file and line; the `.md` key
  file/directory collision guard; the live `choice.set`-clobbers / `choice.remove`-
  orphans findings; fingerprint backward-compatibility detail; the empty-state
  matrix; list-field dedup + footnote namespacing; the tie-back to the 2026-11-16
  section-schema research; the `^merge-vcs-tools` synergy; worked page anatomies.

Figures are carried from the grk report (`album_subtracks__grk_assets/`), rendered
with `@mermaid-js/mermaid-cli@12.0.0` under the Highlights PDF-mirroring config.
