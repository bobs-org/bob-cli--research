# Track Cards Design & Implementation Research

**Context:** `~/bob/bob.md#^track-cards` (linked to `^album-tracks`), screenshot `~/bob/img/20261204_051042.png` (`sase_blog_zettel/tracks/section/turn.md`).
**Governing decisions consulted:** `decisions:album-tracks-are-stored-projections`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:tree-notes-walk-sibling-rings`, `decisions:hidden-walk-marks-refresh-on-show`, `decisions:q-and-ctrl-bracket-mirror-esc`, `decisions:bob-cli-releases-ride-a-daily-train`, `decisions:vault-root-is-path-canonical`, `decisions:bank-hub-is-path-canonical-never-area`, `decisions:reference-ids-follow-file-stems`.

---

## 1. Executive Summary

Before designing anything new, a forensic check of the codebase and live vault uncovered a surprise: **a Track Card implementation already exists in `bob-plugins` (`70f4eb10`, `426ff11b`, `c553787a`, `75441d40`) and is already deployed to `~/bob/.obsidian/plugins/bob-ledger-tools/` (v1.187.1, `c553787a`).** Moreover, the bottom status bar in your screenshot (`Links · Section 6/16 · |< Status · < 🧠 Memory · 🚦 Gates > · Status >|`) proves that your Mac already has the `album_tracks_v1` CLI capability active.

You saw raw Properties, the raw walk line, and the raw `[!track]` callout instead of a card because **12 verified defects** break mounting, hiding, and styling across Live Preview and Reading view—starting with a fatal omission in `buildTrackCardDecorations()` (`249zf-track-card-host.js:845–918`) that constructs the Track Card DOM in memory, never mounts it into the title slot or a CodeMirror widget, and returns `Decoration.none`. None of these defects were caught because unit tests only exercised isolated helpers and `scripts/obsidian-track-ui-e2e.cjs:186–193` was committed as a non-running stub that throws `"staged but not executed"`.

**Bottom-line verdict:**

1. **The goal is unequivocally worth doing.** Replacing the noisy 6-row native Properties table, raw filename title (`turn`), raw walk line, and garbled `[!track]` callout with a calm, album-hued **Track Card**—and splitting **`Track Card`** into its own glossary strand—completes Bob's 14-species Property Card family and makes album tracks genuinely pleasant to read.
2. **Do not just hotfix the mount bug on the existing card.** Taking a fresh design pass reveals several structural and visual flaws in the `bob-cli-tz` draft: a `plain` tile + glossy `💿` fallback that breaks the identity kit's silhouette grammar; cold-start blanking instead of local-first painting; a broken Markdown newline in `bob-cli`'s `[!track]` renderer that forces brittle regex scraping; a useless blank page on the 15 empty tracks in your vault (21% of all tracks); a config clash with `cabinets.all.records: { open_up_to: 5 }`; and a broken, unstyled `↗ Record` button in the card header.
3. **Recommended path (Option B):** Rebuild the Track Card cleanly on the shared Property Card kit (staying well within `bob-ledger-tools/main.js`'s tight **27.3 KB** remaining bundle headroom by replacing bloated/duplicated code in `249zf`), land a tiny additive `bob-cli` cleanup (`track_render.rs` callout newline + optional structured tally breakdown in `bob albums list -f json`), split `glossary:track-card` out of `glossary:album-track`, and replace the fake E2E stub with a real Obsidian CDP proof.

---

## 2. Forensic Audit: Why No Track Card Rendered on `turn.md`

Inspecting `~/bob/img/20261204_051042.png` alongside `~/bob/.obsidian/plugins/bob-ledger-tools/.bob-deploy.json`, `sase/repos/linked/bob-plugins`, and `bob-cli` establishes the exact runtime state when you opened `sase_blog_zettel/tracks/section/turn.md` in Live Preview:

- **What was already working:** `navGroupsTrackResolve` (`296l-plugin-nav-groups-track.js:93`) gated on `capabilities.includes("album_tracks_v1")` and painted `Section 6/16` and `|< Status … Status >|` in the status bar. That rules out a stale `bob` binary or missing capability as the root cause.
- **What failed:** Every layer of the Track Card rendering stack had an independent defect. Even if the Live Preview mount bug had been fixed alone, the walk line, `[!track]` callout, and native Properties would *still* have failed to hide.

### 2.1 The 12 Verified Defects

| # | Severity | Location | Verified Defect | User-Visible Impact |
|---|---|---|---|---|
| 1 | **Fatal** | `bob-plugins` `249zf-track-card-host.js:845–918` | `buildTrackCardDecorations()` builds `card = fresh` in memory, **never calls `propertyCardAdoptTitle(view.dom, card, ...)`**, never returns a CodeMirror `WidgetType` fallback, and returns `Decoration.none`. (All 6 sibling cards have two `propertyCardAdoptTitle` call sites—Reading + Live Preview; Track Card has only Reading.) | **Zero card renders in Live Preview.** |
| 2 | **Fatal** | `bob-plugins` `240wf-plugin-cabinet-regions.js:37–59, 321–330` | `propertyCardCatalogRegionForHide(text, "track")` runs `propertyCardCatalogRegionRowsManaged()` for every `kind !== "records"`, requiring every non-blank callout body line to contain `[[…]]`. `[!track]` lines 2–3 are prose (`whose Section is …`, `Generated by …`) without wikilinks. | `[!track]` absorption **always** returns `damage` and fails open in both Live Preview and Reading view. |
| 3 | **Fatal** | `bob-plugins` `249zf-track-card-host.js:723` | Uses `propertyCardHomeTitleRecognizer(model.title)` (`requireHeading: true`, `follower: () => false`). Track pages have **no H1**—line 11 is the stored walk line (`‹ 🧠 Memory · ↑ SASE Blog Zettel · 🚦 Gates ›`). Compare `recordSheetTitleRecognizer` (`242w`), which sets `requireHeading: false` and recognizes walk lines. | Stored walk line **never hides**, duplicating the card's docked floor rail. |
| 4 | **Fatal** | `bob-plugins` `249zf-track-card-host.js:727, 730, 752, 761–769` | `paintTrackCardReading()` passes `sourceText = ""` to `trackCardOwnMounted()`, failing `propertyCardFrontmatterCacheEvidence()`. And `trackCardSourceTextFor()` only checks `trackCardSourceCache` (populated solely by Live Preview), with no `vault.read` fallback (`propertyCardFootAdapterEnsureSource`). | In Reading view, native Properties **never hide**, `[!track]` **never absorbs**, and the dek loses its status breakdown. |
| 5 | **Fatal** | `bob-plugins` `249zf-track-card-host.js:911–915` | Live Preview passes `card.querySelector(".bob-property-card-foot")` instead of `card` as `mount` to `trackCardOwnMounted()`, failing both `data-track-source` and `mount.querySelector(".bob-property-card-foot")` in `240q:556–557`. It also omits `this.trackCardTrackFoot(view.dom, path, card)`. | Native Properties **never hide** in Live Preview, and `-0`/`-1`/`--` cannot locate the mounted foot. |
| 6 | **High** | `bob-cli` `src/native/albums/track_render.rs:115–118` | Emits `> [!track] {tally} Every {member_noun} in [[…]]\n` with **no newline** between `{tally}` and `Every …`. | Obsidian renders both the tally and the first half of the sentence inside the bold callout title (`6 zettels · 🌱 6 seed Every zettel in SASE Blog Zettel`), forcing `249ze:181` to regex-scrape `/\sEvery\s/i`. |
| 7 | **High** | `bob-plugins` `249zf-track-card-host.js:653–670` vs `240r:378–387` | `trackCardAppendFoot()` calls `propertyCardFootAdapterAppend()`, which already runs `propertyCardCabinetsAssemble()` (with `plugin: null`). Then `trackCardBuildMounted()` calls `propertyCardCabinetsAssemble()` a **second** time, ripping `.bob-property-card-foot` out of the first wrapper and omitting `keyLive` and `repaint`. | Leaves an orphaned empty `.bob-property-card-cabinets` div, drops the `-1` rest keycap, and breaks cross-pane cabinet sync. |
| 8 | **Medium** | `bob-plugins` `240m-plugin-property-card-created.js:191` & `249zf:418` | `"track"` is omitted from the `silent` list for missing `created` dates, and `trackCardFootSpec()` passes `sourceText: undefined`. | Every track card (which deterministically omits `created`) prints a false **`no created date`** warning and loses YAML line numbers for `y` jumps. |
| 9 | **Medium** | `bob-plugins` `240q-plugin-property-card-frontmatter-ownership.js:777` | `propertyCardFrontmatterCoordinatorCapabilityChanged()` refreshes every sibling card when `props_v1` confirms asynchronously on boot, but omits `scheduleTrackCardRefresh`. | An already-open track stays in native Properties after startup capability confirmation. |
| 10 | **Medium** | `bob-plugins` `249zg-track-card-ux.js:345` & `styles.css` | `trackCardOpenRecordFromCard()` calls `this.trackCardOpenTargetFor(sourcePath, null)`—passing `null` instead of the cursor position, so it **always** opens record #1 while its tooltip says *"Open the record under the cursor"*. `.bob-track-card-open-record` also has **zero CSS rules**. | Misleading button rendered as an unstyled gray native Obsidian button inside the kicker row. |
| 11 | **Medium** | `bob-plugins` `styles.css:16752–16770, 16788` | (a) `.bob-track-card-surface h2, .bob-track-card-surface .el-h2` matches **both** `<div class="el-h2">` and its child `<h2>` in Reading view (double hairline + double top padding); (b) `.callout[data-callout="quote"] > .callout-title { display: none; }` hides titles of authored quotes inside record bodies; (c) `.callout[data-callout="track"]` passes a full CSS color into `--callout-color` where Obsidian expects an `R, G, B` triplet. | Double borders in Reading view, broken authored quote titles, and broken callout tinting when card is off. |
| 12 | **Medium** | `bob-plugins` `249ze-track-card-model.js:198, 280, 331` & `241te:64–66` | (a) Model returns `null` when report is cold instead of painting local identity first; (b) `trackCardTallyText` uses `plural.replace(/s$/, "")` instead of `entry.singular` from JSON; (c) `trackRecordsAppliesFor` omits `sourceText`, losing the breakdown in the Records cabinet summary; (d) `emoji \|\| "💿"` bypasses `240f`'s Lucide icon fallback. | Startup flash, broken irregular singulars (`entries` → `entrie`), mismatched cabinet summaries, and glossy `💿` on emoji-less choices (`subscriptions` cadences). |

### 2.2 Why Verification Missed Everything

Two process gaps let all 12 defects ship:

1. **Pure-helper unit tests masked missing integration.** `scripts/test-ledger-tools-track-card.cjs` never called `buildTrackCardDecorations()`, `paintTrackCardReading()`, or `propertyCardCatalogRegionForHide(realTrackText, "track")`—its absorption test (`lines 288–292`) literally asserted only `spec.callout === "track"`.
2. **Fake real-Obsidian E2E script.** While sibling suites (`obsidian-album-ui-e2e.cjs` at 184 KB, `obsidian-record-card-e2e.cjs` at 90 KB, `obsidian-root-card-e2e.cjs` at 49 KB) launch real Electron Obsidian under `xvfb-run` and inspect live DOM over CDP, `scripts/obsidian-track-ui-e2e.cjs` (10 KB, landed in `75441d40`) left `realRun()` as an unimplemented `fail("real-Obsidian Track Card run is staged but not executed in this checkout...")`.

```mermaid
---
title: "Why Track Card failed to mount, and what changes"
accTitle: "Track Card render pipeline today versus proposed"
accDescr: "Side-by-side comparison showing Today's five broken Track Card stages on the left and the proposed fixed stages on the right."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 230
---
flowchart TB
  subgraph NEXT["Proposed pipeline"]
    direction TB
    N_MODEL["`**1. Local-first model**<br/>Paints identity; report patches`"]
    N_MOUNT["`**2. Title-slot adoption**<br/>Both views + widget fallback`"]
    N_WALK["`**3. Track walk recognizer**<br/>Hides stored walk line`"]
    N_ABS["`**4. Track callout guard**<br/>Verifies head + prose lines`"]
    N_FM["`**5. Shared foot & ownership**<br/>One stack; confirmed source`"]
    N_MODEL -.-> N_MOUNT -.-> N_WALK -.-> N_ABS -.-> N_FM
  end
  subgraph TODAY["Today (current plugin)"]
    direction TB
    T_MODEL["`**1. Track model**<br/>Gated on cold report`"]
    T_MOUNT["`**2. Live Preview mount**<br/>Never adopts slot; drops card`"]
    T_WALK["`**3. Walk line hiding**<br/>H1 recognizer misses it`"]
    T_ABS["`**4. Callout absorption**<br/>Prose rows fail link check`"]
    T_FM["`**5. Native Properties**<br/>Wrong mount or empty source`"]
    T_MODEL --> T_MOUNT --> T_WALK --> T_ABS --> T_FM
  end
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef proposed stroke-dasharray:5 3
  class T_MODEL,T_MOUNT,T_WALK,T_ABS,T_FM risk
  class N_MODEL focus
  class N_MODEL proposed
  class N_MOUNT,N_WALK,N_ABS,N_FM outcome
  class N_MOUNT,N_WALK,N_ABS,N_FM proposed
  style TODAY fill:none,stroke:#C0392B
  style NEXT fill:none,stroke:#2E7D4F
```

*Caption: Today's plugin fails at every render stage from cold gating through native-Properties takeover; the proposed pipeline fixes all five stages on the shared Property Card kit (verified with `mmdc 12.0.0`, 676 × 673 px, 96.6% PDF fit).*

---

## 3. Critique of the Plan & Justified Requirement Adjustments

### 3.1 Is a Track Card a Good Idea?

**Yes—strongly.** Look at `~/bob/img/20261204_051042.png`: without a Track Card, opening `turn.md` greets you with a raw snake_case filename H1 (`turn`), a 6-row editable-looking native Properties table for a *read-only* generated page, a plain wikilink walk line, and a garbled orange callout—roughly 320px of machine chrome before the first zettel appears. Replacing that top block with a Property Card while keeping the stored Markdown intact (per `decisions:album-tracks-are-stored-projections` and `decisions:cabinets-absorb-catalogs-at-render-time`) brings Track pages up to the standard of Album, Record, Notebook, Prose, Ref, Area, Project, and Root notes.

### 3.2 Seven Justified Adjustments to the Existing Design & Requirements

Rather than merely patching `bob-cli-tz`'s broken code, I recommend **seven concrete requirement adjustments**, each justified by live vault data or Property Card kit invariants:

1. **Give Track its own silhouette tile (`divider`) and drop the hardcoded `💿` emoji fallback.**
   - *Why:* The identity kit's design rule (`240f-plugin-property-card-species.js:2–3`) is *"Hue says where, form says what, and words say both."* Every species has a unique silhouette readable in grayscale and `forced-colors`: `stack` (Album), `sheet` (Record), `leaf` (Day/Period), `field` (Area), `pennant` (Project), `spine` (Notebook), `folio` (Prose), `ribbon` (Ref), `medallion` (Root). Reusing `plain` made Track indistinguishable from Bank, and forcing `emoji || "💿"` bypassed `240f`'s monochrome Lucide icon while leaning on the music-disc metaphor `glossary:album-track` explicitly rejects.
   - *Adjustment:* Add a **`divider`** tile form—a crisp tabbed index-divider silhouette (a small raised tab along the top-leading edge in `--bob-property-card-accent`) that visually belongs to the `stack` (Album) → `divider` (Track) → `sheet` (Record) family. Inside the tile, show the choice's leading emoji if present (`🔁`, `☕`, `💚`), else a monochrome Lucide `list-filter` (or `layers-2`) icon tinted in `--bob-property-card-ink`. (In your live vault, all 4 `subscriptions` cadence tracks—`Monthly`, `Every 4 weeks`, `Quarterly`, `Yearly`—have no leading emoji and benefit immediately.)

2. **Paint local identity immediately (local-first), then patch report state in place.**
   - *Why:* Every sibling Property Card paints its shell synchronously from local metadata before `bob` reports return (~360ms). A track note already carries `title`, `album`, `track_field`, `track_value`, and `aliases` (`"<Album Title> · <Field Label> · <Choice Label>"`) in frontmatter, plus the parent album's cached frontmatter (for emoji + hue), the stored walk line, and Obsidian's cached H2 headings. Waiting for `album_tracks_v1` causes a visible flash of native Properties + raw callout on cold opens.
   - *Adjustment:* Paint the local Track Card shell synchronously from local metadata + cached source (matching `Record Card`'s walk-rail precedent in `docs/record-card.md:80–81`). Gate *automatic sync*, *live state pills* (`Refreshing…` / `Edited by hand`), *group-row `[N`/`]N` field jumps*, and *structured tally chips* on `album_tracks_v1`, and keep native-Properties hiding strictly gated on `props_v1` + confirmed source/cache parity + editor routing.

3. **Fix `track_render.rs`'s callout newline AND emit structured breakdown data in `bob albums list -f json`.**
   - *Why:* Today `track_render.rs:115–118` concatenates the tally and first prose sentence onto the callout title line (`> [!track] 6 zettels · 🌱 6 seed Every zettel in …`). That looks broken whenever the card is off (Source preview, mobile, embeds, GitHub, PDF) and forced `249ze` into brittle `/\sEvery\s/i` regex scraping. Meanwhile, `bob albums list -f json` already computes track membership on every run.
   - *Adjustment:*
     - In `bob-cli` `track_render.rs`, emit the tally alone on the `[!track]` title line and move `Every <noun> in [[…]] whose …` onto line 2 (matching standard Obsidian callout syntax).
     - Add two optional, additive fields to `tracks.items[]` in `bob albums list -f json` (`tally`: string, `breakdown`: `[{ field, value, label, count }]`, omitted or empty when the track's own field is the group field). Additive JSON preserves `decisions:bob-cli-releases-ride-a-daily-train`, and lets the Track Card render **styled breakdown chips** (e.g., `🌱 6 seed`, or on `adventures/tracks/slot/morning.md`: `🔖 2 to try` `😍 1 loved` `✅ 1 tried`)—which can even link to those status tracks when the breakdown field is also tracked!
     - Because `bob-plugins` must work before the next daily `bob-cli` release train ships, the plugin falls back gracefully to parsing the clean (or legacy) `[!track]` head until the new JSON fields appear.

4. **Design a real empty-track state AND resolve the `Records` cabinet default-open clash.**
   - *Why (live vault data):* Auditing all 7 live albums via `bob albums list -f json` shows **72 generated tracks across 6 active albums (`tv` is `tracks: false`), and 15 of them (21%) are empty**:
     - `sase_blog_zettel`: 22 tracks (6 empty, max 51)
     - `adventures`: 21 tracks (3 empty, max 19)
     - `eat`: 12 tracks (0 empty, max 88)
     - `subscriptions`: 8 tracks (2 empty, 4 emoji-less, max 15)
     - `movies`: 6 tracks (3 empty, max 11)
     - `podcasts`: 3 tracks (1 empty, max 9)
   - Today, absorbing `[!track]` on an empty track (`sase_blog_zettel/tracks/status/draft.md`) hides the capture/frontmatter instructions and leaves a blank void under the card, while the `Records` cabinet falsely says *"No record sections yet — sync the album to fill this track."*
   - Simultaneously, your `~/bob/bob/config.yml` sets `cabinets: all: records: { open_up_to: 5 }`. On an Album Card that's ideal because `Records` absorbs the only copy of the list. On a 3-record Track Card, however, auto-opening `Records` displays a 3-item jump list right above the exact same 3 H2 sections already visible two inches below.
   - *Adjustment:*
     - **Empty tracks (`count === 0`):** Omit the `Records` cabinet entirely (matching `glossary:cabinet`: *"Empty catalogs get none"*) and paint a quiet dashed empty-state strip inside the card explaining how records land here (e.g., `Set status: draft on a zettel, or capture with - status:: draft`) plus a one-click copy-capture pill.
     - **Non-empty tracks (`count >= 1`):** Keep the `Records` jump-list cabinet (invaluable on `eat/tracks/status/liked.md` with 88 restaurants and `sase_blog_zettel/tracks/status/seed.md` with 51 zettels), enrich each row with a subtle trailing `↗` source-record link beside the scroll-to-H2 button, and **keep `Records` closed by default on Track Cards** (honoring an explicit `cabinets.track.records` rule in `config.yml`, rather than inheriting `cabinets.all.records` meant for album catalogs).

5. **Replace the broken `↗ Record` card-header button with `＋ <noun>` and `⊞ Schema`.**
   - *Why:* Every record section already leads with `[[album/stem|↗ Zettel]]` right under its H2. Putting `↗ Record` in the card's top-right kicker row is confusing when you are at the top of the page (or in Reading view with no cursor), and `trackCardOpenRecordFromCard()` was passing `null` for the cursor position anyway.
   - *Adjustment:* Mirror `Album Card`'s exact kicker-row action pills (`.bob-album-header-copy` and `.bob-album-header-schema`):
     - **`＋ <noun>`** (e.g., `＋ Zettel`, `＋ Restaurant`): copies a track-prepopulated capture template (`@sase_blog_zettel/\n- section:: turn`) to clipboard so you can capture a new record directly into this track in one paste.
     - **`⊞ Schema`**: visible mouse equivalent of `=`, opening the album Schema Card focused directly on `track_field`.
     - **Fix and keep** `bob-ledger-tools:open-track-record` (*"Open track record at this section"*) in the command palette and edit-guard notice, properly reading the active editor's cursor line.

6. **Upgrade the floor rail and body typography to match Record Card's polish.**
   - *Why:* Today's rail omits the visible `6 of 16` position from the step row (leaving only `↑ SASE Blog Zettel` centered while hiding `6 of 16` in screen-reader-only text), calls `workspace.openLinkText` directly instead of routing through Navigation Hotkeys (losing jump history and risking accidental empty-note creation on ghost clicks), and applies double top borders to H2s in Reading view.
   - *Adjustment:*
     - Center of Step Row: `↑ SASE Blog Zettel · 6 of 16` (wide) / `6/16` (narrow `< 28rem`), matching Record Card (`🍽️ Eat · 3 of 104`), with `↺` wrap marks at ring ends.
     - Group Row (when ≥ 2 tracked fields OR > 1 choice in the field): `⏮ Status   ▮▮▮▮▮■▮▮▮▮▮▮▮▮▮▮   Status ⏭` (the kit's `propertyCardBuildGroupRow` already switches cleanly to a thumb bar above 21 choices and adds tooltips per tick).
     - Clicking a step/group arm routes through Navigation Hotkeys' link-walk / missing-track sync guard (`openMissingTrackThroughSync` for ghosts, `openLinkText` with jump-history recording for existing tracks).
     - Body CSS: remove the redundant `.bob-track-card-surface h2` rule so Reading view only borders `.el-h2` once; suppress the hairline on the very first H2 directly below the card; scope `[!quote]` title hiding to the featured claim directly following a record's meta line (`.el-h2 + .el-p + .el-blockquote .callout[data-callout="quote"]` in Reading, or a subtle micro-label `CLAIM` instead of hiding) so authored `> [!quote]` callouts inside record notes never lose their titles; fix `.callout[data-callout="track"]` fallback CSS to match `.callout[data-callout="albums"]` (`color-mix` background/border instead of invalid `--callout-color`).

7. **Redefine `Track Card` as its own glossary strand (not an alias of `Album Track`).**
   - *Why:* Every other pair in Bob's glossary separates the vault file from its Property Card (`Album Note` / `Album Card`, `Record Note` / `Record Card`, `Area Note` / `Area Card`, `Project Note` / `Project Card`, `Notebook` / `Notebook Card`, `Prose Note` / `Prose Card`, `Reference Note` / `Ref Card`). Only `glossary:album-track` currently lists `aka track, track file, Track Card`.
   - *Adjustment:* Remove `Track Card` from `glossary:album-track`'s aliases, create a dedicated `glossary:track-card` strand (with alias `track title card`), and update `glossary:property-card` and `glossary:cabinet` to link `[[track-card]]` directly.

---

## 4. Track Card Design Specification

### 4.1 Visual Anatomy (Populated, Empty, Edited, and Narrow States)

The Track Card uses a **calm 3% tint** of the album's root-area hue (`--bob-property-card-tint: 3%`, lighter than Album Card's 8% and Record Card's 4%) with a `2px` leading accent border—framing the chapter without competing with the record prose below.

**Populated Track (`sase_blog_zettel/tracks/section/turn.md`, desktop wide):**

```text
┌────────────────────────────────────────────────────────────────────────────┐
│  ╭──╮                                                                      │
│ ┌┘  └┐  TRACK · 📇 SASE Blog Zettel · Section      [＋ Zettel] [⊞ Schema]  │
│ │ 🔁 │  Turn < Session < Clan < Tribe                                      │
│ └────┘  6 zettels · [🌱 6 seed]                 Read-only · edit zettels   │
│                                                                            │
│ ╭────────────────────────────────────────────────────────────────────────╮ │
│ │ ▸ Records     6 zettels                                            -1  │ │
│ ╰────────────────────────────────────────────────────────────────────────╯ │
│ ╭────────────────────────────────────────────────────────────────────────╮ │
│ │ ▸ Properties  6 generated keys                                     -0  │ │
│ ╰────────────────────────────────────────────────────────────────────────╯ │
│ ────────────────────────────────────────────────────────────────────────── │
│ ‹ 🧠 Memory            ↑ SASE Blog Zettel · 6 of 16             🚦 Gates › │
│ ⏮ Status                 ▮▮▮▮▮■▮▮▮▮▮▮▮▮▮▮                       Status ⏭ │
└────────────────────────────────────────────────────────────────────────────┘
```

**Multi-status Track (`adventures/tracks/slot/morning.md`) — interactive breakdown chips:**

```text
┌────────────────────────────────────────────────────────────────────────────┐
│  ╭──╮                                                                      │
│ ┌┘  └┐  TRACK · 🧭 Adventures · Slot            [＋ Adventure] [⊞ Schema]  │
│ │ ☀️ │  Morning                                                            │
│ └────┘  4 adventures · [🔖 2 to try] [😍 1 loved] [✅ 1 tried]             │
│         Read-only · edit adventures                                        │
│ ...                                                                        │
└────────────────────────────────────────────────────────────────────────────┘
```
*(When the breakdown field—here `status`—is also a tracked field on the album, clicking `[😍 1 loved]` jumps straight to `adventures/tracks/status/loved.md` with Obsidian hover preview. When not tracked, the chip is static text.)*

**Empty Track (`sase_blog_zettel/tracks/status/draft.md`, `count === 0`):**

```text
┌────────────────────────────────────────────────────────────────────────────┐
│  ╭──╮                                                                      │
│ ┌┘  └┐  TRACK · 📇 SASE Blog Zettel · Status       [＋ Zettel] [⊞ Schema]  │
│ │ ✍️ │  Draft                                                              │
│ └────┘  No zettels yet                                                     │
│                                                                            │
│ ┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄ │
│   Empty slice · Set `status: draft` on a zettel, or capture:               │
│   `Title @sase_blog_zettel/` with `- status:: draft`          [Copy]       │
│ ┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄ │
│                                                                            │
│ ╭────────────────────────────────────────────────────────────────────────╮ │
│ │ ▸ Properties  6 generated keys                                     -0  │ │
│ ╰────────────────────────────────────────────────────────────────────────╯ │
│ ────────────────────────────────────────────────────────────────────────── │
│ ‹ 🌱 Seed              ↑ SASE Blog Zettel · 2 of 6              ✅ Ready › │
│ ⏮ Section                    ▮■▮▮▮▮                            Section ⏭ │
└────────────────────────────────────────────────────────────────────────────┘
```

**Abnormal States (quiet when `current`; visible only when action or attention is needed):**

- **Stale / syncing:** Inline outline shimmer pill `Refreshing…` beside the title; optional `↻ Sync` button if sync isn't already in flight.
- **Missing (planned but absent):** Inline outline shimmer pill `Missing — syncing…`.
- **Edited by hand:** Inline solid error-toned pill `Edited by hand` + inline **`Restore`** action button right beside it (opens the Esc/`q`/`Ctrl+[` confirm modal → moves file to system trash → triggers single-flight sync → reopens regenerated track).

**Narrow Panes (`< 28rem` via existing `@container bob-property-card` queries):**

- Actions wrap cleanly below the subtitle (already built into `styles.css:15237–15244`).
- Step row collapses labels to `‹ 6/16 ›` while keeping full `aria-label`s and `≥ 32px` hit targets.
- Group row hides the tick track and keeps `⏮ Status … Status ⏭`.

### 4.2 Visual Craft Details

- **Divider tile (`data-tile-form="divider"`):** Uses the same `2.4em × 2.4em` footprint as all sibling tiles, adding a crisp `0.28em`-tall folder tab rising along the top-leading 55% via `clip-path` + accent top band (or `::before` tab element matching `--bob-property-card-tile-edge`), plus a `@media (forced-colors: active)` outline fallback using `CanvasText`.
- **Emoji vs. Icon rule:** Split leading emoji from `title` with `propertyCardSplitLeadingEmoji`. Put the emoji in the tile and the clean text in the H1 (`Turn < Session < Clan < Tribe`), avoiding emoji duplication. When there is no leading emoji (e.g., `Every 4 weeks`), leave `tile.emoji` empty so `propertyCardBuildGlyphTile` renders the monochrome Lucide icon (`list-filter` or `layers-2`) tinted in `--bob-property-card-ink`.
- **Single-accent cohesion:** Resolve root hue via `notebookHostHueName(albumPath, settledCache, vault)` and stamp `data-root-hue` on both the card and the view scope so the card's border/tile/kicker, the featured claim's `2px` pull-quote bar, and the fallback `[!track]` callout all wear the album's exact area hue.
- **Calm record sections below the card:**
  - Hairline rule (`border-block-start: 1px solid var(--background-modifier-border)`) on `.el-h2` (Reading) and `.cm-line.HyperMD-header-2` (Live Preview), suppressed on the very first record heading immediately below the card.
  - Muted meta line (`0.88em`, `var(--text-muted)`): `.el-h2 + .el-p` (Reading) and `.HyperMD-header-2 + .cm-line + .cm-line` (Live Preview).
  - Featured claim pull-quote: `2px` accent bar; only suppress or micro-style `.callout-title` on a `[!quote]` immediately after the meta line, never on authored quotes deeper inside `### Notes`.

### 4.3 Ownership, Absorption, and Passivity Contract

| Surface / Mechanism | Exact Rule | Fail-Open Guarantee |
|---|---|---|
| **Species precedence** (`240t`) | `track` stays between `album` and `record`, gated on exact canonical 4-segment path (`<stem>/tracks/<field>/<value>.md`) AND exact `type: [[track]]`. | Any stray `type: [[track]]` file outside `<album>/tracks/<field>/<value>.md` does not claim Track Card and stays native. |
| **Title-slot mount** (`240k`) | Both `paintTrackCardReading` AND `buildTrackCardDecorations` call `propertyCardAdoptTitle(scope, card, …)` with a `WidgetType` fallback when `adoption.mode !== "slot"`. | Source mode, embeds, hover popovers, canvas, print, and mobile never mount a card or hide anything. |
| **Title ownership** (`240i`, new `trackCardTitleRecognizer`) | `requireHeading: false`; `follower` matches ONLY a recognized track walk line (`‹ … · ↑ <album> · … ›` or lone `↑ <album>` for 1-choice fields) on the first non-blank body line after frontmatter. | Putting the Live Preview cursor or selection on the walk line reveals the raw Markdown immediately. An altered or non-walk first line is never hidden. |
| **`[!track]` absorption** (`240wf` + `240wg`/`240wh`) | Dedicated managed check for `kind === "track"`: accepts the `[!track]` head plus only bob-emitted body lines (`Every …`, `whose …`, `Generated by \`bob albums sync\`…`, blank `>` lines). Any extra authored line inside `[!track]` triggers `damage` and stays visible. | Hand edits inside `[!track]`, duplicate callouts, Source mode, Find panel (`Ctrl+F`), and failed mounts keep the stored callout visible. |
| **Frontmatter ownership** (`240q`) | Calls `propertyCardFrontmatterOwnMounted` with `mount: card` (never `.bob-property-card-foot`) and confirmed `sourceText` (populated via `view.state.doc.toString()` in LP and `propertyCardFootAdapterEnsureSource` in Reading). Adds `scheduleTrackCardRefresh` to `240q:777`. | Native Properties hide ONLY when card + foot mount, valid YAML matches metadata cache, `props_v1` is confirmed, and editor routing is ready. |
| **Cabinet stack & foot** (`240r`, `240m`, `241te`) | Single assembly via `propertyCardFootAdapterAppend(..., { species: "track", plugin: this, component: this, view, readingScope, frontmatter, source: sourceText, repaint })`—delete the duplicate `propertyCardCabinetsAssemble` call in `249zf:662`. Pass `sourceText` into `trackCardFootSpec`. Add `"track"` to `silent` in `240m:191`. | Zero orphaned `.bob-property-card-cabinets` divs, accurate YAML line numbers for `y` jumps, no false `no created date`, and working `-0`/`-1`/`--` pick preview. |
| **Passivity** | Painting, toggling cabinets, hovering, and scrolling **never** spawn `bob` and **never** write the vault. Lazy refresh runs solely on `file-open` (once per path + report generation when `state` is `stale`/`missing`). | Respects `decisions:hidden-walk-marks-refresh-on-show` and `bob-cli-s9.15.1` editor CPU budgets (O(1) cached WeakMap check on non-track editor updates). |

### 4.4 Keyboard & Gesture Contract

| Gesture | Context | Action |
|---|---|---|
| `=` | Live Preview Vim normal mode | Opens the parent album's **Schema Card** focused on `track_field` (same as clicking `⊞ Schema`). |
| `Ctrl+Shift+P` | Anywhere on a track note | Opens the parent album's **Schema Card** focused on `track_field` (never falls through to bullet picker). |
| `+` | Live Preview Vim normal mode | Opens the **Property Editor** in read-only inspection mode (every key bob-owned, `y` jumps to YAML). |
| `-` / `-0` / `-1` / `--` | Live Preview Vim normal mode | `-` arms cabinet pick; `-0` toggles Properties; `-1` toggles Records (when non-empty); `--` steps the ladder. |
| `[n` / `]n` | Any mode | Steps to previous / next choice track in the same field's ring (wrapping). |
| `[N` / `]N` | Any mode | Jumps to the first track of the previous / next tracked field in schema order (wrapping). |
| Palette: *Open track record at this section* | Editor on a track note | Opens the enclosing H2's source record at the matching demoted heading (`### Notes` → `## Notes`); `Mod` opens in a new tab. |
| Typing in track body | First edit in a 650ms burst | Non-blocking notice warning that edits stop `bob` from refreshing this track, with `[Open <Record Title>]` and `[Undo]`. |

### 4.5 Glossary Redefinition (Memory Proposal)

Because memory edits require Bryan's approval via `/sase_memory_write`, the implementation plan should gate these four clean updates:

1. **Edit `glossary:album-track`**: remove `Track Card` from `aliases:` (leaving `track, track file`) and link `[[track-card]]` where Obsidian framing is mentioned.
2. **Create `glossary:track-card`** (`aliases: [track title card]`):
   > The note-top [[property-card]] Bob Ledger Tools paints on a canonical [[album-track]] (`<album>/tracks/<field>/<key>.md`) in desktop Live Preview and Reading view. A divider tile bearing the choice's emoji (or a monochrome icon in the album's root hue) and a `TRACK · <Album> · <Field>` kicker lead the choice-label title, structured tally chips (or an empty-track capture prompt when zero records match), a quiet read-only provenance caption, and an abnormal-only state pill (`Refreshing…`, `Missing — syncing…`, or red `Edited by hand` with **Restore**). While mounted under confirmed `props_v1` and source/cache evidence, it replaces native Properties, hides the inline title and stored walk line via title ownership, and absorbs the stored `[!track]` callout at render time without changing note bytes; Source mode, embeds, hover, canvas, print, mobile, and damaged or uncertain evidence fail open. A collapsible `Records` [[cabinet]] (omitted on empty tracks; closed by default) jumps to each member H2 or its source record above the read-only `Properties` cabinet (`-0`), and the sibling-ring / field-group [[link-walk]] rail docks as the card's floor. `=` and `Ctrl+Shift+P` open the album Schema Card at `track_field`, `+` opens the read-only Property Editor, and painting never writes the vault or spawns `bob`. Not the [[album-track]] file itself, the Album Card's `Tracks` cabinet, a [[record-card]], or the stored `[!track]` callout. See `docs/reference/plugins/track-card.md`.
3. **Edit `glossary:property-card`**: replace `[[album-track]] Track Card` with `[[track-card]]`.
4. **Edit `glossary:cabinet`**: replace `Records on an [[album-track]] Track Card` with `Records on a [[track-card]]`.

---

## 5. Alternatives Considered & Trade-Off Analysis

| Dimension | Option A: Minimal Hotfix on `bob-cli-tz` | **Option B (Recommended): Clean Track Card v2 on Shared Kit + Additive `bob-cli` Fix** | Option C: Drop Stored `[!track]` / Render-Time Projection |
|---|---|---|---|
| **Fixes all 12 defects** | Fixes #1–#5, #7–#9; leaves #6, #10–#12 half-fixed | **Yes — fixes all 12 defects cleanly** | Sidesteps absorption, introduces new failure modes |
| **Intuitiveness** | Mediocre: empty tracks go blank; `Records` auto-opens redundantly on small tracks; broken `↗ Record` button | **High:** rich empty-state capture prompt, `＋ <noun>` + `⊞ Schema` matching Album Card, visible `k of n`, interactive breakdown chips | Good in Obsidian, broken in Source/GitHub/PDF/mobile |
| **Visual Beauty** | Weak: `plain` tile + `💿` fallback, flat dek string, unstyled action button, double Reading H2 borders | **High:** bespoke `divider` tile completing `stack`/`divider`/`sheet`, styled chips, calm 3% tint, clean pull-quotes | High in Obsidian only |
| **Reliability & Verification** | Risky unless real-Obsidian E2E replaces stub | **High:** local-first shell, strict fail-open guards, real Obsidian CDP E2E in both views | Lower (two-plane sync complexity) |
| **Bundle Budget (`bob-ledger-tools/main.js`: 27.3 KB left)** | +2–4 KB | **~0 KB net (or negative):** deleting duplicate assembly, regex scraper, and dead helpers in `249zf` offsets the new recognizer & tile | +10+ KB (new hydration runtime) |
| **CLI Release-Train Coupling** | Zero | **Zero lockstep:** plugin works immediately with current `bob` and upgrades seamlessly when additive `bob-cli` train lands | High (breaks existing vault contract) |
| **Governing Decisions** | Compliant | **100% compliant** with all accepted decisions | **Violates** `decisions:album-tracks-are-stored-projections` and `decisions:cabinets-absorb-catalogs-at-render-time` |

**Why Option B wins decisively:** Option A saves maybe a day of work but leaves behind the exact visual paper cuts (`plain` tile, `💿`, flat text, empty-track void, `all.records` auto-open clutter, broken `[!track]` Markdown in Source/GitHub) that make a feature feel bolted-on rather than crafted. Option C reopens two accepted architecture decisions for no gain. Option B stays strictly within the existing architecture, respects the 27.3 KB bundle ceiling, requires zero lockstep CLI rollout, and delivers a card that looks and behaves like a native sibling of Album Card and Record Card.

---

## 6. Recommended Solution & Implementation Roadmap

### Phase 1: `bob-cli` Additive Cleanup (small, independent, zero `!` break)
1. **Fix `src/native/albums/track_render.rs:115–138`:** Put `{tally}` alone on the `> [!track]` title line and move `Every <noun> in [[…]] whose …` onto line 2 for both populated and empty tracks. Update golden fixtures and docs.
2. **Add optional `tally` and `breakdown` to `tracks.items[]` in `src/native/albums/report.rs`:** Reuse the already-computed grouping breakdown (omitted when the track's own field is the group field). Document in `docs/reference/json-outputs.md`.
3. Verify with `just check` and `just docs-check`. *(Ships automatically on the next daily release train per `decisions:bob-cli-releases-ride-a-daily-train`; Phase 2 does not wait for it.)*

### Phase 2: `bob-plugins` Track Card v2 Rebuild (stays within 27.3 KB bundle headroom)
1. **Identity & Tile (`240f`, `240g`, `styles.css`):** Add `divider` tile form (tabbed index-divider silhouette, grayscale + `forced-colors` tested) and monochrome `list-filter` / `layers-2` fallback icon; remove hardcoded `"💿"`.
2. **Local-First Model (`249ze`):** Paint local identity synchronously from frontmatter + parent album metadata + cached source; patch state pill, breakdown chips, ring position, and field jumps from `album_tracks_v1`; use `entry.singular` instead of `.replace(/s$/, "")`.
3. **Host & Ownership (`249zf`, `240q`, `240m`):**
   - Implement Live Preview `propertyCardAdoptTitle(view.dom, card, …)` + `WidgetType` fallback (matching `249s` Ref Card / `249i` Notebook Card).
   - Add `trackCardTitleRecognizer` (`requireHeading: false`) to hide the stored walk line cleanly in both views and reveal it on cursor touch.
   - Add `trackCardEnsureSource` (`propertyCardFootAdapterEnsureSource`) so Reading view always gets confirmed `sourceText`.
   - Pass `mount: card` to `trackCardOwnMounted`, call `trackCardTrackFoot(view.dom, path, card)` in Live Preview, and add `scheduleTrackCardRefresh` to `240q:777`.
   - Remove the duplicate `propertyCardCabinetsAssemble` call in `249zf:662`; pass full cabinet context (`plugin`, `component`, `view`, `readingScope`, `frontmatter`, `source`, `keyLive`, `repaint`) through `propertyCardFootAdapterAppend`.
   - Add `"track"` to `silent` in `240m:191` and pass `sourceText` to `trackCardFootSpec`.
4. **Absorption (`240wf`):** Add a Track-specific managed-body verifier in `propertyCardCatalogRegionForHide` for `kind === "track"` (verifies head + bob-generated prose lines, fails open on any authored/extra line) and keep `[!track]` absorption lifecycle clean across slot patches.
5. **Card Actions, Empty State, Records Cabinet, Rail, and CSS (`249zf`, `249zg`, `241te`, `240wn`, `styles.css`):**
   - Replace `↗ Record` with `＋ <noun>` (copies `@<stem>/\n- <field>:: <value>`) and `⊞ Schema`; fix `trackCardOpenRecordFromCard` / `open-track-record` cursor handling.
   - Render empty-track teaching strip + copy button when `count === 0` and omit the `Records` cabinet; on non-empty tracks keep `Records` closed unless `cabinets.track.records` opens it, and add a subtle `↗` source link per row.
   - Show `↑ <Album> · k of n` in the rail step center and route rail clicks through Navigation Hotkeys (jump history + missing-track sync guard).
   - Fix double Reading H2 borders, suppress first-H2 hairline, scope pull-quote title styling, and fix `.callout[data-callout="track"]` fallback CSS.
6. **Check bundle budget:** Verify `bob-ledger-tools/main.js` stays comfortably under `9,213,842` bytes (`npm run build && npm test && npm run docs:check`).

### Phase 3: Real-Obsidian E2E Verification & Deploy
1. **Replace the stub `scripts/obsidian-track-ui-e2e.cjs`** with a real Electron/CDP suite modelled on `obsidian-root-card-e2e.cjs` + `obsidian-record-card-e2e.cjs`, running against an isolated `/tmp` fixture vault generated by `bob albums sync`.
2. **Assert in BOTH Live Preview and Reading view** (with light & dark screenshots inspected visually):
   - Card mounts in title slot (`data-card-kind="track"`, `data-tile-form="divider"`, album root hue);
   - Native Properties hidden (`bob-property-card-owns-frontmatter`), inline title hidden, stored walk line hidden, `[!track]` callout absorbed;
   - Cursor on walk line reveals raw Markdown; `Ctrl+F` reveals absorbed callout; Source mode shows zero card and clean stored Markdown;
   - `-` pick, `-0` Properties (read-only, no `no created date`, `y` jumps to exact YAML line), `-1` Records jump + `↗`, `=` and `Ctrl+Shift+P` open Schema Card at `track_field`;
   - Populated track, multi-status breakdown chips, empty track teaching strip, emoji-less cadence track (`Every 4 weeks`), and `Edited by hand` + confirmed `Restore` round-trip.
3. Deploy via `bob plugins sync`.

### Phase 4: Glossary & Documentation Updates
- Update `sase/memory/glossary/album_track.md`, create `sase/memory/glossary/track_card.md`, update `property_card.md` and `cabinet.md` (gated via `/sase_memory_write`).
- Update `bob-plugins/docs/track-card.md`, `docs/cabinets.md`, and `docs/develop/architecture.md` (`npm run docs:check`).

---

## 7. Open Decisions for Bryan (With Recommended Defaults)

1. **`Records` cabinet default on small tracks:** Since `~/bob/bob/config.yml` has `cabinets.all.records: { open_up_to: 5 }`, should Track Cards **ignore `all.records` and default `Records` closed** (requiring an explicit `cabinets.track.records` opt-in so 1–5 record tracks don't duplicate the visible H2s right below), or inherit `all.records`? *(Recommended: default closed on tracks; opt-in via `cabinets.track.records`.)*
2. **Breakdown chips on Track Card:** When a track's tally includes status/group breakdown chips (e.g., `🔖 2 to try`, `😍 1 loved` on `adventures/tracks/slot/morning.md`), should clicking a chip **navigate to that status track** when tracked, or stay purely decorative? *(Recommended: clickable link to the status track when tracked, static chip otherwise.)*
3. **Kicker-row `＋ <noun>` button:** Do you want `＋ Zettel` / `＋ Restaurant` in the Track Card header copying `@<stem>/\n- <field>:: <value>` (matching Album Card's `＋ <noun>`), or keep only `⊞ Schema` in the header and show the capture copy button only on empty tracks? *(Recommended: `＋ <noun>` + `⊞ Schema` on all tracks for consistency with Album Card.)*
