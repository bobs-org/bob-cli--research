# Album tracks: stored, read-only projections of an album's records

**Researcher:** `cld` (one of five independent swarm researchers) · 2026-12-03
**Task:** `bob#^album-tracks`. "Any album field with a set of fixed values results in a file
named `<album>/tracks/<field>/<value>.md`. Track files render fast and lazily. Add a new
'album tracks' glossary strand. Track files contain one H2 section for each record that
uses that track; the entire record (including markdown sections, which should be leveled
up) should be rendered under each of these H2 sections."
**Ground truth read for this report:** bob-cli `master` at `768d7412`, bob-plugins at
`e8ec152d`, the live vault at `211aafa74` (read-only), `docs/records.md`, the decisions
roster, the glossary (Album Note, Record Note, Record Card, Property Card, Cabinet), and
two unrelated prior reports: `research:202612/album_reading_editions/album_reading_editions__final.md`
and `research:202611/sase_blog_drafting_in_records/sase_blog_drafting_in_records__final.md`.
**Governing decisions:** `decisions:cabinets-absorb-catalogs-at-render-time`,
`decisions:capture-keystrokes-have-latency-budgets`,
`decisions:hidden-walk-marks-refresh-on-show`, `decisions:tree-notes-walk-sibling-rings`,
`decisions:vault-root-is-path-canonical` (path-canonical precedent),
`decisions:mac-capture-is-a-thin-client` (unaffected), and
`decisions:bob-cli-releases-ride-a-daily-train`. No existing decision governs albums or
records directly, so this feature should add one (draft in §8).

---

## 0. Verdict

**Build it. It is a good idea, and the most useful album feature since the walk line.**
I would change *what a track is* more than *what it looks like*:

> A track is a **stored, bob-owned, read-only projection**: a real Markdown file at the
> path you specified, holding every member record (fields and whole body, headings one
> level deeper) under its own H2. Records stay the **only** editable source. `bob albums
> sync` is the **only** writer. It refreshes tracks **lazily** (nightly, on
> frontmatter-triggered auto-sync, and when you open a stale track), never inside capture,
> and never overwrites a track you edited by hand.

I weighed this against the most serious alternative: a stub file whose record bodies the
plugin paints at view time. Copying wins for you specifically. You read and move in Vim
Live Preview, hand files to agents, grep the vault, and print notes to PDF, and plain
Markdown in CodeMirror 6 is already lazy: it renders only the viewport. Copying's real
costs are duplication, staleness, and the edit trap. Each one has a cheap, testable fix
(§5.5–§5.7). Copying also needs no new rendering engine in the plugins.

![Record notes are the only editable source; bob albums sync is the only track writer, run by nightly, auto-sync, or opening a stale track; hand-edited tracks are reported and left alone.](album_tracks_stored_projections__cld_assets/album_tracks_lifecycle.png)

*Figure 1. Record notes stay the only thing anyone edits. Three triggers run the one
writer, `bob albums sync`. A track that was edited by hand is reported and never
overwritten. Every other track is rewritten only when its bytes would change, in one
scoped commit. Source: `album_tracks_stored_projections__cld_assets/album_tracks_lifecycle.mmd`.*

---

## 1. Ground truth

### 1.1 What the vault would get today

I computed membership from the live vault. Tracks cover every `values:`-mapping (choices)
field, and each value counts its records, including list fields.

| Album | Records | Choice fields (values) | Track files | Empty | Notes |
| --- | ---: | --- | ---: | ---: | --- |
| `sase_blog_zettel` | 46 | `status` (6), `section` (16) | 22 | 6 | All 46 are 🌱 Seed. `section` is both `walk_by` and `index_group_by`. |
| `eat` | 107 | `status` (3), `category` (9) | 12 | 0 | 90 bodies are legacy `## Source` fences |
| `adventures` | 28 | `status` (6), `category` (9), `slot` (3, **list**), `setting` (3) | 21 | 3 | `slot` puts one record in several tracks |
| `subscriptions` | 28 | `status` (4), `cadence` (4), `pricing` (2) | 10 | 2 | `pricing` is a low-value split |
| `tv` | 23 | `status` (4), `verdict` (4) | 8 | **7** | Every show is `to_watch` |
| `movies` | 13 | `status` (2), `verdict` (4) | 6 | 3 | Bodies are about 90% empty |
| `podcasts` | 15 | `status` (3) | 3 | 1 | Bodies are legacy `## Source` only |
| **Total** | **260** | | **82** | **22** | about 320 KB of raw member bytes before projection |

- **Record bodies are small.** Across all albums the bodies after frontmatter total
  about 41 KB. The largest single body is 1.25 KB (`adventures`). The largest track
  would be `eat/tracks/status/liked.md`, with 88 records. Once frontmatter and legacy
  `## Source` dumps are stripped, that comes to well under 30 KB of Markdown, which
  Obsidian renders without effort.
- **Bodies hold few links.** Most of `eat`'s 141 apparent block IDs and links sit inside
  legacy `## Source` code fences, so they are not live Markdown.
- **The sync budget is generous.** `bob albums sync -d -f json` takes **0.44 s** on the
  live vault today, and `bob albums list -f json` takes 0.30 s. Rendering 82 tracks
  from bytes sync already holds is a few milliseconds.

### 1.2 Building blocks that already exist

Both code sweeps were delegated to read-only explorer subagents, and I spot-checked
their key citations.

- **Grouping.** `bucket_choice_members` (`src/native/albums/grouping.rs:274`) groups
  records by any choices field: declared order, a trailing needs bucket, and empty
  choices omitted. `title_order` (`:517`) is the album's one canonical order.
  - Gap: `group_value` (`:346`) accepts a list only when it validates to exactly one
    choice. Records that sit in several tracks of a list field need new code.
- **The album edition model.** It landed today in `d467a4c4` and `3eb3e17e`, in
  `src/native/highlights_ref/note_snapshot/album.rs`. It already decides what a record
  looks like when compiled:
  - field classification and the featured-prose rule (`featured_field_keys`, `:742`: a
    non-list, non-`suggest` text field whose longest value is at least 80 characters,
    which is exactly `claim`);
  - card densities;
  - chrome stripping (`record_chrome`, `:1273`): frontmatter, walk lines, and legacy
    `## Source` dumps.

  It is private and tied to the PDF engine (`build_edition`, `:521`), but its data model
  is engine-neutral. **Tracks should share it, not fork it.**
- **Text helpers.** `is_walk_or_nav_line` (`src/native/albums/walk.rs:837`) is public.
  The fence-aware heading demoter `demoted_body` (`src/native/prose/convert/inline.rs:355`)
  is private and prose-specific, but its building blocks are crate-public.
  `strip_redundant_h1` and `strip_empty_notes_sections` live in
  `src/native/records/notes_section.rs`.
- **Sync plumbing.** `plan_sync` (`src/native/albums/sync.rs:334`) already tags changes
  `index | walk | catalog` and commits them guarded and scoped. The guarded writer
  already supports **creates**, including parent directories. It does **not** support
  deletes; only `vault_rewrite` has removes.
- **Edit-detection precedent.** Meeting recaps use a digest-stamped owned region,
  `<!-- bob:meeting-recap:begin v1 sha256:… -->` (`src/native/meetings/recap.rs:5`),
  and report Owned versus Edited.
- **Plugin auto-sync.** It already exists: `bob albums sync -f json`, single-flight, with
  a 3 s debounce, triggered by record **frontmatter** fingerprints
  (`plugins/bob-ledger-tools/src/241l-plugin-album-data.js`, `241m-…-album-data-service.js`).

### 1.3 Hazards a naive implementation would hit

All of these were verified against the code.

1. **Bare-name link ambiguity.** Bob's `NoteIndex` (`src/native/vault_links.rs`)
   resolves an exact path first. Otherwise a basename shared by two files becomes
   `Ambiguous`, which resolves to nothing.
   - Root notes survive, so `project.md` still wins for `[[project]]`.
   - Non-root twins break. `sase_blog_zettel/memory.md` (a record) and
     `sase_blog_zettel/tracks/section/memory.md` (a track) make a bare `[[memory]]`
     ambiguous.
   - Eight of the 82 proposed basenames already collide with an existing note
     (`memory`, `plan`, `project`, `home`, `books`, `later`, `active`, …).
   - `_generated/` was excluded from scanners for exactly this reason
     (`collect_done/tests/plan.rs:779`).
2. **Sync guards only record frontmatter.** A body edit does not invalidate a sync plan
   (`host_catalog/txn.rs:67-68`). Tracks need full-byte dependencies.
3. **Nightly order.** `bob records tidy` runs *after* album sync
   (`src/native/nightly.rs:30-81`) and edits record bodies. Tracks must be tidy-invariant
   or run later.
4. **`verify_current_hosts` misreads nested paths.** It treats any path with a slash as
   a walk host keyed by its parent folder (`sync.rs:460`). A track write would fail
   verification and roll back.
5. **`]n` hijack.** The plugin takes the first `‹…` / `…›` link in the body as the step
   link. A copied record walk line would send `]n` on a track into a record ring.
6. **Plugin loops.** The plugin's album membership treats `parent: [[album]]` as a
   member, and `albumRelevantPath` (`241l:479`) does not skip `tracks/`. If a track
   carried `parent`, bob's own writes would schedule a trailing sync.
   - A track with `parent: [[album]]` also trips bob's `album_child_reparent` info
     finding (`registry.rs:736-777`).
7. **Two plugin classifiers default to "record".** The album-schema entry points
   (`242d-plugin-album-entrypoints.js:10-37`) and the parent-rule model
   (`bob-navigation-hotkeys/src/208-…:23-82`) treat any type outside a short exclusion
   list as a record.
8. **`track` is not a reserved noun** (`src/native/records/schema.rs:18`). An album with
   `noun: track`, for example a music album, would make every `[[track]]` file a record.
9. **Obsidian's link updater** (`alwaysUpdateLinks: true`) and bob's done-collection
   link repair both rewrite links *inside* track files. A naive whole-file digest would
   then mark tracks as hand-edited forever.
10. **Capture latency.** `decisions:capture-keystrokes-have-latency-budgets` says
    keystroke lanes "never open record, notebook, or `done/` bodies they will discard".
    `bob capture --dry-run`, the live preview, runs the full plan
    (`capture/mod.rs:509`). So **capture must never render tracks.**

---

## 2. Is this a good idea? Critique

**Yes.** It turns albums from catalogs into readable collections, and it does so with
machinery that mostly exists already.

**What it unlocks:**

- **The blog's missing step, for free.** The drafting research told you to *"assemble
  early: paste and read the incomplete whole"*
  (`research:202611/sase_blog_drafting_in_records`). A `section` track *is* that
  assembly, kept current per section with no paste step:
  `sase_blog_zettel/tracks/section/memory.md` holds every Memory zettel with its claim,
  notes, and draft. The `status` tracks (✍️ Draft, ✅ Ready) give you a review queue as a
  single page.
- **Browsing the other albums.** "Every 🍕 pizza place with our notes" (`eat`), "every
  🛝 park adventure, with what Abby loved" (`adventures`), "everything ✂️ to cancel"
  (`subscriptions`). Today each of these takes N clicks through Record Cards.
- **The album edition, in the vault.** The PDF edition you are fixing in
  `^fix-ref-album-notes` compiles the whole album. A track is that edition sliced by one
  value and kept as a vault note. One projection then feeds two emitters.

**Where the request as written would hurt:**

1. **Duplication.** Every record body appears in about 2–5 places (one per tracked
   field). Unmanaged, that means doubled search hits, extra backlinks, ambiguous bare
   links, and `#tags` and `^ids` counted twice. Fix: §5.7.
2. **Stale copies.** A copy is only as good as its refresh. Done carelessly, it costs
   either constant churn (a sync and commit on every pause while typing) or silent rot.
   Fix: §5.6, which refreshes lazily and makes the stale state visible.
3. **The edit trap.** The track is the most natural place to fix a typo you just read,
   and the next sync would erase that fix. This is the single biggest usability risk.
   Fix: §5.5 and §5.8. Tracks are read-only by contract, edits are detected and never
   clobbered, and Enter jumps to the record.
4. **File sprawl.** 82 files, 27% of them empty, some for splits nobody will open
   (`subscriptions/tracks/pricing/`, `tv`'s seven empty tracks). Fix: an album-level
   `tracks:` key that narrows the default (§4, A2).
5. **Order.** Title order is right for `eat` and wrong for a blog section, where the
   narrative order matters. A track is a **view, not the manuscript**. The article
   (`sase_blog_contents.md`) stays the authority for order and transitions, exactly as
   the drafting research concluded. Narrative order is a Phase 3 question (§7).
6. **The name.** In music a *track* is one item on an album, which here is a record. In
   a conference a *track* is a themed stream of talks, which is the sense meant here.
   Bob also says "tracked / untracked time" for Pomodoros. Keep "track": it is short,
   evocative, and fits the album metaphor. But the glossary strand must say what a
   track is **not** (§8).
7. **Productive-procrastination check.** The blog's bottleneck is words, and tracks are
   tooling. This one earns its keep only because it removes a real reading step and
   costs about a week across two repos. Keep the scope at that.

---

## 3. The core decision: copy the records, or paint them at view time?

This is the only decision that changes the architecture. Everything else is detail.

| | **A. Stored projection** (recommended) | **B. Render-time view** (stub file + plugin paints bodies) | **C. Embed stub** (`## Title` + `![[record]]`) | **D. CLI / PDF only** | **E. Dataview / Bases** |
| --- | --- | --- | --- | --- | --- |
| Vim Live Preview: `j`/`k`, motions, yank | ✅ native | ❌ cursor skips block widgets | ⚠️ embeds are opaque | ❌ no vault page | ⚠️ `dataviewjs` output is opaque |
| In-file find, select-all copy | ✅ | ❌ widget text is not in the doc | ❌ | — | ❌ |
| Outline pane shows records **and** their sections | ✅ H2 → H3 | ⚠️ H2 only | ⚠️ H2 only | — | ❌ |
| Headings one level deeper | ✅ | ✅ (at paint time) | ❌ impossible natively | ✅ | ⚠️ string munging |
| Fields (for example `claim`) visible | ✅ | ✅ | ❌ embeds drop frontmatter, or mount N Record Cards | ✅ | ✅ |
| Agents, grep, GitHub, phone without plugin | ✅ the whole thing | ⚠️ skeleton only | ⚠️ links only | ⚠️ must run bob | ❌ |
| `bob ref create <track>` works | ✅ today, as an ordinary note | needs a new projector | needs embed expansion | ✅ | ❌ |
| Duplication hazards | ⚠️ need §5.7 exclusions | ✅ none | ✅ none | ✅ none | ✅ none |
| Freshness | ⚠️ lazy refresh (§5.6) | ✅ live | ✅ live | ✅ on demand | ✅ live |
| Edit trap | ⚠️ guarded (§5.5) | ✅ nothing to edit | ✅ | ✅ | ✅ |
| `]n` safety | ✅ walk lines stripped | ✅ | ❌ embedded walk lines are in the DOM | — | ✅ |
| Cost | bob-cli plus small plugin polish | large: new CM6 block-widget renderer, Reading view, fallbacks | small, but fails the requirements | small, but no vault page | fails the house style |

**Why A beats B for you.** B is the more principled design: derived data read at read
time is the house rule for Today, Gap Time, and walk positions. But B buys its purity by
breaking how you actually use notes:

- You live in Vim Live Preview, and CM6 block widgets are invisible to motions, find, and
  yank.
- Your agents read files, not paint.
- The Outline pane would lose the record sections the requirement asks for.

Meanwhile the vault already stores bob-owned derived bytes wherever readers need them:
the `[!records]` index, walk lines, `[!albums]` catalogs. `decisions:cabinets-absorb-catalogs-at-render-time`
governs *how plugins treat* those bytes; it does not forbid storing them. A track is the
same pattern at a larger grain: **its content is bob's, and the reading is yours.**

**What would reopen this:**

- You want to edit a section in place and have the edits flow back to records
  ("write-back"). Copying then becomes a sync problem, not a projection.
- Track volume grows past about 5 MB.
- Mobile stops mattering *and* agents stop reading the vault directly.

---

## 4. Requirement adjustments (explicitly called out)

| # | As written | Adjusted to | Why |
| --- | --- | --- | --- |
| **A1** | "Any album field with a set of fixed values" | Any declared **choices** field (a `values:` mapping), scalar **or list**. A list field puts a record in each matching track. A missing, blank, or invalid value joins **no** track (it is already a `records check` finding). There is no `⚠️ Needs` track. | "Fixed values" means choices. Date, number, URL, link, and free-text `suggest` fields have no closed set. A needs track would just be an error list. |
| **A2** | *(implicit: always all fields)* | **Default unchanged: every choices field.** Add one optional top-level album key `tracks:`, beside `walk_by`, `index_by`, `index_group_by`, and `index_facets`. A list of field keys tracks only those; `false` (or `[]`) tracks none. An invalid value warns `album_tracks_invalid` and **holds** that album's tracks (no creates or deletes) until fixed. | 82 files, 22 empty. `tv` is 7/8 empty, and `subscriptions.pricing` is a split nobody reads. One key, no new flags (`cli_rules.md`: flags are forever). |
| **A3** | `<album>/tracks/<field>/<value>.md` | **Kept**, using the stored **keys** (`section/memory.md`, not the label), so relabeling a choice never moves a file. Choice keys go through the record filename rule, and collisions refuse that track with a finding. **Tracks resolve by exact path only, never by bare basename** (§5.7), and every link bob writes to a track is path-qualified. | Keeps your intuitive path while removing the ambiguous-basename hazard (§1.3.1). |
| **A4** | "Every value results in a file" | Every **declared** value of a tracked field gets a file, **including empty ones**, with a teaching empty state. | Stable paths mean stable links and walk rings. A section going from 0 to 1 zettel shouldn't create files or rewrite neighbours. Empty files cost nothing inside a collapsed `tracks/` folder. |
| **A5** | "Render fast and lazily" | Made concrete in three parts. **Fast:** capture and `bob records` never touch tracks (zero added keystroke or commit latency); track planning adds ≤ 150 ms to a full sync; only changed bytes are written. **Lazy:** tracks refresh when the sync owner runs (nightly, frontmatter auto-sync) or **when you open a stale one** (`decisions:hidden-walk-marks-refresh-on-show` precedent). Body-only edits do not spawn syncs. **Rendering:** plain Markdown, which CM6 already renders viewport-lazily. | The phrase is ambiguous between bob writing tracks and Obsidian painting them. This satisfies both readings and respects the capture latency decision. |
| **A6** | "The entire record … rendered under each H2" | The **whole record as a projection**: fields as a meta line plus a featured-prose callout, then the body. Chrome is stripped: walk line, redundant H1, empty `## Notes`, legacy `## Source` dumps, and trailing `^block-ids`. Footnotes are namespaced and same-note links re-pointed (§5.4). The track's **own** field is omitted from each meta line, since every member shares it. | Copying raw bytes would duplicate walk lines (`]n` hijack), block IDs, footnote labels, and `## Source` noise (90 of `eat`'s bodies). The edition model already made these calls. Share them. |
| **A7** | "Markdown sections … leveled up" | Read as **one level deeper**: `##` → `###`, `###` → `####`. A level-1 heading that survives the H1 strip also becomes `###`. Levels deeper than 6 become bold paragraphs. The demotion is fence-aware. | "Up" could mean promote. Each record is an H2, so its sections must sit below it. |
| **A8** | *(new)* | Tracks are **read-only, bob-owned files**. A hand edit is detected with a rename-tolerant digest, **reported, and never overwritten**. Deleting the file heals it. | Reliability: never lose a keystroke, never stay silently stale. |
| **A9** | *(new)* | Tracks are **not notes for any other purpose**: `type: "[[track]]"`, no `parent`. They are excluded from album membership, the `.base` views (already, since their type is not record), and bob's task, stats, ambiguity, and plugin auto-sync scanners. `track` becomes a reserved record noun. | Closes hazards §1.3.1 and §1.3.5–§1.3.8. |
| **A10** | "Add a glossary strand" | Kept, **plus** a decision record (the copy-versus-paint choice is a governed decision) and docs (`docs/records.md` § Album tracks, JSON outputs). Drafts are in §8. All memory writes go through `/sase_memory_write`. | Decision records bind planners; the next agent must not re-litigate §3. |

---

## 5. Recommended design

### 5.1 Identity

- **The path is canonical.** A file is a track only if all of these hold:
  - it lives at `<album>/tracks/<field>/<value>.md`;
  - `<album>.md` is a valid root album;
  - `<field>` is a tracked choices field;
  - `<value>` is one of that field's declared keys.

  Bob owns only those paths, following the path-canonical precedent of
  `decisions:vault-root-is-path-canonical` and `bank.md`. Anything else under `tracks/`
  is an **orphan**: reported, never deleted unless its digest proves bob wrote it.
- **The type is a hint.** `type: "[[track]]"` lets Obsidian, plugins, and Go To Notes
  classify a track from the metadata cache. Add a one-time `track.md` type note
  (`parent: "[[type]]"`), like `album.md` and `record.md`.
- **No `parent`.** An `album:` key links back instead. That avoids
  `album_child_reparent` and plugin membership loops (§1.3.6).
- **Reserve the noun.** Add `track` to `ALBUM_RESERVED_RECORD_IDS`.

### 5.2 Membership and order

- **Members:** the immediate album-folder members whose validated value for `<field>`
  equals `<value>`. For list fields, any validated member value counts. These are the
  same members the index and walk use (`list_folder_candidates`), so a record that is
  readable but has invalid YAML still appears, with a `⚠ invalid frontmatter` meta chip,
  in any track its parseable values select.
- **Order:** the album's `title_order` (lowercased title, then path). This matches the
  `]n` order inside a `walk_by` group.
- **The track ring:** tracks of one field follow that field's **declared choice order**
  and wrap. Empty tracks stay in the ring, because stable lines beat skipping. This is
  `decisions:tree-notes-walk-sibling-rings` applied to tracks.

### 5.3 Anatomy of a track file

`sase_blog_zettel/tracks/section/memory.md`, as bob would write it:

````markdown
---
type: "[[track]]"
album: "[[sase_blog_zettel]]"
field: section
value: memory
title: 🧠 Memory
---

[[sase_blog_zettel/tracks/section/the_agent_cli|‹ 🤖 Agent CLIs]] · [[sase_blog_zettel|↑ SASE Blog Zettel]] · [[sase_blog_zettel/tracks/section/turn|🔁 Turn \< Session \< Clan \< Tribe ›]]

> [!track] 2 zettels · 🌱 2 seed
> Every 🧠 Memory zettel in [[sase_blog_zettel|SASE Blog Zettel]], by title. Generated by `bob albums sync` — edit the zettels, not this page.

## AGENTS.md Files are Not Enough

[[sase_blog_zettel/memory|↗ zettel]] · 🌱 Seed · Added 2026-11-17

> [!quote] Claim
> AGENTS.md files are not enough. SASE adds structure to agentic memory.

### Notes

- 2026-11-22: I've implemented memory every wrong way possible, so I have to be converging on a solution soon, right?... Right?!

## Skills should be Procedural Memories

[[sase_blog_zettel/skills_should_be_procedural_memories|↗ zettel]] · 🌱 Seed · Added 2026-11-…

> [!quote] Claim
> One decision (mistake?) I made early on when implementing memory was to build on-top of standardized agent CLI practices as much as possible. …

### Notes

- …

<!-- bob:track v1 sha256:… -->
````

**Choices behind that layout:**

- **Plain H2 = the record title.** It is not a link-in-heading, so heading anchors,
  Outline, PDF bookmarks, and `[[…#AGENTS.md Files are Not Enough]]` all stay clean. The
  record link leads the meta line instead.
- **The header callout `[!track]`** carries:
  - the tally: count, plus the distribution over the album's Grouping field when the
    track's field is not that field;
  - one teaching line, which matters most where no plugin runs.
- **The empty state** reads:
  `> [!track] No zettels yet` / ``> Set `section: tools` on a zettel, or capture `Title @sase_blog_zettel/` with `- section:: tools`.``
- **Pure function of vault bytes.** There is no clock, host, relative age ("3d"), or
  absolute path, and line endings are LF. Every host renders identical bytes, so the
  git sync between athena, apollo, and the Mac merges concurrent regenerations without
  conflicts. Absolute dates come from the record (`created`), never from "now".

### 5.4 The record projection

This is shared with the album edition. Extract the engine-neutral half of
`note_snapshot/album.rs` into a pure `albums::projection` module that maps schema plus
member bytes to a projected record. Use it from both the PDF emitter and a new Markdown
track emitter. Rules:

1. **Meta line.** Fields in schema order, minus the track's own field, identity keys,
   `legacy` keys, and the featured field.
   - Choices print their label (emoji plus text) bare.
   - Other fields print `Label: value`. URLs become `[Label](url)` and links keep their
     display text. Lists are joined with `, `. Empty values disappear.
   - `created` prints as `Added YYYY-MM-DD`.
2. **Featured prose** follows the edition's rule (`featured_field_keys`, which is only
   `claim` today) and renders as `> [!quote] <Label>`. A placeholder value (`…`) renders
   as a muted stub.
3. **Body.** Raw record body, then:
   - strip the walk line and nav lines (`is_walk_or_nav_line`), a redundant H1, empty
     `## Notes`, and a legacy `## Source` dump (the same detector the edition uses);
   - drop trailing `^block-ids`, so the record stays the only addressable copy;
   - demote headings by one level (fence-aware; cap H6, then bold paragraphs);
   - namespace footnotes (`[^1]` → `[^memory-1]`). The drafting guidance recommends
     `[^1]` footnotes in `## Draft`, and two records in one track would otherwise
     collide;
   - re-point same-note links (`[[#Draft]]` → `[[sase_blog_zettel/memory#Draft|Draft]]`).
4. **Tidy-invariance.** The projection already normalizes what `bob records tidy` would
   change, so `render(tidy(x)) == render(x)`. Nightly order then cannot matter (§1.3.3).
   Make this a property test.

### 5.5 Ownership and edit safety

- **The marker.** A trailing marker `<!-- bob:track v1 sha256:<digest> -->` follows the
  meeting-recap precedent. The digest covers the body above it after a
  **link-target-blind normalization**:
  - `[[target|alias]]` → `[[|alias]]`, `[[target]]` → `[[]]`;
  - the same treatment for `![[…]]` and `[x](path.md)`.

  Obsidian's rename updater and bob's own link repair (§1.3.9) then never look like
  hand edits. A human text edit still does.
- **Frontmatter is semantic.** Bob owns `type`, `album`, `field`, `value`, and `title`.
  Keys you add, such as `aliases` or `cssclasses`, are preserved.
- **States**, mirroring index, walk, and catalog:

  | State | Meaning | What sync does |
  | --- | --- | --- |
  | `current` | rendered bytes equal stored bytes | nothing |
  | `missing` | the file should exist and does not | create it |
  | `stale` | the digest matches, content differs | rewrite it |
  | `edited` | the digest does not match | **never written**; warns `album_track_edited` with the path and the hint "edit the record; delete this file to regenerate" |
  | `orphan` | a file under `tracks/` that is not a canonical track path | info finding; deleted only if its digest proves bob wrote it, for example after a `choice.remove` |

- **Deletes.** They happen when a choice or field is removed, or a field leaves
  `tracks:`. They go through the scoped commit only when the digest matches, so git
  history always holds the last copy. Deletes are new support for the guarded writer
  (§1.2).
- **Edits never block anything else.** They hold only that track. Healing is one
  obvious gesture: delete the file, or revert the edit.

### 5.6 Writers, refresh, and "fast and lazy"

- **One writer.** `bob albums sync` plans tracks from the same coherent snapshot as
  indexes, walks, and catalogs. Each track gets **full-byte** dependencies on its
  members and the album note, and tracks join `changes[]` as `kind: "track"` with
  `action: create|update|delete`.
  - Fix `verify_current_hosts` so it recognizes track paths (§1.3.4).
  - One commit carries everything: `albums: sync (N notes)`.
- **Never in capture or `bob records`.** This follows the existing rule for owner
  catalogs: "Record capture and `records new|update` never rewrite owner notes". It also
  keeps every capture lane at zero added reads. Enforce that with a counter guard: a
  capture dry-run opens zero track files.
- **Triggers:**
  1. Nightly, which already runs album sync.
  2. The plugin's existing frontmatter-change auto-sync. Membership, retitles, and
     choice changes are all frontmatter.
  3. **New:** opening a track whose members or album are newer than the track, by mtime
     from the metadata cache with no reads. The plugin then requests the same
     single-flight sync and the file reloads in place.
  4. A manual `bob albums sync`.

  Body-only edits schedule nothing, which keeps typing in `## Draft` free of commits.
- **Stale is visible, never silent.** `bob albums list/check` report
  `album_tracks_stale` (warning, hint `bob albums sync`), exactly like
  `album_walk_stale`. An agent that is about to read tracks can run one command first.

### 5.7 Keeping tracks out of everything else

| Consumer | Change |
| --- | --- |
| Bob `NoteIndex` (`vault_links.rs`) | Index track paths for **exact-path** resolution, but keep them **out of the basename map**, so bare `[[memory]]` keeps resolving to the record. |
| Tasks index, plan, stats, `task_status_hooks`, done collection, prose, ref coverage, and other `ALWAYS_EXCLUDED`-style scanners | Add an `is_album_tracks_dir` predicate (a `tracks/` directory that is an **immediate child of a root album folder**). Matching every directory named `tracks` would catch unrelated folders. |
| `bob records show TYPE STEM` | Stop the recursive fallback from finding tracks (`show.rs:101-124`), so it no longer reports a misleading `record_outside_album`. |
| `bob query` (`FROM "eat"`) | Leave it faithful to Dataview, and document "filter `type = [[record]]`", as the `.base` files already do. |
| `[[` completion and Go To Notes | **Include** tracks, as their own TRACK species (they are navigation targets), but don't count their links as inbound links. |
| Plugins: album membership and auto-sync | Skip `<album>/tracks/` in `albumIsMember` and `albumRelevantPath` (`241l:385-488`). |
| Plugins: "anything else is a record" classifiers | Add `track` to the exclusion sets in `242d:10-21` and `bob-navigation-hotkeys/src/208-…:23-30`. |
| Plugins: block-id and task indexes | Skip `<album>/tracks/`, as they already skip `_generated/`. |
| Obsidian "Excluded files" | One-time vault setting (a person makes it; bob never edits `.obsidian`): exclude the tracks folders, with a regex such as `/^[^/]+\/tracks\//` or one entry per album. This removes duplicate hits from search, graph, and unlinked mentions. Whether excluded files still show in backlinks is contested across sources, and harmless here: after §5.4 the only links bob adds are the walk line and one `↗` per record, so a record's backlinks honestly list the tracks it appears in. |

### 5.8 Making it beautiful

All of this is plugin work, render-time only, and leaves the stored bytes alone, per
`decisions:cabinets-absorb-catalogs-at-render-time`.

- **Track Card**, a new property-card species registered at the points listed in
  `240f`/`240t`/`240c`; the ref card set is the newest template.
  - A tile shaped like a vinyl side or a list.
  - Kicker `TRACK · 📇 SASE Blog Zettel · Section`.
  - Title `🧠 Memory`.
  - Dek of choice chips: `2 zettels · 🌱 2`.
  - A live rail docked in the card: `‹ 🤖 Agent CLIs · 5 of 16 · 🔁 Turn ›`. The
    position is painted live and never stored, like record rails.
  - The `[!track]` callout is absorbed into the dek while the card is mounted.
- **Record strips in the body.** Each H2 gets a hairline rule. The meta line that
  follows it is painted as choice chips (reusing `.bob-album-schema-choice*`), with the
  `↗` turned into a quiet open affordance. `[!quote] Claim` becomes a pull-quote with
  the album hue (`--bob-album-hue`).
- **Fresh on open.** A stale track shows a soft shimmer on the dek while its single
  sync runs. An `edited` track shows a red chip, "Edited by hand — not refreshing",
  with **Restore** (delete and sync) and **Diff**.
- **Edit guard.** The first edit keystroke in a track raises a notice: "Tracks are
  generated — edit the zettel. ⏎ opens it". This reuses the BLOCKS-line "notice, write
  nothing" pattern. `Enter` (normal mode), or a click on the H2, opens that record **at
  the matching section**.
- **Entry points.**
  - **Album Card:** a **Tracks** cabinet with one row per tracked field and value chips
    with counts (empty ones muted) linking to each track.
  - **Record Card:** each choice value chip becomes a link to its track, so a click on
    `🧠 Memory` shows every Memory zettel. This is the most intuitive way to discover
    tracks.
  - **Navigation:** a `navGroupsTrackResolve` provider, so `]n` / `[n` step through the
    track ring.

### 5.9 CLI and JSON surface

There is **no new command in v1.** The surface stays inside existing nouns:

- **`bob albums list` and `check`.** Each album gains an additive `tracks` object:
  `fields` (effective), `total`, `counts {current, missing, stale, edited, orphan}`, and
  `items[]` (`field`, `value`, `label`, `count`, `path`, `state`). It also gains the
  capability `album_tracks_v1`.
  - Findings: `album_tracks_stale`, `album_track_edited`, `album_track_orphan`,
    `album_tracks_invalid`, and `album_track_path_collision`.
  - Human `list` adds `· 22 tracks` per album.
- **`bob albums sync`.** `changes[].kind` gains `"track"`, `action` gains `create` and
  `delete`, and `counts.tracks` is new. Human output adds one line per album, such as
  `sase_blog_zettel — 22 tracks (22 new)`.
- **`bob albums update`** (schema ops) does not touch tracks. The plugin's trailing
  auto-sync after a schema apply regenerates them.
- **Release.** These are additive JSON fields and enum values, so the change is not a
  `!` break. It rides the daily train; there are no `Cargo.toml` or `CHANGELOG.md`
  edits. bob-mac-capture is unaffected, because capture targets read only immediate
  album members.

### 5.10 Budgets and tests

- **Budgets:**
  - Track planning adds ≤ 150 ms to `bob albums sync` on the live vault (0.44 s today).
  - The first backfill is one commit of 82 files.
  - In steady state, a frontmatter edit rewrites only the tracks the record enters or
    leaves, plus tracks whose header tally changes (typically 1–4 files).
  - A stale track becomes fresh on open in ≤ 1.5 s, which is one sync spawn.
  - Capture lanes: **zero** added reads, enforced by a guard test.
- **Golden fixtures:**
  - zettel-shaped: `## Notes` plus `## Draft`, footnotes, a self-link, a featured claim,
    a placeholder claim, a code fence that contains `## `;
  - `eat`-shaped: a `## Source` dump, a 12+ member track;
  - `adventures`-shaped: list-field multi-membership, an empty value, an invalid value,
    and a record with a kept H1.
- **Behavioral tests:**
  - a second sync is a byte-identical no-op;
  - tidy-invariance;
  - rename tolerance: an Obsidian-style link rewrite stays `stale`, not `edited`;
  - a hand edit becomes `edited`, never written;
  - deleting an edited file regenerates it;
  - `choice.remove` deletes only digest-matching files;
  - a bare `[[memory]]` link still resolves to the record;
  - capture dry-run opens zero track files;
  - plugin: bob's track writes schedule no trailing sync.

---

## 6. Phasing

1. **Phase 1, bob-cli (about 3 days).**
   - Extract `albums::projection` from the edition model, coordinating with the
     in-flight `^fix-ref-album-notes` work so the two land on one projection.
   - Track planner in sync, with creates, deletes, and verify; states and findings;
     the `tracks:` key; the `track` noun reservation.
   - Scanner exclusions and the exact-path-only `NoteIndex` rule.
   - Docs: `docs/records.md` § Album tracks, and `docs/reference/json-outputs.md`. Read
     `sase/memory/docs.md` first.
   - The glossary strand and decision record via `/sase_memory_write`.
   - Vault: the `track.md` type note and the Obsidian excluded-files entry.
2. **Phase 2, bob-plugins (about 2 days).**
   - Membership and classifier exclusions. **These must land with or before the first
     backfill.**
   - Track Card, open-time refresh, edit guard, and open-at-section.
   - Record Card value links, the Album Card Tracks cabinet, and the `]n` track ring.
   - Deploy with `bob plugins sync`.
3. **Phase 3, only when asked.**
   - `bob ref create <track>` as a *track edition*: a `NoteKind::Track` that reuses the
     album edition filtered to one value. It works sooner as an ordinary note.
   - Narrative order within a track. The best candidate is "the H2 order is yours":
     preserve reordered blocks, keyed by record link.
   - Settled body-edit refresh, for agent-fresh tracks.
   - Write-back editing.

---

## 7. Open questions for Bryan (defaults already chosen)

1. **Scope.** Every choices field by default (your spec), narrowed per album with
   `tracks:`? *Default: yes, and I would immediately set `tv: tracks: false` and
   `subscriptions: tracks: [status, cadence]`.*
2. **Empty tracks.** A file for every declared value (stable), or only occupied values?
   *Default: every value.*
3. **Order inside a track.** Title order now and narrative order later? *Default: yes.
   The article stays the manuscript for the blog.*
4. **Location.** `<album>/tracks/…` as specified, or under `_generated/tracks/<album>/…`,
   which is excluded everywhere for free but further from the album? *Default: as
   specified, plus the §5.7 exclusions.*
5. **Name.** Keep "track"? *Default: keep it, with a glossary strand that rules out the
   music and "tracked time" senses.*

---

## 8. Memory drafts for the implementer

These go through `/sase_memory_write`. I did not write any memory.

**Glossary strand `glossary:album-track`, "Album Track"** (aka track, track file):

> A bob-owned, read-only Markdown page at `<album>/tracks/<field>/<value>.md` that
> gathers every [[record-note]] of one [[album-note]] whose choices field `<field>` holds
> `<value>`: one H2 per record in title order, each with its fields and whole body
> (headings one level deeper; walk line, legacy `## Source`, block IDs, and empty Notes
> removed). Every declared value of a tracked field has a track, empty ones included; a
> list field puts a record in several tracks; a missing or invalid value joins none. The
> album's top-level `tracks:` key narrows the tracked fields (default: every choices
> field). `bob albums sync` is the only writer — nightly, frontmatter auto-sync, and
> opening a stale track run it; capture and `bob records` never do — and it never
> overwrites a track edited by hand (state `edited`; delete the file to regenerate).
> Tracks carry `type: "[[track]]"` and no `parent`, resolve only by path, and stay out of
> album membership and bob's task, stats, and bare-link indexes. `]n` walks a field's
> tracks in declared choice order. Edit the record, not the track. Not a [[record-note]],
> an `[!records]` index group, a walk group, a Pomodoro's trackedness, or a music track.
> See `docs/records.md`.

**Decision record, "Album Tracks Are Stored Read-Only Projections"**
(`decisions:album-tracks-are-stored-projections`):

- **Applies to:** bob-cli albums and records, bob-plugins album and record cards, and the
  Bob vault.
- **Claim:** A track is a stored Markdown projection written only by `bob albums sync`,
  lazily (nightly, frontmatter auto-sync, open-time refresh, never in capture), from
  the shared album projection. Hand edits are detected by a link-blind digest and never
  overwritten. Tracks resolve by exact path only.
- **Why:** Vim Live Preview, find, outline, agents, grep, and PDF need real bytes. CM6
  already renders lazily, and the duplication, staleness, and edit-trap costs each have
  a guard.
- **Rejected:**
  - render-time painted bodies (motions, find, outline, and agents lose them);
  - an embed stub (no demotion, fields hidden, `]n` hijack);
  - CLI or PDF only (no vault page);
  - Dataview or Bases (opaque and unbeautiful);
  - writing tracks inside capture (`decisions:capture-keystrokes-have-latency-budgets`).
- **Cost:** duplicated bytes, scanner exclusions to maintain, and a visible stale
  window between body edits and the next refresh.
- **Reopens when:** Bryan wants write-back editing, track volume passes about 5 MB, or
  agents stop reading the vault directly.
- **Evidence:** this report, plus the plan that implements it.

---

## 9. Recommended solution

Ship **album tracks as stored, read-only projections**. This is your spec with ten
called-out adjustments.

1. **What.** One file per declared value of every tracked choices field, at
   `<album>/tracks/<field>/<value>.md`.
   - Default: all choices fields, narrowed by an optional album `tracks:` key.
   - Each member record sits under a plain H2 in title order, with a chip-ready meta
     line, its featured claim as a callout, and its whole body with headings demoted one
     level and chrome stripped.
   - A track walk line, a `[!track]` tally header, and a digest footer frame the file.
2. **Who and when.** `bob albums sync` is the only writer. It works from one snapshot
   with full-byte guards, writes only changed bytes in one scoped commit, and creates
   and deletes tracks safely.
   - **Lazy refresh:** nightly, existing frontmatter auto-sync, and open-time refresh of
     stale tracks.
   - **Never in capture:** zero latency cost.
3. **Safety.**
   - Hand edits are detected by a rename-tolerant digest and never clobbered; deleting
     the file heals it.
   - Track bytes are a pure function of vault bytes, so git-synced hosts converge.
   - Track paths resolve exactly and never by bare name.
   - Tracks are excluded from membership, task, stats, ambiguity, and auto-sync scanners.
   - `track` becomes a reserved noun.
4. **Beauty.** A Track Card with its own ring, chip-painted record strips, pull-quote
   claims, Record Card value chips that open their track, and an Album Card Tracks
   cabinet.
5. **Shared engine.** One `albums::projection` feeds both the PDF album edition and
   tracks, so "what a compiled record looks like" has exactly one definition.
6. **Order of work.** bob-cli core, plus memory and docs (about 3 days), then plugin
   polish (about 2 days). The plugin exclusions land before the first backfill. PDF
   track editions, narrative order, and write-back wait until you ask.

---

### Sources

- Bob code and vault, read-only. Paths are cited inline, at bob-cli `768d7412`,
  bob-plugins `e8ec152d`, and vault `211aafa74`.
- Prior research, read through `sase artifact read`:
  - `research:202612/album_reading_editions/album_reading_editions__final.md`
  - `research:202611/sase_blog_drafting_in_records/sase_blog_drafting_in_records__final.md`
- Obsidian behavior. These are community reports, not official documentation:
  - [Problem with links when there are multiple files with same name](https://forum.obsidian.md/t/problem-with-links-when-there-are-multiple-files-with-same-name/68944.md)
  - [Absolute link path has higher precedence than relative path](https://forum.obsidian.md/t/absolute-link-path-has-higher-precedence-than-relative-path/69542)
  - [getFirstLinkpathDest API reference](https://docs.obsidian.md/Reference/TypeScript+API/MetadataCache/getFirstLinkpathDest)
  - [Obsidian 0.14.6 changelog (Excluded files: search, graph, Quick Switcher downranking)](https://obsidian.md/changelog/2022-04-11-desktop-v0.14.6/)
  - [Ignore/exclude files from all Obsidian indexers (forum)](https://forum.obsidian.md/t/ignore-exclude-completely-files-or-a-folder-from-all-obsidian-indexers-and-parsers/52025)
  - [Granular control over file exclusion (forum)](https://forum.obsidian.md/t/granular-control-over-file-exclusion/61712)
- Figure: `album_tracks_stored_projections__cld_assets/album_tracks_lifecycle.{mmd,svg,png}`.
  Rendered with mermaid-cli 12.0.0 under the Highlights PDF config (DejaVu Sans,
  `securityLevel: strict`). The SVG is 681 × 960 px, with a fit of 93.0%.
