---
title: "Track Cards — fix the card you already shipped, then make it the album's back cover"
researcher: cld
date: 2026-12-04
task: "^track-cards (bob.md)"
links:
  - "^album-tracks (bob.md)"
  - "decisions:album-tracks-are-stored-projections"
  - "decisions:cabinets-absorb-catalogs-at-render-time"
  - "decisions:tree-notes-walk-sibling-rings"
---

# Track Cards — fix the card you already shipped, then make it the album's back cover

## Bottom line

1. **A Track Card already exists.** It landed last night in bob-plugins
   (`70f4eb10`, `426ff11b`, `c553787a`, `75441d40`) and is deployed on the
   Mac (Bob Ledger Tools 1.187.1, source `902161c0`, deployed 04:54 EST, 16
   minutes before your 05:10 screenshot). `bob` on the Mac reports
   `album_tracks_v1`, and in the reproduction every gate (`props_v1`,
   `album_tracks_v1`, the album report) passes. **You never saw it because it
   cannot mount in Live Preview, and in Reading view it paints on top of the old
   header instead of replacing it.** I reproduced your screenshot exactly in an
   isolated scratch vault (real Obsidian under xvfb on athena, latest plugins,
   your real `sase_blog_zettel` album). Then I proved the root causes by patching
   the scratch copy.
2. **There are three code bugs, plus a gap in the proof.** Live Preview never
   adopts the title slot, so the card is built and then dropped. Reading view
   hands an empty string to the frontmatter-ownership check, so native
   Properties stays. The `[!track]` callout fails a generic "catalog rows must be
   links" heuristic, so it never hides. The commit that claims "real-Obsidian
   proof" ran a stub that always exits 3 (`scripts/obsidian-track-ui-e2e.cjs:187`).
   Its test treats `UNRUN:` as a pass.
3. **The idea is right; the framing needs adjusting.** Don't build a *new* card.
   Make the existing one reliable first. Then redesign it into the album's
   "back cover": a disc tile with a share-of-album arc, a real tracklist, a
   seeded `＋ zettel` action, and a rail without duplicate arms. Keep the stored
   header in the file bytes. The card absorbs it; it does not delete it. Fix the
   header's own bytes too, because today its sentence is split between the
   callout title and the body.
4. **Glossary.** Add a `glossary:track-card` strand (drafted below). Drop the
   "Track Card" alias from `glossary:album-track`, and re-point the
   `glossary:property-card` and `glossary:cabinet` mentions to `[[track-card]]`.

The recommended solution, in four phases, is at the end.

## What you asked, and what is actually on disk

The `^track-cards` task asks to "Replace the header we use for album track notes
currently with a new property card (aka 'track card')" and to "Add a new 'track
card' glossary term." Your screenshot shows native Properties, the stored walk
line, and the stored `[!track]` callout at the top of
`sase_blog_zettel/tracks/section/turn.md`.

What exists today:

| Layer | State |
| --- | --- |
| bob-cli writer | `src/native/albums/track_render.rs` writes the walk line, the `[!track]` callout, and one H2 per record. `bob albums list -f json` reports `album_tracks_v1` and a `tracks` block per album (`items[]` with `field`, `value`, `label`, `count`, `path`, `state`). |
| bob-plugins card | `249ze-track-card-model.js` (model), `249zf-track-card-host.js` (mount), `249zg-track-card-ux.js` (edit guard, Restore), `241te-plugin-cabinet-track-records.js` (Records cabinet), `296l-plugin-nav-groups-track.js` (`]n`/`]N`). Docs: `docs/track-card.md`. |
| Glossary | "Track Card" is an *alias* of `glossary:album-track`. `glossary:property-card` and `glossary:cabinet` talk about "[[album-track]] Track Card". |
| Deploy | The Mac has the newest build (`902161c0`) and apollo's vault has `c553787a`. Both contain the bugs below. |

## Evidence

I ran a real Obsidian 1.x (snap, athena) against a **scratch copy** of the album:
`sase_blog_zettel` plus its parent chain, and your `.obsidian` config and
community plugins, with the bob plugins taken from bob-plugins `902161c0`.
`BOB_DIR`, `HOME`, and the profile pointed into `/tmp`. I drove it over CDP.
The live vault was never opened. The scripts are in
[`track_card_design__cld_assets/harness/`](track_card_design__cld_assets/harness/).

**Today, Live Preview.** This matches your screenshot. The probe found no card,
`.metadata-container` visible, the `[!track]` callout visible, and the inline
title "turn" visible. It *also* found `bob-track-card-surface` on the editor,
`trackCardModelFor()` returning a full model, `props_v1` `confirmed`, and the
report carrying `album_tracks_v1`. Data and gates are fine. The mount is the
failure.

![Today, Live Preview: no card; native Properties, walk line, and [!track] callout. Same as the Mac screenshot.](track_card_design__cld_assets/01_today_live_preview.png)

**Today, Reading view.** The card mounts, but native Properties, the stored walk
line, and the stored `[!track]` callout all still render under it, so the
header appears three times. The reading view also shows two hairlines above
every record H2.

![Today, Reading view: the Track Card mounts, but native Properties, the walk line, and the [!track] callout are still there](track_card_design__cld_assets/02_today_reading_view.png)

**With the two host fixes (scratch-only patch).** I made a roughly 15-line
patch to the built `main.js` *in the scratch vault only*. It adopts the title
slot in Live Preview the way the Notebook Card does, and it passes real source
text to the Reading-view ownership check. With it, the card mounts in both
views, native Properties hides, and the inline title hides. The stored walk
line and `[!track]` callout still show, which is the third bug.

![Scratch patch: card mounts in Live Preview; stored header still visible (third bug)](track_card_design__cld_assets/03_patched_live_preview.png)

## Root causes

| # | Symptom | Cause | Where | Fix |
| --- | --- | --- | --- | --- |
| 1 | Live Preview: no card at all | `buildTrackCardDecorations` builds the card, finds no adopted slot, and returns `Decoration.none`. It never calls `propertyCardAdoptTitle(view.dom, …)` and has no widget fallback. The Notebook, Prose, and Ref hosts all do both. | `plugins/bob-ledger-tools/src/249zf-track-card-host.js:885-917`; compare `249i-plugin-notebook-card-host.js:571-624` | Port the notebook host's Live Preview path: adopt the title slot, call `trackCardOwnMounted` with the editor doc text, and use a widget at the frontmatter end as the fallback. |
| 2 | Reading: card plus native Properties | `paintTrackCardReading` calls `trackCardOwnMounted(…, "", …)`. `propertyCardFrontmatterRecordEligible` then compares `""` against cached frontmatter and refuses ownership. The notebook host passes `notebookCardSourceCache.get(path)` and fills that cache with `notebookCardEnsureSource`. The track source cache is only filled by the Live Preview builder. | `249zf-track-card-host.js:727,730,761-769` | Add `trackCardEnsureSource(path)` (a `vault.cachedRead`, then refresh) and pass the cached source. |
| 3 | `[!track]` callout never absorbed | Tracks reuse the generic catalog-region scanner. `propertyCardCatalogRegionRowsManaged` refuses any non-head row without `[[…]]`. The `[!track]` rows "whose Section is …" and "Generated by `bob albums sync` …" never qualify, so the scanner reports "ambiguous track catalog row" damage and the plan is null. | `240wf-plugin-cabinet-regions.js:19,28-59`; `249zf-track-card-host.js:64-74` | Use a track-specific ownership rule (below). The `[!track]` head is not a catalog. |
| 4 | Stored walk line never hidden | No recognizer claims the track's `‹ prev · ↑ album · next ›` line. The Record Card's walk line becomes a docked rail; the track's does not. | `249zf` (absent) | Claim it under the same track ownership rule. The card's rail stands in for it. |
| 5 | Two hairlines per record in Reading | `.bob-track-card-surface h2` and `.bob-track-card-surface .el-h2` both get `border-block-start`, and Reading wraps every `h2` in `.el-h2`. | `plugins/bob-ledger-tools/styles.css` (the "Record sections on a track page" block) | Drop `.el-h2` from the border selector. |
| P | Nobody noticed | `realRun()` in the track e2e always `fail(…, 3)` with "staged but not executed". `scripts/test-obsidian-track-ui-e2e.cjs` passes on `UNRUN:`. `scripts/test-ledger-tools-track-card.cjs` stubs CodeMirror (`Decoration: {}`) and never calls `buildTrackCardDecorations`. | `scripts/obsidian-track-ui-e2e.cjs:186-191` | Make the e2e real (the album UI e2e already has the whole harness), and require its `pass: true` JSON before a "real-Obsidian proof" claim. |

Minor issues seen in the DOM dump: an empty duplicate `.bob-property-card-cabinets`
container precedes the real one. The foot stamp reads "no created date", which
is noise on a page that can never have one.

## Is this a good idea?

**Yes, a card is the right answer.** I would not take a different architecture.
These points decided it for me:

- Every other typed note in the vault opens on a title-slot card: album, record,
  notebook, prose, ref, area, project, bank, and root. A track that opens on raw
  frontmatter plus a callout feels like a broken page, not a chapter of an album.
  "Intuitive" here mostly means "looks like its siblings".
- `decisions:album-tracks-are-stored-projections` already chose stored bytes
  plus a render-time frame, and it names the Track Card as part of the evidence.
  `decisions:cabinets-absorb-catalogs-at-render-time` already says how a card
  may hide stored bytes. Nothing here needs a new architecture.
- The stored header still matters. Source mode, mobile (cards are desktop-only),
  GitHub, PDF, and the "card failed" fallback all read it. So the header must
  stay, and it must be good on its own.

**Where I disagree with the task as written:**

- "*New* property card" would build a third header on top of two broken ones.
  The model, the cabinet, the rail, the edit guard, and Restore are sound. Fix the
  host, then polish.
- "*Replace* the header" should mean *absorb at render time*, never delete from
  the bytes.
- The real risk is reliability, not design. The card shipped, was declared proven,
  and has never painted in the mode you actually use (Live Preview with Vim).

## Requirement adjustments (called out)

| # | Change | Why |
| --- | --- | --- |
| R1 | **Reframe "new card" as "make the shipped Track Card own the page"** in Live Preview *and* Reading. Acceptance: one card, no native Properties, no stored walk line, no `[!track]` callout, no inline title. It must hold whether the page is opened in Live Preview or Reading first, and with a cold cache. | Root causes 1-4. |
| R2 | **Keep the stored header in the file. The card absorbs it only while mounted and only when bob reports the page `current`.** Otherwise show it. | `decisions:album-tracks-are-stored-projections` and `decisions:cabinets-absorb-catalogs-at-render-time` (stored bytes stay bob's; nothing hides without a working stand-in). Bob already verifies the page bytes and reports `current`, `stale`, `edited`, or `missing`. That is stronger evidence than any row heuristic. |
| R3 | **Fix the stored header bytes in bob-cli.** The callout title line should be the tally only, and the sentence should move to the body. | Today `track_render.rs:116` writes `> [!track] 6 zettels · 🌱 6 seed Every zettel in [[…]]`, and the next line continues "whose Section is …". Obsidian makes the first line the callout *title*, so one sentence is split across title and body. Every card-less reader sees this, and the plugin scrapes the dek out of it with a `/\sEvery\s/` split. |
| R4 | **Replace the card's `↗ Record` action with `＋ <noun>` (and `⊞ Schema`).** | At the top of the page there is no "record under the cursor", so `↗ Record` opens the first record, which is an ambiguous primary action. Each record's meta line already has `↗ Zettel`, and the palette command remains. The action a track invites is *adding to it*. `＋ zettel` copies a capture draft seeded with this choice, the way the Album Card's `＋ zettel` copies its route. bob should author that draft text, because capture grammar belongs to bob. |
| R5 | **Add a Tracks cabinet (the tracklist) to the Track Card**, with this track's chip marked. | The rail shows only neighbours. With 16 sections, you want the whole map. This reuses the Album Card's Tracks cabinet provider. |
| R6 | **Back the "proof" with a real-Obsidian acceptance run**, and stop treating `UNRUN:` as green for this feature. | Root cause P. |
| R7 | **Glossary:** add a `track-card` strand, remove the alias from `album-track`, and re-point `property-card` and `cabinet`. | Your explicit ask. Drafts are below. |

## Design: the Track Card as the album's back cover

The metaphor already exists (album → tracks), so lean on it. A record sleeve's
back cover tells you which disc you're holding, what's on it, and where it sits
in the running order. That maps onto the card's three jobs: **identity**,
**contents**, and **position**.

The mock below is the real Obsidian theme. It is the patched card from the
scratch vault, reshaped in the live DOM by
[`harness/mock.js`](track_card_design__cld_assets/harness/mock.js), with numbers
from the cached album report. The Tracks cabinet is shown open for illustration;
by default it stays closed.

![Proposed Track Card: disc tile with share arc, ＋ zettel / ⊞ Schema, report-sourced dek, Tracks tracklist with the current track filled, single field arm, stored header absorbed, single hairlines](track_card_design__cld_assets/04_proposed_track_card.png)

![Proposed empty track: the dek teaches how to fill it, and ＋ zettel is one click away](track_card_design__cld_assets/05_proposed_empty_track.png)

For reference, this is the Record Card it should rhyme with. It mounts fine
today:

![Record Card reference (today, mounts correctly)](track_card_design__cld_assets/06_record_card_reference.png)

### Anatomy, top to bottom

**Tile: a disc.** Today the tile is a plain emoji square. The family rule is
that the species tile and kicker name the card, not its hue. Album cards use a
stacked-sheets tile and record cards a sheet tile; a track should be a **disc**:
a round tile with faint grooves in the album hue and the choice emoji as the
label. Its rim is a conic **arc showing the track's share of the album**
(6 of 50 is about 12%). For example, "Seed: 50 of 50" reads as a full ring and
"Draft: 0" as an empty one. Add an accessible label such as "6 of 50 zettels".
For list fields, shares can sum past 100%, which is still true per track. The
Root Card's ringed medallion is the precedent for a round tile.

**Kicker and title.** `TRACK · 📇 SASE BLOG ZETTEL · SECTION` is right and stays.
The title stays the choice label with its emoji moved to the tile, as today.

**Actions (top right): `＋ zettel` and `⊞ Schema`.** These replace `↗ Record`
(R4). They match the Album Card's buttons exactly, so the album and its tracks
feel like one object. `=` still opens the Schema Card at this field.

**Dek.** Use `6 of 50 zettels · 🌱 6 Seed · newest Dec 3`:

- "of 50" is the context a lone count lacks.
- The facet shows the other field's spread. On a Status track it would show
  sections.
- "newest" answers "is this track alive?", which is the Album Card catalog's
  "age since latest record" idea.

The dek should come from the report, not scraped callout prose (R3). An empty
track gets a teaching dek: "No zettels yet — set `status: draft` on a zettel, or
press **＋ zettel**." Today that teaching line exists only inside the
soon-hidden callout.

**Cabinets, in fixed family order: Records (`-2`), Tracks (`-1`), Properties
(`-0`).**

- **Records** stays: it is a jump list for long tracks (Seed has 50 members),
  and it is closed by default.
- **Tracks** is new (R5). It has one row per tracked field, with pill chips and
  counts. This track's chip is filled in the album hue, and empty tracks are
  dashed and faded. Upgrade the Album Card's Tracks cabinet chips to the same
  pills; today they are bare underlined links, which is fine on the album but
  busy here.
- **Properties** stays read-only. Its stamp should say `generated · current`
  (or the state), never "no created date".

**Rail (the floor).** Two changes keep the family rail but make it say more:

- Step row: `‹ 🧠 Memory · 📇 SASE Blog Zettel · 6 of 16 · 🚦 Gates ›`. The
  "k of n" moves next to the album, exactly as on the Record Card ("📇 SASE Blog
  Zettel · 20 of 51").
- Group row: with two tracked fields, `[N` and `]N` land on the same field, and
  today both arms read "Status", one with a wrap glyph. Show **one** arm,
  `⇄ Status`, when prev equals next. Hide the row when the album tracks one
  field, and keep both arms at three or more. Keep the tick meter.

**Body.** Keep the scoped styling that works: the pull-quote in the album hue
and the muted meta line. Fix the double hairline (root cause 5).

### What the card must never do

These are unchanged family rules, restated because they decide reliability:

- Painting never writes the vault or spawns bob.
- `＋ zettel` only copies to the clipboard.
- Restore keeps its confirm-then-sync flow.
- Anything uncertain shows the stored header and native Properties. Examples:
  report state not `current`, an unrecognised head shape, Source mode, mobile,
  embeds, hover, and print.
- The Live Preview cursor reveal applies as on every card: a cursor inside the
  absorbed lines shows the raw Markdown.

### The track ownership rule (replacing the heuristic)

This rule implements R2. Hide the stored walk line and the `[!track]` callout
when **all** of these hold:

1. The Track Card is mounted and owns the title slot for this path.
2. The cached report says this page's `state` is `current`. bob compared the
   bytes, so a hand edit (`edited`) automatically keeps everything visible and
   lights the red pill.
3. The source still has the bob shape: the first body line is a walk line of
   wikilinks, and the next block starts with `> [!track]`. The fingerprint is
   taken from the source, as the cabinet absorber already does.

Each stand-in has a working replacement: the rail replaces the walk line, and
the card head (tally, state pill, teaching dek) replaces the callout. That
matches `decisions:cabinets-absorb-catalogs-at-render-time` ("nothing hides
without a working cabinet") in spirit. If you want that spelled out, write a
new decision record, "A Track Card absorbs a current track's stored header";
don't stretch the cabinet rule silently.

## Stored bytes (bob-cli) — R3

Today (`src/native/albums/track_render.rs:116-137`):

```markdown
> [!track] 6 zettels · 🌱 6 seed Every zettel in [[sase_blog_zettel|SASE Blog Zettel]]
> whose Section is 🔁 Turn \< Session \< Clan \< Tribe.
> Generated by `bob albums sync` — edit the zettels, not this page.
```

Proposed:

```markdown
> [!track] 6 zettels · 🌱 6 Seed
> Every zettel in [[sase_blog_zettel|SASE Blog Zettel]] whose Section is 🔁 Turn \< Session \< Clan \< Tribe.
> Generated by `bob albums sync` — edit the zettels, not this page.
```

This is one writer change; every track is rewritten on its next sync, which is
the only writer's job anyway. The tally should keep the label's case ("Seed",
not "seed"). Ship order: the plugin first (its dek parser already accepts a
head without "Every"), then bob-cli on the release train.

Additive report fields per `tracks.items[]` would remove the last bit of
scraping, and none of them breaks the JSON contract:

- `capture`: the seeded draft text for `＋ zettel`.
- `latest`: the newest member date.
- `facets`: counts by the album's group field.

## Glossary (R7)

Routing per `/sase_memory_write`: this turn only recommends. The implementing
plan should carry one memory decision per changed note, defaulting to `true`,
with `requested:` quoting you: *"I want to start rendering a new "track card"
(this glossary term should be re-defined--it should not be an alias for album
track)"*.

**New strand `glossary:track-card`** (draft; fold in whatever the
implementation actually ships):

> **Track Card** — aka track title card
>
> The note-top [[property-card]] for an [[album-track]] page. Bob Ledger Tools
> paints it in desktop Live Preview and Reading view in place of native
> Properties and the page's stored header (its walk line and `[!track]`
> callout), which stays byte-for-byte in the file for Source mode, mobile,
> GitHub, and PDF readers.
>
> - **Identity.** A disc tile wearing the choice emoji in the album hue, with an
>   arc showing the track's share of the album, and a `TRACK · <Album> · <Field>`
>   kicker lead the choice label and a tally dek (`6 of 50 zettels · 🌱 6 Seed`).
>   An empty track teaches how to fill it.
> - **Data.** Only the cached `bob albums list` report: counts, the field's ring,
>   and the page's state. A pill shows only when the page is stale, missing, or
>   edited; Restore regenerates an edited page.
> - **Cabinets and floor.** Records (the page's member sections), Tracks (the
>   album's tracklist with this choice marked), and the read-only Properties
>   foot; the walk rail is the floor.
> - **Keys and actions.** `-` arms the cabinet pick; `=` and ⊞ Schema open the
>   album Schema Card at this field; ＋ *noun* copies a capture draft seeded with
>   this choice.
> - **Passive.** Painting never writes or spawns bob. The stored header hides
>   only while the card is mounted and bob reports the page current; anything
>   uncertain shows it and restores native Properties.
>
> Not the track page itself, the album's Tracks cabinet, an [[album-card]], or a
> [[record-card]]. See `docs/reference/plugins/track-card.md`.

**Edits to existing strands:**

- `glossary:album-track`:
  - Drop "Track Card" from the aka line.
  - Change "In Obsidian, the Track Card frames the page." to "In Obsidian, a
    [[track-card]] frames the page."
  - The walk keys can stay on the page term.
- `glossary:property-card`: change "[[album-track]] Track Card views" to
  "[[track-card]] views".
- `glossary:cabinet`: change "Records on an [[album-track]] Track Card" to
  "Records and Tracks on a [[track-card]]".

Also update bob-plugins `docs/track-card.md`: the `↗ Record` action, the
Tracks cabinet, the ownership rule, and the tile.

## Decisions consulted

| Decision | Bearing |
| --- | --- |
| `decisions:album-tracks-are-stored-projections` | Governs. Bytes stay bob's, a render-time frame is on top, and `bob albums sync` is the one writer. R2 and R3 comply. |
| `decisions:cabinets-absorb-catalogs-at-render-time` | Governs hiding. Stored bytes stay, and nothing hides without a working stand-in. The track rule above is a sibling of it; record it as a new decision if you want it explicit. |
| `decisions:tree-notes-walk-sibling-rings` | Precedent: the rail is the card's floor and no walk order is written. The rail changes keep that. |
| `decisions:bob-cli-releases-ride-a-daily-train` | The R3 bytes and the additive report fields ship on the train. They are not contract breaks, so no `!`. |
| `decisions:mac-capture-is-a-thin-client` | Analogous only: capture grammar is bob's, so bob should author the seeded `＋ zettel` draft. |

## Options considered

| Option | Verdict |
| --- | --- |
| A. No card; just improve the stored header | Rejected as the end state. It can't do state pills, Restore, a tracklist, or a rail, and it fails "beautiful". Keep it as the fallback (R3). |
| B. Build a brand-new Track Card | Rejected. It would duplicate a sound model, cabinet, rail, and UX and re-learn the same host lessons. |
| C. **Fix the shipped card's host, then polish (recommended)** | The fixes are about 40 lines in the host, one new ownership rule, and one CSS line. The polish is mostly reuse (Album Card buttons, Tracks cabinet, rail). |
| D. Delete the stored header from the bytes | Rejected by both decisions. Card-less readers would lose the page head. |
| E. Dataview, Bases, or embeds | Rejected by `decisions:album-tracks-are-stored-projections`. |

## Recommended solution

**Phase 0: make it real (bob-plugins, about half a day).**

1. Port the Notebook host's Live Preview mount into `buildTrackCardDecorations`:
   adopt the title slot, own it with the editor doc text, and fall back to a
   widget.
2. Add `trackCardEnsureSource` and pass the real source in Reading view.
3. Replace the generic catalog absorb for `track` with the three-condition
   ownership rule. Claim both the walk line and the `[!track]` callout.
4. CSS: one hairline per record, and drop the empty cabinets container.
5. Make `scripts/obsidian-track-ui-e2e.cjs` actually run, porting from
   `obsidian-album-ui-e2e.cjs`. Run it Live-Preview-first and Reading-first
   with a cold source cache, plus an `edited` page (header must stay visible).
   Assert one visible card, hidden native Properties, a hidden walk line and
   `[!track]` callout, and a hidden inline title. My
   [`probe.cjs`](track_card_design__cld_assets/harness/probe.cjs) shows the
   minimal shape.
6. Add a unit guard: when the model is non-null, the Live Preview builder must
   adopt a slot or emit a widget.
7. Run `bob plugins sync`, then look at `turn.md` on the Mac.

**Phase 1: honest bytes (bob-cli, release train).** Move the tally alone onto
the `[!track]` title line (R3), and add the per-item `capture`, `latest`, and
`facets` fields to `bob albums list -f json`.

**Phase 2: the back cover (bob-plugins).**

- Disc tile with the share arc.
- `＋ <noun>` and `⊞ Schema` replace `↗ Record`.
- A report-sourced dek and an empty-track teaching dek.
- The Tracks cabinet with the current chip filled, plus pill chips shared with
  the Album Card's Tracks cabinet.
- Rail: "album · k of n" in the step row, one `⇄ Field` arm when prev equals
  next, and no group row for a single field.
- Foot stamp `generated · current`.

Prove it with the Phase 0 e2e and Mac screenshots in both themes.

**Phase 3: words.** Update the glossary (the new `track-card` strand and three
strand edits, via the plan's memory decisions) and `docs/track-card.md`. Write
a decision record for the track ownership rule if you want it explicit.

**Open questions, with my defaults:**

1. Should Tracks open by default? Default: closed, per the family rule; turn it
   on with `cabinets: { track: { tracks: open } }` if you find yourself always
   opening it.
2. Should `＋ zettel` copy to the clipboard or open the Mac capture panel
   pre-filled? Default: copy, to match the Album Card; revisit if the Mac app
   grows a "prefill" URL.

## Appendix: reproducing this

[`harness/probe.cjs`](track_card_design__cld_assets/harness/probe.cjs) takes
`VAULT OUT OBSIDIAN BOB`. It initializes a git origin for the scratch vault,
runs `bob albums sync` with a scratch `BOB_DIR` and `HOME`, launches Obsidian
with `--remote-debugging-port` and a scratch profile, and opens notes per
`SCENARIOS=name:path:live|preview`. For each note it records a DOM and plugin
probe (cards, `.metadata-container`, `[!track]` visibility, `albumReportState`,
`trackCardModelFor`, `props_v1` state) and takes a screenshot. `HOOK_<name>`
runs a page script after the probe; `mock.js` is the design mock.

I ran it as follows:

```
xvfb-run -a node --experimental-websocket probe.cjs <vault> <out> /snap/obsidian/current/app/obsidian $(which bob)
```

The run was on athena (Node 20.19, bob 0.6.0), with `PLUGINS_MIN=1` to load only
the bob plugins plus relative line numbers. With every third-party plugin
enabled, the first run's evaluate calls hung; I didn't chase that because the
bob-only run reproduces the bug exactly.
