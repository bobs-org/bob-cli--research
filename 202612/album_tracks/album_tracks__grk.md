# Album tracks: reading notes for occupied choices

- **Researcher:** grk
- **Date:** 2026-12-03
- **Swarm suffix:** `__grk`
- **Question:** How should Bob implement album tracks so they are intuitive, reliable, and beautiful? Is the `^album-tracks` plan a good idea, and what should change?
- **Peer reports:** not consulted (per swarm instructions).
- **Input material:** vault task `bob#^album-tracks`; live `bob albums list -f json` (7 albums, 259 records, 60 occupied choice values); album notes `eat.md`, `sase_blog_zettel.md`; record samples `eat/la_malinche.md`, `eat/riverside_inn_bar.md`, `sase_blog_zettel/ai_slop.md`; `eat.base`; `docs/records.md`; `docs/reference/plugins/albums.md`; `docs/reference/plugins/record-card.md`; `docs/reference/plugins/cabinets.md`; album registry `src/native/albums/{grouping,index,sync,catalog}.rs`; record folder listing `src/native/records/catalog.rs`; album edition model `src/native/highlights_ref/note_snapshot/album.rs` (unwired into `plan_snapshot`); glossary Album Note, Album Card, Record Note, Record Card, Property Card, Cabinet, Link Walk; decisions `cabinets-absorb-catalogs-at-render-time`, `tree-notes-walk-sibling-rings`, `capture-keystrokes-have-latency-budgets`, `bob-cli-releases-ride-a-daily-train`, `mac-capture-is-a-thin-client`; prior research `research:202612/album_reading_editions/album_reading_editions__grk.md`.

Figures rendered with mermaid-cli 12.0.0 under the Highlights PDF config (DejaVu Sans, `securityLevel: strict`).

| Figure | SVG size | Fit |
| --- | ---: | ---: |
| Today versus proposed | 781.6 × 603 px | 83.5% |
| Store, paint, print | 618.3 × 672 px | 100% |
| Which fields mint tracks | 645.5 × 562 px | 100% |

## Bottom line

**Build it. The product idea is right. Concatenating whole record files into track notes is wrong.**

The hole is real. `[!records]` is a catalog of links. `eat.base` is a sortable table. A record note is one item. The in-flight album edition is a Highlights packet of the *whole* album. Nothing in the vault is a **readable slice**: all ☕ coffee restaurants with their notes, or the six zettels in `turn`, as one document you can open, walk, link, and print.

**Recommended solution in one paragraph:** Mint a new note species, **album track**, at `<album>/tracks/<field>/<value>.md` for every *occupied* Choices value (list fields included, a record on every matching value). Store a cheap bob-owned `[!track]` membership callout, never concatenated YAML. Paint a Track Card that inlines chrome-stripped record bodies under one wikilinked H2 per record, lazily in the viewport. Compile the same members through the existing `AlbumEdition` filter when `bob ref create` targets the track path. Discover tracks from Schema choice chips and a Tracks cabinet; keep the owner-card group chip jumping at the `[!records]` group. Painting never writes. Notes-only record edits restage zero track files.

## Critique of the plan

The plan as stated (`bob#^album-tracks`):

1. Any album field with a set of fixed values (status, category, section) results in `<album>/tracks/<field>/<value>.md`.
2. Track files render fast and lazily.
3. Add a new "album tracks" glossary strand.
4. Track files contain one H2 per record that uses that track; the entire record, with markdown sections leveled up, renders under each H2.

Lead a design that is intuitive, reliable, and beautiful.

**The product idea is good.** Bryan already groups albums three ways that do not read: the generated index (`docs/records.md` Grouping / `index_group_by`), the `]n` walk (`walk_by`), and Bases tables (`eat.base` already has 💚 Favorites and 🔖 To Try). He already wants a reading packet of album members (`^fix-ref-album-notes`, prior album-edition research). A track is the vault-native, per-choice version of that packet. `sase_blog_zettel/tracks/section/turn.md` is the "Turn < Session < Clan < Tribe" chapter. `eat/tracks/category/coffee.md` is the coffee list with notes, not sixteen separate opens.

![Today a slice is a catalog, a table, or one record; a track is a reading note of that slice](album_tracks__grk_assets/today_vs_proposed.png)

*Today an occupied choice opens an index group, a Bases table, or one record. The proposal adds a first-class track note whose Reading view is packed records and whose print path is a filtered album edition.*

**"Entire record" cannot mean the file bytes.** Record notes start with YAML frontmatter. Concatenating 88 liked restaurants produces 88 `---` documents in one Markdown file, which is not a document. They also start with a Bob-owned walk line and, on eat, often a `## Source` zorg dump. Those are chrome in a reading packet, the same omission the album-edition work already named. A track that pasted `eat/riverside_inn_bar.md` verbatim would lead with a neighbor rail and a fenced import line, then bury the one sentence Bryan cares about.

**Eager full-body writes fight both "fast and lazily" and the churn budget Bob already paid for.** `docs/records.md` Record walk bounds a status edit at **zero** walk-line rewrites. Inlining bodies would rewrite `eat/tracks/status/liked.md` (~57 KB of member source, 88 H2s, 40 of them with notes) on every liked restaurant's note bullet. Nightly `bob albums sync` would reprint every occupied track. That is the opposite of the index/walk design: stored catalogs stay small, derived counts paint live (`glossary:album-card`, `decisions:cabinets-absorb-catalogs-at-render-time`).

**"Any field with a set of fixed values" is the Choices kind, and the examples already agree.** Eat `category` is a `values:` mapping (☕ Coffee & treats … 🥂 Dinner & drinks). Podcast and subscription `category` are suggest *text*. Location on eat is suggest text with free town strings (`cranford`, `Chelsea Market in NYC`). Treating observed unique text as "fixed values" would mint unsafe path segments and an unbounded folder. Tracks follow `FieldKind::Choices`, including the one list field (`adventures.slot`).

**Empty declared choices should not get files.** Index rendering already omits empty groups (`grouping.rs`). Adventures `later` and `not_for_us`, zettel `tools` and five unused statuses, TV `verdict` (four choices, zero fills) would otherwise add empty notes that teach nothing. Occupied-only is 60 files today, not 82.

**The path under the album folder is right, and it is already almost safe.** Membership is immediate `.md` children of the album folder (`docs/records.md`; `list_folder_candidates`). Nested `eat/tracks/status/liked.md` is not a record. A `tracks/` directory is skipped because it is not Markdown. The remaining collisions are `eat/tracks.md` (that *would* be a record) and a record stem `tracks`. Reserve them. Give tracks `type: "[[album-track]]"` so `record_outside_album` does not fire.

**Dataview, Bases, and `![[record]]` transclusion are the wrong renderers.** Bob has been moving catalogs off Dataview onto bob-owned callouts. `eat.base` already covers the table job; duplicating Favorites as a track *table* would be a third sorter, not a reading packet. Obsidian transclusion of a record dumps YAML, the walk rail, and native Properties; Record Cards refuse embeds (`docs/reference/plugins/record-card.md`). Heading leveling has to be Bob's.

**I would still make the files.** A plugin-only virtual view cannot be linked, grepped, or failed-open on mobile. The path in the task is the identity. What I would not put *in* those files is a second copy of every record body.

## Requirement adjustments explicitly called out

These preserve the request. Each one is a change to the prompt as written.

**ADJ-1 — Tracks mint from Choices fields, not from "any field with repeated values."** `values:` mappings (status, eat/adventures category, zettel section, cadence, slot, …). Suggest text, dates, URLs, and numbers never mint tracks. Podcast `category` stays a facet on the index, not a folder of free-text files.

**ADJ-2 — Occupied declared values only.** Empty choices are omitted, matching `[!records]`. When the last member leaves, delete the track file in the same sync transaction. Invalid, blank, and needs-group records do not get a `_needs.md` in v1; they stay on the album index's ⚠️ group.

**ADJ-3 — Stored files are membership catalogs, not concatenated records.** The vault bytes are frontmatter plus a bob-owned `[!track]` callout of member wikilinks. That is what "results in a file" means for reliability: small, byte-stable except when membership changes, fail-open in Source mode and on mobile, backlinks from each record to the tracks it belongs to. `decisions:cabinets-absorb-catalogs-at-render-time` applies: the callout stays bob's; the cabinet paints over it; nothing hides without a working card.

**ADJ-4 — "The entire record" is the chrome-stripped reading body.** Under each H2: choice/text chips in schema order with the *track field omitted* (the track owns it), then `## Notes` and any other authored sections. Omit YAML, the walk rail, generated intros, and `## Source` import dumps (same rule as the album edition's `record_chrome`). Do not paste a second frontmatter.

**ADJ-5 — H2 is the canonical record, as a wikilink; authored headings demote one level.** `## [[eat/la_malinche|La Malinche]]`, then `### Notes`. Cap at `######`. Records with no body become a compact H2 plus chips (edition density `Row` / `Bare`); do not emit an empty `### Notes`.

**ADJ-6 — List Choices get multi-membership.** `adventures.slot` is the only live list Choices field. A record with `[morning, evening]` belongs on both tracks. Today's `group_value` returns `None` for a multi-value list, so walk/index bucketing cannot be reused as-is; tracks need a multi-bucket helper. Scalar Choices stay one track per record per field.

**ADJ-7 — Lazy is the paint, not the identity.** Nonempty tracks exist after `bob albums sync` and after a record write that changes membership. Opening a track never writes the vault (album-card rule: painting, peeking, and navigation never write). First paint is the stored callout, instant. Record bodies fill for the viewport, from canonical files and the cached album report, with at most one bob spawn per open if the report is cold (`decisions:capture-keystrokes-have-latency-budgets` spirit: nothing per open scales as records × files × process).

**ADJ-8 — Derived walks, no walk lines on tracks.** Sibling ring is the occupied values of the same field, declared order (`]n`). The album hub is `↑`. `]N` moves to the next Choices field's tracks, then back to the album. Written walk lines are the record exception; generated notes follow `decisions:tree-notes-walk-sibling-rings`.

**ADJ-9 — Reserve the child name `tracks`.** Refuse a record stem `tracks` (and `Tracks.md`) so `eat/tracks.md` cannot occupy the folder's immediate-member slot. Capture `@eat/tracks` and `@eat/tracks/…` refuse as record routes with a teaching rewrite to `@eat/`.

**ADJ-10 — One membership engine: filter `AlbumEdition` / `bucket_choice_members`, do not fork a second catalog.** Track order: when the track field is not `walk_by`, members follow walk order (liked coffee shops in morning-to-night category order). When it *is* the walk field, members follow title order, with `index_by` subgroup dividers as non-heading rules once a group exceeds 12 (reuse `LARGE_GROUP`). `bob ref create eat/tracks/category/coffee` is an edition filter, not a new typesetter.

**ADJ-11 — Tracks complement `[!records]` and Bases; they do not replace them.** Index = catalog. Bases = table. Track = reading packet. Keep the owner-card group-chip jump on the `[!records]` group (learned gesture). Schema choice chips and a new Tracks cabinet open the track file.

**ADJ-12 — Additive JSON, no `!`.** Grow `bob albums list` with optional `tracks[]` (`path`, `field`, `value`, `label`, `count`, `state`). Clients `decodeIfPresent`. No existing field changes.

**ADJ-13 — Out of scope for v1.** Suggest-text tracks; a `_needs` track; on-open vault writes; Dataview or Bases as the renderer; virtual-only files with no disk identity; auto-refreshing PDFs; mobile Track Cards (fail-open to the callout); capture that sets a field from `@eat/tracks/status/liked`; a `track_by` opt-out key.

## What the vault actually shows

Live `bob albums list -f json` on 2026-12-03, plus a folder scan of record sizes and H2s.

| Album | Records | Choices fields (occupied / declared) | Heaviest track |
| --- | ---: | --- | --- |
| Restaurants (`eat`) | 107 | status 3/3, category 9/9 | `status/liked` · 88 records · ~57 KB source |
| SASE Blog Zettel | 45 | status 1/6, section 15/16 | `section/future` · 9 records · claims + notes |
| Adventures | 28 | status 4/6, category 8/9, slot 3/3 (list), setting 3/3 | four fields; slot is multi-membership |
| Subscriptions | 28 | status 3/4, cadence 3/4, pricing 2/2 | money catalog; Bases already paints this album |
| Podcasts | 15 | status 2/3 | small; category is suggest text, not a track |
| TV | 23 | status 1/4, verdict 0/4 | `to_watch` only; skip empty verdict |
| Movies | 13 | status 2/2, verdict 1/4 | almost all stubs |

**259 records. 60 occupied track files if we mint every occupied Choices value. 82 if we also write empty declared choices.**

Record bodies are small (eat median 607 bytes; zettel median 567). Size is not the objection. Churn and YAML concatenation are. Across all records the H2 mix is 128 `Notes`, 105 `Source`, 1 `Draft`. `Source` is import residue (one-line zorg / URL fences), not reading material.

Eat already has a Bases companion:

```text
eat.base views: 🍽️ All Restaurants · 💚 Favorites · 🔖 To Try
```

Favorites is `status == "liked"` grouped by cuisine. That is the table. The track is the notes.

A compact record that should read well on `eat/tracks/category/mexican.md`:

```markdown
title: "La Malinche"
status: liked
category: mexican
location: "Rahway"

## Notes
- 2026-11-23: Got 3 tacos (one of each meet) last night when walking to UCPAC with Abby!
```

A zettel that should read well on `sase_blog_zettel/tracks/section/not_ready.md`:

```markdown
title: "AI Slop"
status: seed
claim: "I have noticed several different types of AI slop. …"
section: not_ready

## Notes
- 2026-11-17: See the corresponding [[ref/notes/sase_blog_261116|…]] task for the categories!
```

The in-tree album edition model already strips walk lines and `## Source` dumps and classifies Full / Row / Bare density (`note_snapshot/album.rs`). It is not wired into `plan_snapshot` yet. Tracks should consume that model, not reimplement chrome rules.

## Why a naive dump fails

Three facts from the current contract:

1. **Frontmatter is file-scoped.** One `---` … `---` block at the top of a note. A track that includes 88 records' YAML is not Markdown Bob, Obsidian, or pandoc will parse as one note.
2. **Immediate children are records.** `eat/*.md` are members; nested files are not, unless they are `type: [[record]]`, in which case they error `record_outside_album` (`records/check.rs`). Tracks must be a different type, nested on purpose.
3. **Painting never writes.** Album and record cards read cached reports and local metadata (`docs/reference/plugins/albums.md`, `glossary:property-card`). An "on open, compile the bodies into the file" implementation would make navigation a vault mutator.

A 88-H2 Source-mode packet *could* be written at sync time as chrome-stripped Markdown. That satisfies "files contain H2s" literally. It also reprints `liked.md` whenever any liked note changes, including a dated-notes stamp. The walk-line design exists because that class of rewrite was too noisy. Do not reopen it for tracks.

## Alternatives

| Approach | Intuitive | Reliable | Beautiful | Verdict |
| --- | --- | --- | --- | --- |
| Concatenate raw records into the track file | Looks like "the whole note" | YAML collision, Source dumps, huge git diffs | Ugly in Source, slow in Reading | Reject |
| Store compiled H2 packets at every sync | Source mode *is* the packet | Quiet only with digest short-circuit; notes-only edits still dirty the track | Fine in any renderer | Fallback if Bryan vetoes ADJ-3 |
| `![[record]]` transclusions | Familiar | No heading level, dumps YAML, Record Cards refuse embeds | Native Properties soup | Reject |
| Dataview / Bases as the track | Bryan already has `eat.base` | Live, but not a reading packet | Tables, not leveled notes | Complement, not the feature |
| Plugin virtual file, no disk | Fast, lazy | No `[[link]]`, no git, no mobile fail-open | Can be pretty | Reject as sole identity |
| On-open compile into the file | Lazy writes | Navigation writes the vault | Source becomes a packet after the first open | Reject; violates paint-never-writes |
| **Membership callout + Track Card + edition PDF** | Path is the identity; chips are the doors | Small files, bounded churn, fail-open catalog | Packed cards, H2 per record, same projector as album PDFs | **Recommend** |

![Membership is stored; bodies are painted lazily and compiled only for a PDF](album_tracks__grk_assets/store_paint_print.png)

*Canonical records stay the only body source. The track note stores member wikilinks. The Track Card paints viewport-lazy packed records. `bob ref create` filters the album edition by field and value.*

![Occupied choices mint a track file; other field kinds and empty values do not](album_tracks__grk_assets/which_fields.png)

*A Choices field with at least one record on a declared value writes `<album>/tracks/<field>/<value>.md`. Text, date, URL, number, and empty declared choices do not.*

## Recommended solution

### Identity

Path: `<album>/tracks/<field>/<value>.md`, using the stored choice key (`to_try`, `not_ready`, `the_agent_cli`), never the emoji label.

```markdown
---
parent: "[[eat]]"
type: "[[album-track]]"
title: "💚 Liked"
field: status
value: liked
---

## Track

> [!track] 88 restaurants · 💚 Liked
>
> - [[eat/amys_omelette_house|Amy's Omelette House]] — 🥞 Breakfast & brunch · Cherry Hill
> - [[eat/la_malinche|La Malinche]] — 🌮 Mexican & Latin · Rahway
> - …
```

`title` is the choice label with emoji. `parent` is the album, so parent walks pass through to the area or project the way albums already do. Tracks are not notebooks, not records, not task homes, not root parents.

### Membership and sync

Extend `bob albums sync` (and the record-write transaction that already rebuilds `[!records]`) with `kind: "track"`.

- Create a track when a value becomes occupied.
- Patch the callout when membership or titles change.
- Delete the file when the value is emptied.
- Notes-only and same-value field edits restage **0** track files.
- A status change restages **at most 2** track callouts (old value, new value) plus the records index.

Reuse `host_catalog` region planning so the callout is bob-owned the way `[!records]` is. Damaged tracks are left intact; healthy albums continue; `list`/`check` report `tracks[].state` as `current | missing | stale | damaged`.

Member order: walk order when the track field ≠ `walk_by` (liked restaurants in coffee → … → dinner); title / `index_by` order when the track *is* the walk field. Facet chips on callout rows skip the track field.

List Choices: one appearance per matching value. Do not put the record in a needs bucket because it has two slots.

### Track Card (beauty)

A property-card species on desktop Live Preview and Reading, same kit as Album and Record cards (`glossary:property-card`).

- Tile: choice emoji (else the album emoji).
- Kicker: `TRACK · <field label>` with the album as a crumb link (`TRACK · Status · Restaurants`).
- Title: choice label.
- Subtitle: `88 restaurants` from the callout tally, plus sibling chips of the same field (`🔖 To try` `💚 Liked` `🚫 Not liked`) that open sibling tracks.
- Body: one packed record per member.
  - Full: wikilinked H2, chips, then demoted `### Notes`.
  - Row: H2 plus chips (claim/location/amount).
  - Bare: H2 only.
- Cabinets: absorb `[!track]` (content) above Properties. Schema is not on this card; `=` is disabled or focuses the title. Edits happen on the canonical record (click the H2).
- Walk rail: derived, not stored. `‹ To try    🍽️ Liked · 2 of 3    Not liked ›`.

**Viewport lazy:** mount compact rows from the callout immediately. Read canonical bodies for the first screen of Full-density members, then for rows as they enter the viewport. Never open 88 Record Card *editors*. Never spawn bob per member.

Worked leveling for La Malinche on the Mexican track (track field `category` omitted from chips):

```markdown
## [[eat/la_malinche|La Malinche]]
💚 Liked · Rahway

### Notes
- 2026-11-23: Got 3 tacos (one of each meet) last night when walking to UCPAC with Abby!
```

Riverside Inn Bar on the same dinner track omits `## Source` and the walk rail; the dated zorg note under `### Notes` is what remains.

### Discovery

- **Tracks cabinet** on the album card, closed by default, summary `4 fields · 12 tracks` (eat). Each Choices field is a chip row. Empty declared values are muted and unopenable.
- **Schema choice chips** already show usage counts; Enter opens the track.
- **Owner-card group chip** stays on the `[!records]` group (ADJ-11).
- File explorer: one new `tracks/` folder beside the record notes.

### Print

Once album editions wire into `bob ref create` (sibling `^fix-ref-album-notes`):

```text
bob ref create eat/tracks/category/coffee
bob ref create sase_blog_zettel/tracks/section/turn
```

Filter `AlbumEdition` members to that `(field, value)`. Same masthead family with kicker `TRACK`. Do not block the vault feature on the PDF work: v1 is the note plus the card.

### Capture, completion, JSON

- `@eat/tracks` refuses: albums hold no tasks and tracks hold no records; teach `@eat/`.
- Completion after `@eat/` does not offer `tracks` as a record stem.
- `bob albums list -f json` grows `tracks[]` additively (`decisions:bob-cli-releases-ride-a-daily-train`: no `!` for an added optional array).
- Mac Capture is unchanged (`decisions:mac-capture-is-a-thin-client`).

### Glossary strand (draft)

> **Album Track.** A generated reading note for one occupied choice of one album field, at `<album>/tracks/<field>/<value>.md`, with frontmatter `type: "[[album-track]]"`. Bob owns a `[!track]` membership callout; the Track Card paints each member as an H2 with chrome-stripped, level-shifted body. Tracks are not records, task homes, or root parents. List Choices put a record on every matching value. Empty declared choices omit a file. See `docs/records.md`.

Link `[[album-note]]`, `[[album-card]]`, `[[record-note]]`, `[[record-card]]`, `[[property-card]]`, `[[cabinet]]`.

### Docs

- `docs/records.md`: a Track notes section beside Records index and Record walk (behavior contract).
- `docs/reference/plugins/albums.md` plus a short `album-track.md` plugin page (card, cabinet, lazy paint).
- `docs/reference/cli/albums.md`: sync grows `kind: track`.
- `docs/reference/json-outputs.md`: additive `tracks[]`.
- Do not present tracks as a new capture grammar.

### Phasing

1. **Identity and sync.** Type, path, reserve `tracks`, membership callout, list/check/sync, glossary, docs. User-visible as files plus Source-mode catalogs.
2. **Track Card.** Title slot, packed H2s, viewport-lazy bodies, Schema chips, Tracks cabinet, derived walk. This is the beauty release.
3. **Edition path.** `bob ref create <track>` once album editions land. Shared chrome stripper, no second projector.

Phase 1 is useful alone (linkable slices, backlinks). Do not ship phase 1 as the user-visible "album tracks" without a committed phase 2 in the same epic: a folder of callouts without the card fails "beautiful" and fails "H2 per record" in Reading view.

### Tests that would catch the naive design

- A track file contains exactly one YAML document.
- `eat/tracks/status/liked.md` is not in the eat record catalog and does not warn `record_outside_album`.
- Creating `eat/tracks.md` as a record is refused.
- Status `to_try` → `liked` restages two track callouts and zero other tracks; a notes-only update restages none.
- List field: one adventure with `slot: [morning, evening]` appears in both track callouts.
- Empty `verdict` on TV mints no files.
- Callout H2 count equals occupied membership; plugin Reading view demotes `## Notes` to `###` and drops walk lines and `## Source`.
- Opening a track with a cold cache does not spawn one bob per member.

## Risks and limits

- **Eat liked is 88 packed cards.** Viewport windowing is load-bearing. A naive "mount every Record Card" will hitch and fail "fast." Compact rows first, Full density on screen.
- **Three slice surfaces.** Index, Bases, tracks. The glossary and the cabinet copy have to say the jobs in one line each, or Bryan will hunt for which door is which.
- **Album-edition coupling.** Phase 3 should wait on `^fix-ref-album-notes`. Phase 2 can read canonical files directly and still match edition chrome rules by sharing `record_chrome`.
- **`dated_notes` is in flux** (`^rm-date-from-record-notes`). Tracks render notes as they exist; they do not restamp.
- **Music metaphor.** A vinyl album's tracks are sequential songs. These tracks are grooves / playlists by field. The glossary must say that in the first sentence so agents do not invent one file per record.

## Would I take a different approach?

I would keep the path, the occupied-choice rule, the glossary, and the H2-per-record *reading* structure. I would drop the implication that the stored Markdown is a concatenation of record files. That single change is what makes the feature reliable (bounded churn, one YAML document, paint-never-writes) and what makes it beautiful (Track Card and edition projector, not 88 pasted walk rails).

If Bryan vetoes ADJ-3 and wants Source mode to be the packet, the fallback is digest-short-circuited compiled bodies at sync, still chrome-stripped, still one YAML document at the top of the track. That is a larger sync surface. It is still better than pasting raw records.

Do not skip the files in favor of a filtered album view or a Bases view. The files are how a slice becomes a first-class note. That is the part of the plan that is already right.
