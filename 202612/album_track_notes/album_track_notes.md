# Album tracks: readable slices of an album, consolidated design

> **Research query:** How should Bob add support for "album tracks" (the `^album-tracks`
> task in `~/bob/bob.md`) so the feature is intuitive, reliable, and beautiful? Critique
> the plan — is it a good idea, and would a different approach be better? — call out any
> justified requirement adjustments, and end with a recommended solution.

![Album tracks infographic: records stay the editable source; a shared projection engine writes generated, read-only track files at album/tracks/field/value.md; membership follows declared Choices; bob albums sync refreshes lazily and never overwrites hand edits; a Track Card makes tracks beautiful](album_track_notes_infographic.png)

## Bottom line

**Build it.** All five researchers, working independently, reached the same product
conclusion: albums today give you a catalog (the `[!records]` index), a table
(`.base` views), and one-record-at-a-time reading (the `[n`/`]n` walk) — and nothing
that lets you *read a slice of the collection as one document*. A track is that missing
surface. The strongest case is `sase_blog_zettel`: reading every zettel in one blog
section, claims and notes together, is exactly how a section gets drafted, and the prior
drafting research ("assemble early: paste and read the incomplete whole") already asked
for it. `eat/tracks/category/coffee.md` — every coffee spot with your notes in one
scroll — is the everyday version.

All five also agreed, unanimously, that **one reading of the task would hurt: copying
raw record files into the track**. Concatenating records byte-for-byte produces a file
with 88 YAML documents, duplicated `^z-` block IDs, pasted walk rails, and legacy
`## Source` fences — not a document. "The entire record is rendered" has to mean a
*projection*: fields plus body, chrome stripped, headings pushed one level deeper.

Where the swarm split is *where that projection lives* — stored in the file by bob, or
painted at view time by the plugin. That is the one decision that changes the
architecture ([the architecture decision](#the-architecture-decision)). My
recommendation, after verifying both sides' claims against [the code](#code-facts) and
[the live scale numbers](#what-the-vault-gets):

> Ship tracks as **stored, bob-owned, read-only projections** (the `__cld` design,
> hardened with `__gem`'s and `__grk`'s guards): a real Markdown file at
> `<album>/tracks/<field>/<value>.md` holding every member record under its own H2 —
> meta line, featured claim, chrome-stripped body, headings demoted one level.
> Records stay the **only** editable source; `bob albums sync` is the **only** writer,
> refreshing lazily (nightly, frontmatter auto-sync, opening a stale track) and never
> inside capture; a hand-edited track is detected by digest and **never overwritten**.
> The Track Card paints beauty over those bytes at render time and writes nothing.

![Record notes are the only editable source; three lazy triggers run bob albums sync, the only track writer; edited tracks are reported, never overwritten; capture never touches tracks](album_track_notes__final_assets/track_ownership.png)

*Figure 1. Who writes a track file, and what can never happen. Record notes stay the
only thing anyone edits. Nightly sync, the plugin's existing frontmatter auto-sync, and
(new, dashed) opening a stale track all run the one writer, which rewrites only changed
bytes in one scoped commit. A digest mismatch marks a track edited-by-hand: reported,
never overwritten, healed by deleting the file. Capture and `bob records` never read or
write tracks. Source: `album_track_notes__final_assets/track_ownership.mmd`, rendered
with Mermaid CLI 12.0.0 under the Highlights PDF config (SVG 553 × 1033 px, fit 86.4%).*

## Evidence from the vault and the code

### What the vault gets

Merged inventory: all five reports measured the live vault on 2026-12-03 and agree
within a record or two (the vault moved between reads: 259–260 records, 45–46 zettels).
Consolidated:

| Album | Records | Choices fields (declared values) | Declared / occupied tracks | Largest track |
| --- | ---: | --- | --- | --- |
| `eat` (Restaurants) | 107 | `status` (3), `category` (9) | 12 / 12 | `status/liked` — **88 records** |
| `sase_blog_zettel` | 45–46 | `status` (6), `section` (16) | 22 / 16 | `status/seed` — every zettel |
| `adventures` | 28 | `status` (6), `category` (9), **`slot` (3, list)**, `setting` (3) | 21 / 18 | multi-membership via `slot` |
| `subscriptions` | 28 | `status` (4), `cadence` (4), `pricing` (2) | 10 / 8 | Bases already covers tables |
| `tv` | 23 | `status` (4), `verdict` (4) | 8 / 1 | 7 of 8 empty |
| `movies` | 13 | `status` (2), `verdict` (4) | 6 / 3 | mostly stubs |
| `podcasts` | 15 | `status` (3) — `category` is suggest *text* | 3 / 2 | small |
| **Total** | **~259** | 15 Choices fields | **82 / 60** | — |

Facts that shape the design, each verified by at least two independent reports:

- **Bodies are tiny.** All record bodies together total about **41 KB**; the largest
  single body is 1.25 KB. The largest projected track (`eat/tracks/status/liked.md`,
  88 records) comes to **under 30 KB of Markdown** once frontmatter and legacy
  `## Source` dumps are stripped. Scale is *not* a reason to build heavy machinery.
- **Frontmatter is the content on many records.** 28 of 45 zettels, 22 of 23 TV shows,
  and 11 of 13 movies have empty bodies — their substance is `claim`, `service`,
  `verdict`. "Render the entire record" **must** render schema fields, not just bodies.
- **Multi-value membership is a v1 requirement, not a future case.** `adventures.slot`
  is `kind: choices, list: true` today; a record with `[morning, evening]` belongs on
  both tracks.
- **"Fixed values" means the Choices kind, by schema.** `podcasts.category` and
  `eat.location` are open `suggest` text; treating observed strings as fixed values
  would mint unsafe paths and an unbounded folder. Eligibility follows
  `FieldKind::Choices`, never the field name.
- **Cross-album basename collisions are guaranteed.** `liked.md` would exist in 4
  albums; 8 of the 82 proposed basenames also collide with existing vault notes
  (`memory`, `plan`, `project`, `home`, …).
- **All 7 `.base` files are already safe.** Every one filters
  `note.type == link("record")`, so a non-record `type` keeps every Base view clean
  with zero edits.

### Code facts

Verified against bob-cli `834b9748`. I re-verified the load-bearing claims myself rather
than trusting any single report. All hold, plus one is **newer than every report**:

| Fact | Where | Consequence |
| --- | --- | --- |
| **The album edition is now wired into `bob ref create`** (`4a36fbfe`, after the swarm's baseline). `load_album_edition` / `load_record_edition`, chrome stripping, densities, and the featured-claim rule live in `note_snapshot/album.rs` with a new `album_projection.rs` view layer. | `src/native/highlights_ref/note_snapshot/{album,album_projection}.rs` | The shared "what a compiled record looks like" engine every report asked for **already exists and is live**. Tracks must consume it, not fork it. Extract its engine-neutral half into `albums::projection`, coordinating with `^fix-ref-album-notes`. |
| `verify_current_hosts` treats **any slash-containing path** that is not an album note or catalog host as a record walk host. | `src/native/albums/sync.rs:431,460` | A track write fails post-write verification today. Sync must learn a track path class. |
| The guarded host-catalog writer supports preimage-checked rewrites and no-replace **creates** (with parent dirs) — **no deletes**. Only `vault_rewrite` removes files. | `src/native/host_catalog/txn.rs` | Create-heavy designs are cheap; every delete path (emptied tracks, removed choices) is new, riskier machinery. This weighs on the empty-tracks decision ([A4 in requirement adjustments](#requirement-adjustments)). |
| `album_child_reparent` fires for **any** note with a single `parent: [[album]]` living outside `<album>/` — the check never looks at `type`. | `src/native/albums/registry.rs:736` | A track carrying `parent: "[[eat]]"` trips an info finding on every check (and feeds the plugin's album-membership watcher). Use an `album:` key instead of `parent`, as `__cld` proposed; `__gem`/`__grk`'s `parent:` frontmatter would need classifier changes in two repos. |
| `group_value` returns a choice only when a list validates to **exactly one** choice; multi-value lists return `None`. | `src/native/albums/grouping.rs` | Walk/index bucketing cannot be reused as-is. Tracks need a new overlapping-membership projector (one pure function feeding files, counts, and reports). |
| Bare-name links resolve `Ambiguous` (to nothing) when two non-root notes share a basename. | `src/native/vault_links.rs:146` | With 8 existing collisions, track paths must resolve **exact-path only** and stay out of the basename map, or `[[memory]]` breaks. |
| Choice keys are only validated non-empty; field keys enforce `valid_identifier`. | `src/native/records/schema.rs` | Path-safety validation for choice keys is required before literal `<value>.md` interpolation (all 82 current keys pass). |
| Sync plans guard record **frontmatter only**; body edits do not invalidate a plan. Nested canonical records report `record_outside_album`; the orphan scan inspects only `type == record` notes. | `host_catalog/txn.rs`, `records/check.rs:583` | Tracks need full-byte dependencies on member bodies, and a non-record `type` keeps them out of the orphan scan for free. |
| `bob capture --dry-run` runs the full plan per keystroke; `decisions:capture-keystrokes-have-latency-budgets` bars keystroke lanes from opening bodies they discard. | `capture/mod.rs` | **Capture must never render or stage tracks.** Enforced with a counter-guard test. |

Hazards reported by individual researchers and confirmed by this pass or by two
independent reports: the plugin album watcher (`241l-plugin-album-data.js`) treats
`parent: [[album]]` notes as members and does not skip `tracks/` (sync-loop risk); the
plugin walk-rail reader takes the first `‹…›` link in a body as the step link (a copied
record walk line would hijack `]n`); Obsidian's `alwaysUpdateLinks` rewrites links
*inside* track files on record renames (a naive whole-file digest would then mark every
track hand-edited forever); nightly runs `records tidy` *after* album sync, so track
output must be tidy-invariant.

## The architecture decision

**Where does the projection live?** The five reports proposed four storage shapes. This
is the only genuine disagreement; everything else converged.

| | Stored projection (`__cld`) | H2 stubs + lazy plugin hydration (`__gem`, `__cdx` with fence slots) | Membership callout (`__grk`) | Native `![[embed]]` stubs (`__mus`) |
| --- | --- | --- | --- | --- |
| File contains the reading (Source mode, agents, grep, GitHub, phone) | ✅ whole thing | ❌ H2 skeleton only | ❌ link list only | ⚠️ links; embeds resolve only in Obsidian |
| Vim Live Preview: motions, yank, `/` find across bodies | ✅ native | ⚠️ `j`/`k` works over widgets; bodies not yankable/searchable in-document | ⚠️ same | ⚠️ embeds are opaque blocks |
| Outline shows records **and** their sections | ✅ H2 → H3 | ⚠️ H2 only | ❌ | ⚠️ H2 only |
| Heading level-up requirement | ✅ in bytes | ✅ at paint | ✅ at paint | ❌ impossible natively |
| `bob ref create <track>` PDF | ✅ works day one as an ordinary note | needs a new projector or export flow | needs projector | needs embed expansion |
| Duplication (search hits, backlinks, block IDs) | ⚠️ needs guards ([recommended design](#recommended-design)) | ✅ none | ✅ none | ✅ none |
| Freshness | ⚠️ lazy refresh, visible stale state | ✅ live | ✅ live | ✅ live |
| Edit trap | ⚠️ digest guard, never clobbered | ✅ little to edit | ✅ | ✅ |
| Engineering cost | bob-cli planner + cosmetic plugin work | large: CM6 StateField widgets, IntersectionObserver queues, eviction, lifecycle, honest Find/Outline/export gaps | medium plugin renderer | small, but fails level-up and floods embed chrome |

**I recommend the stored projection.** Three observations decide it:

1. **The scale argument for hydration evaporates on this vault.** The entire corpus of
   record bodies is ~41 KB; the worst track is <30 KB of plain Markdown, which
   CodeMirror 6 already renders viewport-lazily. "Fast and lazily" is satisfied by
   *plain Markdown plus lazy refresh*: capture adds zero latency, sync rewrites only
   changed bytes, and Obsidian paints the viewport. The two-plane design (`__gem`) is a
   beautiful piece of engineering built to avoid storing ~300 KB of derived text — and
   `__cdx`'s own honest audit of that plane (native Find cannot search unhydrated
   bodies, Outline misses inner headings, PDF export needs a dedicated materialize
   flow, every slot needs lifecycle-owned components) is the strongest argument against
   building it first.
2. **Bryan's actual reading surfaces want bytes.** Vim Live Preview motions, yank, and
   in-file find; agents that read vault files; grep; GitHub diffs; `bob ref create`.
   A stored track is a first-class note everywhere, including with plugins off and on
   mobile, with zero renderer work. The vault already stores bob-owned derived bytes
   wherever readers need them — the `[!records]` index, walk lines, owner catalogs —
   and `decisions:cabinets-absorb-catalogs-at-render-time` governs how plugins *treat*
   those bytes, not a prohibition on storing them.
3. **Every cost of copying has a cheap, testable guard**
   ([recommended design](#recommended-design)): block IDs are stripped from
   projections, track paths resolve exact-only, a one-time Obsidian excluded-files
   entry removes duplicate search hits, the link-blind digest makes rename churn
   invisible, and body edits cost nothing until the next lazy refresh.

**What would flip this** (record in the decision): wanting write-back editing (fix a
typo in the track, flow to the record); track volume growing past ~5 MB; or the
duplicate-search-hit cost proving intolerable in practice despite the excluded-files
setting. The fallback is `__gem`'s two-plane hybrid — its disk contract (thin YAML + H2
stubs) is deliberately a *subset* of the stored projection, so a later migration drops
bytes rather than inventing structure.

## Requirement adjustments

Explicitly called out, and consolidated from all five reports; each row changes the task
as written.

| # | As written | Adjusted to | Why |
| --- | --- | --- | --- |
| **A1** | "Any album field with a set of fixed values" | Any declared **Choices** field (a `values:` mapping), **scalar or list**; a list field puts a record on every matching track. Suggest text, dates, URLs, links, and numbers never mint tracks. Missing/blank/invalid values join **no** track (they are already `records check` findings; no `⚠️ Needs` track in v1 — 4 of 5 reports against). | "Fixed values" is a schema property, not an observed one. `podcasts.category` free text would be unbounded and path-unsafe. |
| **A2** | *(implicit: always, every field)* | **Default on for every Choices field**, narrowed per album by one optional top-level `tracks:` key beside `walk_by`/`index_group_by` (`[field, …]` restricts; `false` disables; invalid warns and holds). Recommend `tv: tracks: false` and `subscriptions: tracks: [status, cadence]` on day one. | Keeps the spec's zero-config default while bounding sprawl (`adventures` alone is 21 declared values). One key, no new flags. `__mus`'s mandatory opt-in rejected as spec-unfaithful; its concern lands in this key. |
| **A3** | `<value>.md` | The stored **choice key** (`liked`, `turn`), never the label; relabeling never moves a file (`decisions:reference-ids-follow-file-stems` analog). Keys are validated path-safe (single segment, no `/ \ .. .` or control chars, no case-insensitive twins); unsafe keys warn and skip that track only. | Labels and emoji edit freely; keys are identity. Choice keys today are only checked non-empty ([code facts](#code-facts)). |
| **A4** | "results in a file" | **Every declared value of a tracked field gets a file, empty ones included**, with a teaching empty state; deletes happen only on schema changes (choice/field removal, `tracks:` narrowing), digest-checked. | Stable paths mean stable links and stable `]n` rings, and a 0↔1 membership flip rewrites one callout instead of creating/deleting files. Decisive engineering fact: the guarded writer has **no delete support today** ([code facts](#code-facts)) — occupied-only makes deletion a steady-state path; all-declared makes it a rare schema event. The swarm split 2–3 here; this is flagged as a Bryan call ([Q1 in open questions](#open-questions-for-bryan)). |
| **A5** | "Render fast and lazily" | **Fast:** capture and `bob records` never touch tracks (zero keystroke cost, counter-guarded); sync writes only changed bytes; track planning rides the existing snapshot. **Lazy:** refresh happens when the sync owner runs — nightly, the plugin's existing frontmatter auto-sync, opening a *stale* track (`decisions:hidden-walk-marks-refresh-on-show` precedent), or manual sync; body-only edits schedule nothing. **Rendering:** plain Markdown, which CM6 renders viewport-lazily. | The phrase is ambiguous between bob writing and Obsidian painting; this satisfies both readings and the capture latency decision. |
| **A6** | "The entire record … rendered under each H2" | The record **as a projection**: meta line of fields in schema order (minus the track's own field — every member shares it), featured long-text field (`claim`) as a `[!quote]` callout, then the body with chrome stripped: walk/nav lines, redundant H1, empty `## Notes`, legacy `## Source` dumps, trailing `^block-ids`. Footnotes namespaced; same-note links re-pointed at the record. | Raw bytes would duplicate YAML, walk rails (a `]n` hijack), block IDs, and `## Source` noise (90 of eat's 107 bodies). The now-wired album edition already made these calls — share them. |
| **A7** | "leveled up" | **One level deeper**: `##` → `###`, capped at H6 (deeper becomes bold paragraphs), fence-aware (ATX and Setext, never inside code fences). Each record is an H2; its sections sit below it. | "Up" reads two ways; promotion toward H1 would break the page structure. All five reports converged on demotion. |
| **A8** | *(unspecified: editing)* | Tracks are **read-only, bob-owned**. A hand edit is detected by a rename-tolerant digest, reported (`album_track_edited`), and **never overwritten**; deleting the file heals it. The plugin's first edit keystroke raises a notice and offers the record. | The track is the most natural place to fix a typo you just read; silent clobbering is the biggest usability risk. |
| **A9** | *(unspecified: identity)* | Tracks are **not notes for any other purpose**: `type: "[[track]]"` (plus a one-time root `track.md` type note), an `album:` back-link key and **no `parent`**, exact-path-only resolution, excluded from album membership, Bases (already, via type), tasks, stats, prose, done-collection, and plugin auto-sync scanners. `track` joins the reserved record nouns; a record stem `tracks` is refused; capture `@album/tracks/…` refuses with a teaching rewrite to `@album/`. | Closes every verified hazard in [the code facts](#code-facts) without touching the `parent` classifiers in two repos. |
| **A10** | "Add a glossary strand" | Kept — **plus a decision record** (the stored-vs-painted choice is exactly what `decisions:decision-rules-are-read-at-planning-time` exists for) and docs (`docs/records.md` § Album tracks, JSON outputs, plugin reference). All memory writes via `/sase_memory_write`. | No existing decision governs albums; the next planner must not re-litigate [the architecture decision](#the-architecture-decision). |

## Recommended design

### Identity and anatomy

A file is a track only when the whole tuple holds: `<album>.md` is a valid root album,
`<field>` is a tracked Choices field, `<value>` is a declared key, and the file sits at
`<album>/tracks/<field>/<value>.md`. Bob owns exactly those paths (path-canonical, like
`bank.md` and `root.md`); anything else under `tracks/` is an orphan — reported, deleted
only when its digest proves bob wrote it.

`sase_blog_zettel/tracks/section/memory.md`, as bob writes it:

````markdown
---
type: "[[track]]"
album: "[[sase_blog_zettel]]"
track_field: section
track_value: memory
title: 🧠 Memory
aliases:
  - "SASE Blog Zettel · Memory"
---

[[sase_blog_zettel/tracks/section/the_agent_cli|‹ 🤖 Agent CLIs]] · [[sase_blog_zettel|↑ SASE Blog Zettel]] · [[sase_blog_zettel/tracks/section/turn|Turn ‹ Session ‹ Clan ‹ Tribe ›]]

> [!track] 2 zettels · 🌱 2 seed
> Every 🧠 Memory zettel in [[sase_blog_zettel|SASE Blog Zettel]], by title.
> Generated by `bob albums sync` — edit the zettels, not this page.

## AGENTS.md Files are Not Enough

[[sase_blog_zettel/memory|↗ zettel]] · 🌱 Seed · Added 2026-11-17

> [!quote] Claim
> AGENTS.md files are not enough. SASE adds structure to agentic memory.

### Notes

- 2026-11-22: I've implemented memory every wrong way possible…

<!-- bob:track v1 sha256:… -->
````

Choices embedded in that shape, with their owners:

- **Plain H2 titles, link in the meta line** (`__cld`): heading anchors, Outline, PDF
  bookmarks, and `[[…#Heading]]` stay clean; the Track Card makes the H2 *clickable*
  at render time, so `__gem`/`__grk`'s click-the-title gesture survives without
  link-in-heading costs. Flagged for Bryan ([Q3 in open questions](#open-questions-for-bryan)).
- **Prefixed `track_field` / `track_value` keys** (`__gem`): Obsidian's vault-wide
  property type registry means bare `field:`/`value:` could collide with a record
  field's type. Costs nothing.
- **Disambiguating `aliases`** (`__gem`): `liked.md` exists in four albums; the alias
  makes Quick Switcher resolve `restaurants liked` instantly.
- **`album:` instead of `parent:`** (`__cld`, verified in [code facts](#code-facts)):
  avoids the `album_child_reparent` finding and the plugin membership watcher with zero
  classifier edits.
- **Empty state teaches** (`__cld`/`__cdx`): `> [!track] No zettels yet` / `Set
  section: tools on a zettel, or capture 'Title @sase_blog_zettel/' with
  '- section:: tools'.`
- **Pure function of vault bytes** (`__cld`): no clocks, no host names, no relative
  ages, LF endings — so athena, apollo, and the Mac regenerate identical bytes and git
  sync merges cleanly. Dates come from the record (`Added 2026-11-17`), never "now".
- **Walk line frames the file**: the track ring is that field's declared choice order,
  wrapping, empty tracks included (`decisions:tree-notes-walk-sibling-rings` applied
  deliberately to a new kind — stored here because tracks are themselves generated;
  the live position count stays render-time).

### Membership, order, and the projection

- **One pure membership projector** feeding files, counts, JSON, and tests —
  overlapping buckets, not today's one-bucket `group_value` (verified gap,
  [code facts](#code-facts)). Validated values only; a list with `[morning, evening]`
  lands on both tracks once; a record invalid in an unrelated field still joins the
  tracks its parseable values select (with a quiet ⚠ chip); undeclared values are
  findings, never invented files.
- **Order**: filter the album's canonical walk sequence (`__cdx`) — honors `walk_by`
  grouping when present, title-then-path otherwise, and degenerates to title order on
  the walk field's own tracks. No persisted per-track order in v1; narrative order for
  the blog stays in the article (the manuscript), per the drafting research.
- **Projection**: extract the engine-neutral half of the now-wired album edition
  (`note_snapshot/album.rs` + `album_projection.rs`) into `albums::projection`, used by
  both the PDF edition and the new Markdown track emitter. One definition of "what a
  compiled record looks like": field classification, featured-prose rule (`claim`),
  densities (Full / Row / Bare — a bodyless record is an H2 plus chips, never an empty
  `### Notes`), chrome stripping, heading demotion, footnote namespacing, self-link
  re-pointing. Tidy-invariance (`render(tidy(x)) == render(x)`) is a property test, so
  nightly ordering cannot matter.

### Writers, refresh, and safety

- **One writer.** `bob albums sync` plans tracks from the same coherent snapshot as
  indexes, walks, and catalogs; tracks join `changes[]` as `kind: "track"` with
  `action: create|update|delete`; one scoped commit. Required plumbing (all verified in
  [code facts](#code-facts)): teach `verify_current_hosts` the track path class; add
  guarded **deletes** (exact-preimage, digest-checked, restore-on-rollback) to the
  transaction writer; give each track **full-byte** dependencies on its members and
  album.
- **Never in capture or `bob records`** — the existing owner-catalog rule, enforced by
  a counter-guard test (capture dry-run opens zero track files). Record writes *stage*
  affected track membership updates in their own transaction the way they stage walk
  lines; body-only edits stage zero track files.
- **Lazy refresh triggers** (Figure 1): nightly; the plugin's existing single-flight
  frontmatter auto-sync (membership, retitles, and schema changes are all
  frontmatter); **new**: opening a track whose members are newer than it (mtime from
  the metadata cache, no reads) requests the same single-flight sync; manual
  `bob albums sync`. Stale is visible, never silent: `album_tracks_stale` warning with
  the `bob albums sync` hint, like `album_walk_stale`, so an agent about to read tracks
  runs one command first.
- **Edit safety.** Trailing `<!-- bob:track v1 sha256:… -->` (meeting-recap precedent)
  over a **link-target-blind** normalization (`[[target|alias]]` → `[[|alias]]`), so
  Obsidian's rename updater and bob's own link repair never look like hand edits, while
  a human text edit always does. States mirror index/walk/catalog:
  `current | missing | stale | edited | orphan`; `edited` is never written and never
  blocks anything else.
- **Keeping tracks out of everything** (consolidated exclusion table): NoteIndex
  exact-path-only (bare `[[memory]]` keeps resolving to the record); an
  `is_album_tracks_dir` predicate (a `tracks/` directory **immediately under a root
  album folder** — never every directory named `tracks`) added to task, stats, plan,
  done, prose, and ref scanners; `records show` recursive fallback stops reporting
  tracks; plugin `albumIsMember` / `albumRelevantPath` skip `tracks/` (sync-loop
  guard — must land **with or before** the first backfill); the two plugin
  anything-else-is-a-record classifiers learn `track`; `[[` completion and Go To Notes
  include tracks as their own species. One-time human-made Obsidian "Excluded files"
  entry for `/^[^/]+\/tracks\//` removes duplicate search/graph hits; a record's
  backlinks then honestly list its tracks (the projection's only links are the `↗` and
  the walk line).

[The edit-guard diagram](#figure-rename-safe-edit-guard) traces both paths through the
proposed link-target-blind digest: an Obsidian rename update stays stale rather than
edited, while a human text edit is never overwritten.

<div id="figure-rename-safe-edit-guard">

```mermaid
---
title: "Proposed guard: rename or hand edit?"
accTitle: "Proposed link-blind digest guard"
accDescr: "Either kind of change is normalized. Ignoring link targets preserves the digest after a link-only rename; a human text change alters it and protects the edited track."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 20
    wrappingWidth: 200
---
flowchart TD
  RENAME["`**Link targets change**<br/>Rename or link repair`"]
  EDIT["`**Human text changes**<br/>Hand-edited track`"]
  NORMAL["`**Normalize either change**<br/>Ignore targets; keep text`"]
  MATCH{{"`**Digest still matches?**`"}}
  STALE["`**Stale, not edited**<br/>Rename can refresh`"]
  PROTECT["`**Edited**<br/>Never overwritten`"]
  RENAME -.->|normalize| NORMAL
  EDIT -.->|normalize| NORMAL
  NORMAL -.->|compare stored digest| MATCH
  MATCH -.->|Yes: link-only change| STALE
  MATCH -.->|No: text change| PROTECT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class RENAME,EDIT,NORMAL,STALE focus
  class MATCH decision
  class PROTECT risk
  class NORMAL,MATCH,STALE,PROTECT proposed
```

_Ignoring link targets keeps rename churn refreshable; human text edits mark a track edited and protect it from overwrite._

</div>

### Beauty

All render-time, per `decisions:cabinets-absorb-catalogs-at-render-time`.

- **Track Card**, a new property-card species on the shared kit: tile wearing the
  choice emoji (vinyl-disc motif, album hue), kicker `TRACK · 📇 SASE Blog Zettel ·
  Section`, title `🧠 Memory`, dek of tally chips (`2 zettels · 🌱 2`), the `[!track]`
  callout absorbed while mounted, live sibling rail as the card floor
  (`‹ 🤖 Agent CLIs · 5 of 16 · 🔁 Turn ›`, painted, never stored), `-0` Properties
  cabinet.
- **Record strips**: hairline rule per H2, meta line painted as choice chips (track's
  own field omitted), `[!quote] Claim` as a pull-quote in the album hue, `↗` as a quiet
  open affordance; H2 click / `Enter` opens the record **at the matching section**;
  `=` on a record H2 opens its Record Card editor (`__gem`).
- **Edit guard**: first edit keystroke raises "Tracks are generated — edit the zettel.
  ⏎ opens it" (the BLOCKS-line notice pattern); an `edited` track wears a red chip
  with **Restore** (delete + sync) and **Diff**; a stale track shimmers while its
  single sync runs.
- **Entry points** (converged across all five): Album Card **Tracks cabinet** (one row
  per tracked field, value chips with counts, empty ones muted); **Schema cabinet
  choice chips** link to their tracks; **Records cabinet group headings** get a hover
  `↗`; **Record Card value chips** open their track (the most intuitive discovery);
  `]n`/`[n` walk the field's track ring and `]N`/`[N` jump fields via a
  `navGroups` provider; a Command Mode "Open album track…" picker can wait.
- Deferred niceties (`__gem`): in-card filter input and cross-field narrowing pills —
  good Phase 3 candidates, not v1.

[The edit-routes diagram](#figure-edit-the-source) traces the proposed path a reader
takes from the Album Card or a Record Card, through a track, back to the editable record
or its Record Card editor.

<div id="figure-edit-the-source">

```mermaid
---
title: "Proposed: how do I edit from a track?"
accTitle: "Proposed source-edit routes from an album track"
accDescr: "Album and Record Card value chips open a track. A record heading opens its source, equals opens its Record Card editor, and an edit attempt shows a notice offering the source."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 180
---
flowchart TD
  ALBUM["`**Album Card**<br/>Tracks cabinet value chip`"]
  RECORD["`**Record Card**<br/>Value chip`"]
  TRACK["`**Track**<br/>Read compiled records`"]
  SOURCE["`**Original record**<br/>Editable source`"]
  EDITOR["`**Record Card editor**<br/>Edit source`"]
  NOTICE["`**Edit notice**<br/>Tracks are generated`"]
  ALBUM -.->|open track| TRACK
  RECORD -.->|open track| TRACK
  TRACK -.->|"H2 click / Enter:<br/>open matching section"| SOURCE
  TRACK -.->|"= at record H2"| EDITOR
  TRACK -.->|first edit key| NOTICE
  NOTICE -.->|Enter opens record| SOURCE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ALBUM,RECORD,TRACK focus
  class NOTICE decision
  class SOURCE,EDITOR outcome
  class ALBUM,RECORD,TRACK,NOTICE,SOURCE,EDITOR proposed
```

_Value chips open tracks; heading actions and edit notices route readers to the original record or its Record Card editor._

</div>

### CLI, JSON, releases

No new command in v1; the stored file *is* the compiled Markdown, so agents and
terminals read it directly (dropping `__gem`'s `bob albums tracks show`). `bob albums
list`/`check` gain an additive per-album `tracks` object (`fields`, `total`, `counts
{current,missing,stale,edited,orphan}`, `items[] {field, value, label, count, path,
state}`) and capability `album_tracks_v1`; findings `album_tracks_stale`,
`album_track_edited`, `album_track_orphan`, `album_tracks_invalid`,
`album_track_key_unsafe`. `sync` grows `kind: "track"` and `counts.tracks`. All
additive — no `!`, no `Cargo.toml`/`CHANGELOG.md` edits, rides the daily train;
bob-mac-capture is untouched (`decisions:mac-capture-is-a-thin-client`).

`bob ref create <track>` works **day one** as an ordinary note PDF; a dedicated track
edition (the album edition filtered to one value, kicker `TRACK`) is Phase 3, now
unblocked since `4a36fbfe` wired album editions in.

### Budgets and the tests that catch the naive designs

- Track planning ≤ 150 ms added to `bob albums sync` (0.44 s today); first backfill is
  one commit; steady state: a frontmatter edit rewrites only entered/left tracks plus
  tally changes (1–4 files); a stale track is fresh on open in ≤ 1.5 s; capture lanes
  add **zero** reads (guard test).
- Golden fixtures: zettel-shaped (claim, footnotes, self-link, fence containing `## `),
  eat-shaped (`## Source` dump, 88-member track), adventures-shaped (list
  multi-membership, empty value, invalid value, kept H1).
- Behavioral: second sync is byte-identical; tidy-invariance; Obsidian-style link
  rewrite stays `stale`, never `edited`; hand edit becomes `edited` and is never
  written; deleting an edited file regenerates it; a track file contains exactly one
  YAML document; `eat/tracks/status/liked.md` is not a record and trips no
  `record_outside_album`; record stem `tracks` is refused; a `[morning, evening]`
  adventure appears on both slot tracks; bare `[[memory]]` still resolves to the
  record; empty `tv.verdict` values follow the A4 decision; bob's track writes schedule
  no trailing plugin sync.

## Phasing

1. **Phase 1 — bob-cli core (~3 days).** `albums::projection` extraction (coordinate
   with the in-flight `^fix-ref-album-notes` edition work); membership projector; track
   planner in sync with creates/updates/deletes, verify fix, full-byte deps, states and
   findings; `tracks:` key; noun/stem reservations; scanner exclusions and exact-path
   NoteIndex rule; docs (`docs/records.md`, JSON outputs — read `sase/memory/docs.md`
   first); glossary strand + decision record via `/sase_memory_write`; vault `track.md`
   type note and the excluded-files entry (human gesture).
2. **Phase 2 — bob-plugins (~2 days).** Plugin exclusions (**with or before the first
   backfill**); Track Card, record strips, edit guard, stale-on-open refresh,
   open-at-section; entry points and the `]n` ring; deploy via `bob plugins sync`.
   Do **not** present Phase 1 alone as the shipped feature: a folder of generated files
   without the card is functional but fails "beautiful" (`__grk`'s warning) — commit
   both phases in one epic.
3. **Phase 3 — on demand.** Track editions in `bob ref create`; narrative order
   within a track; in-card filter/cross-filter; write-back editing (the recorded
   reopen-trigger for the whole architecture).

## Open questions for Bryan

Defaults chosen.

1. **Empty tracks:** a file for every declared value (recommended; stable links, rare
   deletes, teaching empty states) — or occupied-only with create/delete churn, as
   three researchers preferred?
2. **Initial narrowing:** start with `tv: tracks: false`,
   `subscriptions: tracks: [status, cadence]`? And for `eat`, both `status` and
   `category`, or live with one first (`__mus` would start with one)?
3. **H2 shape:** plain heading text with the record link leading the meta line
   (recommended; clean anchors/outline, plugin makes it clickable) — or
   `## [[record|Title]]` wikilink headings as four researchers sketched?
4. **Confirm the storage call:** stored projections accept duplicate search hits
   (mitigated by the excluded-files entry) and a visible stale window in exchange for
   bytes-everywhere reading. If zero duplication matters more to you than
   Source-mode/agent/PDF fidelity, say so now — the fallback is the two-plane hybrid
   and it changes [Phase 1](#phasing).
5. **`podcasts.category`:** it is open suggest text today. Close the vocabulary to
   Choices if you want category tracks there; otherwise podcasts tracks `status` only.

## Where the swarm disagreed and how each was resolved

| Question | Positions | Resolution |
| --- | --- | --- |
| Stored bodies vs painted bodies | `__cld` stored; `__gem`/`__cdx` hydrated; `__grk` callout+paint; `__mus` embeds | **Stored projection** ([the architecture decision](#the-architecture-decision)): scale is tiny, Bryan's surfaces want bytes, every copy-cost has a verified guard, and the hydration plane is the costliest build with honest Find/Outline/export gaps. Flip conditions recorded. |
| Empty declared values | `__cdx`/`__cld` all-declared; `__grk`/`__mus`/`__gem` occupied-only | **All-declared** ([A4](#requirement-adjustments)), decided by the verified absence of delete support in the guarded writer plus stable links/rings; Bryan question [Q1](#open-questions-for-bryan). |
| Opt-in vs default-on | `__mus` opt-in `track_by:`; others default-on | **Default-on + `tracks:` narrowing** (A2): spec-faithful, sprawl bounded. |
| List Choices in v1 | `__mus` excluded; others included | **Included**: `adventures.slot` is live today, and the membership projector is new code either way. |
| Needs/missing-value track | `__mus` wanted `needs_<field>.md`; others no | **No needs track in v1**; invalid values stay check findings and the index ⚠️ group. |
| H2 shape | `__cld` plain text; `__grk`/`__mus`/`__gem`/`__cdx` wikilinked | **Plain H2 + leading `↗` link**, clickable at render time; [Q3](#open-questions-for-bryan). |
| `parent:` frontmatter | `__gem`/`__grk`/`__mus` yes; `__cld` no | **No `parent`; `album:` key** — verified: the reparent finding is type-blind and the plugin watcher keys on `parent`. |
| New CLI command | `__gem` `bob albums tracks show/list`; others none | **None in v1** — the stored file serves agents; list/check JSON covers inventory. |
| Record-count baselines | 259 vs 260 records, 45 vs 46 zettels | Vault moved between reads; immaterial to the design. |

## Memory drafts

For the implementer, via `/sase_memory_write`.

**Glossary strand `glossary:album-track`** ("Album Track", aka track, track file, track
note — adapted from `__cld`'s draft to the final choices):

> A bob-owned, read-only Markdown page at `<album>/tracks/<field>/<value>.md` that
> gathers every [[record-note]] of one [[album-note]] whose Choices field `<field>`
> holds the declared key `<value>`: one plain H2 per record in the album's walk order,
> each with its fields as a meta line (the track's own field omitted), its featured
> claim as a quote callout, and its whole body with headings one level deeper and
> chrome stripped (walk line, legacy `## Source`, block IDs, empty Notes). Every
> declared value of a tracked field has a track, empty ones included; a list field puts
> a record on several tracks; a missing or invalid value joins none. The album's
> optional top-level `tracks:` key narrows the tracked fields (default: every Choices
> field). `bob albums sync` is the only writer — nightly, frontmatter auto-sync, and
> opening a stale track run it; capture and `bob records` never do — and it never
> overwrites a track edited by hand (state `edited`; delete the file to regenerate).
> Tracks carry `type: "[[track]]"`, `track_field`/`track_value`, an `album:` link and
> no `parent`; they resolve by exact path only and stay out of album membership,
> Bases, and bob's task, stats, and bare-link indexes. `]n` walks a field's tracks in
> declared choice order; the Track Card paints the tally, chips, and rail and writes
> nothing. Edit the record, not the track. Not a [[record-note]], an `[!records]`
> index group, a `.base` view, a Pomodoro's trackedness, or a music track. See
> `docs/records.md`.

**Decision record `decisions:album-tracks-are-stored-projections`:** claim, rejected
alternatives (render-time hydration; membership-callout-only files; native embeds;
CLI/PDF-only; Dataview/Bases; writing tracks inside capture), costs (duplicated bytes,
scanner exclusions, a visible stale window), and reopen conditions (write-back editing;
~5 MB track volume; intolerable search duplication) — substantially `__cld` §8, with
`__gem`'s two-plane design named as the fallback shape.

## About this report

**Lead researcher consolidation** · 2026-12-03

### The task as written

`bob#^album-tracks` — "Any album field with a set of fixed values (e.g. status,
category, section) results in a file named `<album>/tracks/<field>/<value>.md`. Track
files render fast and lazily. Add a new 'album tracks' glossary strand. Track files
contain one H2 section for each record that uses that track; the entire record
(including markdown sections, which should be leveled up) should be rendered under each
of these H2 sections."

### Inputs and governing decisions

**Inputs:** five independent swarm reports (`__cdx`, `__cld`, `__grk`, `__mus`, `__gem`,
siblings in this directory), plus my own verification pass against bob-cli `834b9748`
(six commits past the researchers' shared `768d7412` baseline), the decisions roster,
and the glossary (Album Note, Album Card, Record Note, Record Card, Property Card,
Cabinet).

**Governing decisions:** `decisions:cabinets-absorb-catalogs-at-render-time`,
`decisions:capture-keystrokes-have-latency-budgets`,
`decisions:tree-notes-walk-sibling-rings`, `decisions:hidden-walk-marks-refresh-on-show`,
`decisions:vault-root-is-path-canonical` (path-canonical precedent),
`decisions:reference-ids-follow-file-stems` (keys-are-identity precedent),
`decisions:decision-rules-are-read-at-planning-time`,
`decisions:mac-capture-is-a-thin-client` (unaffected), and
`decisions:bob-cli-releases-ride-a-daily-train`. I re-read the full roster: **no
existing decision governs albums or records directly**, so this feature should mint one
(draft in [memory drafts](#memory-drafts)).

### Sources

- Peer reports in this directory: `album_track_notes__{cdx,cld,grk,mus,gem}.md` (read
  via `sase artifact read`; figures under their original `*_assets/` directories).
- My verification pass: bob-cli `834b9748` (`src/native/albums/{sync,registry,
  grouping}.rs`, `src/native/host_catalog/txn.rs`,
  `src/native/highlights_ref/note_snapshot/{album,album_projection}.rs`,
  `src/native/records/{schema,check}.rs`, `src/native/vault_links.rs`); the decisions
  roster and glossary via `sase memory read`; `~/bob/bob.md#^album-tracks`.
- Prior research cited by the swarm: `research:202612/album_reading_editions/…`,
  `research:202611/sase_blog_drafting_in_records/…`,
  `research:202611/album_index_group_by_section`.
- Figure: `album_track_notes__final_assets/track_ownership.{mmd,svg,png}`, Mermaid CLI
  12.0.0, Highlights PDF config, 553 × 1033 px, fit 86.4%.
