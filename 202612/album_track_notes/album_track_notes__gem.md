# Album Tracks — Architecture, Critique, and Design Proposal

> **Scope.** Independent design research for `^album-tracks` (`~/bob/bob.md:75-79`), spanning `bob-cli`, `bob-plugins` (`bob-ledger-tools`, `bob-navigation-hotkeys`), and Bryan's Bob vault.
> **Governing Bob decisions consulted:** `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:tree-notes-walk-sibling-rings`, `decisions:prose-notes-are-owned-prose`, `decisions:bob-cli-releases-ride-a-daily-train`.

---

## Executive Summary & Recommendation

**Verdict: Album Tracks is a strong, high-leverage addition to Bob — with one critical architectural pivot.**

Bob's album model currently gives you three views of a collection: a **catalog** (`[!records]` inside the Album Card), a **table/gallery** (`.base`), and **single-record reading + walking** (`<album>/<stem>.md` with `[n` / `]n`). What is missing is a **continuous reading / compilation view** where you can read all records belonging to one slice — fields, claims, notes, drafts, images, and Markdown sections together — in one scroll. Looking at your real vault (`sase_blog_zettel` with 16 blog sections, `eat` with 9 cuisine categories, `adventures` with evening/daylight slots), the need is immediate and the **Album → Record → Track** metaphor is memorable and cohesive.

However, **naively copying full record Markdown onto disk inside `<album>/tracks/<field>/<value>.md` would create severe vault regressions**: 2×–5× duplication of every record's prose, duplicate `^z-` block IDs (105 records in `eat/` and `podcasts/` carry them today), duplicated Global Search hits and backlinks, git commit churn on every body edit, and an accidental-edit trap in Vim Live Preview.

### Recommended Solution (Option 4: Two-Plane Hybrid)

1. **Disk plane (`bob-cli`):** `<album>/tracks/<field>/<value>.md` is a **thin, Bob-owned structural stub** containing canonical YAML frontmatter (`type: "[[track]]"`, `parent: "[[<album>]]"`, `track_field`, `track_value`, `title`, disambiguated `aliases`) and **one real Markdown `## [[<album>/<stem>|<Title>]]` heading per matching record** in canonical `title_order`. No record bodies are duplicated on disk.
2. **Live render plane (`bob-ledger-tools`):** Opening a track note in Obsidian (desktop Live Preview, Reading view, **and** mobile — zero `bob` CLI spawns) paints a **Track Card** (`kind: "track"`, root-area hue, disc medallion tile, inline filter/cross-filter bar, and derived sibling walk rail) at the top, then **lazily hydrates each H2 section** as it nears the viewport (`IntersectionObserver` + CodeMirror 6 viewport + bounded async queue). Each hydrated section renders:
   - a **0 ms compact metadata strip** from `app.metadataCache` (crucial because 28 of 45 `sase_blog_zettel` records store their entire thesis in frontmatter `claim:` with no body yet!), followed by
   - the record's **full Markdown body** via `app.vault.cachedRead` + `MarkdownRenderer.render`, with walk lines and redundant H1s stripped and all inner Markdown headings leveled up outside code fences (`H1/H2 → H3`, `H3 → H4`, …, `H6 → H6`).
3. **CLI & agent read plane (`bob-cli`):** `bob albums tracks show <album> <field> <value>` compiles and emits the **full leveled-up Markdown** to stdout on demand, giving terminal workflows and SASE agents a fresh single-file reading view without duplicating bytes across the vault.
4. **Key requirement adjustments (explicitly called out in §2):**
   - Hydrate bodies lazily at render time instead of materializing bodies on disk; keep real `##` headings on disk so Outline, Section Map, heading links, and Vim `j`/`k` work natively.
   - Materialize **only occupied tracks** by default (60 files today instead of 82, pruning empty tracks automatically) with an optional album-level `tracks:` override (`occupied` | `all` | `false` | `[field, ...]`).
   - Support **both scalar and `list: true` `Choices` fields** (so `adventures.slot` works!), while excluding free-text `suggest: true` fields and unset/invalid values.
   - Enforce choice-key path safety, add Quick Switcher disambiguation aliases, include a `track.md` vault type note, and prevent an infinite sync loop in `bob-ledger-tools`'s `albumIsMember()` watcher.

---

## 1. Empirical Baseline: Your Vault Today

Before designing, I inspected all 7 albums and 259 records currently in `~/bob` via `bob albums list -f json` and direct record scans, plus your `.base` files and `.obsidian/` settings (`vimMode: true`, `alwaysUpdateLinks: true`, `outline: true`, `global-search: true`, `backlink: true`, `obsidian-linter` with `add-blank-line-after-yaml`).

| Album (`stem`) | Records | `Choices` fields (`list`) | Total choices | Empty choices | Largest track | Records with body | Non-`Notes` H2s | Records w/ `^id` |
| --- | ---: | --- | ---: | ---: | --- | ---: | ---: | ---: |
| `eat` (Restaurants) | 107 | `status`, `category` | 12 | 0 | `status/liked` (**88**) | 100 / 107 | 90 (`## Source`) | 90 |
| `sase_blog_zettel` | 45 | `status`, `section` | 22 | 6 | `status/seed` (**45**) | **17 / 45** | 1 (`## Draft`) | 0 |
| `adventures` | 28 | `status`, `category`, **`slot` (list)**, `setting` | 21 | 3 | `slot/evening` (**19**) | 28 / 28 | 0 | 0 |
| `subscriptions` | 28 | `status`, `cadence`, `pricing` | 10 | 2 | `pricing/fixed` (**24**) | 28 / 28 | 0 | 0 |
| `tv` | 23 | `status`, `verdict` | 8 | 7 | `status/to_watch` (**23**) | **1 / 23** | 0 | 0 |
| `podcasts` | 15 | `status` (`category` is text) | 3 | 1 | `status/subscribed` (**9**) | 15 / 15 | 15 (`## Source`) | 15 |
| `movies` | 13 | `status`, `verdict` | 6 | 3 | `status/to_watch` (**11**) | **2 / 13** | 0 | 0 |
| **Total** | **259** | **15 `Choices` fields** | **82** | **22 (27%)** | **88 records** | **191 / 259** | **106** | **105** |

### Six Concrete Facts From Vault Data That Shape the Design

1. **Frontmatter IS the content on many records:** 28 of 45 `sase_blog_zettel` records, 22 of 23 `tv` records, and 11 of 13 `movies` records have **empty bodies** — their whole substance is frontmatter (`claim`, `service`, `recommended_by`, `amount`/`cadence`). Rendering "the entire record" under each H2 **must** render the record's schema fields, not only its Markdown body.
2. **Multi-value choice fields already exist:** `adventures.slot` is `kind: choices, list: true` (`morning`, `evening`, `daylight`). One record belongs to up to **5 tracks simultaneously** (`status`, `category`, `setting`, plus 2 `slot` values).
3. **105 records carry legacy `^z-...` block IDs and `## Source` fenced blocks:** Copying record bodies onto disk into 2–5 track files would duplicate those block IDs, links (`[[img/hot_sopressata.png]]`, `[[nj_towns#^z-241117-0b|cranford]]`, `[[2026/20261103#^disney-movie-night]]`), and fenced text blocks across the vault.
4. **27% of choice values are currently empty (22 / 82):** `tv/verdict` has 4/4 empty values; `sase_blog_zettel/status` has 5/6 empty values. Materializing empty tracks creates dead-weight files in Quick Switcher and File Explorer.
5. **Cross-album filename collisions are guaranteed:** Under `<album>/tracks/<field>/<value>.md`, `liked.md` appears in **4** albums, `to_try.md` and `loved.md` in **3**, and `to_watch.md` and `later.md` in **2**. Quick Switcher disambiguation is mandatory, not optional.
6. **All 7 existing album `.base` files are already safe:** Every album `.base` file (`adventures.base`, `eat.base`, `movies.base`, `podcasts.base`, `sase_blog_zettel.base`, `subscriptions.base`, `tv.base`) filters with both `file.inFolder("<stem>")` and `note.type == link("record")`. Giving tracks `type: "[[track]]"` keeps every Base table clean with zero edits.

---

## 2. Critique of the Original Plan & Justified Requirement Adjustments

The four bullets in `~/bob/bob.md:75-79` are:
1. *Any album field with a set of fixed values (e.g. status, category, section) results in a file named `<album>/tracks/<field>/<value>.md`!*
2. *Track files render fast and lazily!*
3. *Add a new "album tracks" glossary strand!*
4. *Track files contain one H2 section for each record that uses that track! The entire record (including markdown sections, which should be leveled up) should be rendered under each of these H2 sections!*

### What the Plan Gets Right
- **Solves a real workflow gap.** Reading `sase_blog_zettel/tracks/section/turn.md` turns a folder of atomic zettels into a single cohesive chapter draft; `eat/tracks/category/breakfast.md` lets you browse every breakfast spot's dish notes and photos in one scroll.
- **Real files fit Obsidian's mental model.** Wikilinks, tabs, splits, Quick Switcher, Outline, Section Map, and link-walking all expect notes with stable vault paths.
- **Explicitly calling out lazy rendering** anticipates the exact bottleneck of opening an 88-record track (`eat/tracks/status/liked.md`) or future 300+ record albums.
- **H2 per record with leveled-up sections** establishes unambiguous visual and structural hierarchy (`## Record` → `### Notes` / `### Draft` / `### Source`).

### Eight Justified Adjustments (Clearly Called Out)

| # | Original Assumption / Ambiguity | Recommended Adjustment | Why It Is Justified |
| --- | --- | --- | --- |
| **A1** | Ambiguous whether full record bodies are written to disk or rendered live under each H2. | **Store only YAML + `## [[<album>/<stem>\|<Title>]]` H2 stubs on disk; render full metadata + leveled-up bodies lazily in Obsidian, plus `bob albums tracks show` for CLI/agent Markdown output.** | Preserves single source of truth; avoids 2×–5× duplicate search hits, backlinks, and `^z-` block IDs; prevents Vim accidental-edit data loss; keeps `bob albums sync` frontmatter-only with zero git churn on body edits; makes large tracks open in <10 ms. |
| **A2** | "Any fixed value" implies creating files even when 0 records use that choice. | **Materialize only occupied tracks by default (prune when count drops to 0).** Allow optional `tracks: all` on an album if pre-created stubs are ever wanted. | Avoids 22 empty files today (e.g., all 4 `tv/verdict/*` files) and matches Bob's existing `[!records]` and `walk_by` rule (*"Empty groups are omitted"*, `docs/records.md:70,570`). |
| **A3** | No opt-out or field scoping for albums with low-value choice fields (e.g., `subscriptions.pricing`). | **Default to all `FieldKind::Choices` fields (scalar AND `list: true`), plus optional top-level `tracks:` override** (`true` / `false` / `all` / `[field1, ...]`). Exclude `suggest: true` text fields and unset/invalid values. | Honors the zero-config default while letting an album skip noisy binary facets or disable tracks cleanly; explicitly includes `adventures.slot` (`list: true`). |
| **A4** | Assumes `<value>` is always a valid filename. | **Validate track choice keys for path safety** (no `/`, `\`, `..`, `.`, control chars, or case-insensitive collisions within a field); isolate unsafe keys with `album_track_key_unsafe` warning instead of breaking the album. | `src/native/records/schema.rs:1331-1361` currently only checks that choice keys are non-empty strings, unlike field keys which enforce `valid_identifier`. |
| **A5** | `<album>/tracks/<field>/<value>.md` creates duplicate basenames across albums (`liked.md` × 4, `to_try.md` × 3). | **Generate disambiguating frontmatter `aliases`** (e.g. `"Restaurants · Breakfast & brunch"`) and always emit full vault-relative wikilinks `[[eat/tracks/category/breakfast\|🥞 Breakfast & brunch]]`. | Keeps your exact requested path shape while making Quick Switcher (`Cmd+O`) fast and unambiguous. |
| **A6** | "The entire record" can be read as body-only, which leaves bodyless records blank. | **Render a compact 0 ms metadata strip + full leveled-up body** under each H2; omit the redundant scalar track field (while keeping other values of `list: true` fields); strip the Bob walk line and redundant leading H1; level `H1 → H3` and `H(n) → H(min(n+1, 6))` outside fences. | 62% of `sase_blog_zettel`, 96% of `tv`, and 85% of `movies` have empty bodies; walk lines inside a track would be visual noise; `H1 → H3` guarantees no inner heading can match or outrank the record's H2. |
| **A7** | No mention of navigating *between* tracks or editing a record from a track. | **Add a derived Track Walk Rail** (`[n`/`]n` sibling choices in YAML order, `[N`/`]N` across fields, nothing written to disk per `decisions:tree-notes-walk-sibling-rings`) and **in-place `=` Record Card editing** from any record's H2. | Turns tracks from passive dumps into first-class Bob citizens that match your keyboard-first Vim workflow. |
| **A8** | No mention of user edits to track files or sync-loop hazards. | **Treat track files as Bob-owned with a strict damage guard** (never overwrite user-authored prose; report `album_track_damaged`), and **exclude `<album>/tracks/` from `bob-ledger-tools`'s `albumIsMember()`** watcher. | Prevents silent data loss if someone types into a track file and prevents an infinite `metadataCache` → `bob albums sync` loop in `241l-plugin-album-data.js:385`. |

---

## 3. Architecture Evaluation: Four Candidate Approaches

| Dimension | Option 1: Materialized Markdown on Disk | Option 2: Thin Stub + Single `bob-track` Fence | Option 3: H2 + Native `![[record]]` Embeds | **Option 4 (Recommended): Structural H2 Stubs + Lazy Live Hydration** |
| --- | --- | --- | --- | --- |
| **Single source of truth** | Broken — 2×–5× body copies; accidental Vim edits overwritten | Clean | Clean | **Clean** |
| **Global Search / Backlinks / `^id`s** | Polluted (105 `^z-` records cloned 2×–5×) | Clean | Clean (embed refs only) | **Clean** (one `[[album/rec]]` H2 link per track) |
| **Git churn on record body edits** | High — every note bullet rewrites 2–5 track files | Zero | Zero | **Zero** (only membership/title changes touch stubs) |
| **Open latency on 88–300 records** | Slow monolithic parse + no Record Card metadata | Fast if virtualized | Poor — native embeds are eager & janky | **Instant (<10 ms)** — 0 ms H2 + metadataCache strip, viewport-only body hydration |
| **Heading level-up (`##` → `###`)** | Exact | Exact | **Fails** — native embeds keep original heading levels | **Exact** (fence-aware in-memory transform) |
| **Obsidian Outline & Section Map** | Native | **Broken** — hidden inside fence | Native | **Native** (real `##` headings in file) |
| **Vim Live Preview (`j`/`k`, `=`, `gf`)** | Noisy (hundreds of lines); easy to edit wrong copy | **Broken** — cursor collapses entire fence into raw text | Clunky — embed boxes, duplicate walk lines & titles | **Superb** — one `j`/`k` per record, `=` edits record in place, `gf` opens source |
| **Live updates when record edited** | Stale until sync + git commit | Instant | Instant | **Instant** (surgical single-slot repaint on `vault.modify`) |
| **Obsidian Mobile & Plugins-off** | Full text | Blank fence | Native embeds (ugly, no level-up) | **Mobile renders live (pure JS, no `bob` spawn)**; plugins-off shows clean H2 record index |
| **In-note `Ctrl+F` / Vim `/`** | Full body | DOM-only (hydrated) | Partial / flaky | Titles via Vim `/`; **bodies via Track Card inline Filter** |
| **CLI / SASE agent reading** | Direct `cat` | Empty | Embed links only | **`bob albums tracks show` emits compiled Markdown on stdout** |

### Why Option 4 Beats Every Alternative

- **Option 1** fails Bob's deepest architectural principle: *derived views must not clone authored prose across the vault* (the same reason `decisions:cabinets-absorb-catalogs-at-render-time` and `decisions:tree-notes-walk-sibling-rings` keep derived presentation in the render layer rather than multiplying written vault bytes).
- **Option 2** breaks Vim Live Preview catastrophically: landing the cursor inside a single ```` ```bob-track ``` ```` block collapses the whole 88-record document into two lines of raw codeblock text and makes Obsidian's Outline and `bob-navigation-hotkeys`'s Section Map blind to every record.
- **Option 3** cannot satisfy heading level-up, renders ugly bordered `.markdown-embed` chrome with redundant walk lines and titles, and hits Obsidian's well-known performance cliff when dozens of embeds sit in one note.
- **Option 4** gets **all** of Option 1's structural benefits (real file at `<album>/tracks/<field>/<value>.md`, real `##` H2 per record, Outline, Section Map, heading wikilinks, plugins-off fallback) **and** all of a live view's benefits (zero duplication, instant live reactivity, 0 ms viewport-lazy rendering, Desktop + Mobile parity, Vim-native navigation).

```mermaid
---
title: "How do record edits reach an Album Track without duplicating bodies?"
accTitle: "Album Tracks two-plane architecture"
accDescr: "Shows how bob-cli maintains thin H2 track stubs on disk while bob-ledger-tools lazily hydrates metadata and leveled-up Markdown bodies at render time."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TB
  subgraph SRC["Canonical Vault Sources"]
    direction LR
    ALB["`**Album note**<br/>Schema & choices`"]
    REC["`**Record notes**<br/>Frontmatter & body`"]
  end

  subgraph DISK["Disk & Writer Plane (bob-cli)"]
    direction LR
    SYNC["`**Album & record writers**<br/>sync, capture, update`"]
    STUB["`**Track stub file**<br/>YAML + H2 links`"]
    SYNC -->|"frontmatter or<br/>schema edit"| STUB
  end

  subgraph OBS["Live Render Plane (bob-ledger-tools)"]
    direction LR
    VP["`**Viewport observer**<br/>CM6 & Reading hooks`"]
    HYD["`**Lazy hydrator**<br/>Strip + leveled body`"]
    VP -->|"visible H2s"| HYD
  end

  subgraph CLI["CLI & Agent Plane"]
    SHOW["`**bob albums tracks show**<br/>Compiled Markdown`"]
  end

  ALB -->|"choices"| SYNC
  REC -->|"frontmatter only"| SYNC
  STUB ==>|"H2 skeleton (0 ms)"| VP
  REC -.->|"metadataCache +<br/>cachedRead"| HYD
  REC -.->|"direct read"| SHOW

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3

  class ALB,REC focus
  class SYNC,STUB,VP,HYD outcome
  class STUB proposed
  class VP proposed
  class HYD proposed
  class SHOW muted
  class SHOW proposed

  style SRC fill:none,stroke:#3B78C2
  style DISK fill:none,stroke:#2E7D4F
  style OBS fill:none,stroke:#2E7D4F
  style CLI fill:none,stroke:#6B7280
```
*Figure 1 (verified at 831×1162 px, 76.8% fit via Mermaid CLI 12.0.0): `bob-cli` only rewrites thin H2 track stubs on frontmatter or schema changes, while `bob-ledger-tools` lazily hydrates visible record bodies straight from canonical record notes and `bob albums tracks show` compiles full Markdown on demand.*

---

## 4. Disk Contract, Schema Rules & `bob-cli` Architecture

### 4.1 Canonical Track File Format

Path: `<album>/tracks/<field>/<value>.md` (for example, `eat/tracks/category/breakfast.md` or `sase_blog_zettel/tracks/section/turn.md`).

```markdown
---
parent: "[[eat]]"
type: "[[track]]"
track_field: category
track_value: breakfast
title: "🥞 Breakfast & brunch"
aliases:
  - "Restaurants · Breakfast & brunch"
---

## [[eat/amys_omelette_house|Amy's Omelette House]]

## [[eat/andgrain|&grain]]

## [[eat/chat_and_griddle|Chat & Griddle]]
```

- **Why `track_field` / `track_value` (not bare `field` / `value`)?** Obsidian maintains a vault-wide property type registry (`docs/records.md:647`). Prefixing avoids ever colliding with an album record field named `field` or `value`.
- **Why `type: "[[track]]"`?**
  - Automatically excluded from all 7 `.base` files (`note.type == link("record")`).
  - Automatically excluded from `collect_orphan_records` (`src/native/records/check.rs:599`), which flags nested `type: "[[record]]"` notes as `record_outside_album`.
  - Accompanied by a root vault type note `track.md` (`parent: "[[type]]"`, parallel to `album.md` and `record.md`) and reserving `"track"` in `RESERVED_RECORD_NOUNS`.
- **Why `aliases`?** Strips the leading choice emoji and pairs `<Album Title> · <Choice Label>` so typing `restaurants liked` or `zettel turn` in Obsidian Quick Switcher resolves immediately despite duplicate `<value>.md` stems across albums.
- **Why no `created:` and no walk line?** Tracks are derived views — omitting `created` prevents timestamp churn when a track empties and refills, and sibling track walking is derived at render time (`decisions:tree-notes-walk-sibling-rings`).
- **Member ordering:** Canonical `title_order` (`src/native/albums/grouping.rs` — lowercase title, then vault-relative path tie-break).
- **Display escaping:** Reuse `index::ALIAS_DROP` (`|[]#^`) and active Markdown escaping from `src/native/albums/index.rs` (important for titles like `Turn < Session < Clan < Tribe`).
- **Linter compatibility:** One blank line after closing `---` and one blank line between H2 lines satisfies your enabled `obsidian-linter` `add-blank-line-after-yaml` rule.

### 4.2 Track Eligibility, Path Safety & Optional Album Config

- **Eligible fields:** Every declared `FieldKind::Choices` field in `record.fields`, including both `list: false` and `list: true` (`adventures.slot`). Deduplicate repeated values within a record's list. Open-ended `Text` (including `suggest: true`), `Date`, `Link`, `Url`, and `Number` fields never generate tracks; unset/invalid record values never generate a `_needs` track.
- **Choice-key path safety:** Field keys already enforce `valid_identifier` (`[a-z][a-z0-9_]*`). For choice keys, require non-empty single path segments containing no `/`, `\`, `..`, `.`, NUL/control characters, or case-insensitive duplicates within the same field. (All 82 choice keys in your vault already pass.) Unsafe keys emit a non-fatal warning `album_track_key_unsafe` and skip only that track.
- **Optional top-level album key `tracks:`** (omitted = default):
  - omitted / `occupied` / `true`: all `Choices` fields, occupied values only (recommended default — 60 files across your vault today).
  - `all`: all `Choices` fields, including empty choice values (for albums where pre-linked empty tracks are desired).
  - `false`: disable tracks for this album.
  - `[field_a, field_b]`: restrict tracks to named `Choices` fields (invalid or non-choices names warn `album_tracks_field_invalid` and fall back safely).

### 4.3 Ownership, Damage Guard & Transaction Semantics

- **Recognized track body grammar:** Blank lines plus `## [[<album>/<stem>|<Title>]]` lines (or an empty-state italic teaching line if `tracks: all` renders a 0-record track).
- **Obsidian `alwaysUpdateLinks` resilience:** When you rename `eat/toast.md` → `eat/toast_cranford.md` in Obsidian, Obsidian rewrites the H2 wikilink inside `breakfast.md`. Because the rewritten line still matches the H2 link grammar (`^## \[\[<album>/[^\]|#]+\|[^\]]+\]\]$`), `bob` classifies the track as **`stale`** (not `damaged`) and re-sorts/updates it cleanly on the next sync — matching how `walk.rs` handles Obsidian-rewritten walk arms.
- **Damage guard:** If a track file contains user-authored prose, extra headings, or corrupted frontmatter, `bob` marks it **`damaged`**, **never overwrites or deletes it**, reports `album_track_damaged` with path + line, and continues syncing healthy tracks.
- **Transaction radius across `bob` writers:**
  - `bob albums sync` (and `bob nightly`): full repair owner — creates missing tracks, updates stale tracks, prunes emptied/orphaned tracks (and best-effort `rmdir`s empty `<field>/` and `tracks/` dirs).
  - `bob records new`, `bob records update`, `bob capture`: stage **only the affected tracks** (e.g., changing `status` from `to_try` to `liked` touches at most 2 stub files; adding a body note touches **0** track files!) in the same guarded transaction as the record write and `[!records]` index.
  - `bob albums update`: choice label/emoji rename or choice/field removal stages affected track updates/prunes in the same guarded commit.
- **Required `bob-cli` infrastructure upgrades (verified against source):**
  1. **`src/native/host_catalog/txn.rs`**: Extend `PlannedTxn` alongside `FileEdit` and `PlannedAppend` with `PlannedCreate` (preimage `None` + no-replace create + unlink rollback) and `PlannedDelete` (exact preimage guard + restore rollback + `git rm` staging), plus post-commit empty-dir cleanup.
  2. **`src/native/albums/sync.rs:431,492`**: Currently `is_record_path` assumes every path containing `/` is a record walk host (`verify_current_hosts` rejects anything else!). Update to classify `<album>/<record>.md` vs `<album>/tracks/<field>/<value>.md`, add `kind: "track"` and `action: "create" | "update" | "delete"` to `changes[]`, and add `counts.tracks`.
  3. **`src/native/albums/report.rs` & `bob albums list -f json`**: Add additive `tracks` summary per album (`state`, `counts`, `fields[]` with per-choice track path + occupied state) and capability `"album_tracks_v1"` so `bob-ledger-tools` gates track UI cleanly.
  4. **`src/native/props/roles.rs:528`**: Add `"track"` to built-in types and `NoteKind::Track` (all track frontmatter keys locked/managed under `props_v1`).
  5. **`src/native/note_catalog/mod.rs` & `src/native/capture/`**: Classify `type: "[[track]]"` cleanly and refuse capture writes targeting a track path with a teaching message pointing to `@<album>/`.
  6. **CLI commands (following `cli_rules.md`):**
     - `bob albums tracks [list] [-b DIR] [-f human|json] [-r ROOT]` — read-only inventory & health of tracks (flag-only default for bare `bob albums tracks`).
     - `bob albums tracks show ALBUM FIELD VALUE [-b DIR] [-f human|markdown|json]` — compiles and outputs the full track (frontmatter summary + every matching record's schema fields + leveled-up Markdown body) on stdout, using the exact same heading-leveling and walk-stripping core!
     - `bob albums check` — surfaces `album_tracks_stale`, `album_track_damaged`, `album_track_orphan`, and `album_track_key_unsafe`.

---

## 5. Fast & Lazy Rendering Engine (`bob-ledger-tools`)

### 5.1 Zero-Subprocess Passive Rendering

Following Bob's passive-rendering rule (*painting never spawns `bob` or writes the vault*), rendering a track note uses **only Obsidian's in-process APIs**:
- Track identity + H2 targets come directly from the open track document.
- Album schema (field order, choice labels/emojis, root hue) comes from the already-cached shared `albumReport` (`241m-plugin-album-data-service.js`), with synchronous fallback to the album note's `app.metadataCache` frontmatter when the report is cold (and on Obsidian mobile!).
- Each record's properties come synchronously from `app.metadataCache.getFileCache(recordFile)?.frontmatter` (~0.01 ms/record).
- Each visible record's Markdown body comes asynchronously on demand from `app.vault.cachedRead(recordFile)`.

### 5.2 Two-Tier Lazy Hydration Pipeline

```mermaid
---
title: "How does one track record slot hydrate lazily and stay live?"
accTitle: "Track record slot lazy hydration lifecycle"
accDescr: "State diagram of a single record slot inside an open Album Track note: from zero-ms skeleton through bounded async hydration, surgical live refresh, and off-screen eviction."
---
stateDiagram-v2
  state "Skeleton (0 ms)<br/>H2 + metadataCache strip" as SKEL
  state "Queued<br/>Bounded batch (max 4)" as QUEUE
  state "Hydrated<br/>Leveled-up body mounted" as HYD
  state "Evicted<br/>Height-locked placeholder" as EVICT
  state "Removed notice<br/>Awaiting album sync" as GONE

  [*] --> SKEL: Track opened
  SKEL --> QUEUE: Enters viewport (+500 px)
  QUEUE --> HYD: cachedRead + MarkdownRenderer
  HYD --> HYD: Record edited (surgical repaint)
  HYD --> EVICT: Far off-screen (> 60 slots)
  EVICT --> QUEUE: Re-enters viewport
  SKEL --> GONE: Record deleted
  HYD --> GONE: Record deleted
  GONE --> [*]: Sync removes H2

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937

  class SKEL,QUEUE focus
  class HYD outcome
  class EVICT,GONE muted
```
*Figure 2 (verified at 771×1090 px, 81.9% fit via Mermaid CLI 12.0.0): Each record section paints its H2 and metadata strip synchronously at 0 ms, queues body hydration only within 500 px of the viewport, repaints surgically on edit, and evicts far-offscreen DOM on large tracks to keep memory and scroll smoothness bounded.*

1. **Mounting in both Obsidian modes:**
   - **Live Preview (CodeMirror 6):** A `StateField` (mirroring `278e-plugin-gap-section-paint.js:737` and `240wg-plugin-cabinet-absorb-editor.js`) attaches a `Decoration.widget({ widget, side: 1, block: true })` at `line.to` of each recognized `## [[<album>/<stem>|...]]` line (never in Source mode!). CM6's native viewport virtualization only invokes `widget.toDOM()` for headings near the visible screen, and a `WidgetType.estimatedHeight` backed by a session height map (`recordPath → px`) prevents scrollbar jumps. Because the widget sits *below* the H2 without occupying document characters, pressing `j`/`k` in Vim moves cleanly **one record per keypress** without collapsing the rendered record!
   - **Reading View:** `registerMarkdownPostProcessor` detects track H2 sections in the active track note (checking `type: "[[track]]"` + path match) and appends the same `.bob-track-record-slot` container under each H2, bound to a `MarkdownRenderChild` for deterministic teardown.
2. **Tier 0 — 0 ms Metadata Strip:** Synchronously paints the record's compact schema fields from `metadataCache` into the slot header. On `sase_blog_zettel` (where 28/45 zettels have no body yet), the entire `claim:` text is already visible on frame 1 with **zero disk reads**.
3. **Tier 1 — Viewport Hydration (`IntersectionObserver`, `rootMargin: "500px 0px"`):**
   - Enqueues intersecting slots into a per-view **bounded concurrency queue (max 4 concurrent renders)** scheduled across animation frames so fast scrolling stays smooth.
   - Checks a shared **in-memory LRU transform cache** keyed by `(recordPath, file.stat.mtime)`.
   - Runs pure `transformRecordBodyForTrack(raw, frontmatter, albumStem)` (identical semantics to Rust's `bob albums tracks show`):
     1. Strip YAML frontmatter.
     2. Strip the Bob-owned walk line (reusing `242t-plugin-record-walk-model.js`'s recognizer).
     3. Strip a leading redundant H1 if its text equals the record's `title` (keeping any differing H1).
     4. **Fence-aware heading level-up:** track ```` ``` ```` and `~~~` CommonMark fences (respecting fence char and length ≥3). Outside fences, transform ATX headings (`^ {0,3}(#{1,6})([ \t]+|$)`) via `H1 → H3`, `H2 → H3`, `H3 → H4`, `H4 → H5`, `H5 → H6`, `H6 → H6`, and Setext headings (`===` / `---` underlines under paragraph text) → `### Heading`.
     5. Rewrite bare self-block links (`[[#^id]]` → `[[<recordPath>#^id]]`) so internal references stay valid.
   - If the transformed body is blank, mark hydrated immediately with no `MarkdownRenderer.render` call and zero trailing gap.
   - Otherwise call `MarkdownRenderer.render(app, transformedBody, bodyEl, recordFile.path, slotRenderChild)` — passing `recordFile.path` as `sourcePath` so relative image embeds (`[[img/hot_sopressata.png]]`), wikilinks, hover previews, `bob-chips`, callouts, and code blocks render identically to the record note itself.
   - Stamp `data-bob-track-embed="true"` on `.bob-track-record-body` so `bob-ledger-tools` never recursively mounts a Record Card or title-ownership claim inside a hydrated body.
4. **Tier 2 — Off-Screen Eviction (> 60 hydrated slots):** When a large track (`eat/tracks/status/liked.md`, 88 records, or future 300-record albums) has more than 60 hydrated slots, slots > 3,000 px from the viewport unload their `MarkdownRenderChild` and collapse back to a height-locked placeholder (`min-height: <measured>px`), re-hydrating smoothly if scrolled back.
5. **Surgical Live Updates & Watcher Safety:**
   - `vault.on("modify")` and `metadataCache.on("changed")` invalidate and repaint **only the single affected record slot** in open track panes — zero full-page flicker.
   - If a record's edited field removes it from the current track, paint a subtle inline badge (`Moved to 💚 Liked · syncing…`) until the 3 s debounced `bob albums sync` updates the H2 stub.
   - **Critical bug guard (`241l-plugin-album-data.js:385`):** Exclude `type: "[[track]]"` and `<stem>/tracks/...` paths from `albumIsMember()` and `albumFingerprintNeedsSync()`, preventing track file writes from re-triggering `albumScheduleSync` in a loop!

---

## 6. Visual & Interaction Design: Intuitive, Reliable, Beautiful

Bob's Property Card visual grammar states: **"Hue says where, form says what, and words say both."** Album Tracks should feel like a first-class member of the Property Card family from day one.

### 6.1 The Track Card (`kind: "track"`)

Registers in `240f-plugin-property-card-species.js` alongside `album` (`stack`) and `record` (`sheet`):
- **Species identity:** `kind: "track"`, `word: "Track"`, `tile: "disc"` (a subtle circular vinyl/groove medallion in the parent album's root-area hue wearing the choice's own emoji, e.g. `🥞` or `🔁`, falling back to the album emoji or Lucide `disc-3`), `kicker: TRACK · <Owner Breadcrumb> › <Album Link> · <Field Label>`.
- **Live subtitle / breakdown:** Computes counts from cached member frontmatter — e.g., on `eat/tracks/category/breakfast.md`: `18 restaurants · 💚 16 liked · 🔖 2 to try · last added 3d ago`.
- **Session-only Filter & View Bar** (inside the card, never writes the vault):
  - **Instant Filter input (`/` or click):** Solves Option 4's one tradeoff (in-note `Ctrl+F` across unhydrated bodies) by filtering visible records live across titles, cached frontmatter fields (`claim`, `location`, `service`), and async-loaded bodies when a query has no metadata hit!
  - **Cross-filter choice pills:** On `eat/tracks/category/breakfast.md`, shows quiet pills for the album's other choice field (`💚 Liked 16`, `🔖 To try 2`) so you can narrow a track in one click without creating N×M combinatorial track files!
  - **Expand/Collapse all toggle:** Collapse all 88 records in `eat/tracks/status/liked.md` to scannable one-line H2 + metadata strips, then expand individual entries on demand.
- **Properties cabinet (`-0`)**: Standard kit foot listing `parent`, `type`, `track_field`, `track_value`, `title`, `aliases` under **On this card** / **Managed**.
- **Derived Track Walk Rail (Card Floor — nothing written to disk):**
  - `[n` / `]n` walks sibling occupied tracks of the **same field** in declared YAML choice order (wrapping with `↺`), e.g. `‹ ☕ Coffee & treats  ·  🍽️ Category · 2 of 9  ·  🥗 Salads, bowls & juice ›`.
  - `[N` / `]N` jumps across **fields** of the same album when ≥ 2 fields have tracks (e.g. `Status` ↔ `Category` on `eat`; `Status` ↔ `Category` ↔ `Slot` ↔ `Setting` on `adventures`), showing a tick per sibling track in the center.

### 6.2 How a Track Looks on Screen (Two Real Vault Examples)

```text
╭─[ 🔁 ]  TRACK · SASE Blog › 📇 SASE Blog Zettel · Section ──────────────────────╮
│  Turn < Session < Clan < Tribe                                                  │
│  6 zettels · 🌱 6 seed · last added Nov 26                                      │
│  [ 🔍 Filter 6 zettels… ]   All · 🌱 Seed 6                        [ ▾ Fold ]  │
│  ▸ Properties · 6 keys                                                       -0 │
│  ‹ 🧠 Memory                 📇 Section · 6 of 15                 🚦 Gates ›    │
│  ⏮ Status (1)               ▮▮▮▮▮■▮▮▮▮▮▮▮▮▮                Status (1) ⏭       │
╰─────────────────────────────────────────────────────────────────────────────────╯

## Agents Are Single-Turn                                            [⊞ Edit] [↗]
┃  🌱 Seed
┃  "A SASE agent run is exactly one provider turn; anything longer — waiting,
┃   monitoring, planning, asking me a question — is a mechanical handoff to a
┃   new turn, never an agent promising to resume."

───────────────────────────────────────────────────────────────────────────────────
## Finalizers                                                        [⊞ Edit] [↗]
┃  🌱 Seed
┃  "Finalizers are like a guided 'choose your own adventure' that give an agent
┃   a set of valid doors to walk through (that ends their turn)."
┃
┃  ### Notes
┃  - *2026-11-22 09:14* — Contrast with hooks in Claude Code and Codex.
```

```text
╭─[ 🥞 ]  TRACK · Body › 🍽️ Restaurants · Category ───────────────────────────────╮
│  Breakfast & brunch                                                             │
│  18 restaurants · 💚 16 liked · 🔖 2 to try · last added 5d ago                 │
│  [ 🔍 Filter 18 restaurants… ]   All · 💚 Liked 16 · 🔖 To try 2   [ ▾ Fold ]  │
│  ▸ Properties · 6 keys                                                       -0 │
│  ‹ ☕ Coffee & treats        🍽️ Category · 2 of 9     🥗 Salads, bowls & juice ›│
│  ⏮ Status (3)                 ▮■▮▮▮▮▮▮▮                     Status (3) ⏭       │
╰─────────────────────────────────────────────────────────────────────────────────╯

## Amy's Omelette House                                              [⊞ Edit] [↗]
┃  💚 Liked  ·  Cherry Hill  ·  Visited Nov 2025 (1y ago)
┃
┃  ### Notes
┃  - Great omelettes; huge portions.
┃
┃  ▸ Source (legacy)                                    ← optional default-folded
```

### 6.3 Craft Details That Make It Feel Effortless

- **Visual hierarchy without box fatigue:** Instead of wrapping every record in a heavy bordered embed card, each record gets generous top whitespace, a crisp hairline divider, an H2 title link, and a delicate **2 px left rail in muted root-area hue** (`.bob-property-card`'s signature motif) that visually groups the compact metadata strip and leveled-up `###` sections into one editorial entry.
- **Smart field presentation inside the metadata strip:**
  - **Omit the redundant scalar track value** (don't repeat `🥞 Breakfast & brunch` 18 times inside `breakfast.md`).
  - **Keep sibling values on `list: true` fields** (inside `adventures/tracks/slot/evening.md`, an adventure with `[evening, daylight]` shows `+ 🌤️ Daylight`).
  - **Cross-field choice chips are clickable track links!** Clicking `💚 Liked` inside `breakfast.md` jumps straight to `eat/tracks/status/liked.md` (`Mod+Click` opens a tab).
  - **Long text fields (`claim`, > 60 chars)** render as a full-width editorial lead paragraph directly under the chip row — never truncated with an ellipsis!
  - **Missing required fields** show a quiet amber `missing <label>` pill that opens the Record Card editor straight onto that field.
  - **Subscriptions track bonus:** Reuses cached `bob-bank` subscription data to display the compact `$58.50/mo` pill on each subscription record.
- **Keyboard-first Vim ergonomics (Live Preview):**
  - `j` / `k`: steps cleanly from one record H2 to the next (one keypress per record!).
  - `=`: with cursor on a record H2, opens Bob's existing **Record Card editor** for that record in place; with cursor at top/card, opens the parent album's Schema editor.
  - `Enter` / `gf` / click H2: opens the canonical record file (`Mod+Click` splits/new tab).
  - `[n` / `]n` and `[N` / `]N`: walks sibling tracks and album fields; `<C-o>` records jump history.
  - `-0` / `-` / `--`: standard Property Card cabinet keys.
- **Cross-surface discoverability:**
  1. **Album Card → Schema cabinet (`241x-plugin-album-schema-dom.js`):** Every occupied choice chip (`🥞 Breakfast & brunch · 18`) becomes a direct link to its track!
  2. **Album Card → Records cabinet (`241s-plugin-album-records-dom.js`):** Each group heading (`🔖 To try · 12`) gets a subtle hover `↗` button to open that group's track.
  3. **Album Card → Tracks cabinet (optional addition to fixed cabinet order):** `Records → Tracks → Schema → Properties` (numbered `-2` above Schema), giving one-keystroke `-` ladder access to every trackable field and its occupied track chips.
  4. **Record Card (`242j-plugin-record-sheet-dom.js`):** A quiet trailing track glyph (or `Mod+Click` / `t` on a focused choice chip) jumps from any record directly to that value's track.
  5. **Command Mode & Command Palette:** **Open album track…** fuzzy modal (`Album › Field › Choice (N)`).

---

## 7. Proposed Glossary Strand & Architecture Decision

Per Bullet 3 (*"Add a new 'album tracks' glossary strand!"*), here is the draft strand matching the voice, structure, and disambiguation style of `glossary:album-note` and `glossary:record-card` (to be added via `/sase_memory_write` during implementation):

```markdown
---
title: Album Track
aliases:
  - album tracks
  - track note
  - track card
summary: >-
  A Bob-owned view note at <album>/tracks/<field>/<value>.md for one fixed choice value
  of an album field, storing one H2 record link per matching record and lazily rendering
  each record's metadata and leveled-up Markdown body.
---

A Bob-owned view note at `<album>/tracks/<field>/<value>.md` with frontmatter
`type: "[[track]]"` and `parent: "[[<album>]]"` that sequences every [[record-note]]
in an [[album-note]] matching one declared choice value of a `Choices` field (scalar or
`list: true`), such as `eat/tracks/category/breakfast.md`, `eat/tracks/status/to_try.md`,
or `sase_blog_zettel/tracks/section/turn.md`. Only occupied choice values materialize by
default; emptying a value prunes its file on sync unless the album sets `tracks: all`.

On disk, a track note holds only canonical frontmatter (`track_field`, `track_value`,
`title`, and disambiguating `aliases`) plus one `## [[<album>/<stem>|<Title>]]` heading
per matching record in `title_order` — never copied record bodies, walk lines, or
duplicated block IDs. `bob albums sync` is the full repair owner; `bob records new|update`,
`bob albums update`, and [[capture]] stage only the tracks their writes affect. A track
containing user-authored prose reports `album_track_damaged` and is never overwritten.
`bob albums tracks show <album> <field> <value>` compiles the full leveled-up Markdown
for CLI and agent readers on demand.

In Obsidian, Bob Ledger Tools paints a Track [[property-card]] (`kind: "track"`, disc
tile, root-area hue, inline filter and cross-filter pills, and a derived sibling walk
rail where `[n`/`]n` step through choice values and `[N`/`]N` jump between fields with
nothing written to disk) and lazily hydrates each H2 section near the viewport from
`metadataCache` and `vault.cachedRead` (zero `bob` spawns, desktop and mobile). Each
hydrated section renders a compact metadata strip (omitting the redundant scalar track
field) followed by the record's Markdown body with its walk line and redundant H1
stripped and inner headings leveled up outside code fences (`H1/H2 → H3`, `H3 → H4`,
clamped at `H6`). Pressing `=` on a record H2 edits that record in place through the
[[record-card]] editor.

Not a [[record-note]], an [[album-note]]'s `[!records]` index, an Obsidian Base
(`.base`), a [[notebook]], or a [[prose-note]]. See `docs/records.md` and
[[decisions:album-tracks-hydrate-at-render-time]].
```

**Suggested companion ADR:** `decisions:album-tracks-hydrate-at-render-time` — recording why track files store structural H2 stubs on disk and hydrate record bodies lazily at render time (rejecting full on-disk body duplication, single opaque `bob-track` fences, and native `![[...]]` embeds), plus what would reopen it (e.g., wanting zero-plugin offline Markdown exports committed to git).

---

## 8. Phased Implementation & Verification Roadmap

| Phase | Repo | Scope & Deliverables | Key Verification |
| --- | --- | --- | --- |
| **1. Transaction & Track Core** | `bob-cli` | Extend `host_catalog::txn` with `PlannedCreate`/`PlannedDelete` + rollback + empty-dir cleanup. Add `src/native/albums/tracks.rs` (eligibility, path-safety validation, stub rendering, damage classifier, body transform / heading level-up). Reserve `track` noun; add `NoteKind::Track` in `props/roles.rs`. | Unit tests for scalar & `list: true` fields, fence-aware heading level-up (`H1..H6`, Setext, fences), Obsidian-rewritten H2 stale-vs-damaged classification, create/prune rollback, and preimage race refusal. |
| **2. Sync, Writers & CLI** | `bob-cli` | Wire tracks into `bob albums sync` (fixing `is_record_path` and `verify_current_hosts`), `bob albums list/check` (`album_tracks_v1`), `bob records new/update`, `bob albums update`, and `bob capture`. Add `bob albums tracks [list\|show]`. Create `~/bob/track.md`. | Integration tests across full capture/update/sync/nightly cycles; verify `bob albums sync` idempotency (second run is no-op), `eat.base` exclusion, and `record_outside_album` non-interference. |
| **3. Lazy Track Renderer & Track Card** | `bob-plugins` | Fix `albumIsMember()` in `241l-plugin-album-data.js` first! Register `track` species in `240f`, build Track Card (`title-slot`, filter/cross-filter bar, Properties `-0` cabinet), CM6 `StateField` block widgets (Live Preview) + `MarkdownPostProcessor` (Reading view) with `IntersectionObserver` + bounded queue + mtime cache + eviction + surgical live refresh + `=` in-place Record Card edit. | Unit tests for body transformer & watcher loop guard; real Obsidian CDP E2E walkthrough on an 88-record track + synthetic 300-record track measuring open time (<50 ms first paint, ≤10 initial hydrations), scroll smoothness, live edit repaint, and light/dark screenshots. |
| **4. Navigation, Discoverability & Docs** | `bob-plugins` + `bob-cli` | Add derived Track Walk Rail (`[n`/`]n`, `[N`/`]N`), clickable track links on Album Schema chips / Records group headers / Record Card chips, optional Album **Tracks** cabinet, Command Mode **Open album track…** picker, `Album Track` glossary strand, ADR, and `docs/` updates (`just docs-check`, `npm run docs:check`). | Navigation E2E (`[n`/`]n`, `[N`/`]N`, `<C-o>` jump history), `bob albums check` clean on real vault after backfill sync. |

---

## 9. Three Product Decisions for Your Sign-Off

Every design choice above has a clear default, and three are pure preference calls worth confirming before writing a plan:

1. **Empty tracks (`count == 0`):** Confirm default **`occupied` only** (60 track files today, auto-pruned when emptied, optional `tracks: all` per album) vs. materializing all 82 choice values upfront? *(Recommended: `occupied` default.)*
2. **Legacy `### Source` sections inside tracks (`eat/` has 90, `podcasts/` has 15):** Render `### Source` **expanded** by default for 100% literal fidelity, or **folded by default** (`▸ Source`) inside track views to keep restaurant/podcast scrolling crisp? *(Recommended: folded by default with one-click expand — never hidden or deleted.)*
3. **Album Card entry point:** Add a dedicated **Tracks cabinet** (`Records → Tracks → Schema → Properties`) in addition to making Schema choice chips clickable track links, or keep the Album Card cabinet stack unchanged and rely on clickable Schema chips + Records group headers? *(Recommended: clickable Schema chips + Records group headers first, plus a compact Tracks cabinet so `-` ladder browsing reaches tracks in two keystrokes.)*
