# Universal Note Snapshots: Archive-First Bundles Across Bob's Note Types

**Task:** `~/bob/bob.md#^all-notes-support-snapshots` · Independent design research (`__gem`) · 2026-12-15.

**Verdict: BUILD — with five deliberate adjustments to the requirements as written.**

The instinct behind `^all-notes-support-snapshots` is strongly validated by Bryan's real vault history: **16 of the 19 non-test vault-note PDFs in `~/bob/ref/notes/` (84%) are NOT prose notes** — they are **Album Tracks (7)**, **Albums (4)**, and **Projects (4)**, collecting 138 Highlights annotations whose exact source bytes were never archived alongside them (though every Nov/Dec edition is hash-verified recoverable from vault Git). However, generalizing the shipped prose snapshot system naively — either by stripping the `is_prose_note` guard or by snapping *every* note type literally — would fail on both architecture and UX: multi-file Albums and Tracks cannot be archived as a single `.md` file, `.bob/prose-snapshots/<stem>/` collides on nested notes and tracks, Track and Record editions currently inherit a whole-album digest bug in `album_projection.rs`, the snapshot write service is wrongly coupled to the `bob-articles` plugin, and snapshotting meta/temporal types (`ref`, `day`/`period`, `bank`, `root`, `mail`) creates noise and infinite-regress footguns.

**Recommended solution in one paragraph.** Promote prose snapshots into a first-class, archive-first **Note Snapshots** subsystem (`bob snapshots`, `.bob/snapshots/`) backed by a **content-addressed blob store** (`blobs/<ab>/<sha256>.md`) and collision-free per-note manifests (`notes/<route>.snap/<version-id>/snapshot.json`). Support all **8 authored and compiled note kinds** — Tier 1 (`prose`, `album`, `track`, `record`, `project`, `area`, all with custom `bob ref create` renderers and Property Cards) plus Tier 2 (`notebook` with its Property Card, and `ordinary` untyped notes via `gs`/CLI without a card) — while explicitly refusing 5 meta/dated/already-archived kinds (`ref`, `day`/`period`, `bank`/`bank_month`, `root`, `mail`). Fix Track and Record digests so they hash only their scoped sources (album frontmatter schema + scoped member records, excluding the album's generated `## Records` body), and make `load_album_edition` render strictly from frozen archive bundles so reading-copy prints and `-s vN` retries never touch live records. Move the Obsidian snapshot cache, multi-tab dirty-buffer flusher, and write runner out of `bob-articles` into a shared `SnapshotService` inside `bob-ledger-tools` fed by one ~75 ms background `bob snapshots list -f json` call, mount the existing `Snapshots` cabinet (`rank: 58`) on all 7 eligible Property Cards whenever history exists, make `gs` the universal Snapshot Sheet door with contextual `-C` (closed tasks) and `-U` (hidden notes) options, and upgrade the Version Sheet with kind-native metrics, a Record-Level Structural Diff for Albums/Tracks, a Task-Aware Diff for Projects/Areas, and a fix for the `status: abandoned` chip bug.

---

## 1. Empirical Vault Evidence: Where Real Snapshot Demand Lives

Before designing anything, I surveyed `~/bob/` (6,048 non-excluded `.md` notes), every file in `~/bob/ref/notes/` (26 files), `~/bob/.bob/prose-snapshots/`, `~/bob/.bob/ref-sources/notes/`, and vault Git history.

### 1.1 Vault Composition & `created:` Coverage

| Note Type | Vault Count | Property Card | Custom `bob ref create` Profile (`NoteKind`) | Has `created:` Frontmatter | Total Size (Largest) |
| --- | ---: | --- | --- | ---: | --- |
| Ordinary / untyped | 2,548 | None | Generic `NOTE` (`Ordinary`) | 24 / 2,548 (0.9%) | — |
| `[[ref]]` | 1,579 | Ref Card | None (`Ordinary`) | 0 / 13 outside `ref/`* | — |
| `[[day]]` / period | 1,315 | Day & Period Card | None (`Ordinary`; live fences omitted) | 200 / 1,315 (15.2%) | — |
| `[[record]]` | 313 | Record Card | **Yes** (`Record` edition) | 207 / 313 (66.1%) | 345.9 KB across 8 albums |
| `[[project]]` | 108 (46 open, 62 closed) | Project Card | **Yes** (`Project` / `TerminalProject`) | 105 / 108 (97.2%) | 457.1 KB (`bob.md` 69.2 KB) |
| `[[track]]` | 72 | Track Card | **Yes** (`Track` edition) | **0 / 72 (0.0%)** | Generated projections |
| `[[mail]]` | 45 | None | None (`Ordinary`) | — | Archived Gmail threads |
| `[[notebook]]` | 38 | Notebook Card | None (`Ordinary`) | 11 / 38 (28.9%) | 156.5 KB (`legacy_eat.md` 19.0 KB) |
| `[[area]]` | 18 | Area Card | **Yes** (`Area`) | 2 / 18 (11.1%) | 89.8 KB (`dev.md` 17.9 KB) |
| `[[album]]` | 8 | Album Card | **Yes** (`Album` edition) | 8 / 8 (100.0%) | 64.4 KB index + 345.9 KB records |
| `[[prose]]` | 2 | Prose Card | **Yes** (`Prose`) | 1 / 2 (50.0%) | 7.5 KB (`sase_blog_contents.md` 7.3 KB) |
| `[[bank_month]]` / `bank.md` | 3 | Bank Card (`bank.md`) | None (`bob-bank` inert placeholder) | 2 / 2 months | Ledgers / setup |
| `root.md` | 1 | Root Card | None (`Ordinary`) | — | Hub |

*\*`ref/` notes carry `created:` from the importer; the 13 `[[ref]]` notes outside `ref/` are legacy `*_ref.md` hubs.*

**Album sizes matter for multi-file archiving.** Across all 8 albums in `~/bob/`:
- Largest: `sase_blog_zettel` — **76 records (218.1 KB)** + `album.md` (28.5 KB), 22 tracks.
- Most records: `eat` — **107 records (65.1 KB)** + `album.md` (11.5 KB), 12 tracks.
- Remaining 6 albums (`adventures`, `subscriptions`, `tv`, `word_of_the_day`, `podcasts`, `movies`): 13–29 records each (3–19 KB).

### 1.2 Real-World Usage in `~/bob/ref/notes/`

Of the 26 files in `~/bob/ref/notes/`, 7 are Dec 14 acceptance/testing runs of `sase_blog_contents_261214` (`__v1`–`__v7`, noted in `sase_blog.md:63`). The **19 real vault-note reading editions** break down as follows:

| Source Note Kind | Editions | Share | Read / Abandoned | Total Highlights | Real Examples |
| --- | ---: | ---: | --- | ---: | --- |
| **Album Track (`[[track]]`)** | **7** | **37%** | 3 read / 4 abandoned | **25** | `sase_blog_zettel/tracks/section/close` (4×), `.../not_ready` (3×) |
| **Album (`[[album]]`)** | **4** | **21%** | 1 read / 3 abandoned | **74** | `sase_blog_zettel` (`261208` alone had **73 highlights**) |
| **Project (`[[project]]`)** | **4** | **21%** | 2 read / 2 abandoned | **39** | `sase_blog` (Oct 16–Nov 16: 0, 1, 17, **21 highlights**) |
| **Prose (`[[prose]]`)** | **3** | **16%** | 3 read / 0 abandoned | **27** | `sase_blog_contents` (Dec 12–13: 16, 9, 2 highlights) |
| **Reference (`[[ref]]`)** | **1** | **5%** | 0 read / 1 abandoned | **0** | `ref/chat/bob_task_agent_delegation` (Dec 14, abandoned immediately) |

**Three immediate takeaways from this data:**
1. **Albums, Tracks, and Projects are the real power users.** 15 of the 18 productive editions (83%) and 138 of the 165 highlights (84%) live on multi-file Album/Track editions and Project notes — all of which currently fall through to the bare `bob ref create` toast with zero archive, zero cabinet history, and zero diffing.
2. **Snapshotting a `ref/` note is a proven footgun.** The lone `[[ref]]` edition (`bob_task_agent_delegation_261214.md`) rendered a 1 KB PDF containing only an embed of its own reading task and an empty `## Highlights` heading, and was abandoned immediately.
3. **Existing Nov/Dec Album, Track, and Project editions are 100% hash-verified recoverable from vault Git.** I verified exact SHA-256 recovery against `~/bob/.git` on all three non-prose families:
   - **Project** `sase_blog_261116` (21 highlights): exact SHA-256 match (`22afa24c...`) at vault commit `dd2d5354a`.
   - **Album** `sase_blog_zettel_261208` (73 highlights): **74/74** member + album exact SHA-256 matches (listed in `.bob/ref-sources/notes/sase_blog_zettel_261208--f621412991ba/source.md`'s `bob-edition.sources[]`!) at vault commit `dbe850522`.
   - **Track** `sase_blog_zettel_section_not_ready_261214` (11 highlights): **76/76** exact SHA-256 matches at vault commit `47a01ff3f`.

---

## 2. Critique of the Plan & Five Justified Requirement Adjustments

The task in `~/bob/bob.md#^all-notes-support-snapshots` has a productive tension between its title (*"Add support for snapshots to ALL bob note types!"*) and its sub-requirement (*"Any note type that supports a custom rendering when the `bob ref create` command targets it (to create. a ref note and PDF) should support snapshots?!"*). Neither reading works unmodified. Here are the **five adjustments** I recommend, called out explicitly:

| What the task asks / implies | Recommended adjustment | Why |
| --- | --- | --- |
| **1. "ALL bob note types" vs. "only custom `bob ref create` renderers"** | Support **8 authored & compiled kinds** (6 custom-rendered: `prose`, `album`, `track`, `record`, `project`, `area`; plus 2 authored generic kinds: `notebook` [with card] and `ordinary` [no card, `gs`/CLI only]). **Explicitly refuse 5 meta/dated/archived kinds** (`ref`, `day`/`period`, `bank`/`bank_month`, `root`, `mail`). | Literal "ALL" adds footguns (`ref`-of-`ref`, empty `bob-bank` placeholders, redundant daily-log snapshots). Literal "custom-rendered only" arbitrarily breaks `gs` on Notebooks (which have a Property Card and authored writing) and Ordinary notes (which `bob ref create` already prints cleanly). |
| **2. Extend Prose Snapshots' single-file `original.md` archive** | Upgrade storage to a **content-addressed blob + manifest bundle store** at `.bob/snapshots/` (`blobs/<ab>/<sha256>.md` + `notes/<route>.snap/<version-id>/snapshot.json`), reading legacy `.bob/prose-snapshots/` seamlessly. | Single-file archiving fails completely for **Albums** (76 record files) and **Tracks** (generated projections whose printed content comes from `album.md` + matching records, never the track `.md` bytes). Stem-keyed folders also collide on nested records/tracks (e.g., `eat/tracks/status/liked` vs `movies/tracks/status/liked`) and mix album notes with album subdirectories (`sase_blog_zettel` is both a note and a folder). |
| **3. Reuse `bob ref create`'s existing `source_digest` as-is** | **Fix a live scoping bug in `album_projection.rs:896`** so Track and Record snapshots hash only their scoped primary sources (Track: album frontmatter schema + track's own members, *excluding* the album's generated `## Records` index body; Record: the record's own bytes, with `album.md` stored as `role: "context"`). | Today, `album_projection.rs:896` sets `source_digest = edition.digest` (all 76 records!) for Track and Record editions alike. Editing an unrelated record in `section/intro` would falsely mark `tracks/section/not_ready` and every other record as "changed." |
| **4. Keep snapshots inside `bob prose` / `bob-articles` and leave `bob-project-tasks` separate** | Promote CLI to top-level Vault noun **`bob snapshots`** (keeping `bob prose snapshot|snapshots|diff` as permanent compatibility aliases per `cli_rules.md`), move the Obsidian `SnapshotService` into **`bob-ledger-tools`**, and route `bob-project-tasks`'s two commands into the same Snapshot Sheet. | `bob-articles` only watches `[[prose]]` notes and piggybacks history on `bob prose format`. Non-prose Property Cards never call `bob prose format` and must work even when `bob-articles` is disabled. Routing `bob-project-tasks` through the Sheet removes today's split UX while keeping `-C` one click away. |
| **5. Reuse Prose's word-count metrics, diff, and chips verbatim** | Add **kind-native metrics** (words for Prose/Notebook/Record/Ordinary; `N <plural>` for Album/Track; `N open · M done` for Project/Area), **contextual reading toggles** (`-C` on Project/Area; `-U` on Album/Track/Record when hidden notes > 0), **structural diffs** (record-level for Album/Track; task-aware with `[fresh::]` folding for Project/Area), and **fix the `status: abandoned` chip bug** (`⊗ abandoned` instead of `○ to read`). | Raw word counts on `bob.md` or `sase_blog_zettel` are noise; word-by-word diffs on task logs drown real changes in `[fresh::]` churn; and 14 of 26 existing `ref/notes/` editions have `status: abandoned`, which `cabinetSnapshotsReferenceInfo()` currently mislabels `○ to read`. |

### Figure 1 — Note-Type Classification & Archive Routing

*Caption: Authored single-file notes freeze one blob, album-family notes freeze a content-addressed bundle of schema plus member records, and meta or already-dated note kinds are refused cleanly.*

```mermaid
---
title: "Which Bob note types freeze, and how?"
accTitle: "Snapshot eligibility and archive shape by note type"
accDescr: "Decision tree routing Bob note types to single-file archive, multi-file bundle archive, or explicit refusal."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
    wrappingWidth: 240
---
flowchart TD
  Q1{{"`**Meta, dated, or<br/>already archived?**`"}}
  Q2{{"`**Depends on an<br/>album schema?**`"}}
  Q3{{"`**Has a Property Card?**`"}}
  REFUSE["`**Refuse with reason**<br/>Ref, Day/Period, Bank,<br/>Root, Mail, excluded dirs`"]
  BUNDLE["`**Bundle archive + card**<br/>Album, Track, Record<br/>(schema + member blobs)`"]
  CARD["`**Single-blob + card**<br/>Prose, Project, Area,<br/>Notebook (cabinet + gs)`"]
  NOCARD["`**Single-blob, no card**<br/>Ordinary untyped note<br/>(gs, palette, and CLI)`"]

  Q1 -->|"Yes"| REFUSE
  Q1 -->|"No"| Q2
  Q2 -->|"Yes"| BUNDLE
  Q2 -->|"No"| Q3
  Q3 -->|"Yes"| CARD
  Q3 -->|"No"| NOCARD

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class Q1,Q2,Q3 decision
  class BUNDLE,CARD,NOCARD outcome
  class REFUSE risk
```

*(Verified under Highlights PDF config with `@mermaid-js/mermaid-cli@12.0.0`: natural SVG 791.58 × 810 px, fit scale 82.5%, PNG visually inspected.)*

---

## 3. Storage, Identity & Archive-First Printing Architecture

### 3.1 Why `.bob/snapshots/` Uses Content-Addressed Blobs + `.snap/` Manifest Directories

```text
.bob/snapshots/
  blobs/
    ae/ae6b5530d1fd481b02c4c2734d68b671dcd1840bae85218eeccf5086f378826d.md
    65/6550d14bd36c50d682e7110ae311deba50d5f683510daaf2aba8dadd09438014.md
  notes/
    sase_blog_contents.snap/
      .write.lock                                   # gitignored (OS flock)
      2026-12-14_1124--c2e5f9a402d0/
        snapshot.json
    sase_blog.snap/
      2026-11-16_1845--22afa24c5870/
        snapshot.json
    sase_blog_zettel.snap/
      2026-12-08_0818--3fcfeb3070c8/
        snapshot.json
    sase_blog_zettel/
      ai_slop.snap/
        2026-12-15_1005--91a4c0e712fb/
          snapshot.json
      tracks/
        section/
          not_ready.snap/
            2026-12-14_0941--5e82bc109a34/
              snapshot.json
```

Four properties make this layout strictly superior to stem-keyed folders or per-version raw file trees:

1. **Zero path collisions across nested notes and album/folder twins.** In Bob, `sase_blog_zettel.md` is an Album note *and* `sase_blog_zettel/` is the directory holding its records and tracks. Naming every note's store leaf `<route>.snap/` guarantees `sase_blog_zettel.snap/` never collides with `sase_blog_zettel/`, and `eat/tracks/status/liked.snap/` never collides with `movies/tracks/status/liked.snap/`.
2. **One unified format for single-file and multi-file notes.** Every version is a single `snapshot.json` referencing immutable blobs under `blobs/<sha256[0..2]>/<sha256>.md`. Single-file notes list 1 file; Records list 2 (`record` + `album` context); Albums and Tracks list `1 + K` files (`album` + member records).
3. **Tiny Git commits and instant multi-file snapshots.** Snapshotting 76-record `sase_blog_zettel` a second time after editing 1 record writes **1 new blob + 1 `snapshot.json`** (2 files committed, ~10 ms) instead of re-writing and `fsync`-ing 77 files. Snapshotting `tracks/section/not_ready` right after its album writes **0 new blobs + 1 `snapshot.json`**! Even 20 snapshots of `sase_blog_zettel` with 5 edits each add ~500 KB total on disk (compare 29 MB already in `.bob/ref-sources/`).
4. **Zero-conflict multi-host Git sync.** Blobs are write-once and content-addressed: two hosts snapshotting the same record produce the exact same blob path and bytes, and `snapshot.json` lives in a unique `<minute>--<hash12>` folder. Required vault dotfile rules (verified by `bob ref doctor`, matching `docs/vault-git-sync.md`):
   - `.gitignore`: `!/.bob/snapshots/**/*.json` (blobs `.md` are already tracked via `!*.md`; `.write.lock` and `*.tmp` are already ignored).
   - `.gitattributes`: `.bob/snapshots/**/*.md -text` (preserves exact CRLF/LF digests across Linux and macOS).

**Backward compatibility with `.bob/prose-snapshots/`.** Readers scan **both** `.bob/snapshots/notes/` (schema v2) and legacy `.bob/prose-snapshots/` (schema v1). Existing `sase_blog_contents` v1–v5 versions keep working immediately with zero migration required on day one, and an optional idempotent `bob snapshots migrate` command can convert them cleanly once all hosts (`athena`, `apollo`, Mac) have upgraded via the daily release train (`decisions:bob-cli-releases-ride-a-daily-train`).

### 3.2 Scoped Digests, Manifest Schema v2 & Rename Continuity

A subtle trap lurks in `album.md`: its frontmatter holds the album's schema (`record:`, choices, labels, descriptions), while its body holds the Bob-generated `## Records` `[!records]` index listing *every* record in the album. Whenever any unrelated record changes, `bob albums sync` rewrites `album.md`'s body. Hashing all of `album.md` into a Track or Record digest would falsely trigger changes whenever an unrelated sibling record is edited.

We solve this cleanly by splitting archived files into **`role: "primary"`** (governs change detection and `digest`) and **`role: "context"`** (archived in `blobs/` so offline/historical PDF rendering is 100% deterministic, without polluting change detection):

| Note Kind | `digest` Algorithm (`primary` inputs) | `context` Blobs Archived | Rename / Continuity Identity |
| --- | --- | --- | --- |
| **Prose, Project, Area, Notebook, Ordinary** | Raw `SHA-256(note_bytes)` (100% compatible with prose v1 & `ref/notes/`) | None (v1)* | 1. Exact `note` path · 2. Unique `note_created` (same kind, copy-safe) |
| **Record** | Raw `SHA-256(record_bytes)` | `album.md` (schema for chips, Key, `dated_notes`) | 1. Exact `note` path · 2. Unique `note_created` in same album |
| **Album** | `bob-album-edition-v1\n` + `album.md` + sorted member records (matches existing `edition_digest`) | None (all inputs are primary) | 1. Exact `note` path · 2. Unique `note_created` |
| **Track** | `bob-track-edition-v1\n` + `album_frontmatter_bytes` + sorted **scoped** track members (direct + subtrack descendants) | Full `album.md` (for `load_album_edition_from_bundle`) | 1. Exact `note` path · 2. `(album, track_field, track_value)` (survives subtrack re-parenting!) |

*\*Single-file notes with one-level `![[block]]` embeds (12 root notes in `~/bob/`, mostly 1-line `^ref`/`^prj` embeds) keep their primary raw SHA-256 unchanged; optional `role: "embed"` context blobs can be added additively later without a schema break.*

**Manifest (`snapshot.json`, schema v2):**

```json
{
  "schema_version": 2,
  "id": "2026-12-14_0941--5e82bc109a34",
  "note": "sase_blog_zettel/tracks/section/not_ready.md",
  "kind": "track",
  "identity": {
    "note_created": null,
    "album": "sase_blog_zettel",
    "track_field": "section",
    "track_value": "not_ready"
  },
  "captured": "2026-12-14T09:41:57-0500",
  "label": "Before cutting AI slop anecdotes",
  "digest": "5e82bc109a34...",
  "legacy_edition_digest": "2aee2aa9fe30...",
  "files": [
    { "route": "sase_blog_zettel", "role": "context", "sha256": "d4ea296c...", "bytes": 28512 },
    { "route": "sase_blog_zettel/sase_is_too_complex", "role": "primary", "sha256": "81c0f2...", "bytes": 3890 }
  ],
  "metrics": {
    "words": 1840,
    "records": { "count": 6, "noun": "zettel", "plural": "zettels" },
    "hidden_notes": 31
  },
  "host": "athena",
  "mode": "reading",
  "recovered": "47a01ff3f..."
}
```

- **Legacy reading-copy join:** For historical Track/Record reading copies in `ref/notes/` whose `code.json` stored the pre-fix full-album `source_note_sha256`, reading-copy matching checks `source_note_sha256 == manifest.digest` OR `source_note_sha256 == manifest.legacy_edition_digest`, linking all 7 existing Track editions cleanly on day one.
- **Publish atomicity (preserved from `prose/snapshots.rs`):** Under `.write.lock`: (1) write any missing blobs to `blobs/<ab>/<sha256>.<pid>.tmp`, `fsync`, verify read-back SHA-256, atomic rename to `blobs/<ab>/<sha256>.md` (idempotent if already exists and hash matches; refuse on mismatch); (2) write `snapshot.json` into `<id>.<pid>.tmp`, `fsync`, read back & verify every blob reference, atomic rename to `<id>/`; (3) emit `{"event":"version_kept","id":"...","ordinal":N}` to stderr immediately so Obsidian shows `vN kept` before Git commit or XeLaTeX even begins; (4) best-effort local Git commit of only the newly added blobs + `snapshot.json` (`snapshots: <stem> vN`).

### 3.3 True Archive-First PDF Printing for Multi-File Bundles

Today, `create_prose_reading_copy` (`src/native/highlights_ref/create.rs:349`) seeds `SourceStore::seed_canonical(&canonical, bytes)` with the single archived file. For multi-file bundles (`album`, `track`, `record`), `load_album_edition` (`note_snapshot/album.rs`) currently discovers members by walking `<album>/` on disk via `RecordCatalog`. If a record is edited, added, or deleted mid-render — or when retrying `-s v3` days later — live disk discovery would violate `decisions:prose-snapshots-are-archive-first`.

**Solution:** Refactor `create_prose_reading_copy` into **`create_snapshot_reading_copy`** accepting a verified `FrozenBundle` (`Vec<(vault_relative_path, Vec<u8>)>` + `RenderOptions { include_closed, show_hidden }`):
- Seed `SourceStore` with every archived file in `manifest.files`.
- Add a pure `load_album_edition_from_bundle` entry point (mirroring the in-memory overlay pattern already established in `src/native/notebooks/snapshot.rs`) that parses the archived `album.md` and archived member bytes directly — **never walking `<album>/` on disk**.
- Generalize the `bob ref create` hook (`create.rs:3842`) from `NoteKind::Prose` to **all 8 eligible vault note kinds**, so terminal `bob ref create sase_blog_zettel` or `bob ref create sase_blog` also archives write-once before rendering and prints from the frozen bundle!

---

## 4. CLI & JSON Contract (`bob snapshots`)

Per `sase/memory/cli_rules.md`: top-level Vault nouns are plural (`albums`, `areas`, `attachments`, `notebooks`, `periods`, `props`, `records`), a bare group defaults to its flag-only read-only member (`list`), every public long flag has a short alias, options stay sorted alphabetically, and old commands become permanent hidden/compatibility aliases with byte-identical behavior.

| Command | Effect | Exit Codes |
| --- | --- | --- |
| `bob snapshots` / `bob snapshots list [NOTE]` | Read-only. Lists every note with snapshot or reading-copy history (or one note's versions), with `live.changed` and kind-native metric deltas. Never reads `blobs/*.md`. | `0` ok · `2` error |
| `bob snapshots create NOTE` | Preview by default; `-w, --write` archives first, then prints a reading copy unless `-m, --markdown-only`. Options: `-a, --again`, `-b, --bob-dir`, `-C, --closed` (Project/Area), `-e, --expect SHA256`, `-f, --format human\|json`, `-l, --label TEXT`, `-m, --markdown-only`, `-P, --parent NOTE`, `-s, --snapshot VERSION`, `-U, --show-hidden` (Album/Track/Record), `-w, --write`. | `0` ok · `1` kept, reading failed/busy · `2` refused, nothing kept |
| `bob snapshots print NOTE VERSION` | Prints verified archived bytes to stdout. For multi-file bundles, prints a clean compiled Markdown edition by default, or one member's raw bytes with `-F, --file ROUTE`. | `0` ok · `2` missing/damaged |
| `bob snapshots diff NOTE [FROM] [TO]` | Structural diff (`latest → live` by default; `-s, --stdin` for single-file live buffer). Returns kind-appropriate diff (`sections`, `records`, or `tasks` + `properties`). | `0` ok · `2` unavailable/error |
| `bob snapshots recover NOTE` | Walks vault Git to recover exact SHA-256 matches for `text not kept` reading copies (single-file AND multi-file Albums/Tracks via `bob-edition.sources[]`). Preview by default; `-w` writes. | `0` ok · `2` error |
| `bob snapshots migrate` | Optional one-time idempotent migration from `.bob/prose-snapshots/` (v1) to `.bob/snapshots/` (v2). Preview by default; `-w` writes. | `0` ok · `2` error |

**Permanent compatibility aliases:** `bob prose snapshot`, `bob prose snapshots`, and `bob prose diff` delegate directly into `src/native/snapshots/` and preserve their exact existing JSON shapes and exit codes (`prose_snapshots_v1`, `prose_snapshot_write_v1`, `prose_diff_v1`). `bob ref doctor` generalizes its `prose-snapshots` check into `snapshots` (verifying both `.bob/snapshots/` and legacy `.bob/prose-snapshots/`, missing blobs, digest mismatches, unattached stores, leftover `.tmp` dirs, and Git rules).

**Capabilities & Performance:**
- `bob snapshots list -f json` advertises `capabilities: ["snapshots_v1", "snapshots_diff_v1"]`.
- **Measured baseline on `~/bob/` (6,048 notes, 1,566 refs):** `bob prose snapshots -f json` runs in **76 ms** wall time (37 ms to scan all 1,566 `ref/` headers). Because `bob snapshots list` reads only `snapshot.json` manifests (never `blobs/*.md`) and computes `live.changed` only for notes that *actually have* history (5 notes today, ~20–50 notes after a year of heavy use), vault-wide listing stays under **~100 ms** as a single background call.

---

## 5. Plugin Architecture & UX Design (Intuitive, Reliable, Beautiful)

### 5.1 Architecture: One Shared `SnapshotService` in `bob-ledger-tools`

Right now, snapshot state is fragmented across three plugins: `bob-articles` (`036-prose-snapshot-service.js`, coupled to `bob prose format`), `bob-ledger-tools` (cabinet + sheet UI gated on `species === "prose"`), and `bob-project-tasks` (blind `bob ref create` commands).

Moving snapshot orchestration into **`bob-ledger-tools`** mirrors its proven `AlbumReportService` (`241l-plugin-album-data.js`) and `RefLibraryReportService` (`241ak-plugin-ref-library-report.js`) architecture:

```text
Obsidian (bob-ledger-tools)                      bob-cli                     Vault (.bob/snapshots/)
───────────────────────────                      ───────                     ─────────────────────
[gs / cabinet + / palette / bob-project-tasks]
         │
         ▼
  SnapshotSheetModal ──preview/submit──▶ SnapshotService ──create -w──▶ Freeze (lock + scoped digest)
                                           │  • flushes dirty tabs        │  • write-once blobs/*.md
                                           │    (single file OR all       │  • atomic snapshot.json
                                           │     open album records!)     │  • stderr: version_kept
                                           │  • 1 serialized flight/note  ▼
                                           │  • background list cache   Optional Reading Copy
                                           │    (bob snapshots list     (PDF from seeded archive
                                           │     -f json, ~75 ms)        bytes -> ref/notes/)
                                           ▼
                                  SnapshotsCabinetProvider (rank 58)
                                  Mounts on ALL 7 Property Cards when
                                  history exists · ZERO paint spawns
```

**Key reliability guarantees:**
1. **Multi-tab dirty-buffer flush for Albums & Tracks.** On a single-file note, `SnapshotService` saves the open view and sends `-e <sha256>`. On an **Album** or **Track**, Bryan often has open editor tabs for one or more member records (`sase_blog_zettel/ai_slop.md`, etc.). Before running `bob snapshots create` on an Album or Track, `SnapshotService` finds **every open Markdown view whose path is `<album>.md` or under `<album>/`** and flushes `await view.save()` on each dirty tab before `bob` reads disk — guaranteeing an unsaved zettel edit is never silently missed!
2. **Zero spawns on card paint (`decisions:cabinets-absorb-catalogs-at-render-time`).** Every Property Card already calls `propertyCardCabinetsAssemble` (`240r-plugin-property-card-foot-adapter.js:380`, `242kc-plugin-record-sheet-foot.js:249`). `cabinetSnapshotsApplies(plugin, context)` simply switches from `context.species !== "prose"` to the 7 supported card species (`prose`, `album`, `track`, `record`, `project`, `area`, `notebook`) and reads synchronously from `SnapshotService`'s in-memory cache.
3. **Smart cache revalidation.** `SnapshotService` refreshes `bob snapshots list -f json` lazily after startup, immediately after a snapshot write (`onKept` + completion), and (debounced) when Obsidian's `metadataCache` sees a change to a `ref/` note carrying `source_note:` or to a file belonging to a note that already has snapshots. The 6,000+ notes with no snapshots trigger zero work.
4. **Zero-breakage keymap & plugin compatibility:**
   - Keep command ID `bob-ledger-tools:open-prose-snapshot` so `~/bob/obsidian_vimrc.md` (`nnoremap gs :bob_prose_snapshot<CR>`) keeps working with zero vimrc edits; update its display title to **"Snapshot this note"**.
   - Keep `bob-project-tasks`'s two palette commands routing into `bob-ledger-tools.openSnapshotSheet({ path, includeClosed })`, unifying the experience across every entry point.
   - Gate the generalized path on `snapshots_v1`, falling back to `bob-articles` prose-only behavior on an older `bob` build.

### 5.2 Snapshot Creation Sheet (`gs`) — Clean, Adaptive, Uncluttered

Every supported note opens the exact same calm, fixed-layout sheet (zero layout jump when preview arrives, `Esc`/`q`/`Ctrl+[` close per `decisions:q-and-ctrl-bracket-mirror-esc`, focus on `Label`, `⏎` = Snapshot + reading task, `⇧⏎` = Markdown only). A quiet right-aligned species badge wears the card's own accent hue, and the `Options` row appears **only** when the note kind has a meaningful reading-copy flag:

**Album (`sase_blog_zettel`):**
```text
📸 Snapshot · SASE Blog Zettel                                     ALBUM
────────────────────────────────────────────────────────────────────────
Label    Optional. What is this version?
v5       76 zettels · 3 more than v4, 7d ago (4 edited)
Task     goes to  sase_blog_v1_draft                              change
Options  ☐ Show 34 hidden notes (-U)
────────────────────────────────────────────────────────────────────────
[ Snapshot + reading task   ⏎ ]   Keeps album + 76 zettels, prints a
                                  PDF, and adds a task to read it.
[ Markdown only            ⇧⏎ ]   Keeps album + 76 zettels. No PDF, no task.
```

**Project (`sase_blog`):**
```text
📸 Snapshot · SASE Blog                                          PROJECT
────────────────────────────────────────────────────────────────────────
Label    Optional. What is this version?
v5       12 open · 10 done · +2 open since v4, 29d ago
Task     goes to  sase_blog                                       change
Options  ☐ Include closed tasks (-C)
────────────────────────────────────────────────────────────────────────
[ Snapshot + reading task   ⏎ ]   Keeps this note, prints a PDF,
                                  and adds a task to read it.
[ Markdown only            ⇧⏎ ]   Keeps this note. No PDF, no task.
```

- **Unchanged text + toggled option:** If the note's primary digest matches `v4` and `v4` already has an open-only PDF, checking `Include closed tasks (-C)` (or `Show hidden notes (-U)`) updates the primary CTA to **`Print v4 with closed tasks`** (`Create reading task for v4 (-C)`) while keeping `Markdown only` disabled (`Nothing new to keep`).
- **Prose, Notebook, Ordinary:** No `Options` row — visually identical to today's Prose Snapshot Sheet, plus the subtle species badge.
- **Excluded kinds (`gs` pressed on `ref`, `day`/`period`, `bank`, `root`, `mail`):** Does not open a broken modal; shows a concise, helpful one-line Notice (e.g., *"Reference notes are already reading copies — snapshot the source note instead."* / *"Daily notes are already dated records."*).

### 5.3 Snapshots Cabinet Across All 7 Property Cards

In `240wa-plugin-cabinet-model.js`, `snapshots` is **already registered at `rank: 58`**. Remarkably, that single global rank places Snapshots cleanly in the `--` ladder on **every** eligible card species without displacing a single existing rung-1 default:

| Card Species | Mounted Stack Order (top → bottom) | Rung `1` (first `--` step) | `Snapshots` Rung |
| --- | --- | --- | --- |
| **Prose** | `[Prose] → Snapshots → Outline → Properties` | `Outline` (unchanged) | `2` |
| **Track** | `Tracks → Snapshots → Outline → Properties` | `Outline` (unchanged) | `2` |
| **Record** | `Snapshots → Links → Properties` | `Links` (unchanged) | `2` (or `1` if no Links) |
| **Album** | `Snapshots → Schema → Properties` | `Schema` (unchanged) | `2` |
| **Area / Project** | `Areas → Projects → Notebooks → Albums → Prose → Snapshots → Properties` | `Snapshots` (only on snapshotted notes) | `1` |
| **Notebook** | `Snapshots → Properties` | `Snapshots` | `1` |

*Notes with no snapshot or reading-copy history never mount the Snapshots cabinet — zero visual clutter on untouched cards.*

**Kind-native closed headers & rows (with the `abandoned` chip fix):**
- **Album (`sase_blog_zettel`):**
  ```text
  ▾ 📸 Snapshots                                     v4 · 7d ago · +3 zettels
     v4   Dec 8 · 08:18   before section split     73 zettels    +5   ✓ 73 notes
     v3   Dec 6 · 07:45                            68 zettels    +2   ⊗ abandoned
     v2   Dec 5 · 17:35                            66 zettels    +4   ⊗ 1 note
     v1   Dec 3 · 20:29                            62 zettels         ⊗ abandoned
     ＋ Snapshot
  ```
- **Track (`sase_blog_zettel/tracks/section/not_ready`):** `v3 · 1d ago · +1 zettel`
- **Project (`sase_blog`):** `v4 · 29d ago · +2 open` (row measure: `12 open · 10 done`)
- **Prose / Record / Notebook:** `v4 · 5h ago · +12 words` (row measure: `1,435 words`)
- **Bug fix in `cabinetSnapshotsReferenceInfo()` (`241to-plugin-cabinet-snapshots-model.js:167`):** Recognize `status: abandoned` / `canceled` / `cancelled` as `⊗ abandoned` (or `⊗ N notes` when `highlights_count > 0`, as on `sase_blog_zettel_section_close_261209__v3` with 9 highlights!). Also, when a version has multiple `readings[]`, prefer the newest non-abandoned reading copy over abandoned ones, and show any additional copies in the Version Sheet header.

### 5.4 Version Viewer & Structural Diff Sheet

Clicking any kept row opens the read-only Version Sheet (`Tab` cycles `Full text`/`Edition` → `Changes since` → `Changes in`, `[` / `]` step Older/Newer, `y` copies Markdown, `Esc`/`q`/`Ctrl+[` closes):

1. **Album & Track — `Edition` + Record-Level Structural Diff:**
   - **`Edition` view:** Renders a clean compiled chapter of the frozen bundle (header summary + jumpable list of archived records; for albums with >25 records, collapsible group/record cards so 107-record `eat` stays instantaneous). `y` copies the compiled Markdown.
   - **`Changes since` / `Changes in`:** Driven by O(N) blob-hash comparison in `bob snapshots diff`:
     - Summary bar: `+3 added · −1 removed · ~4 edited · 68 unchanged` (on Tracks: `+1 joined · −2 left · ~3 edited`).
     - **Schema changes** block when `album.md` frontmatter changed (choices added/reordered/renamed/described).
     - **Added / Removed** record titles, and **Edited** record cards showing frontmatter field diffs (`status: 🌱 Seed → 📌 Placed`) above inline word-level body diffs.
     - Quiet folded footer: `Unchanged: 68 zettels`.
2. **Project & Area — `Full text` + Task-Aware Section Diff:**
   - Non-task sections (`## Notes`, `## Design`, prose sections) reuse `prose/diff.rs`'s exact section-aligned word diff (bold+underline inserts, strikethrough deletes, accessible in grayscale).
   - Under `## Tasks`, tasks are matched by `^block-id` (then normalized task text) into **Added**, **Completed / Canceled**, **Archived / Removed**, **Lane-changed**, and **Edited** blocks — folding pure `[fresh:: YYYY-MM-DD]`-only refreshes into a single muted line (`14 tasks refreshed only`) so real roadmap changes stand out cleanly.
3. **Record — `Full text` + Property & Body Diff:**
   - `Full text` renders a compact frontmatter property table (the archived schema fields) above the Markdown body.
   - `Changes since` / `Changes in` renders a compact **Properties** diff block above the body section diff.
4. **Prose, Notebook, Ordinary:** Existing section-aligned word diff (skipping prose-numbering normalization on non-prose notes).

### 5.5 Where `=` Species Editors Fit

- Keep `gs` as the universal primary key across all 8 supported kinds (matching `gb` for Beats and `gB` for Align).
- Keep the existing `Snapshot` action row in the **Prose** `=` editor, and optionally add the same action row at the bottom of the **Area** and **Project** settings-list `=` editors (where it matches the list-modal layout cleanly).
- **Do NOT cram a `Snapshot` row into the Album Schema Card (`=` on Album and Track) or the Record Sheet (`=` on Record).** On a Track, `=` explicitly edits the *album's schema*, not the track page; adding a page-snapshot button inside a schema editor would blur ownership (`decisions:card-editors-cover-authored-type-fields`). `gs` and the Snapshots cabinet `＋ Snapshot` button cover Album, Track, and Record cleanly.

---

## 6. Alternatives Considered & Rejected

| Rejected Alternative | Why It Loses to the Recommended Design |
| --- | --- |
| **A. Keep single-file `original.md` under `.bob/prose-snapshots/<stem>/`** | Breaks completely on Albums and Tracks (loses all member records; prints stale/mutated live records on retry), collides on nested notes with shared stems (`liked.md`), and misnames non-prose archives as `prose-snapshots`. |
| **B. Copy all member `.md` files raw inside each version folder (no `blobs/`)** | Snapshotting a 76-record album twice after 1 edit writes, `fsync`s, and Git-commits 77 redundant files every time, bloating vault sync logs and working trees. Content-addressed `blobs/<ab>/<sha256>.md` reduces that to 2 files with identical write-once simplicity. |
| **C. Reuse `.bob/ref-sources/<ref_type>/<stem>--<hash12>/source.md` as the snapshot store** | Already rejected by `decisions:prose-snapshots-are-archive-first`: `ref-sources/source.md` holds *projected pandoc input* (escaped LaTeX/Markdown with `bob-snapshot: true` and stripped chrome), not verbatim authored bytes — it cannot be diffed against the live note or printed cleanly under future renderers, and Markdown-only snapshots have no `ref-sources` entry. |
| **D. Nest the CLI under `bob ref snapshot`** | Violates `decisions:prose-snapshots-are-archive-first`: a snapshot is an archive-first version that may never produce a PDF, reference note, or reading task. `bob snapshots` is a clean peer Vault noun beside `bob albums`, `bob records`, `bob prose`, and `bob ref`. |
| **E. Support literally all 16+ Bob note types (including Ref, Day/Period, Bank, Root, Mail)** | Adds useless clutter and footguns (empirically proven by `bob_task_agent_delegation_261214`, a `ref`-of-`ref` abandoned at 0 highlights; `bob-bank` and stats strips don't print in `bob ref create`; daily/period/mail notes are already dated/immutable records). |
| **F. Keep the snapshot service inside `bob-articles` (Bob Prose)** | `bob-articles` is prose-only and couples history to `bob prose format`. Non-prose Property Cards live in `bob-ledger-tools` and must work even when `bob-articles` is disabled. |

---

## 7. Governing Decisions, Risks & Phased Implementation Plan

### 7.1 Governing Decisions & Memory Follow-Ups

This design complies with every accepted record from `roster:decisions`:
- Extends **`decisions:prose-snapshots-are-archive-first`** (archive-first write-once bytes under `.bob/`, optional reading copies printed from archived bytes, zero bytes written into live notes) and **`decisions:reference-sources-are-preserved-write-once`**.
- Honors **`decisions:album-tracks-are-stored-projections`** and **`decisions:album-subtracks-nest-by-choice-parent`** (Track snapshots freeze schema + recursive member records directly, never stale generated track bytes).
- Honors **`decisions:cabinets-absorb-catalogs-at-render-time`** (derived Snapshots cabinet at fixed global `rank: 58`, passive paint, zero spawns) and **`decisions:card-editors-cover-authored-type-fields`** (zero fake frontmatter keys; clean `=` boundary).
- Honors **`decisions:reference-parent-is-projected-eagerly`**, **`decisions:references-are-ingested-at-birth`**, **`decisions:reference-ids-follow-file-stems`**, **`decisions:reference-renames-keep-identity`**, **`decisions:open-pdf-writes-are-coordinated`**, **`decisions:q-and-ctrl-bracket-mirror-esc`**, **`decisions:tree-notes-walk-sibling-rings`**, and **`decisions:bob-cli-releases-ride-a-daily-train`**.

**Memory work for the eventual plan (via `/sase_memory_write`):** Add a new decision record (`decisions:note-snapshots-are-archive-first-bundles`, superseding/generalizing `decisions:prose-snapshots-are-archive-first` without editing it in place), generalize `glossary:prose-snapshot` → `glossary:note-snapshot` (keeping `prose snapshot` as an alias), and update `glossary:cabinet` to list the 7 card species that mount Snapshots.

### 7.2 Key Risks & Mitigations

1. **Multi-host rolling deploy skew:** Older hosts still run `bob prose snapshot` (writing `.bob/prose-snapshots/`) while newer hosts write `.bob/snapshots/`. *Mitigation:* New `bob` reads both stores seamlessly; plugins gate generalized UX on `snapshots_v1` and fall back cleanly on older `bob`; vault `.gitignore` and `.gitattributes` add the two new lines first.
2. **Stale album edition printing from live disk:** Forgetting one disk read inside `load_album_edition` would silently read mutated records during `-s vN` retries. *Mitigation:* `load_album_edition_from_bundle` accepts an in-memory map and is verified by a unit test that deletes/mutates live vault records before retrying `-s v1` and asserts byte-identical projected Markdown.
3. **Large album render lag in Obsidian's Version Sheet:** Rendering 107 records (`eat`) at once via `MarkdownRenderer.render` could hitch the modal. *Mitigation:* Render group/record headers immediately and expand/render Markdown bodies lazily when a bundle has >25 records.
4. **Dirty sibling record tabs during Album/Track snapshot:** *Mitigation:* `SnapshotService` flushes all open Markdown views under `<album>/` + `<album>.md` before invoking `bob snapshots create`.

### 7.3 Phased Implementation Roadmap

1. **Phase 1 — `bob-cli` Core Store & Scoped Digests (`src/native/snapshots/`):**
   - Implement `.bob/snapshots/` (content-addressed `blobs/`, `<route>.snap/<id>/snapshot.json` v2) + dual-reader for legacy `.bob/prose-snapshots/`.
   - Fix scoped digests for Track (album frontmatter + track members) and Record (record bytes + `album.md` context), keeping `legacy_edition_digest` join compatibility.
   - Add `load_album_edition_from_bundle` and generalize `create_prose_reading_copy` → `create_snapshot_reading_copy` (supporting `-C` and `-U`).
   - Ship `bob snapshots` (`list`, `create`, `print`, `recover`, `migrate`), wire `bob prose snapshot|snapshots` aliases, extend `bob ref create`'s archive-first hook to all 8 eligible kinds, and update `bob ref doctor`.
2. **Phase 2 — `bob-cli` Polymorphic Structural Diff (`bob snapshots diff`):**
   - Extract `prose/diff.rs`'s section/word differ into `snapshots/diff.rs`.
   - Add Record-Level Structural Diff for Album & Track (hash-pruned O(N) comparison + schema/field/body diffs), Property + Body Diff for Record, and Task-Aware Diff with `[fresh::]` folding for Project & Area.
3. **Phase 3 — `bob-plugins` Shared `SnapshotService` & Universal Sheet (`bob-ledger-tools` + `bob-project-tasks`):**
   - Build `SnapshotService` in `bob-ledger-tools` (background `bob snapshots list -f json` cache, multi-tab dirty flush for Albums/Tracks, serialized per-note write queue, `snapshots_v1` gate).
   - Generalize `SnapshotSheetModal` (species badge, contextual `-C` / `-U` option row, kind-native preview metrics, clean refusal notices on excluded kinds).
   - Generalize `gs` (`open-prose-snapshot` → "Snapshot this note"), update `bob-command-mode`, and route `bob-project-tasks`'s two commands into the sheet.
4. **Phase 4 — Universal Snapshots Cabinet & Upgraded Version Sheet (`bob-ledger-tools`):**
   - Enable the `Snapshots` cabinet (`rank: 58`) on all 7 Property Cards (`prose`, `album`, `track`, `record`, `project`, `area`, `notebook`).
   - Fix the `status: abandoned` chip (`⊗ abandoned` / `⊗ N notes`) and multi-reading prioritization.
   - Upgrade the Version Sheet for multi-file `Edition` browsing, Record-Level Diff, Task-Aware Diff, and Record Property Diff; add light/dark/narrow/forced-colors E2E verification.
5. **Phase 5 — Live Vault Rollout, Git Recovery & Memory:**
   - Add the two `.gitignore` / `.gitattributes` lines to `~/bob/`, verify multi-host currency (`athena`, `apollo`, Mac).
   - Offer one-time `bob snapshots recover` on `sase_blog` (Project), `sase_blog_zettel` (Album), and `sase_blog_zettel/tracks/section/{close,not_ready}` (Tracks) so Bryan's 138 historical highlights gain their exact archived source bundles on day one!
   - Land memory decision + glossary updates via `/sase_memory_write`.
