# Universal note snapshots: one archive-first engine for every note Bob prints

> **Research query:** What is the best way to implement the `^all-notes-support-snapshots` task from `~/bob/bob.md` so the feature is intuitive, reliable, and beautiful? Critique the plan (is it a good idea, would a different approach be better, which requirement adjustments are justified, called out clearly) and end with a recommended solution.

![Infographic for universal note snapshots: keep the exact source before printing a reading copy; 84% of real reading copies (16 of 19) were not prose; one album keeps one history, keeping the album note and all 76 records while printing the 9-record Close track; and gs, Enter, and Shift+Enter work across eight note types](universal_note_snapshots_infographic.png)

## Bottom line

**Verdict: BUILD.** All five researchers independently said **build**, and all five
independently rejected the literal reading of "ALL note types." The consolidated
verdict is: **build one snapshot engine for every vault note `bob ref create` can
print, [refuse the meta/dated kinds with teaching messages](#requirement-adjustments),
and [treat the album family as one snapshot subject](#the-snapshot-model).** The
[prose snapshot product that shipped Dec 13–14](#what-exists-today) (archive-first
write-once bytes, reading copies printed from kept bytes, derived Snapshots cabinet,
`gs`) is the right core; the work is to generalize its *mechanism*, not to clone it
per type.

The demand evidence is unambiguous and was measured independently three times
(`cld`, `grk`, `gem`): of the 26 vault-note reading copies in `~/bob/ref/notes/`, 7 are
Dec 14 acceptance-test runs of one prose note (`sase_blog_contents_261214__v1`–`__v7`,
noted in `sase_blog.md` — this also resolves `cld`'s "investigate the 7 identical
copies" question). Of the **19 real editions, 16 (84%) are not prose**: 7 album tracks,
4 albums, 4 projects, 1 abandoned ref-note print. They carry ~138 Highlights
annotations whose exact source bytes were never archived. The 73-comment
`sase_blog_zettel_261208` album edition is the loudest single argument in the vault
that albums deserve the product prose already has. Twice the same text was reprinted
because nothing showed it was already printed — exactly the waste the prose feature was
built to stop.

## Is this a good idea and would we take a different approach

**Yes, with one reframe.** The task frames this as per-type support ("ALL note
types"). Every report converged on reframing it as [**one rule**](#recommended-design): *every reading copy of
a vault note is printed from a kept version, and a version keeps the exact bytes of
everything the print reads.* Note kinds then decide only presentation details — the
unit a version is measured in (words, records, open tasks, notes) and how it diffs —
not separate implementations. The sub-bullet's "custom rendering" test is the right
instinct but is neither necessary (notebooks and ordinary notes version cleanly through
the generic projection) nor sufficient (daily notes also print but are already dated
records).

## What exists today

Each item below was verified.

- **Prose snapshots** (`decisions:prose-snapshots-are-archive-first`,
  `docs/prose.md`, `src/native/prose/{snapshots,snapshot_write}.rs`):
  `bob prose snapshot NOTE -w` keeps exact bytes write-once under
  `.bob/prose-snapshots/<stem>/<minute--sha12>/` (`original.md` + `snapshot.json`),
  verifies by read-back, commits, then prints the Highlights reading copy **from the
  kept bytes** (`create_prose_reading_copy` seeds `SourceStore::seed_canonical`).
  `-m` keeps text only. History is derived at read time; readings join versions via
  the `source_note_sha256` each reference's `code.json` records; `vN` is display-only;
  renames follow the `created:` stamp. `bob ref create` on a prose note archives first
  (warn-and-continue). The live store holds five versions of one note (112 K).
- **Printing** (`note_snapshot/classify.rs`): `NoteKind` = `Ordinary`, `Prose`, `Area`,
  `Project`, `TerminalProject`, `Album`, `Track`, `Record`. Everything except
  `Ordinary` has a dedicated edition (mastheads, task lanes, catalogs, album/track/
  record cards). Notebooks, dailies, `root.md`, `bank.md`, and ref notes classify as
  `Ordinary` and print the generic `NOTE` projection.
- **Digest scoping (confirmed twice):** `album_projection.rs:896` sets
  `source_digest = edition.digest.clone()` — the whole-album composite
  (`bob-album-edition-v1` over the album note + every sorted member) — for album,
  track, **and** record editions alike. `cdx` confirmed it empirically with real PDF
  runs: three different targets (album, track, nested track) reported the same source
  SHA, which changed when an *unrelated* record was edited. A track print is therefore
  a view of one album state, not a separate document — but a naive "changed since"
  chip keyed on that digest would lie on track and record cards.
- **Plugins:** the Snapshot sheet (`gs`, command id `open-prose-snapshot`), Snapshots
  cabinet, and version sheet exist in bob-ledger-tools but are gated
  `species === "prose"`; the snapshot write service lives in `bob-articles`, coupled to
  `bob prose format`. `bob-project-tasks` ships two blind `ref create` commands.
- **Cabinet numbering (conflict resolved by code read):** in
  `240wa-plugin-cabinet-model.js`, `snapshots` is registered at rank 58 (between
  Tracks 55 and Outline 60), and `propertyCardCabinetNumbering` assigns
  `number = count − index` over the rank-ascending order — i.e. **cabinets are numbered
  bottom-up from Properties**. So `cld` is right and `gem`'s "no displacement" claim is
  wrong: at rank 58 the Snapshots cabinet would become `-1` on Area/Project cards the
  moment history exists, renumbering every other cabinet and stealing the default `--`
  target. The fix is a rank above Areas (top of the stack), where its presence can
  never renumber anything (one deliberate, one-time change to the shipped Prose card).
- **Recovery is real:** `cld` rebuilt 13 of 15 past album/track print states and the
  project print exactly from vault Git by recomputing edition digests from `git show`
  trees; `gem` independently hash-verified 74/74 and 76/76 member matches and found
  that `.bob/ref-sources/.../source.md` already records per-member SHA-256s in
  `bob-edition.sources[]`. `cdx`'s caution (a composite digest alone cannot prove
  declaration bytes) is answered by those per-member hash lists: recovery archives only
  exact, per-file matches and guesses nothing.
- **Costs are small:** keeping the largest album (76 records, 218 KiB) costs
  ~0.4 s with per-file fsync and ~218 KiB per version; `bob prose snapshots -f json`
  over the whole vault runs in ~76 ms. Git deduplicates unchanged record blobs in
  history.

[The cabinet-shortcuts diagram](#figure-cabinet-shortcuts) sets two project-card stacks side by side, showing why rank 58 would hand Snapshots the first shortcut while a place above Areas would preserve existing keys.

<div id="figure-cabinet-shortcuts">

```mermaid
---
title: "Where should Snapshots sit on a project card?"
accTitle: "Project cabinet shortcuts with snapshot history"
accDescr: "Cabinet numbering starts above Properties and works upward. At rank 58, Snapshots would take the first shortcut. The proposed top position preserves existing keys."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 22
    wrappingWidth: 230
---
flowchart TB
  subgraph TOP["Proposed top placement"]
    direction TB
    UPPER["`**Snapshots**<br/>Above Areas`"]
    STABLE["`**Existing cabinets**<br/>Keep -1 and --`"]
    FLOOR["`**Properties**<br/>Bottom of stack`"]
    UPPER ~~~ STABLE ~~~ FLOOR
  end
  subgraph RANK["If mounted at rank 58"]
    direction TB
    OLD["`**Existing cabinets**<br/>Numbered keys shift`"]
    LOWER["`**Snapshots**<br/>Takes -1 and --`"]
    BASE["`**Properties**<br/>Bottom of stack`"]
    OLD ~~~ LOWER ~~~ BASE
  end
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class OLD,LOWER risk
  class UPPER,STABLE outcome
  class BASE,FLOOR muted
  class UPPER,STABLE,FLOOR proposed
  style RANK fill:none,stroke:#C0392B
  style TOP fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_Bob numbers cabinets upward from Properties, so placing Snapshots at the top would preserve `-1` and the default `--` target on project cards._

</div>

## Requirement adjustments

The table lists every change from the task as written.

| Task as written | Adjustment | Why |
| --- | --- | --- |
| "ALL bob note types" | **Eligible = every vault note `ref create` can print, minus meta/dated kinds.** In: prose, album, track, record, project (incl. terminal), area, notebook, ordinary untyped notes. Refused with teaching notices: `ref`, daily/period, `bank`/bank months, `root.md`, `mail`, excluded dirs (dot-dirs, `_conflicts/`, `lib/`, `xlib/`, `lit_review/`). | One engine makes notebook/ordinary nearly free; the lone `ref`-note print was a proven footgun (a 1 KB PDF of its own reading task, abandoned at once); dailies are already dated records; `bob-bank` fences don't print. |
| Sub-bullet: types with custom rendering | Kept as the *first-class* set (own measures and diffs); notebook/ordinary ride the generic projection with word measures. | Matches where all the demand evidence is. |
| (implied) one snapshot per note file | **An album is one subject.** A `gs` on the album, a track page, or a record keeps the album note + every member record under the existing `bob-album-edition-v1` composite digest; album, track, and record reading copies are *print targets* of that one version. | bob already hashes the whole album for all three routes (verified at `album_projection.rs:896` and empirically); per-record or per-track histories could not reproduce a print or its digest, and the stored track page is bob's output, not Bryan's writing (`decisions:album-tracks-are-stored-projections`). |
| (implied) keep the note file | **Keep the source set**: the note (plus one-level note embeds recorded by digest), or the whole album bundle. Images/attachments are recorded by digest, not copied. | A print must be provably made from what was kept; a retry must reprint the kept edition, not a mutated one. |
| "Runs `bob ref create` … and stores a copy" | **Keep the archive-first inversion**: freeze → publish write-once → print from frozen bytes. Also: **every eligible-kind `ref create` keeps a version first** (extending the prose hook), so one history exists whichever door started it. Explicit `-o` exports outside the library skip the archive, as today. | All 16 non-prose prints were made from the terminal; an explicit-only path would have zero history exactly where the usage is (4 of 5 reports; `cdx`'s privacy concern is mitigated: bytes stay in the private synced vault, and first use explains that omitted/hidden material is kept verbatim). |
| Silent on CLI | [New top-level group](#cli) **`bob snapshots`** (bare = read-only `list`); `bob prose snapshot`/`snapshots`/`diff` stay permanent with byte-identical contracts. | `cli_rules.md`: plural vault noun, stated membership rule ("a note's kept versions and their reading copies"), never hard-rename; extending `bob prose` to non-prose would break the noun. |
| `=s` keymap (cancelled `^equals-key-group`) | **Not revived. `gs` becomes universal.** No Snapshot row in the Album Schema or Record `=` editors; the Prose `=` row stays, and Area/Project settings editors *may* add an action row. | The cancel log already said `gs`/`gb` exist; `=` is the species editor (`decisions:card-editors-cover-authored-type-fields`), and on album/track `=` opens the schema — a snapshot button there blurs ownership. (This rejects `mus`'s `=s` adoption; 4 of 5 agree.) |
| Silent on reading default | **Enter = Snapshot + reading task everywhere; Shift+Enter = Markdown only.** Same two gestures as prose. | Uniformity beats `mus`'s inverted default: every real non-prose print was made to be read, and the markdown-only opt-out stays one keystroke away. Unchanged text mints nothing and the sheet names the existing version — the guard that would have caught both observed double-prints. |
| — (added) | **Vocabulary**: *snapshot/version* = kept bytes; *reading copy* = the PDF + ref note + task. Retire "note snapshot" meaning the PDF in user-facing text. | `docs/highlights-create.md` currently uses "snapshot" for the PDF; two meanings of one word in one sheet is how trust dies. |
| — (added) | **Snapshots cabinet mounts at the top of every stack** (rank above Areas), only when history exists; day-one join of existing `ref/notes/` editions as `text not kept`. | Verified: [bottom-up numbering](#figure-cabinet-shortcuts) means any lower rank renumbers `-N` keys and `--` when history appears. Top placement is the only stable one; it also puts history where the eye lands first. |
| — (added) | **`bob snapshots recover`**: vault-Git backfill, exact per-file digest matches only. | 15 of 16 tested historical states recovered exactly across two independent experiments; the album card opens with a real December history instead of an empty cabinet. |
| — (dropped from v1, unchanged from prose) | No in-place restore, no autosnapshots, no pruning, no taskless open references, mobile read-only. | Same reasons as `decisions:prose-snapshots-are-archive-first`; Git remains the autosave — a version is a choice or a print. |

## Recommended design

### The snapshot model

The model has three parts: subject, version, and reading copy.

- **Subject** — the note that owns a history. For the album family the subject is the
  album, whichever page the gesture starts on. For everything else, the note itself.
- **Version** — exact bytes of the subject's source set under one digest: plain
  SHA-256 for single-file subjects (keeps every existing prose version and
  reading-copy join valid), the existing `bob-album-edition-v1` composite for the
  album family (keeps every existing album/track/record edition joinable). Published
  write-once, verified by read-back, never repaired from live files.
- **Reading copy** — an ordinary Highlights reference printed from one version, joined
  by `(source_note_sha256, source_note)`; the second key names the print target
  (album, a track path, a record path). The dedupe key is **(version, target,
  options)** — printing Close after the album at the same version is *not* a
  duplicate; reprinting Close at the same version requires explicit `--again`.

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
hashes the whole album for each of them; the album keeps one history and tracks and
records are print targets inside it.* (Rendered with `@mermaid-js/mermaid-cli@12.0.0`
under the PDF config: 638.8 × 668 px, fit 100%.)

**The one display rule this model demands:** a track or record surface must compute
"changed since" from the **per-member file digests in the manifest**, never from the
album-wide version digest alone. Editing an unrelated sibling creates a new album
version (true and cheap), but the Close card must say "Close unchanged since v6," and
an unchanged target must not mint a fresh reading. `gem` proposed fixing this by
re-scoping the digests themselves (new `bob-track-edition-v1` schemes); the
consolidated recommendation is the display-level fix because it preserves join
compatibility with every existing reading copy and avoids new digest grammars — but
the false-change trap itself is real, verified, and must be a release-gating test. [The Close-track printing diagram](#figure-close-track-copy) contrasts two proposed cases: a first Close print joining the existing v6 album version, and an unrelated edit that changes only the album digest.

<div id="figure-close-track-copy">

```mermaid
---
title: "When would the Close track get a new copy?"
accTitle: "Proposed printing rules for the Close track"
accDescr: "A first print of Close can join an existing album version. After a sibling edit, the album gets a new version but unchanged Close files do not trigger a fresh copy."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 24
    wrappingWidth: 235
---
flowchart TB
  subgraph NEXT["New album version"]
    direction TB
    EDIT["`**After printing Close**<br/>Edit outside the track`"]
    VER["`**Album v7**<br/>Album digest changed`"]
    SAMECOPY["`**Close unchanged**<br/>No new reading copy`"]
    EDIT -.->|"Keep the album"| VER
    VER -.->|"Close hashes match v6"| SAMECOPY
  end
  subgraph SAME["Same album version"]
    direction TB
    ALB["`**Album v6**<br/>Only the album printed`"]
    FIRST["`**Close track**<br/>First print requested`"]
    NEW["`**New Close copy**<br/>Joins v6`"]
    ALB -.->|"Request another target"| FIRST
    FIRST -.->|"Print from v6"| NEW
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ALB,FIRST,EDIT,VER focus
  class NEW,SAMECOPY outcome
  class ALB,FIRST,EDIT,VER,NEW,SAMECOPY proposed
  style SAME fill:none,stroke:#3B78C2
  style NEXT fill:none,stroke:#3B78C2
```

_Close could get its first copy at v6 and skip another at v7 when the hashes of its records still match._

</div>

### Store

```text
.bob/snapshots/
  <vault-relative-route>.snap/<YYYY-MM-DD_HHMM--sha12>/
      snapshot.json                 manifest: kind, identity (created: stamp),
                                    digest + scheme, label, mode, host, measure,
                                    files[] {path, sha256, role}, attachments[] digests
      files/<vault-relative path>   exact bytes, one per source-set file
.bob/prose-snapshots/               legacy v1: read forever, then optionally migrated
```

- **`<route>.snap/` leaf naming (from `gem`)** is the one store detail that is not
  negotiable: `cdx` measured 402 repeated stems across the vault, and
  `sase_blog_zettel` is simultaneously a note and a folder. Stem-keyed folders
  (`cld`'s layout) collide; route-mirrored `.snap/` directories cannot.
- **Self-contained version folders (from `cld`/`grk`/`mus`)** beat `gem`'s
  content-addressed blob layer for v1: they reuse the proven prose publish path
  (stage in `.tmp`, fsync, read back, atomic rename), every version is independently
  verifiable, and `cat` works. Cost is ~218 KiB per album version. **Reopen trigger:**
  move `files/` to a blob layer if `.bob/snapshots/` passes ~50 MB on any host — the
  per-file digests already in the manifest make that migration mechanical.
- Vault Git rules generalize the two prose lines: `!/.bob/snapshots/**/*.json` in
  `.gitignore`, `.bob/snapshots/**/*.md -text` in `.gitattributes`; verify with
  `git check-ignore` / `git check-attr` and a fresh clone. `.bob` stays hidden from
  Obsidian indexing, search, and `alwaysUpdateLinks` rewrites — which matters 76× more
  for albums than it did for prose.
- Prose stays in its legacy store behind a union reader; a one-shot idempotent
  `bob snapshots migrate` runs only after every host rides the release train past the
  union reader (`decisions:bob-cli-releases-ride-a-daily-train`). Doctor covers both
  stores (hashes, broken joins, interrupted publishes, missing Git rules).

### Engine in bob-cli

Three changes carry the whole generalization (from `cld`, corroborated by `gem`):

1. **Source-set capture.** The projection already reads every content source through
   one `SourceStore`. Tag loads as *content* (subject, transclusion, album member) vs
   *lookup* (link labels), and expose the content set with per-file digests
   (`AlbumEdition.sources` already builds this list for albums).
2. **Kept-universe rendering.** Printing from a version seeds every kept file *and*
   fixes album membership from the manifest (a pure `load_album_edition_from_bundle`),
   never walking `<album>/` on disk — a record added between keep and print must not
   slip in, and a `-s vN` retry days later must reprint the kept members exactly.
3. **Post-render digest check.** After projection, recompute the digest from the
   sources the renderer actually used; file the reading copy only if it equals the
   version digest. Cheap (the digest functions exist) and it turns "printed from the
   kept text" from a promise into an invariant.

Multi-file keeps read the source set twice until digests agree (refuse `text-moving`
after N tries); publication is under a per-subject lock; `version_kept` is emitted
before Git commit or XeLaTeX starts, so the UI can say "v6 kept" immediately and
report the print outcome separately. [The print-retry diagram](#figure-print-retry) traces how a proposed retry returns to the kept files and member list, while two checks catch changing sources and digest mismatches before keeping or filing.

<div id="figure-print-retry">

```mermaid
---
title: "What would survive a failed album print?"
accTitle: "Proposed album snapshot and retry"
accDescr: "Unstable sources prevent a keep. A failed print leaves the verified version available. A retry uses that version's files and member list, and filing requires a matching digest."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 22
    wrappingWidth: 240
---
flowchart TD
  READ{{"`**Two matching reads?**<br/>Album source hashes`"}}
  STOP["`**Nothing kept**<br/>Sources still changing`"]
  KEEP["`**Version kept**<br/>Verified, write-once files`"]
  RENDER["`**Render the copy**<br/>Kept files and member list`"]
  FAIL["`**Retry available**<br/>Version stays saved`"]
  CHECK{{"`**Matches saved digest?**`"}}
  BLOCK["`**Digest mismatch**<br/>Do not file`"]
  COPY["`**Reading copy**<br/>Ready to file`"]
  READ -.->|"No, even after retries"| STOP
  READ -.->|"Yes"| KEEP
  KEEP -.->|"Print requested"| RENDER
  RENDER -.->|"Print fails"| FAIL
  FAIL -.->|"Retry even after edits"| RENDER
  RENDER -.->|"Hash the sources used"| CHECK
  CHECK -.->|"No"| BLOCK
  CHECK -.->|"Yes"| COPY
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class READ,CHECK decision
  class KEEP,RENDER,COPY outcome
  class STOP,FAIL,BLOCK risk
  class READ,STOP,KEEP,RENDER,FAIL,CHECK,BLOCK,COPY proposed
```

_The proposed snapshot would survive a print failure, and a retry would use the same files and album membership even after edits._

</div>

### CLI

```text
bob snapshots [list] [NOTE]          notes with history, or one note's versions + copies
bob snapshots keep NOTE [-w]         keep the source set; print a reading copy by default
bob snapshots show NOTE VERSION      verified kept bytes (-F/--file for one album member)
bob snapshots diff NOTE [FROM] [TO]  kind-aware diff (latest → live by default)
bob snapshots recover NOTE [-w]      exact-match vault-Git backfill of text-not-kept copies
bob snapshots check                  damaged / orphaned / half-published versions
bob snapshots migrate                one-shot prose-store migration (later, idempotent)
```

`keep` mirrors `bob prose snapshot` semantics: preview by default, `-w`, `-m/--markdown-only`,
`-l/--label`, `-P/--parent` (sticky), `-s/--snapshot` retry, `-a/--again`, `-e/--expect`,
`-f json`, plus pass-through print filters (`-C` closed tasks on project/area, `-U`
hidden notes on the album family). NOTE may be a track or record path — the subject
becomes the album, the target that page. Verb choice `keep` over `create` because a
keep of unchanged text honestly creates nothing (settle final spelling at plan time
under `cli_rules.md`: alphabetical options, short aliases, excellent `-h`). JSON is
additive (`snapshots_v1`, `snapshot_write_v1`, `snapshot_diff_v1` capabilities);
prose wire contracts stay byte-identical; **no `!`**, no version/changelog edits.
Typed refusals teach: `not-eligible` names the kind and the right action ("Reference
notes are already reading copies — snapshot the source note"; "Daily notes are already
dated records").

### UX and the beauty budget

- **Doors:** `gs` on any eligible note (keep command id `open-prose-snapshot`, display
  name "Snapshot this note" — zero vimrc edits), command palette, Command Mode, every
  cabinet's `＋ Snapshot`, the Prose `=` row. `bob-project-tasks`' two commands route
  into the same sheet. On refused kinds `gs` shows the one-line teaching notice, never
  a broken modal.
- **One sheet, species-aware.** Fixed layout, label focused, species badge in the
  card's accent hue, `Esc`/`q`/`Ctrl+[` close (`decisions:q-and-ctrl-bracket-mirror-esc`).
  The two rows that make the album model legible at the moment it matters (`cld`):

  ```text
  ╭───────────────────────────────────────────────────────────────╮
  │ ◧ SNAPSHOT · TRACK                                            │
  │ Close  ·  sase_blog_zettel › Section                          │
  │                                                               │
  │ Keeps    the whole album · 76 records                         │
  │ Version  v7 · 2 new · 5 edited since v6, 3h ago               │
  │ Prints   Close · 9 records (unchanged since v6)               │
  │ Task     goes to  sase_blog_v1_draft                [change]  │
  │ Label    [ …                                               ]  │
  │ Options  ☐ Show 31 hidden notes (-U)                          │
  │                                                               │
  │  ↵   Snapshot + reading task                                  │
  │  ⇧↵  Markdown only · keeps the album, no PDF, no task         │
  │                                                               │
  │  ◔ v6's Close copy is still unread.                           │
  ╰───────────────────────────────────────────────────────────────╯
  ```

  Unchanged version + unprinted target → `↵ Create reading task for v7 · Close`;
  already printed → `↵ Print v7 · Close again` with the copy row reading
  `already made · ○ to read`. The Options row appears only where the kind has a
  meaningful flag (`-C` project/area, `-U` album family). Toasts stay: `v7 kept`, then
  `ready to read` or `v7 kept · reading copy failed [Retry]`.
- **Cabinet:** derived, mounts only when history exists (including `text not kept`
  joins), **top of the stack** so numbering never shifts. Kind-native header census
  and rows: `v7 · 3h ago · 76 records · 2 new · 5 edited` (album), `+12 words`
  (prose/record/notebook), `12 open · 4 fewer` (project/area). Reading chips per
  print target; fix the `status: abandoned` chip (`⊗ abandoned`, currently mislabeled
  `○ to read` on 14 of 26 existing editions — `gem`). A track/record card shows the
  album history filtered to versions that printed it, so "have I printed Close?" is
  answerable from the Close page.
- **Version sheet:** read-only; albums/tracks open **Contents-first** (grouped record
  titles, lazy-expanded bodies — never a 107-record wall), with a record-level
  `Changes since` (`＋ added / ✎ edited / ⇄ moved / = unchanged`, expanding into the
  existing word diff). Projects/areas open on the frozen outline with a clearly
  **labelled text diff** in v1 ("archived tasks appear as removed"); the task-aware
  diff with `[fresh::]` folding is phase 2+. Historical content renders inert — no
  Dataview execution, task toggles, or live embeds from kept bytes (`cdx`).
- **Ref Card "Printed from" strip** (`cld`): on any reading copy with `source_note`,
  one line — `PRINTED FROM v6 · Dec 13 · 2 newer versions · [Changes since]` — so
  while working Highlights comments, one key answers "has this passage changed since I
  annotated it?"
- **Plumbing:** move the snapshot service out of `bob-articles` into a shared
  `SnapshotService` in bob-ledger-tools (modelled on `AlbumReportService`), fed by one
  cached background `bob snapshots list -f json` (~76 ms measured), refreshed after
  writes/focus/ref events; **zero spawns from card paint**
  (`decisions:cabinets-absorb-catalogs-at-render-time`). Before an album-family keep,
  flush every dirty open tab under `<album>/` plus `<album>.md` (`gem`) — an unsaved
  zettel edit must never be silently missed. Gate on `snapshots_v1`; older bob falls
  back to prose-only behavior. PROJECT/AREA PDF kickers replace the lying `NOTE`
  kicker (`grk` — cheap beauty).

### Reliability contract

Each row becomes a test.

| Situation | Required outcome |
| --- | --- |
| Buffer save fails / transient zero-byte save window (`bob-cli-y4`) | Nothing written; never archive stale or empty bytes |
| A member changes during the read | Two-read digest disagreement → retry, then refuse `text-moving`; nothing kept |
| `bob albums sync` rewrites pages mid-keep | Shared lock or the two-read rule catches it; old versions keep their member bundles |
| Record added after keep, before print | Kept-universe loader prints exactly the kept members; post-render digest check proves it |
| Print/intake fails | Version kept; typed failure; Retry reprints the same version — **the release-gating test: fail a print, edit a record, retry; the old reading must contain the old record** (`cdx`) |
| Same (version, target, options) already printed | `exists` / `queued`; a new copy only with explicit `--again` |
| Same version, different target | Not a duplicate; prints and attaches to the same version |
| Unchanged text | No new version; the sheet names the existing one |
| Unrelated sibling edited | New album version, but the track/record surface shows its target unchanged; no fresh reading minted for an unchanged target |
| Rename (note or album folder) | History follows the `created:` stamp, then path; manifest paths are historical facts, never rewritten; a copy never steals an existing history |
| Kept file missing/damaged on this host | `damaged`; never repaired from live files; never printed |
| Explicit snapshot archive failure | Fail closed — `bob snapshots keep -w` never claims success without a verified freeze (legacy `ref create` keeps warn-and-continue) |
| Double-click / lost response | One version, at most one reading task |
| Same-day reprint queue (`bob-cli-y5`) | No queued PDF silently replaced; reserve names under the intake allocator lock |

Prerequisites the plan must sequence: the vault-Git-root guard from `cdx`'s test-isolation
finding (`bob-cli-yx` — a nested fixture without its own Git root let intake commit to
the enclosing repo; require canonical root equality before any vault Git mutation), and
the hidden-notes predicate gap on ordinary/task-bearing notes (`bob-cli-w2` — warn
honestly before printing those kinds until the shared predicate exists).

## Where the five reports disagreed and the resolution

| Question | Positions | Resolution |
| --- | --- | --- |
| Eligibility | `cdx`/`cld`: every vault note · `grk`: only dedicated print kinds, defer notebooks · `mus`: defer albums, refuse tracks · `gem`: 8 kinds, refuse 5 meta kinds | **gem's cut** (8 in, meta/dated refused). `grk`'s narrow cut starves the free generic path; `mus`'s album deferral contradicts the strongest demand evidence (74 highlights on album editions); track *gestures* stay (Bryan cut 7 track editions in a week) but freeze the album, satisfying `mus`'s real objection that the stored page is generated. |
| Album family subject | `cld`: album is the subject · `gem`: per-target histories with re-scoped digests · `grk`: per-species freezes · `cdx`: version = target file, readings carry frozen inputs | **Album as subject** (one history, existing digest, full join compatibility) plus the [display-level per-target change rule](#the-snapshot-model). `gem`'s scoped-digest bug report is confirmed and absorbed as the display rule + test; `cdx`'s three-identity split survives as version/reading-copy separation and the (version, target, options) key. |
| Store | `gem`: content-addressed blobs · others: version folders | Version folders with `gem`'s collision-free `<route>.snap/` naming; blobs deferred behind a measured 50 MB trigger. |
| Keep-first on every `ref create` | `cld`/`grk`/`mus`/`gem`: yes · `cdx`: explicit path only at first | **Yes** — all 16 non-prose prints came through the CLI; `cdx`'s retention concern handled by first-use disclosure and the `-o` exception. |
| Cabinet rank | `cld`: rank 58 renumbers; move to top · `gem`: rank 58 lands cleanly | [Code read](#what-exists-today) settles it for `cld`: numbering is bottom-up, so rank 58 steals `-1` and `--` on Area/Project cards. **Top of stack**, one-time Prose card change, recorded as a new decision. |
| Default Enter on non-prose | `mus`: Markdown only · others: Snapshot + reading task | **Snapshot + reading task**, uniform; markdown-only stays Shift+Enter. |
| `=s` / `=`-editor row | `mus`: adopt `=s` · others: no | **No `=s`**; `gs` universal; no snapshot rows in schema editors. |
| Git backfill | `cld`/`gem`: yes, day one · `grk`: join as text-not-kept only · `cdx`: single-file only | **Both**: day-one join as `text not kept` (zero risk), plus explicit `bob snapshots recover` doing exact per-file matches (the per-member SHA lists in `ref-sources` remove `cdx`'s objection). |

## Alternatives rejected

These rejections are consolidated across the five reports.

- **Git tags/commits as the product** — durability tied to history that merges and
  future migrations rewrite; every reader needs git plumbing; already rejected by the
  prose decision. Git stays the *recovery* source.
- **Visible `snapshots/` folders** — 76 record copies per version flood search,
  backlinks, Quick Switcher; `alwaysUpdateLinks` rewrites old copies.
- **`.bob/ref-sources/source.md` as the archive** — projected pandoc input; loses
  fields, hidden notes, record boundaries; not diffable
  (`decisions:reference-sources-are-preserved-write-once` keeps it as print input).
- **Extending `bob prose snapshot` to any note** — breaks the `prose` noun's
  membership rule and its frozen `not-prose` refusal.
- **Per-noun clones** (`bob areas snapshot`, …) — N stores, locks, sheets for one idea.
- **Per-record/per-track subjects** — cannot reproduce an album print or its digest;
  splits one album state across dozens of histories.
- **Freeze only `projected.md`** — cannot diff authored records or survive a projector
  bug; keep inputs (and optionally the projected input too, as `grk` argued for
  anchor-stable retries — a plan-time refinement, not a blocker).
- **Autosnapshots / task born done / restore-in-place** — same rejections as prose.

## Phasing

1. **Engine, CLI-first** (bob-cli; useful alone): extract publish/lock/digest/doctor
   from `prose/snapshots.rs` into the shared store; source-set capture; kept-universe
   loader; post-render digest check; `.bob/snapshots/` with union reader;
   `bob snapshots keep|list|show|check`; keep-first hook for all eligible kinds;
   dedupe on (version, target, options); prose commands rebased byte-identically.
   Fixed-clock fixtures for [the reliability table](#reliability-contract); land the Git-root guard first.
2. **Diff + recover**: kind-aware `bob snapshots diff` (prose engine for single files;
   record-level album diff; labelled text diff for project/area), then
   `bob snapshots recover`; run it on `sase_blog_zettel`, the two tracks, and
   `sase_blog`.
3. **Plugins** (after 1's JSON): `SnapshotService` in bob-ledger-tools; universal `gs`
   + generalized sheet; cabinet on every eligible card at the new top rank;
   Contents-first version sheet; abandoned-chip fix; Ref Card strip; Command Mode
   entry; `bob plugins sync`. E2E: real command id, cardless note, one generated
   track, keyboard-only, light/dark/forced-colors/320 px, zero paint spawns.
4. **Polish + rollout**: PROJECT/AREA kickers; task-aware project diff; vault
   `.gitignore`/`.gitattributes` lines; multi-host verification; then the optional
   one-shot prose-store migration.
5. **Memory + docs** (via `/sase_memory_write` at plan time): new decision record
   *"note snapshots are archive-first freezes of the print source set; an album is one
   subject"* (superseding-by-extension, never editing,
   `decisions:prose-snapshots-are-archive-first`); a second record for the cabinet
   placement; glossary: widen *Prose Snapshot* into a family **Note Snapshot** term +
   **Reading Copy**; `docs/snapshots.md`; vocabulary pass over
   `highlights-create.md`; `vault-git-sync.md`.

**Live acceptance** (the real blog loop): `gs` on the Close track page keeps one album
version and prints Close; the album card shows the new version with a Close chip; edit
one beat → card and sheet say `1 edited since v7`; `gs` on Close again hits the
duplicate guard; a forced XeLaTeX failure leaves the bundle kept with Retry; one
terminal `bob ref create sase_blog` appears in the project's cabinet.

## Open questions each with a recommended default

1. **[Eligibility](#requirement-adjustments)** — 8 kinds in, 5 meta/dated kinds refused? **Default: yes.**
2. **Album as the one subject for track/record gestures?** **Default: yes** (forced by
   how bob already hashes editions).
3. **Scoped per-target digests (gem) vs display-level per-target change?**
   **Default: display-level**, keeping the existing edition digest; reopen only if
   the chips still confuse in practice.
4. **[Store layout](#store)** — `<route>.snap/` version folders, blobs deferred? **Default: yes**,
   blob trigger at ~50 MB.
5. **[CLI spelling](#cli)** — `bob snapshots` group, writer verb `keep`? **Default: yes**;
   exact flags at plan time under `cli_rules.md`.
6. **Keep-first on every eligible `ref create`?** **Default: yes**, `-o` exports exempt.
7. **Enter default on non-prose = Snapshot + reading task?** **Default: yes.**
8. **Cabinet placement** — top of every stack, one-time Prose card change, new decision
   record? **Default: yes.**
9. **Notebooks now, via the generic projection?** **Default: yes** (don't wait for a
   NOTEBOOK print profile; the freeze and cabinet are kind-independent).
10. **Daily/period notes** — refuse in v1? **Default: refuse with a teaching notice**;
    revisit only with a retention story.
11. **Prose store migration** — later, optional, after all hosts current? **Default:
    yes** (union reader permanent until then).
12. **Git backfill** — join day one + explicit exact-match `recover`? **Default: yes.**
13. **Also persist `projected.md` per reading** (grk's anchor-stable retries)?
    **Default: yes for readings** (it is small and makes retries byte-stable); the
    authored source set remains the version of record.
14. **Task-aware project/area diff in v1?** **Default: no** — labelled text diff first.
15. **Ref Card "Printed from" strip in the plugin phase?** **Default: yes** (small, and
    it closes the annotation loop from the side Bryan actually works).

## Governing decisions

Binding records (roster read this turn): `prose-snapshots-are-archive-first` (extended,
not edited), `prose-notes-are-owned-prose`, `reference-sources-are-preserved-write-once`,
`references-are-ingested-at-birth`, `reference-parent-is-projected-eagerly`,
`reference-ids-follow-file-stems`, `reference-renames-keep-identity`,
`album-tracks-are-stored-projections`, `album-subtracks-nest-by-choice-parent`,
`cabinets-absorb-catalogs-at-render-time`, `card-editors-cover-authored-type-fields`,
`q-and-ctrl-bracket-mirror-esc`, `open-pdf-writes-are-coordinated`,
`code-copy-reads-render-time-catalog`, `tree-notes-walk-sibling-rings`,
`vault-root-is-path-canonical`, `bank-hub-is-path-canonical-never-area`,
`bob-cli-releases-ride-a-daily-train`, `decision-rules-are-read-at-planning-time`.
`bob albums sync` remains the only track writer; a snapshot never adopts a note as
prose or turns a hub into a task home.

## Provenance and limits

**Task:** `~/bob/bob.md#^all-notes-support-snapshots` ("Add support for snapshots to ALL
bob note types!", depends on the closed `^prose-note-snapshots`) · Consolidated report ·
2026-12-15.

This merges five independent swarm research reports — `__cdx`, `__cld`, `__grk`, `__mus`,
`__gem`, filed beside this report as `universal_note_snapshots__{cdx,cld,grk,mus,gem}.md`
(`grk`'s rendered figures remain in `all_notes_support_snapshots__grk_assets/`) — plus
the lead researcher's own verification passes (decisions roster, `cli_rules.md`,
`album_projection.rs`, and the bob-plugins cabinet model and numbering code).
Lead-researcher verification this turn:
the task text in `~/bob/bob.md`; `album_projection.rs:896`
(`source_digest = edition.digest`); bob-plugins `240wa-plugin-cabinet-model.js`
(snapshots rank 58, ascending sort) and `propertyCardCabinetNumbering`
(bottom-up numbering, confirming `cld` over `gem`); the decisions roster and
`cli_rules.md` via `sase memory read`; the carried-over figure re-rendered and
reviewed under the Highlights PDF config. Vault censuses, Git-recovery experiments,
PDF experiments, and performance timings are the individual researchers' measurements,
cross-checked against each other where they overlapped (edition counts, digests,
store state) and found consistent after removing the seven Dec 14 test prints. No
live Obsidian session or multi-device sync trial was run; the sheet and cabinet
layouts are proposals for the plan to refine against the shipped prose UX.
