# Snapshots for every note bob prints: keep what you read, and treat an album as one thing

**Task:** `~/bob/bob.md#^all-notes-support-snapshots` ("Add support for snapshots to ALL
bob note types!", which depends on the closed `^prose-note-snapshots`) · researcher
`cld` (one of five in the swarm) · 2026-12-15.

**Verdict: BUILD, but generalize the mechanism rather than the note types.** The
prose-snapshot design that shipped on Dec 13–14 (archive first, print from the kept
bytes, derived Snapshots cabinet) is the right core. It is also already mostly
type-agnostic. Making it work for "all note types" does not take one implementation per
type. It takes one idea the prose version never needed: **a version keeps every file the
print reads, not just the note.** For an album that means the album note plus every
record, because bob already hashes the whole album when it prints the album, a track, or
a single record. So one album version backs any number of album, track, and record
reading copies.

**Recommended solution in one paragraph.** Widen the prose engine into one snapshot
engine for every vault note that `bob ref create` can print, under one store
(`.bob/snapshots/`). A **version** is the exact bytes of the note's *source set*: the
note and its one-level note embeds, or, for anything in the album family, the album note
and all of its records. It is published write-once and identified by the same digest
that `ref create` already writes on every reading copy. Every vault-note print keeps its
version first, whichever door started it. Tracks and records are *prints of an album
version*, not separate histories. Add a `bob snapshots` group (`keep`, `list`, `show`,
`diff`, `recover`, `check`), leaving `bob prose snapshot|snapshots|diff` exactly as they
are. Make `gs` work on any printable note. Give every property card a Snapshots cabinet
that mounts once history exists, and put it **at the top of the stack**, so no existing
`-N` key or `--` target ever moves. Add a "Printed from v6" strip to the Ref Card so a
reading copy links back to its version. Then backfill the history from vault git: I
rebuilt 13 of 15 past album and track print states and the project print exactly. That
means the `sase_blog_zettel` album gets a real history on the first day.

---

## 1. What the task asks, and what already exists

The task line is short. Its one sub-bullet is the real scope hint:

> Any note type that supports a custom rendering when the `bob ref create` command
> targets it (to create a ref note and PDF) should support snapshots?!

The cancelled `^equals-key-group` task also proposed `=s` as the door. It was cancelled
because `gs` (Snapshot sheet) and `gb` (Beats sheet) already exist.

### 1.1 What shipped for prose (the base to generalize)

From `docs/prose.md` "Snapshots", `src/native/prose/snapshots.rs`, `snapshot_write.rs`,
and `decisions:prose-snapshots-are-archive-first`:

- `bob prose snapshot NOTE [-w]` reads the note **once**. It keeps the exact bytes
  write-once under `.bob/prose-snapshots/<stem>/<YYYY-MM-DD_HHMM--sha12>/` as
  `original.md` + `snapshot.json`, reads them back to verify, and makes one vault Git
  commit. It then prints a Highlights reading copy **from the kept bytes**
  (`create_prose_reading_copy` seeds the renderer's `SourceStore` with them through
  `seed_canonical`). `-m` keeps the text only.
- History is derived on every read and never stored. Reading copies join kept versions
  by the `source_note_sha256` that `ref create` records in each reference's `code.json`.
  `vN` is a display position, and identity across renames follows the `created:` stamp.
- `bob ref create` on a prose note also archives first (best effort: it warns and
  continues).
- Plugins: the Snapshot sheet (`gs`, the Prose `=` row, and the cabinet's `＋`), the
  Snapshots cabinet (newest first, word count and delta, reading chips), and a read-only
  version sheet with Full / Changes since / Changes in. The sheet currently refuses
  anything that isn't prose (`proseSnapshotSheetIsProse`). The vimrc comment says
  "gs opens the Snapshot sheet on a prose note."

### 1.2 What `bob ref create` can print today

`note_snapshot/classify.rs` sorts every vault-note target into one of these kinds:
`Ordinary`, `Prose`, `Area`, `Project`, `TerminalProject`, `Album`, `Track`, `Record`.
Every kind except `Ordinary` gets a custom rendering: a masthead, task lanes, catalogs,
or album, track, and record editions. `Ordinary` covers everything else (notebooks, ref
notes, daily and period notes, zk notes) through the generic Obsidian projection. So
the sub-bullet's set is "prose, area, project, album, track, record". The literal
"ALL" adds the ordinary notes.

### 1.3 What Bryan actually prints (vault evidence, `~/bob/ref/notes/`)

26 reading copies of vault notes carry `source_note:`:

| Printed note | Kind | Copies | Abandoned | Same-text reprints |
| --- | --- | ---: | ---: | --- |
| `sase_blog_contents` | prose | 10 | 7 | 7 copies of one text in 70 s (Dec 14, 11:25) |
| `sase_blog_zettel/tracks/section/close` | track | 4 | 2 | `__v2` and `__v3` share one digest, 20 min apart |
| `sase_blog_zettel/tracks/section/not_ready` | track | 3 | 2 | — |
| `sase_blog_zettel` | album | 4 | 3 | — |
| `sase_blog` | project | 4 | 2 | — |
| `ref/chat/bob_task_agent_delegation` | ordinary (ref note) | 1 | 1 | — |

That makes **16 of the 26 prints non-prose**, and 11 of those come from the album family
in 12 days of blog drafting (Dec 3–14). The waste looks like the waste the prose feature
was built to stop. Copies get printed, superseded within hours, and abandoned, and twice
the same text was printed again because nothing showed it was already printed.

### 1.4 Three measurements that shape the design

**(a) Track and record prints hash the whole album.** `album.rs::edition_digest` hashes
`bob-album-edition-v1` plus `(route, sha256)` for the album note and every member
record. `album_projection.rs` uses that same `edition.digest` as the
`source_note_sha256` for album, track, *and* record editions. The track reading copies
confirm it: their digests equal the whole-album digest at print time (below). So a
track print is a view of one album state. It is not a separate document.

**(b) Old album prints can be rebuilt exactly from vault git.** I recomputed the album
edition digest from `git show` trees (a throwaway script outside the vault), compared it
with each reading copy's recorded `source_note_sha256`, and found:

| Source stores tested | Matched at the commit just before ingest | Matched with a wider Dec 2–6 walk | Not found |
| --- | ---: | ---: | ---: |
| 15 album + track (11 album-family reading copies; 261203 and 261206 were overwritten in place) | 11 | +2 | 2 |
| 1 project (`sase_blog_261116`, plain file digest) | 1 | — | 0 |

The two misses: one probably came from an uncommitted working-tree state, and the other
records a value equal to its projected-source hash, which suggests an older digest
scheme. Exact digest matching recovers almost everything and guesses nothing.

**(c) Keeping a 76-record album costs little.** On athena, reading all 76 files (218 KiB)
twice and hashing them took about 3 ms. Writing them to a staging directory with an
fsync per file, reading them back, and renaming took 0.36–0.41 s. That is fine for a
deliberate gesture, and one `syncfs`/batched flush can shrink it further. A version
adds about 218 KiB to the working tree. Git stores unchanged records once (blobs are
content-addressed), so history grows only by the records that changed.

Other inventory: 24 areas, 115 projects, 14 albums, 319 records, 40 notebooks, 9 prose
notes, and 1,581 ref notes. 14 of the 115 project notes contain `![[…]]` embeds (mostly
images). No area, prose, notebook, or album note does.

---

## 2. Is this a good idea?

**Yes for the album family and for printed projects. It's neutral-to-cheap for
everything else, as long as it falls out of one engine.** The reason is the same one
behind the prose feature. A reading copy freezes text into a PDF that Bryan then
annotates in Highlights, and the authored source is lost to everything except git. The
projected `source.md` in `.bob/ref-sources/` is the pandoc input, which loses record
boundaries, fields, hidden notes, and walk lines. That gets worse for albums, where the
text spans 76 files.

| Kind | Value | Why |
| --- | --- | --- |
| Prose | shipped | — |
| Album / track / record | **High** | 11 prints in 12 days; annotations are written against beats that keep changing; "what changed in the beats since I proofread Close?" is the question Bryan asks before each re-print |
| Project / area | **Medium** | Printed as dated status reports (4× `sase_blog`). A kept version turns "what moved since the last review?" into a diff. bob rewrites these notes daily, so almost every keep is a new version |
| Notebook, ordinary, ref, daily, period | **Low** | No demand evidence (one abandoned ref-note print). Free if the engine is generic. Don't build per-kind features for them |
| `bank.md`, `root.md`, bank months | ~none | They are printable, so the rule covers them, but nothing special should be built |

Would I take a different approach than the task implies? Partly. The task frames this as
*per-type* support ("ALL note types"). I'd frame it as **one rule: every reading copy of
a vault note is printed from a kept version**. Note types then only decide two
presentation details: the unit a version is measured in (words, records, tasks, notes)
and how it is diffed.

---

## 3. Critique: eight traps in the obvious implementation

1. **"ALL note types" taken literally means N implementations.** Writing per-type
   snapshot code (prose, then albums, then projects …) multiplies the store, lock,
   history, and UI code. The renderer already has the seam: one `SourceStore` per
   projection, a `SourceLoader` trait, and `seed_canonical`. One engine over a *source
   set* covers every kind.
2. **Per-record snapshots would be wrong.** Snapshotting each record (or the stored
   track page) as its own subject can't reproduce an album or track print or its digest.
   A track page is also a bob-owned projection, so keeping it records bob's output
   rather than Bryan's writing (`decisions:album-tracks-are-stored-projections`; the
   track edition already "never reads stale generated page bytes"). **The album is the
   unit.**
3. **Keying "already printed" on the version alone breaks for albums.** Prose had one
   print target per version. An album version can have an album copy, a Close-track copy,
   and a record copy. If "exists" is keyed on the version only, then printing Close
   after the album at the same version would wrongly say "already made". The dedupe key
   must be (version, print target, print options).
4. **"Snapshot" already means a PDF in `ref create`.** `docs/highlights-create.md` says
   "Vault notes become projected reading snapshots" and the dry run prints "earlier
   snapshot <stem> is still unread". Once "Snapshot" means a kept version for every
   note, the PDF has to be called the **reading copy** everywhere users see it.
   Otherwise `gs` "takes a snapshot" while `ref create` "makes a snapshot", and they
   mean different things.
5. **The shipped cabinet rank would renumber the busiest cards.** Snapshots has global
   rank 58 (`240wa-plugin-cabinet-model.js`), between Tracks (55) and Outline (60).
   Cabinets are numbered bottom-up from Properties, so on an **Area or Project card**
   (Areas 10 … Prose 45) Snapshots would land lowest. It would become `-1`, shift every
   existing `-N`, and become the cabinet `--` opens. On a **Track card** it would push
   Tracks from `-2` to `-3`. The same flaw already exists on the Prose card, where the
   Prose cabinet's number changes depending on whether any history exists.
6. **bob writes area and project notes every day, so text diffs mislead.** Freshness
   stamps and schedule logs make nearly every keep a new version, which is acceptable.
   The trap is that closed tasks get archived to `done/`, so a plain diff shows
   completed work as *deleted*. Version 1 should show a clearly labelled text diff and
   save task-aware diffs for later.
7. **Two doors and two histories.** Prose already avoided this by making
   `bob ref create` keep the version first too. Generalized, that has to hold for every
   vault-note print. Otherwise the history has holes exactly where Bryan prints through the
   CLI. No plugin door exists for non-prose prints, so all 16 of them were made that way.
8. **`.bob/prose-snapshots/` names the wrong thing.** Albums and projects stored there
   would confuse agents and people. That calls for one store with a short, safe
   migration (§5.3).

---

## 4. Adjusted requirements (every change from the task, called out)

| Task as written | Adjustment | Why |
| --- | --- | --- |
| "ALL bob note types" | **Changed to "every vault note `bob ref create` can print"**: one rule shared with `ref create` (same exclusions: dot-dirs, `_conflicts/`, `lib/`, `xlib/`, `lit_review/`) | Avoids N per-type features while still covering "all"; nothing new to maintain |
| Sub-bullet: types with custom rendering | **Kept as the first-class set**: prose, album family, project and area get their own measure and diff. Notebook and ordinary notes use generic words + section diff | Matches where the evidence is |
| (implicit) one snapshot per note | **Changed: album, track, and record share one album history**; tracks and records are print *targets* | bob already hashes the whole album for all three (§1.4a) |
| (implicit) keep the note file | **Changed: keep the source set**, meaning the note plus one-level note embeds, or the album plus records. Images are recorded by digest, not copied | A print must be provably made from what was kept |
| — (added) | **Every vault-note `bob ref create` keeps a version first** (like prose) | One history whatever the door; closes trap 7 |
| — (added) | **Vocabulary:** *snapshot* = kept version; *reading copy* = the PDF + ref note + task. Retire "note snapshot" from user-facing text | Trap 4 |
| — (added) | **Snapshots cabinet sits at the top of every stack** (moves prose's too) | Trap 5: presence never renumbers anything |
| — (added) | **Ref Card "Printed from" strip** linking a reading copy to its version and "Changes since" | Closes the proofreading loop in the other direction |
| — (added) | **Backfill from vault git** for the album family and projects | Proven exact for 14 of 16 tested states (§1.4b) |
| `=s` keymap (from the cancelled task) | **Not adopted; `gs` becomes universal** | `gs` exists and is in the vimrc; `=` belongs to species editors |
| — (unchanged from prose) | No restore, no pruning, no autosnapshots, no taskless references, mobile still read-only | Same reasons as `decisions:prose-snapshots-are-archive-first` |

---

## 5. The recommended design

### 5.1 The model: subject, version, reading copy

```mermaid
---
title: "What does one album snapshot keep, and what prints from it?"
accTitle: "Album snapshot model"
accDescr: "An album snapshot keeps the album note and every record note once, under one composite digest; album, track, and record reading copies are all printed from that one version."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TB
  subgraph KEEP["Kept once, write-once"]
    direction TB
    ALB["`**sase_blog_zettel.md**<br/>the album note`"]
    REC["`**76 record notes**<br/>every album member`"]
    VER["`**Version v6**<br/>one composite digest`"]
    ALB -->|"hashed into"| VER
    REC -->|"hashed into"| VER
  end
  subgraph PRINTS["Reading copies printed from v6 (zero or more)"]
    direction LR
    P1["`**Album copy**<br/>the whole edition`"]
    P2["`**Track copy**<br/>Section › Close`"]
    P3["`**Record copy**<br/>one beat`"]
  end
  VER ==>|"prints"| P1
  VER -->|"prints"| P2
  VER -->|"prints"| P3
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class ALB,REC,VER focus
  class P1,P2,P3 outcome
  style KEEP fill:none,stroke:#3B78C2
  style PRINTS fill:none,stroke:#2E7D4F
```

*Album, track, and record prints all come from one album version, because bob already
hashes the whole album for each of them. So the album keeps one history, and tracks and
records are print targets inside it.* (Rendered with `@mermaid-js/mermaid-cli@12.0.0`
under the PDF config: 638.8 × 668 px, fit 100%.)

- **Subject:** the note that owns a history. For the album family the subject is the
  album, whether `gs` is pressed on the album, a track, or a record. For everything else
  it is the note itself.
- **Version:** the exact bytes of the subject's source set, with one digest. A one-file
  set uses the file's plain SHA-256, exactly as today, so every existing prose version
  and reading-copy join stays valid. An album set uses the existing
  `bob-album-edition-v1` composite. A note with note embeds uses a new
  `bob-note-bundle-v1` composite, and `ref create` records that same value for new
  prints.
- **Reading copy:** an ordinary Highlights reference printed from one version, joined by
  `(source_note_sha256, source_note)`. The second key says which target was printed
  (album, a track path, a record path).

| Gesture on … | Subject (history) | Source set kept | Print target |
| --- | --- | --- | --- |
| prose note | the note | note + one-level note embeds | the note |
| project / area | the note | note + one-level note embeds | the note (task lanes as printed today) |
| album | the album | album note + every member record | album edition |
| track page | its **album** | album note + every member record | that track |
| record | its **album** | album note + every member record | that record |
| notebook / any other note | the note | note + one-level note embeds | the note |
| `-M/--plain` print | the printed file | that file only | the file as written |

Images and other attachments are **not copied**. Their digests are recorded in the
manifest, and a later reprint warns if one changed or disappeared. Link-label lookups
(the titles of linked notes) resolve live. They are not content, and keeping them would
pull half the vault into every project version.

### 5.2 One keep, exact for many files

```mermaid
---
title: "How does one keep stay exact for a many-file note?"
accTitle: "Generalized archive-first keep flow"
accDescr: "bob reads the note's source set twice until digests agree, reuses an unchanged version or publishes a new write-once one, prints from the kept bytes, and files the reading copy only when the print's digest equals the version's."
config:
  flowchart:
    rankSpacing: 10
    nodeSpacing: 22
    wrappingWidth: 220
---
flowchart TD
  STABLE{{"`**Source set read twice:<br/>digests agree?**`"}}
  BUSY["`**Refuse**<br/>nothing kept`"]
  SAME{{"`**Same as latest?**`"}}
  REUSE["`**Reuse that version**<br/>no new files`"]
  PUB["`**Publish new version**<br/>write-once, read back`"]
  PRINT["`**Print from kept bytes**<br/>never the live files`"]
  MATCH{{"`**Print digest matches?**`"}}
  FILE["`**File reading copy**<br/>ref note + task`"]
  HOLD["`**Version stays kept**<br/>Retry offered`"]
  STABLE ==>|"yes"| SAME
  STABLE -.->|"no, after retries"| BUSY
  SAME -->|"no"| PUB
  SAME -->|"yes"| REUSE
  PUB --> PRINT
  REUSE -.->|"if asked to print"| PRINT
  PRINT --> MATCH
  MATCH -->|"yes"| FILE
  MATCH -.->|"no"| HOLD
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class PUB,PRINT,REUSE,FILE focus
  class STABLE,SAME,MATCH decision
  class BUSY,HOLD risk
```

*Proposed flow. A version is published only after two identical reads of the whole
source set. A reading copy is filed only when the print provably came from that version,
and a failed print never loses the kept text.* (Rendered with
`@mermaid-js/mermaid-cli@12.0.0` under the PDF config: 533.5 × 1096 px, fit 81.5%.)

The three engine changes this needs, all in bob-cli:

1. **Source-set capture.** The projection already reads every content source through one
   `SourceStore`. Tag each load as *content* (subject, transclusion, album member) or
   *lookup* (link labels and fragment indexes), and expose the content set with
   per-file digests. The album edition already builds this list (`AlbumEdition.sources`).
2. **Bundle-backed rendering.** Printing from a version seeds *every* kept file, and it
   also has to fix album membership. The album loader enumerates members from the live
   folder, so a record added between keep and print would slip in. A
   `KeptUniverse`-backed loader answers "which records exist" from the manifest.
3. **Post-render digest check.** After projection, recompute the digest from the sources
   the renderer actually used, and file the reading copy only if it equals the version
   digest. This is cheap because `edition_digest` already exists, and it turns "printed
   from the kept text" from a promise into an invariant.

Reliability contract (the plan should turn each row into a test):

| Situation | Required outcome |
| --- | --- |
| A record or note changes during the read | Two-read digest disagreement → retry; after N tries refuse `text-moving`; nothing kept |
| `bob albums sync` rewrites walk lines mid-keep | The keep takes the shared vault lock bob's album writers take, or else the two-read rule catches it |
| A record is added after keep, before print | The kept-universe loader prints exactly the kept members; the digest check proves it |
| Print fails or digest mismatches | Version stays kept; typed failure; Retry prints the same version (`-s vN`) |
| Same version + same target + same options already printed | `exists` (or `queued` / `elsewhere`); a new copy only with explicit `--again` |
| Same version, different target (album printed, Close not yet) | Not a duplicate: prints Close and attaches it to the same version |
| Unchanged text | No new version; the sheet names the existing one |
| Note renamed / album folder renamed | History follows the `created:` stamp, as prose does; the manifest's paths are historical facts and are never rewritten |
| A kept file is missing or damaged on this host | Version shows `damaged`; never repaired from live files; never printed |
| An attachment changed since keep | Reprint warns and names it; the kept version stays valid |

### 5.3 Store layout and manifest

```text
.bob/snapshots/<subject-stem>/<YYYY-MM-DD_HHMM--sha12>/
    snapshot.json                     manifest (schema 2)
    files/<vault-relative path>       exact bytes, one per source-set file
.bob/prose-snapshots/…                legacy schema-1 versions: read forever,
                                      never written again, then moved by a one-shot
                                      migration once every host runs the reader
```

```json
{
  "schema_version": 2,
  "id": "2026-12-15_0912--4c1d9e0b7a21",
  "subject": { "kind": "album", "note": "sase_blog_zettel.md", "note_created": "2026-11-30T…" },
  "captured": "2026-12-15T09:12:44-0500",
  "label": "before the Close rewrite",
  "host": "athena",
  "mode": "reading",
  "sha256": "4c1d9e0b7a21…",
  "digest_scheme": "bob-album-edition-v1",
  "measure": { "unit": "records", "count": 76 },
  "files": [
    { "path": "sase_blog_zettel.md", "sha256": "…", "role": "subject" },
    { "path": "sase_blog_zettel/memory_budget.md", "sha256": "…", "role": "member" }
  ],
  "attachments": [{ "path": "img/20261209_101500.png", "sha256": "…" }]
}
```

Why self-contained version folders rather than a shared content-addressed blob store:
they reuse the proven publish path (stage in `.tmp`, flush, read back, rename). Each
version can be checked on its own, and `cat` works on every file. Git already
deduplicates identical records across versions in history. The working-tree cost is
about 218 KiB per album version. **Reopen trigger:** switch the `files/` trees to a blob
layer if `.bob/snapshots/` passes about 50 MB on any host. The manifest already lists
per-file digests, so that migration is mechanical.

Vault Git rules (generalizing the two prose lines): `!/.bob/snapshots/**/*.json` in
`.gitignore` and `.bob/snapshots/**/*.md -text` in `.gitattributes`. Kept Markdown is
already tracked by the vault's `!*.md` rule. Because `.bob` is a dot-folder, Obsidian
never indexes the 76 copied records. That keeps them out of search, backlinks, Quick
Switcher, and `alwaysUpdateLinks` rewrites. That protection is the main reason the
prose decision rejected a visible folder, and it matters 76 times more for albums.

### 5.4 Measures: the one line that makes each kind readable

bob computes the measure when it keeps a version, stores it in the manifest, and works
out deltas between neighbouring versions when it reads them. The plugin renders
`{count} {unit}` plus a delta and never interprets the kind.

| Kind | Unit | Delta shown | Example row |
| --- | --- | --- | --- |
| prose | words | ± words (today's) | `v7 · Dec 15 · 1,435 words · −12` |
| album family | records | new · edited · removed, from the per-file digest sets (no parsing) | `v6 · Dec 14 · 76 records · 2 new · 5 edited` |
| project / area | open tasks | ± open tasks | `v5 · Nov 16 · 23 open tasks · 4 fewer` |
| notebook | notes | ± notes | `v2 · Dec 1 · 41 notes · 3 new` |
| anything else | words | ± words | `v1 · Dec 14 · 3,210 words` |

### 5.5 CLI surface (exact spellings settle at plan time under `cli_rules.md`)

A new top-level group, **`bob snapshots`**. Its noun rule: "Commands over a note's kept
versions and their reading copies." The bare group defaults to the read-only `list`, and
members are alphabetical:

```text
bob snapshots [list] [NOTE]        Notes with history, or one note's versions and copies
bob snapshots check                Damaged, orphaned, or half-published versions
bob snapshots diff NOTE [FROM] [TO]  Changes between versions or against the live note
bob snapshots keep NOTE [-w]       Keep the source set and print a reading copy
bob snapshots recover NOTE [-w]    Rebuild old reading copies' text from vault git
bob snapshots show NOTE VERSION    Verified kept bytes (-F/--file for one album member)
```

`keep` mirrors `bob prose snapshot`'s options and semantics: preview by default, `-w`
writes, `-m/--markdown-only`, `-l/--label`, `-P/--parent`, `-s/--snapshot VERSION`
retry, `-a/--again`, `-e/--expect`, `-f/--format`. NOTE may be a track or record path.
The subject becomes the album and the print target becomes that page. Examples:

```bash
bob snapshots keep sase_blog_zettel/tracks/section/close        # preview: keep album, print Close
bob snapshots keep sase_blog_zettel/tracks/section/close -w
bob snapshots keep sase_blog -m -w                               # keep the project, no PDF
bob snapshots diff sase_blog_zettel v6                           # records changed since v6
bob snapshots recover sase_blog_zettel -w                        # backfill Dec 3–14 prints
```

`bob prose snapshot|snapshots|diff` **stay exactly as they are**: visible, prose-scoped,
and with the same `prose.*` JSON contracts. They become thin callers of the shared
engine. That honours "never hard-rename" and the byte-identical-alias rule, which an
alias couldn't satisfy because the prose verbs refuse non-prose notes. Their help gets
one line pointing at `bob snapshots` for every other note.

JSON: `snapshot.keep` v1 (a superset of ProseSnapshot v1 that adds `subject`,
`measure`, `print.target`, and `files_count`) and `snapshot.list` v1 (subjects →
versions → readings, each reading carrying its target). Capability flags are
`snapshots_v1`, `snapshot_write_v1`, and `snapshot_diff_v1`. Everything is additive: no
`!` is needed and no version or changelog edits are made
(`decisions:bob-cli-releases-ride-a-daily-train`).

### 5.6 The UI (the beauty budget)

**Doors.** `gs` works on any printable note. The existing command id
`open-prose-snapshot` stays, so no vimrc edit is needed, and its display name becomes
"Snapshot this note". Other doors: the Command palette, a Command Mode entry, every
Snapshots cabinet's `＋ Snapshot`, and the existing Prose `=` row. No `=` rows on other
species editors: those editors hold authored fields
(`decisions:card-editors-cover-authored-type-fields`), and since every print now keeps a
version, history appears on its own the first time a note is printed.

(Counts, dates, and labels in the mockups below are illustrative.)

**The Snapshot sheet**, generalized. It shows bob's preview, so bob decides and the
plugin never guesses. Two new rows, **Keeps** and **Prints**, make the album-as-unit
model visible at the moment it matters:

```text
╭───────────────────────────────────────────────────────────────╮
│ ◧ SNAPSHOT · TRACK                                            │
│ Close  ·  sase_blog_zettel › Section                          │
│                                                               │
│ Keeps    the whole album · 76 records                         │
│ Version  v7 · 2 new · 5 edited since v6, 3h ago               │
│ Prints   Close · 9 records                                    │
│ Task     goes to  sase_blog_v1_draft                [change]  │
│ Label    [ before the Close rewrite                        ]  │
│                                                               │
│  ↵   Snapshot + reading task                                  │
│      Keeps the album, prints Close, adds a task to read it.   │
│  ⇧↵  Markdown only                                            │
│      Keeps the album. No PDF, no task.                        │
│                                                               │
│  ◔ v6's Close copy is still unread.                           │
╰───────────────────────────────────────────────────────────────╯
```

If the album is unchanged and the Close track hasn't been printed from that version
yet, it reads `Version  Unchanged since v7, 20m ago` and `↵ Create reading task for v7 ·
Close`. If Close has been printed, it reads `↵ Print v7 · Close again`, with the copy
row reading `already made · ○ to read`. Those two cases are exactly what would have
caught the `__v2`/`__v3` and 7× reprints. Projects show `Keeps sase_blog.md` and
`Prints the project · 23 open tasks`. Toasts stay as they are: `v7 kept`, then
`v7 · Close ready to read`, or `v7 kept · reading copy failed [Retry]`.

**The Snapshots cabinet on every card**, mounted only when history exists. It stands in
for no callout and hides nothing (`decisions:cabinets-absorb-catalogs-at-render-time`).
It sits **at the top of the stack**, by giving `snapshots` a rank above Areas. Its
presence then never renumbers another cabinet, and `--` never opens it by default. It
is also the first cabinet the eye meets below the card body, which helps people find
it.

```text
▾ Snapshots · v7 · 3h ago · 4 records edited since          ＋ Snapshot    -3
  v7  Dec 15  before the Close rewrite  76 records  2 new · 5 edited
        [Album ○ to read]  [Close ✓ 4 notes]
  v6  Dec 14                            75 records  3 edited
        [Not ready ✓ 6 notes]
  v5  Dec 12                            75 records  1 new · 2 edited
        [Not ready ⊗ dropped]
  Show 8 older
```

Each version row can carry several reading chips, one per print target, each labelled
with what was printed. A track or record card shows the same album history *filtered to
the versions that printed it* and links to the full album history. That keeps "have I
already printed Close?" answerable from the Close page itself.

**The version sheet** keeps Full / Changes since / Changes in. For an album, **Changes
since** is the main view and is record-aware:

```text
v6 → now · sase_blog_zettel · 75 → 76 records
  ＋ 1 new        Close › The factory floor
  ✎ 4 edited     Intro › Why now   status: to_write → placed · +41 −12 words
                 …
  ⇄ 1 moved      Memory budget   Intro → Close
  = 70 unchanged
```

Each record expands into the existing prose word diff. Full shows the kept records
grouped as in the kept album declaration, with Copy per record. For projects and areas,
version 1 shows the prose-section text diff labelled **"text changes"** and says that
archived tasks show up as removed (trap 6).

**The Ref Card "Printed from" strip** is new and opens the loop from the other side. It
shows on any reading copy that has `source_note`:

```text
PRINTED FROM  v6 of Why I built SASE · Dec 13 · 2 newer versions · +312 words live
              [Changes since ↵]  [Open note]
```

While working through Highlights comments, one key answers "has this passage changed
since I annotated it?" That is the question every proofread pass actually asks.

### 5.7 Backfill: history on day one

`bob snapshots recover NOTE -w` generalizes `bob prose snapshot -r`. For each reading
copy marked `text not kept`, it walks vault Git commits before the copy's `created`
minute, rebuilds the subject's source set at each commit (for albums: the album note
plus every member whose frontmatter makes it a record of that album), and recomputes
the digest. It archives only on an **exact** match, stamped with the copy's own time and
the commit. My throwaway version of this matched 13 of 15 album-family stores and the
one project store (§1.4b). The album card would open with about a dozen versions and
their reading chips on the first day.

---

## 6. Alternatives considered and rejected

- **Git commits or tags as the version (manifest-only, no copied bytes).** Zero storage,
  and the recovery experiment shows git holds the bytes today. Rejected because it ties
  durability to vault history that tools rewrite (vault-sync merges, `_conflicts`, any
  future squash during the `bob_git` migration). Every reader would need git plumbing,
  and the prose decision already chose kept bytes as the product. It stays as the
  *recovery* source, not the store.
- **A visible `snapshots/` folder.** Rejected again, and more strongly. 76 record copies
  per version would flood search, backlinks, and Quick Switcher, and `alwaysUpdateLinks`
  would rewrite record links inside old copies.
- **Per-record or per-track subjects.** Can't reproduce an album or track print or its
  digest, and splits one album state across many histories (trap 2).
- **Treating `.bob/ref-sources/…/source.md` as the snapshot.** It is projected pandoc
  input: it loses fields, hidden notes, walk lines, and record boundaries, and it can't
  be diffed per record.
- **Extending `bob prose snapshot` to accept any note.** It breaks the `prose` noun's
  membership rule (`cli_rules.md`) and its frozen `not-prose` refusal.
- **Separate snapshot features per type.** This is trap 1: N stores, locks, histories,
  and sheets for one idea.
- **Autosnapshots** (on save, nightly, or at weekly review). Git is the autosave. A
  version should be a choice or a print. Revisit only for an explicit "weekly review
  keeps its projects" feature.

---

## 7. Governing decisions and the memory and doc work a plan must carry

Roster read for this report (`sase memory read roster:decisions`). Strands read in full:
`prose-snapshots-are-archive-first`, `reference-sources-are-preserved-write-once`,
`cabinets-absorb-catalogs-at-render-time`, `card-editors-cover-authored-type-fields`,
`album-tracks-are-stored-projections`, and `prose-albums-bind-one-authored-note`. Also
binding: `prose-notes-are-owned-prose` (nothing is written into the subject),
`references-are-ingested-at-birth`, `reference-ids-follow-file-stems` (reading-copy
stems unchanged), `reference-parent-is-projected-eagerly` (no taskless references),
`open-pdf-writes-are-coordinated`, `code-copy-reads-render-time-catalog` (same lesson:
never re-parse projections), `q-and-ctrl-bracket-mirror-esc` (both sheets),
`tree-notes-walk-sibling-rings` (`.bob` stays out of the rings),
`task-lines-carry-birth-and-close-minutes` (reading-task `created_at`, already handled
by create), `bob-cli-releases-ride-a-daily-train`, and
`decision-rules-are-read-at-planning-time`.

Memory and docs changes. Each goes through `/sase_memory_write` at plan time, and
decision records are immutable, so these are new records:

- **New decision:** "Every Printed Note Keeps Its Source Set First; An Album Is One
  Snapshot". It partly supersedes `prose-snapshots-are-archive-first`, widening its
  scope.
- **New decision:** "Snapshots Sits On Top Of Every Cabinet Stack". It changes the
  shipped prose order once, so that it is stable from then on.
- **Glossary:** widen *Prose Snapshot* into **Snapshot** (aliases: prose snapshot,
  version, kept version) and add **Reading Copy**. Update *Cabinet* (the Snapshots
  placement) and *Ref Card* (the Printed-from strip).
- **Docs:** a new `docs/snapshots.md`; `highlights-create.md` swaps "note snapshot" for
  "reading copy"; `prose.md` "Snapshots" points to the new doc; `vault-git-sync.md`
  rules; and the plugin cabinet and Ref Card reference pages.

---

## 8. Phasing

1. **Engine, CLI-first** (bob-cli; valuable on its own). Source-set capture, the
   kept-universe loader, and the post-render digest check. The `.bob/snapshots` store
   with a reader that unions the legacy prose root. Manifest schema 2 with measures.
   `bob snapshots keep|list|show|check`. Keep-first for **every** vault-note
   `ref create`. Dedupe keyed on (version, target, options). Prose commands rebased on
   the engine with byte-identical contracts.
2. **Diff and recover** (parallel after 1). `bob snapshots diff` (prose engine for
   single files, record-level album diff, labelled text diff for the rest) and
   `bob snapshots recover`. Then run recover on `sase_blog_zettel` and `sase_blog`.
3. **Plugins** (after 1's JSON). A shared snapshots service in bob-ledger-tools (a
   background `bob snapshots list -f json`, cached and refreshed after writes, on focus,
   and on `ref/` reading-copy events, never spawned from a paint). The generalized
   Snapshot sheet, universal `gs`, the cabinet on every card at the top rank, the
   album-aware version sheet, the Ref Card strip, and the Command Mode entry. Then
   `bob plugins sync`.
4. **Migration and memory.** One-shot `git mv` of `.bob/prose-snapshots/` into
   `.bob/snapshots/` (a `scripts/migrations` script) once every host runs the
   union reader. The two decision records, the glossary, and the docs vocabulary pass.

Live acceptance should use the real blog workflow: keep and print Close from its track
page, confirm the album card shows one new version with a Close chip, edit one beat,
confirm "1 edited since v7" on the card and in the sheet, press `gs` again on Close, and
confirm the duplicate guard. Also print one project from the terminal and confirm it
appears in that project's cabinet.

---

## 9. Open questions, each with a recommended default

1. **Album as the unit for tracks and records?** **Default: yes.** It is forced by how
   bob already hashes editions.
2. **Eligibility** = "anything `ref create` can print"? **Default: yes**, with no
   per-kind work beyond the measure table.
3. **Move Snapshots to the top on the Prose card too** (its key changes once, from `-2`
   to `-3`/`-4`)? **Default: yes.** It is the only placement where the number never
   depends on whether history exists.
4. **CLI verb:** `keep` (matches "v7 kept") versus `create` (matches `ref create`)?
   **Default: `keep`.** A keep of unchanged text creates nothing, so `keep` describes
   the idempotent behaviour honestly.
5. **Store migration** from `.bob/prose-snapshots/`? **Default: yes**, but only after the
   union reader has shipped to every host.
6. **Task-aware project diffs** (closed vs archived vs deleted)? **Default: defer.**
   Ship the labelled text diff first.
7. **Pair a bound post with its album** in one gesture (keep `sase_blog_contents` and
   `sase_blog_zettel` together with one label)? **Default: defer.** It is attractive for
   the blog, but both `gs` doors already exist.
8. **Content-addressed blob layer?** **Default: no**, until `.bob/snapshots/` passes
   about 50 MB.
9. **Investigate the 7 identical Dec 14 prose copies?** **Default: yes, as part of phase
   1's dedupe tests.** Whatever caused them (a loop, a test, repeated `-a`), the new key
   (version, target, options) must make them impossible without an explicit `--again`.

---

## 10. Recommendation

Build it as **one engine and one rule, not N per-type features**:

- **The rule:** every reading copy of a vault note is printed from a kept version, and a
  version keeps the exact bytes of everything the print reads. That means the note and
  its note embeds, or, for albums, tracks, and records, the whole album.
- **The engine:** widen the shipped prose snapshot engine. Add source-set capture, a
  kept-universe loader, a post-render digest check, and dedupe keyed on (version,
  target, options). Put it all under one `.bob/snapshots/` store, and make every
  vault-note `bob ref create` keep first.
- **The surface:** a `bob snapshots` group, with `bob prose …` unchanged; a universal
  `gs` and a generalized Snapshot sheet with Keeps and Prints rows; a Snapshots cabinet
  at the top of every card once history exists; per-kind measures (words, records, open
  tasks, notes); a record-aware album diff; and a Ref Card "Printed from" strip.
- **Day one:** recover the blog's album, track, and project history from vault git (13
  of 15 and 1 of 1 states matched exactly in this research). The feature then opens on a
  real history instead of an empty cabinet.

That honours the task's "ALL" without the cost of per-type features, treats albums the
way bob already does, and adds the one link the prose version lacks: from what Bryan
annotated back to what he wrote, for every note he prints.
