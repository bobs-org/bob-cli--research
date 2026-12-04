# Track Card: a property-card species for album tracks

**Researcher:** grk · **Date:** 2026-12-04 · **Swarm suffix:** `__grk`
**Question:** How should Bob start rendering a new Track Card at the top of album tracks — redefining that glossary term so it is no longer an alias for Album Track — so the result is intuitive, reliable, and beautiful? Is the `^track-cards` plan a good idea, and what should change?
**Peer reports:** not consulted (per swarm instructions).
**Input material:** `~/bob/bob.md#^track-cards` and its screenshot `img/20261204_051042.png`; live track `sase_blog_zettel/tracks/section/turn.md`; type note `track.md`; `bob albums list -f json` on 2026-12-04; glossary Album Card, Album Note, Album Track, Property Card, Record Card, Record Note, Cabinet, Root Card, Notebook Card; decisions `album-tracks-are-stored-projections`, `cabinets-absorb-catalogs-at-render-time`, `bob-cli-releases-ride-a-daily-train`, `mac-capture-is-a-thin-client`; `plan:202612/album_tracks.md`; `plan:202612/album_tracks_landing.md`; `docs/records.md`; bob-plugins `docs/track-card.md`, `249ze-track-card-model.js`, `249zf-track-card-host.js`, `249zg-track-card-ux.js`, `240t-plugin-property-card-note-species.js`, `241te-plugin-cabinet-track-records.js`; bob-cli `src/native/albums/track_render.rs`; prior research `research:202612/album_track_notes/album_track_notes.md`.

Figures rendered with mermaid-cli 12.0.0 under the Highlights PDF config (DejaVu Sans, `securityLevel: strict`).

## Bottom line

**Yes — replace the track header with a property-card species named Track Card. Split that term from Album Track. Make the card local-first so it actually mounts.**

The plan is the right family of work. Every other first-class Bob note already has a title-slot card. A track currently opens as three stacked headers (native Properties, a walk line, a salmon `[!track]` callout) that the reader has to climb before the first zettel. That is the opposite of the album-tracks beauty rule: *nothing on the page is chrome you have to read past*.

The surprising fact: **the species already exists in bob-plugins.** Epic `bob-cli-tz` registered `kind: "track"`, painted a host, absorbed `[!track]`, docked a rail, added a Records cabinet, and wrote `docs/track-card.md`. Bryan's screenshot is that card **failing open**. `trackCardModel` returns null unless the cached `bob albums list` report carries `album_tracks_v1` *and* the album entry. No model, no mount, native Properties stay. That gate is why a generated page still looks like YAML plus a callout after the plugin landed.

**Recommended solution:** keep the stored Album Track bytes (`decisions:album-tracks-are-stored-projections`). Finish the existing Track Card as a sibling of Record Card and Notebook Card: identity from the note, report data as a patch, native Properties hidden once the title slot is owned. Redefine glossary **Track Card** as the property-card species and leave **Album Track** as the stored page. Do not invent a new widget family, do not hydrate record bodies, do not add a CLI noun.

## Critique of the plan

The task as written (`bob.md#^track-cards`):

1. Replace the header currently used for album track notes with a new property card (aka "track card"), with a screenshot of `sase_blog_zettel/tracks/section/turn`.
2. Add a new "track card" glossary term.

**The idea is good.** A track is a reading surface. The header is the first thing the eye hits, and today it is the ugliest part of the page. A property card is the kit Bob already uses to make a note species look like itself: tile, kicker word, title, dek, rail, cabinets, fail-open native Properties. Restyling the `[!track]` callout into a fake card would fight that family. Concatenating less chrome into the stored file would make Source mode, GitHub, and PDF worse (`decisions:cabinets-absorb-catalogs-at-render-time`).

**The framing is under-specified in three ways that would send an implementer the wrong direction.**

First, it reads like a greenfield card. It is not. The plugin host, model, UX, Records cabinet, Album Card Tracks cabinet, CSS, unit tests, and a real-Obsidian e2e harness already live under bob-cli-tz. The comment in `240t-plugin-property-card-note-species.js` still says "Until the track_card phase lands it mounts no card" — that sentence is false and should die with this work. The job is to make the landed species *behave* like the rest of the family, then name it correctly in the glossary.

Second, "replace the header" circles the walk line and the `[!track]` callout in the screenshot. Native Properties sit *above* that box and are the worse offender: six bob-owned keys (`type`, `album`, `track_field`, `track_value`, `title`, `aliases`) as an Obsidian YAML table whose visible title is the file stem `turn`. A Track Card that absorbs the callout and leaves native Properties would still fail the screenshot test.

Third, "add a new track card glossary term" has to *redefine* an existing alias. Today `glossary:album-track` lists `Track Card` as an aka for the stored page, while `glossary:property-card` already describes Track Card as a card-family member. Agents will keep collapsing the two ideas until the alias is removed.

A different approach I would not take: a two-plane hydrator that paints record bodies at view time. That was rejected for the stored page itself (`decisions:album-tracks-are-stored-projections`) and it is worse as a header. The bodies are already in the file. The header is the gap.

## What exists today

### The screenshot is the fail-open

![Live Preview of sase_blog_zettel/tracks/section/turn.md on 2026-12-04, showing native Properties, a walk line, and a salmon track callout above the first zettel](track_card_property_species__grk_assets/today_native_header.png)

*Figure 1. The circled header in `^track-cards`. Native Properties name the species as YAML. The walk line and `[!track]` callout then repeat the same facts as Markdown. The first record heading is below the fold of chrome. Source: vault screenshot `img/20261204_051042.png`.*

The stored page at `sase_blog_zettel/tracks/section/turn.md` is already the right document:

- Frontmatter `type: "[[track]]"`, `album: "[[sase_blog_zettel]]"`, `track_field: section`, `track_value: turn`, title `🔁 Turn < Session < Clan < Tribe`.
- Walk line `‹ Memory · ↑ SASE Blog Zettel · Gates ›`.
- `[!track]` tally `6 zettels · 🌱 6 seed` plus the teaching line "Generated by `bob albums sync` — edit the zettels, not this page."
- Six H2s, each with a `↗ Zettel` meta line and a `[!quote]` claim.

`bob albums list -f json` on this host reports `album_tracks_v1` and `sase_blog_zettel.tracks.state = current` (22 items: 6 status + 16 section). The plugin styles the unscoped `[!track]` callout (disc icon) even with the card off, which is why the screenshot's callout already looks "designed" while native Properties do not.

### The plugin species is built, then ungated only after a report

Verified in bob-plugins master:

| Piece | Where | Status |
| --- | --- | --- |
| Species `track`, word Track, tile `plain`, icon `disc-3` | `240f-plugin-property-card-species.js` | Registered |
| Precedence: bank, root, album, **track**, record, … | `240t` `propertyCardNoteSpecies` | Correct; track beats record |
| Title model, kicker, dek, state pill, ring | `249ze-track-card-model.js` | Returns **null** without `album_tracks_v1` and the album entry |
| Host, title slot, `[!track]` absorption, rail floor | `249zf-track-card-host.js` | Paints only when the model is non-null |
| Edit guard, Restore, stale-on-open | `249zg-track-card-ux.js` | Present |
| Records cabinet of H2 rows | `241te-plugin-cabinet-track-records.js` | Present |
| Album Card Tracks cabinet | `241tf-plugin-cabinet-tracks.js` | Present; open-by-default on album cards |
| `=` / Ctrl+Shift+P → Schema Card at `track_field` | `248m`, navigation fallback | Landed in `75441d40` |
| CSS hairline / muted meta / pull-quote | `styles.css` `.bob-track-card-surface` | Landed for Reading and Live Preview |
| Tests + e2e harness | `test-ledger-tools-track-card.cjs`, `obsidian-track-ui-e2e.cjs` | Present; model test *pins* the capability gate |
| Docs | bob-plugins `docs/track-card.md` | Describes the intended card, not the screenshot |

The unit test `"the model needs the track kind and the tracks capability"` asserts that an empty `capabilities` array yields `null`. That is the screenshot, encoded as a passing test.

Notebook Card's model comment is the family contract this species violates: "The shell is local-first: title and summary come from the current note … before that report arrives." Record Card paints the title from local metadata before any report. Track Card waits.

Release-train skew makes the wait expensive (`decisions:bob-cli-releases-ride-a-daily-train`). The landing plan for `bob-cli-tz` already warned that apollo's installed `bob` did not yet know tracks. A newer plugin plus an older binary produces exactly native Properties plus a styled callout.

### Scale that shapes the card

Live vault, 2026-12-04:

| Track | Bytes | Member H2s |
| --- | ---: | ---: |
| `sase_blog_zettel/tracks/section/turn.md` (the screenshot) | 2.7 KB | 6 |
| `eat/tracks/status/liked.md` | 19.6 KB | **88** |

Bodies are small. An open Records cabinet of 88 rows is not. The reading *is* the H2s; the cabinet is a table of contents.

## Requirement adjustments

Call these out as changes to `^track-cards` as written, and as corrections to the tz Track Card contract where they disagree.

**ADJ-1 — Glossary split, not an extra alias.** New strand **Track Card**. Remove `Track Card` from Album Track's aka list (`track` and `track file` stay). Point Album Track at Track Card the way Record Note points at Record Card. `glossary:property-card` and `glossary:cabinet` already mention the species; retarget those `[[album-track]] Track Card` links to `[[track-card]]`.

**ADJ-2 — Local-first identity. This is the load-bearing fix.** A canonical track path plus `type: "[[track]]"` plus a title paints the card from the note: tile, kicker (album stem and field key until the report names them), title, dek parsed from the stored `[!track]` head, rail from the stored walk line. `album_tracks_v1` patches state, ring membership, Restore, and album hue. A cold or old report no longer unmounts the card.

**ADJ-3 — Hide native Properties on title ownership with `props_v1` alone.** Every stored key is bob-owned and read-only. Waiting on `album_tracks_v1` to hide YAML is what leaves the six-row table in the screenshot. `+` still opens the Property Editor; managed keys stay locked. `=` still opens the album Schema Card at `track_field`.

**ADJ-4 — Absorb the walk line and the `[!track]` callout; do not delete them.** Stored bytes stay bob's (`decisions:cabinets-absorb-catalogs-at-render-time`). Uncertain contexts, Source mode, mobile, embeds, and print keep the callout and walk line. The card is the Live Preview / Reading replacement.

**ADJ-5 — Drop 💿 as the visible fallback.** The species icon is already `disc-3`. A CD emoji leans on the music sense the Album Track glossary spends a sentence ruling out. Tile: leading choice emoji in the album hue; if the label has no emoji, the Lucide disc, not 💿.

**ADJ-6 — Relocate ↗ Record off the title block.** The command `bob-ledger-tools:open-track-record` is cursor-relative. A permanent title-block button asks "which record?" at the top of a six-zettel page. Keep the palette command and the edit-guard notice. Show a title action only when a record section is focused, or omit it.

**ADJ-7 — Records cabinet stays closed on first paint.** Family default is closed unless `cabinets:` opens it. Do not add `cabinets.track.records: open`. `eat/tracks/status/liked` has 88 H2s; an open TOC of 88 rows is chrome in front of the reading. `-1` opens it. The Album Card's Tracks cabinet may stay default-open: that cabinet is the *index* of tracks, not a TOC of one track's members.

**ADJ-8 — No new CLI, no capture work, no stored-byte rewrite.** `cli_rules.md` does not want a noun without a membership rule. Capture must not touch tracks (`decisions:album-tracks-are-stored-projections`, `decisions:mac-capture-is-a-thin-client`). Do not slim `track_render.rs` in this pass; the teaching callout is the fail-open header.

**ADJ-9 — No new decision record.** The stored-vs-painted choice is already `decisions:album-tracks-are-stored-projections`. Local-first paint is already the property-card family rule. This work *implements* those records.

**ADJ-10 — No in-card filter, cross-field pills, or per-H2 widgets.** Those were Phase 3 niceties in the album-tracks research. CSS-only section styling is the beauty budget. 88 records at 20 KB already viewport-lazy in CodeMirror 6.

**ADJ-11 — Delete the stale "until track_card lands" comment** in `240t`. Species precedence already returns `"track"`.

## Recommended design

### Glossary

**Album Track** (keep, aliases `track`, `track file` only). The stored, bob-owned, read-only Markdown page at `<album>/tracks/<field>/<key>.md`. One writer: `bob albums sync`.

**Track Card** (new). The property-card species Bob Ledger Tools paints in the title slot of an Album Track in desktop Live Preview and Reading view. It owns one visible title, absorbs the stored walk line and `[!track]` callout while mounted, docks the field rail as the card floor, and stacks a Records cabinet over a read-only Properties cabinet. Painting never writes and never spawns bob. Native Properties return when evidence is uncertain. `=` opens the album Schema Card at this track's field. Not the stored page, a Record Card, an Album Card, or a music track.

That split is the same cut Bob already uses for Record Note / Record Card and Album Note / Album Card.

![Record notes are the editable source; bob albums sync writes an Album Track page; Record Card and Track Card are the Obsidian title-slot species](track_card_property_species__grk_assets/note_vs_card.png)

*Figure 2. An Album Track is a stored page. A Track Card is the property-card species that frames it. Source: `note_vs_card.mmd`, mermaid-cli 12.0.0, SVG 470 × 430 px, fit 100%.*

### Identity block

On `sase_blog_zettel/tracks/section/turn.md`, once mounted:

```text
[🔁]  TRACK · 📇 SASE Blog Zettel · Section
      Turn < Session < Clan < Tribe
      6 zettels · 🌱 6 seed
‹ Memory    Section 6 of 16    Gates ›
```

- **Tile.** Choice emoji in the album hue (here 🔁, from the title / choice label). Fallback: species `disc-3` icon.
- **Kicker.** Species word `TRACK`, then the album (linked, wearing *its* emoji — 📇 is `sase_blog_zettel.emoji`, not a generic album glyph) and the field label (`Section`).
- **Title.** Choice label with the leading emoji stripped, because the tile carries it. The file stem `turn` never leads.
- **Dek.** The stored `[!track]` head, already `6 zettels · 🌱 6 seed`. Count-only fallback (`6 zettels`) when the head is missing. Empty track: `0 zettels` plus the stored teaching sentence, absorbed with the callout.
- **State pill.** Quiet when current. `Refreshing…` / `Missing — syncing…` / `Edited by hand` + Restore only when the report says so. No pill on a cold report.

The teaching line "edit the zettels, not this page" lives in the absorbed callout for fail-open, and in the edit-guard notice when someone types. It does not occupy a salmon band under the title once the card is on.

### Floor, cabinets, body

![The Track Card owns identity, a docked rail, and cabinets; record headings stay in the body](track_card_property_species__grk_assets/card_anatomy.png)

*Figure 3. Card chrome stops at the cabinets. Record headings are the reading, with hairline, muted meta, and pull-quote claim. Source: `card_anatomy.mmd`, mermaid-cli 12.0.0, SVG 307 × 478 px, fit 100%.*

- **Rail.** Docked as the card floor from the stored walk line, plus `k of n` from the field ring when the report is ready. `[n` / `]n` step the field; `[N` / `]N` jump to the first track of the neighbouring tracked field. Ghosts for missing siblings, with a sync hint. Same pattern as the Record Card rail.
- **Cabinets.** Properties `-0` (read-only inventory of every key). Records `-1` (H2 rows from the metadata cache; click scrolls and, in Live Preview, moves the cursor). `--` steps the stack. Bare `_` stays Vim's first-non-blank motion.
- **Body.** CSS only: hairline above each member H2, muted small meta line, `[!quote]` as a pull-quote with a 2 px bar in the album hue. No click-to-open on the heading (Live Preview Vim cursor placement). The `↗ Zettel` meta link is the native open.

### Mount rule

![A track path and title paint identity from the note; a missing albums report currently unmounts the card and should leave it mounted](track_card_property_species__grk_assets/local_first_mount.png)

*Figure 4. Today a missing `album_tracks_v1` report unmounts the card (the screenshot). Proposed: identity stays mounted from the note; the report only patches state and the ring. Source: `local_first_mount.mmd`, mermaid-cli 12.0.0, SVG 755 × 848 px, fit 86.5%.*

Eligibility for *species* is path + `type: "[[track]]"` (already true in `propertyCardNoteSpecies`). Eligibility for *paint* should be the same, plus a title. Capability `album_tracks_v1` is a patch gate, not a mount gate.

### Keys and editors

| Gesture | Track Card |
| --- | --- |
| `=` | Album Schema Card at `track_field` |
| `+` | Property Editor, every managed key locked |
| `-` / `-0` / `-1` / `--` | Cabinet pick / Properties / Records / step |
| First edit | Notice: generated page, Open record, Undo |
| Ctrl+Shift+P | Schema Card at this field, never the bullet picker |
| Open track record | Palette command; optional focused-section action |

There is no track editor. Edits belong on the record. Restore (trash + sync) is the only write the plugin requests, and `bob albums sync` remains the only writer of track bytes.

### Discovery (already designed; keep)

Do not rebuild entry points. They are the intuition of the feature:

- Album Card Tracks cabinet (field rows, value chips with counts).
- Record Card choice chips, landing on this record's H2.
- Schema cabinet choice chips.
- Records-group hover `↗` when the group field is tracked.

The Track Card is what those doors open onto. If it fails open to native Properties, the doors look broken.

### Docs and memory

- bob-plugins `docs/track-card.md` is the behaviour reference (`docs.md`: plugin hotkeys and card behaviour live in plugin reference). Update the capability sentence so identity is local-first.
- bob-cli `docs/records.md` already describes the stored page; add one sentence that Obsidian frames it with the Track Card.
- Glossary via `/sase_memory_write` in the implementing plan: new `track-card` strand, Album Track alias correction, cabinet/property-card link retarget. Default that memory decision to `true` with `requested:` quoting Bryan's "Add a new track card glossary term" and the instruction that it must not remain an alias.

## Implementation path

One bob-plugins tale, then a small memory pass. No bob-cli source change.

1. **Local-first model** in `249ze`: paint from path, frontmatter, and source text; treat a missing report as `state: "unknown"` with no pill; keep the existing capability checks for report-derived fields only. Rewrite the unit test that requires `album_tracks_v1` to mount.
2. **Host** in `249zf`: `trackCardEligible` follows species, not `trackCardModelFor !== null`. Hide native Properties when the title slot is owned and `props_v1` is confirmed. Parse the dek and rail from source when the report is cold.
3. **Beauty nits:** disc-3 fallback, no always-on ↗ Record, Records cabinet closed, delete the stale `240t` comment.
4. **Tests:** model without capabilities still returns identity; e2e mounts with a cold report and hides native Properties; existing absorption / rail / Schema / edit-guard cases stay.
5. **Docs + glossary** as above. `bob plugins sync`. No `Cargo.toml` / `CHANGELOG.md` edits.

A later `just install` or the daily train still matters for *report* chrome (ring counts, Restore, hue). It must not matter for the title slot.

## What would change my mind

- Bryan wants write-back editing from the track. That reopens `decisions:album-tracks-are-stored-projections` and is a different epic.
- The 88-member liked track proves an in-card filter is needed. That is a later cabinet search, not a hydrator.
- He prefers the salmon callout as the header and only wants native Properties hidden. That would still be a property card with a thinner identity; I would still split the glossary.

## Recommended solution

Ship **Track Card** as the property-card species for **Album Track** pages: local-first title slot, absorbed walk line and `[!track]` callout, docked field rail, closed Records cabinet, read-only Properties, Schema on `=`, edit guard, no 💿, no title-block ↗ Record. Redefine the glossary so Track Card is that species and Album Track is the stored page. Finish the card bob-plugins already has; do not start a new one.
