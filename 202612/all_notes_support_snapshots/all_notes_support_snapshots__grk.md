# All-notes snapshots: one freeze, every custom print kind

- **Researcher:** grk
- **Date:** 2026-12-15
- **Swarm suffix:** `__grk`
- **Question:** How should Bob implement `^all-notes-support-snapshots` so it is intuitive, reliable, and beautiful? Is the plan a good idea, and what should change?
- **Peer reports:** not consulted (per swarm instructions).
- **Input material:** vault task `bob#^all-notes-support-snapshots` (Next, depends on closed `^prose-note-snapshots`); cancelled `^equals-key-group` (`=s` / `=S`); live `ref/notes/` editions; `.bob/prose-snapshots/`; `docs/prose.md` Snapshots; `docs/highlights-create.md`; `src/native/highlights_ref/note_snapshot/{classify,plan,transclusion,album_projection}.rs`; `src/native/prose/snapshot_write.rs`; `src/native/highlights_ref/create.rs` (prose archive hook); bob-plugins Snapshots cabinet (`cabinetSnapshotsApplies` is prose-only) and `gs` sheet; glossary Prose Snapshot, Prose Card, Cabinet, Property Card, Album Note, Album Track, Record Note, Notebook, Ref Card; decisions `prose-snapshots-are-archive-first`, `prose-notes-are-owned-prose`, `cabinets-absorb-catalogs-at-render-time`, `reference-sources-are-preserved-write-once`, `album-tracks-are-stored-projections`, `card-editors-cover-authored-type-fields`, `q-and-ctrl-bracket-mirror-esc`, `reference-ids-follow-file-stems`, `references-are-ingested-at-birth`, `reference-parent-is-projected-eagerly`, `tree-notes-walk-sibling-rings`, `open-pdf-writes-are-coordinated`, `code-copy-reads-render-time-catalog`, `bob-cli-releases-ride-a-daily-train`; `cli_rules.md`; prior research `research:202612/prose_snapshot_editions/prose_snapshot_editions__final.md`, `research:202612/album_reading_editions/album_reading_editions__final.md`.

Figures rendered with mermaid-cli 12.0.0 under the Highlights PDF config (DejaVu Sans, `securityLevel: strict`).

| Figure | SVG size | Fit |
| --- | ---: | ---: |
| Eligibility | 669.896 × 586 px | 97.4% |
| Freeze then print | 621.859 × 1050 px | 85.0% |

## Bottom line

**Build a narrowed version of this. Do not snapshot every Bob note type.** The title overclaims. `bob ref create` already prints a Highlights PDF of any vault note. What prose snapshots added — and what this task should spread — is the *versioning product*: a write-once freeze, a derived Snapshots cabinet, `gs`, and a markdown-only opt-out whose reading copy is optional.

The sub-bullet is the real requirement, and the vault already voted: every `ref/notes/` edition whose `source_note` is a vault note is a prose spine, an album, a track chapter, or the `sase_blog` project. Ordinary notes, dailies, hubs, and references have no such loop. Copying `.bob/prose-snapshots/` file-for-file onto those species would also be the wrong freeze: an album edition is the member set, a track edition is a chapter of records, and an area or project packet transcludes other notes. The generalization of `decisions:prose-snapshots-are-archive-first` is **persist the projection `SourceStore` (plus `projected.md`) write-once, then print from those frozen bytes.**

**Recommended solution in one paragraph.** Keep `bob prose snapshot` as a permanent alias. Add a family writer `bob snapshot NOTE` whose membership is every `NoteKind` with a dedicated print branch — prose, album, record, track, area, project. Each gesture freezes that species' payload first (one file, member bundle, or warmed `SourceStore` cache), publishes it under `.bob/note-snapshots/` (prose keeps `.bob/prose-snapshots/`), then by default files a reading copy through existing intake. `gs`, a derived Snapshots cabinet, and the existing sheet become species-aware instead of prose-only. Notebooks wait for a `NOTEBOOK` print profile. Ordinary notes, dailies, period notes, `root.md`, `bank.md`, and ref notes stay on generic `bob ref create` with no cabinet and no `gs`. Do not revive `=s`.

---

## 1. What the task actually asks

The live task (`bob.md`, Next, `id:: bob__all-notes-support-snapshots`) is three lines:

1. Title: “Add support for snapshots to ALL bob note types!”
2. Depends on closed `^prose-note-snapshots`.
3. Sub-bullet, phrased as a question: any note type with custom rendering when `bob ref create` targets it (to create a ref note and PDF) should support snapshots.

A cancelled sibling, `^equals-key-group`, wanted `=s` for “take a snapshot of the file” and `=S` for the beats sheet. Its cancel log says those already exist as `gs` and `gb`.

That is a *product* task on top of a finished mechanism, not a request to invent PDF snapshots. The print pipeline, the archive-first prose store, the cabinet, and `gs` already exist. The work is to decide **which species inherit that product** and **what bytes each freeze must keep.**

---

## 2. What already ships (verified this turn)

### Print: every vault note can already become a reading PDF

`docs/highlights-create.md` and `note_snapshot/classify.rs` already accept a vault note as a snapshot target. `NoteKind` is:

| Kind | Dedicated print | What the PDF is |
| --- | --- | --- |
| `Prose` | Yes | `PROSE` kicker, `summary:` dek, real footnotes; `ref create` archives `.bob/prose-snapshots/` first |
| `Album` | Yes | Compiled edition of every record, Contents, cards |
| `Record` | Yes | One record card when the parent album resolves |
| `Track` | Yes | Chapter edition of that choice's records |
| `Area` / `Project` / `TerminalProject` | Yes | Catalog filtering, chips, transclusion, closed-task policy |
| `Ordinary` | Generic | `NOTE` kicker, Obsidian projection, no species masthead |

Notebooks, daily notes, period notes, `root.md`, and `bank.md` have property cards. They do **not** have a `NoteKind` of their own in `note_snapshot`. They fall through to `Ordinary`.

### Versioning: prose only

`decisions:prose-snapshots-are-archive-first` is in force. `bob prose snapshot NOTE -w` keeps exact bytes under `.bob/prose-snapshots/<stem>/<id>/` as `original.md` + `snapshot.json`, then prints from those bytes. `-m` keeps text only. `bob prose snapshots` and `bob prose diff` read that history. The Prose Card mounts a derived Snapshots cabinet. `gs` opens the sheet. `cabinetSnapshotsApplies` returns null unless `context.species === "prose"`. The command palette entry is still named “Snapshot this prose note”.

The live prose store on 2026-12-15 is five versions of `sase_blog_contents` (112K). That is the only stem in `.bob/prose-snapshots/`.

### The vault's real snapshot habit

`ref/notes/` holds 27 vault-note editions. Their `source_note` values:

| `source_note` | Count | Kind | Signal |
| --- | ---: | --- | --- |
| `[[sase_blog_contents]]` | 10 | prose | Already on the Snapshots cabinet |
| `[[sase_blog_zettel]]` | 4 | album | `sase_blog_zettel_261208` has **73** Highlights comments |
| `[[sase_blog_zettel/tracks/section/close]]` | 4 | track | Chapter packets, with comments |
| `[[sase_blog]]` | 4 | project | `sase_blog_261116` has **21** comments |
| `[[sase_blog_zettel/tracks/section/not_ready]]` | 3 | track | Chapter packets |
| `[[ref/chat/bob_task_agent_delegation]]` | 1 | research report | Generic notes PDF |

There are zero album-record editions, zero area editions, zero notebook editions, zero daily-note editions, and zero `eat` editions. Bryan already snapshots the custom-print kinds that feed the blog. He does it with terminal `bob ref create`, so those editions never appear on an Album Card, Track Card, or Project Card.

---

## 3. Is this a good idea?

**Yes, with the mechanism and the scope corrected.** The blog loop is the proof: write → freeze a named version → read the PDF in Highlights → comments come back as tasks. Prose snapshots made that loop a card gesture. Album editions (`research:202612/album_reading_editions`) and track chapters are the same loop on a compiled object. The 73-comment zettel booklet is the loudest argument in the vault that albums deserve the cabinet prose already has.

**Literal “ALL note types” is a bad idea.** It would bind `gs` on daily notes, `root.md`, `bank.md`, and every ordinary Markdown file; mint version stores for notes whose “version” is already the date in the filename; and freeze the wrong object (one file) for every compiled edition. Git already autosaves. Named snapshots earn their keep only when Bryan proofreads a *reading object* that is not the live note.

The sub-bullet's `?!` is the right instinct. Treat that question as the requirement, then cut Ordinary from it. Generic `bob ref create` on an ordinary note stays available. It does not get a cabinet, a freeze store, or `gs`.

---

## 4. Critique of the task as written

### The title names a feature that already exists

“Support for snapshots” in bob-cli has meant `bob ref create` on a vault note since the note-snapshot profile landed. The task reads as if albums and projects cannot be snapshotted. They can, and Bryan does it. The missing piece is the *prose snapshot product* on those cards: freeze, history, `gs`, markdown-only, Retry from frozen bytes.

### `=s` was already rejected

`^equals-key-group` cancelled the same day it was filed because `gs` and `gb` exist. `=` is the species-editor dispatcher (`decisions:card-editors-cover-authored-type-fields`). Reclaiming `=s` would fight that dispatcher on every property card, including Album Schema (`=` opens schema, not a shutter) and Track (`=` opens the album Schema Card at that choice). Keep `gs`.

### A one-file archive is too small for most of the new species

Prose snapshots freeze one authored file. That matches `decisions:prose-notes-are-owned-prose`. An album PDF is every record (`docs/highlights-create.md` Album editions). A track PDF is that choice's records (`decisions:album-tracks-are-stored-projections`: the page is a stored projection; the reading object is still the members). An area or project PDF transcludes embeds and filters catalogs (`note_snapshot/transclusion.rs`). Archiving only the root note would make Retry reprint a *different* edition than the one that was kept.

`SourceStore` is already the in-memory freeze for one projection: one cache, each source read once, the root digest taken from those bytes (`classify.rs`). Persist that cache.

### Do not write catalogs into live notes

Derived Snapshots cabinets stand in for no callout (`decisions:cabinets-absorb-catalogs-at-render-time`). That rule already protects prose. It also protects albums (bob-owned `[!records]`), tracks (generated pages), and tree notes (bob-owned catalogs). The cabinet stays derived on every new species.

### Do not mint taskless open references

The markdown-only path shipped for prose because a v2 reference without a reading task is `open_ref_without_task`. Keep that opt-out. Do not add `--no-task` to `bob ref create`.

### Schema Card is the wrong door

Album and track `=` editors are schema. Snapshot is an action, not an authored key. `decisions:card-editors-cover-authored-type-fields` does not require a Snapshot row there. Doors: `gs`, cabinet `＋ Snapshot`, Command Palette / Command Mode (`open-prose-snapshot` renamed to “Snapshot this note”). Prose and area/project settings editors may keep an action row; Schema must not grow one.

---

## 5. Requirement adjustments (called out)

Each row changes the task as written.

| Task text | Adjustment | Why |
| --- | --- | --- |
| “ALL bob note types” | **Eligible = dedicated `NoteKind` print branch:** prose, album, record, track, area, project | Matches the sub-bullet and the vault's 27 editions. Ordinary / daily / period / root / bank / ref stay on generic `ref create`. |
| (implied) notebooks | **Defer** until a `NOTEBOOK` print profile exists | Notebooks classify as `Ordinary` today. Snapshot UX on a generic dump would look unfinished. |
| `=s` from the cancelled sibling | **Do not revive.** `gs` is the family shutter | Cancel log; `=` is species editor. |
| “a snapshot directory” of the file | **Freeze the species payload:** one file (prose, record); member bundle (album, track); warmed `SourceStore` (area, project). Persist inputs **and** `projected.md` | Retry must reprint the kept edition. Album/track/project are not one file. |
| Runs `bob ref create` | **Family writer `bob snapshot NOTE`** wraps freeze-then-intake. `bob ref create` on an eligible kind archives first (extend the prose hook). `bob prose snapshot` stays a permanent alias | `cli_rules.md`: never hard-rename. One owner for freeze + print. |
| Snapshots cabinet on prose cards | **Same derived cabinet on every eligible property card**, species-aware census in the header | One folio, not five cabinet designs. |
| Option to skip the ref task | **Keep markdown-only**, non-default, no PDF / no ref / no task | Already the shipped honest opt-out. |
| — (added) | **Day-one join** of existing `ref/notes/` by `source_note`, as `text not kept` until a freeze exists | Album/track/project editions appear on their cards immediately, the way December prose editions did. |
| — (added) | **`PROJECT` / `AREA` kickers** on those PDFs (today they still say `NOTE`) | Cheap beauty; prose already got `PROSE`. |
| — (dropped from v1) | In-place restore, autosnapshot, pruning, git-bundle recover, taskless PDFs, Snapshot on Schema Card, `gs` on ordinary notes | Same drops as the prose epic; bundle git recover is harder than one file. |

---

## 6. Recommended design

### Eligibility

![Dedicated print kinds get the snapshot system; notebooks wait for a print profile; ordinary notes, hubs, dailies, and references keep generic ref create.](all_notes_support_snapshots__grk_assets/eligibility.png)

*A note inherits `gs`, the Snapshots cabinet, and archive-first freeze only when `note_snapshot` already has a dedicated print kind and that kind's profile is ready. Notebooks wait. Generic `bob ref create` remains for everything else.*

Tracks stay **in**. They are generated pages (`decisions:album-tracks-are-stored-projections`), and Bryan still cut seven chapter editions in a week. The freeze is the chapter's member records at that moment, so a later `bob albums sync` cannot rewrite history.

Records stay **in**. The projector already exists; a Record Card `gs` is the obvious “print this card.” No live demand, almost no extra design once album bundles work.

Area stays **in** with project. `sase_blog` already has four project editions. Area uses the same transclusion and catalog policy. Shipping one without the other splits a shared code path for no product reason.

### One gesture, species freeze, two outcomes

![A snapshot gesture freezes the species payload write-once, then optionally prints a reading copy from those frozen bytes; a render failure still leaves the version.](all_notes_support_snapshots__grk_assets/freeze.png)

*Solid arrows are the default path. Dashed arrows are markdown-only and render failure. Converging arrows mean any branch that reaches the cabinet. The version is kept before XeLaTeX runs.*

Freeze rules:

| Species | Freeze set, taken before print | Unchanged digest |
| --- | --- | --- |
| Prose | The note's exact bytes (already ships) | No new version |
| Record | The record's exact bytes | No new version |
| Album | Album note + every folder member the registry names, before projection | Same member digests and order |
| Track | The records that chapter includes (plus the choice identity), before projection | Same member digests |
| Area / project | Persist the warmed `SourceStore` cache after plan, render from that cache; do not re-read disk | Same cache digests |

Always also keep `projected.md` (the pandoc input just produced). **Retry / `-s VERSION` reprints that `projected.md`**, so page anchors stay still under a Highlights reread. A *new* version re-plans from live sources through the current projector, so renderer fixes still land on the next cut.

Store layout (new species):

```text
.bob/note-snapshots/<note-stem>/<version-id>/
    original.md       root note bytes
    members/<path>    other frozen sources, vault-relative
    projected.md      exact print input
    snapshot.json     kind, census, digests, label, mode, host, captured
```

Prose stays in `.bob/prose-snapshots/` (`cli_rules.md`: never hard-rename). The family reader joins both stores when the note is prose. `.bob` is already excluded from every walker (`decisions:tree-notes-walk-sibling-rings`). Manifests need the same gitignore / `-text` gitattributes pattern vault-git-sync already documents for prose.

### CLI (`cli_rules.md`)

- **`bob snapshot NOTE`** — family writer. Preview by default, `-w` writes. `-m/--markdown-only`, `-l/--label`, `-P/--parent` (sticky: latest reading's home), `-s/--snapshot` retry, `-a/--again`, `-e/--expect`, `-f json`. Vault section of `--help`.
- **`bob snapshots [NOTE]`** — read-only history. `--print VERSION` writes verified frozen root bytes (and refuses to invent a concatenated album dump on stdout; use JSON for the census).
- **`bob snapshot diff NOTE [FROM] [TO]`** — compare frozen payloads. Prose keeps section-aware `bob prose diff`. Album/track diffs are record-level (added / removed / changed members, then per-record word runs). Area/project diffs are file-level inside the cache.
- **`bob prose snapshot` / `snapshots` / `diff`** — permanent aliases when the target is prose; still refuse `not-prose`.
- **`bob ref create` on an eligible kind** — archives first, the way it already does for prose (`create.rs` around the `NoteKind::Prose` hook). Failure to archive warns and still prints (same best-effort as today) unless the caller is `bob snapshot -w`, which must not claim success without a verified freeze.

JSON grows an additive `note_snapshots_v1` capability. Prose capabilities stay. No `!`, no version or changelog edits (`decisions:bob-cli-releases-ride-a-daily-train`).

Refuse with typed codes: `not-eligible` (name the species and point at `bob ref create`), `not-notebook-yet`, `conflict-copy`, `stale-text`, `store-busy`, `not-kept`. Tracks that cannot resolve their album already have a projection error; `gs` surfaces it instead of falling back to an ordinary dump.

### Card UX (intuitive and beautiful)

One folio, already designed for prose:

- Cabinet mounts on eligible cards once history exists (including `text not kept` joins). Closed header carries count, latest age, and a species census: `v4 · 2d ago · +12 words` (prose/record), `v4 · 2d ago · 38 records · +2` (album), `v3 · 1d ago · 12 records` (track), `v2 · 4w ago` (project).
- Rows: derived `vN` + date + optional label + census + reading chip (`✓ 73 notes`, `○ to read`, `md only`). Primary click opens the version sheet; the chip opens the reference.
- `＋ Snapshot` and `gs` open the same sheet. Label focused. Two buttons: **Enter · Snapshot + reading task** / **Shift+Enter · Markdown only**. Preview states the freeze census *before* commit (“keep 38 records, print the album edition”). `Esc` / `q` / `Ctrl+[` back out (`decisions:q-and-ctrl-bracket-mirror-esc`).
- Toasts: `v4 kept`, then `v4 ready to read`; on failure `v4 kept · reading copy failed` with Retry.
- Version sheet: prose stays full text. **Album and track sheets open on the edition Contents** (group → record titles, expand one record), because a wall of 107 concatenated files is not a booklet. Project/area sheets open on the frozen outline (section titles), not a raw YAML dump.
- Paint from the cached report the card already warms (`api.prose` today; album/track/area/project reports gain additive `snapshots`). Painting still never spawns bob.
- CSS class names may stay `bob-prose-snapshot-*` in v1 (no visual churn). Aria labels say “versions”, not “prose versions”.

### Reliability contract (extend the prose table)

| Situation | Required outcome |
| --- | --- |
| Buffer save fails | Nothing written |
| Members change after freeze | Archive and PDF match the freeze; live album/track/project untouched |
| Render/intake fails | Version kept; Retry from saved `projected.md` |
| Double-click / lost response | One version, at most one reading task |
| Unchanged digest | No new version; existing one offered; `-a` is explicit |
| Track regenerated by sync | Old versions keep their member bundle |
| Note renamed | History follows `created:` (prose rule), then path |
| Album member unreadable | Fail closed (album edition invariant); do not ship a short booklet |
| Archive damaged on this host | `damaged` / `unavailable`; never repaired from the live note |
| Ref renamed or deleted | Archive intact; chip shows missing |

Intake, sticky parent, same-day `__vN`, coordinated PDF writes, and ingest-at-birth stay the reference engine's job (`decisions:references-are-ingested-at-birth`, `decisions:open-pdf-writes-are-coordinated`, `decisions:reference-parent-is-projected-eagerly`).

---

## 7. Alternatives rejected

| Approach | Why it loses |
| --- | --- |
| Bind `gs` on every property card, including dailies and hubs | No reading object; accidental versions; cabinet noise |
| One-file `original.md` for albums and projects | Retry reprints a different booklet than the one that was kept |
| Freeze only `projected.md` (the pandoc input) | Cannot diff authored records; cannot rebuild after a projector bug without the inputs. Keep both. |
| Per-species commands only (`bob albums snapshot`, `bob projects snapshot`, …) | Five shutters for one habit. Family `bob snapshot` with prose as a permanent alias matches how Bryan already thinks (“snapshot this”) |
| New `bob albums pdf` / skip the reference pipeline | Loses Highlights comments, listen, code-copy, intake, sticky parent |
| Visible snapshot folders | `alwaysUpdateLinks: true` rewrites old copies; walkers on older hosts would index them. Hidden `.bob` already wins for prose |
| Stored `[!snapshots]` callouts | Forbidden on prose; equally wrong on bob-owned catalogs |
| Snapshot row on Album Schema / Track `=` | Mixes schema with a shutter; `gs` is the door |
| Task born done as the opt-out | Already rejected for prose; still pays XeLaTeX and files a ref Bryan asked not to be nagged about |
| Git tags as the UX | Git remains autosave. Named versions are the cabinet |
| Autosnapshot on save | The live note is the draft; snapshots are chosen |
| In-place restore in v1 | Same reopen condition as the prose decision: when split-pane / mobile reading of old drafts is actually missed |
| Git backfill of album bundles in v1 | Matching 38 records at one timestamp is a different recover than one prose hash. Join `ref/notes/` as `text not kept` instead |

---

## 8. Phasing

1. **Shared freeze engine.** Extract publish / lock / digest / doctor from `src/native/prose/snapshots.rs` into a store that prose already uses and other species can call. No user-visible change. Additive tests.
2. **Album + track + record.** Bundle freeze, `bob snapshot` / `bob snapshots`, `ref create` archive hook for those kinds, JSON `snapshots` on the album report. Day-one join of the four zettel editions and seven track editions. This is the acceptance cut: `gs` on `sase_blog_zettel` keeps v5, cabinet shows the December booklets, markdown-only is instant, a forced XeLaTeX failure leaves the bundle.
3. **Plugin.** `cabinetSnapshotsApplies` accepts eligible species; `gs` and “Snapshot this note” use the family writer; sheet census is species-aware; album/track version sheet is Contents-first. Wire after the report cache exists so paint stays bob-free.
4. **Area + project.** Persist warmed `SourceStore`; `PROJECT` / `AREA` kickers; join the four `sase_blog` editions. Same sheet and cabinet.
5. **Later, separate tasks.** Notebook print profile then notebook snapshots. Album/track git-bundle recover. Restore. Record-aware Highlights (`records.json` page map) remains the album-editions follow-up, not this epic.

No `!`. Prose behavior stays byte-stable; it gains a family alias.

---

## 9. Open questions, each with a default

1. **Scope of “ALL”** — dedicated print kinds, or every property card? **Default: dedicated print kinds** (this report).
2. **Tracks** — skip because they are generated, or include because Bryan already snapshots them? **Default: include**, freeze the chapter members.
3. **Area** — wait for demand, or ship with project? **Default: ship with project** (shared path).
4. **Family CLI spelling** — `bob snapshot NOTE` vs only per-noun verbs. **Default: `bob snapshot`**, prose commands permanent.
5. **Store** — migrate prose into `.bob/note-snapshots/` now? **Default: no.** Join in the reader. Revisit only if two stores hurt doctor output.
6. **Album version sheet** — Contents-first vs full concatenated text. **Default: Contents-first.**
7. **Markdown-only for albums** — keep? **Default: yes.** A 38-record freeze without XeLaTeX is the cheap checkpoint before a schema or reorder.
8. **`PROJECT` / `AREA` kickers** — in this epic? **Default: yes**, small, and those PDFs currently lie with `NOTE`.

---

## 10. Governing decisions

Read at research time (`decisions:decision-rules-are-read-at-planning-time`):

- `decisions:prose-snapshots-are-archive-first` — extend the claim from prose notes to eligible print kinds; the freeze payload becomes species-specific.
- `decisions:prose-notes-are-owned-prose` — still zero bytes into prose; do not start writing catalogs into other live notes either.
- `decisions:cabinets-absorb-catalogs-at-render-time` — Snapshots cabinet stays derived.
- `decisions:reference-sources-are-preserved-write-once` — `projected.md` / `source.md` remain print input; they are not the authored archive.
- `decisions:album-tracks-are-stored-projections` — the live track page can change; the snapshot freeze is the members.
- `decisions:card-editors-cover-authored-type-fields` — `=` stays the species editor; snapshot is `gs` / cabinet / optional action row, never Schema.
- `decisions:q-and-ctrl-bracket-mirror-esc`
- `decisions:reference-ids-follow-file-stems`, `decisions:references-are-ingested-at-birth`, `decisions:reference-parent-is-projected-eagerly`
- `decisions:tree-notes-walk-sibling-rings` — archives stay out of rings.
- `decisions:open-pdf-writes-are-coordinated`, `decisions:code-copy-reads-render-time-catalog`
- `decisions:bob-cli-releases-ride-a-daily-train`

A later plan should request (via the memory-write flow) a new decision that **note snapshots are archive-first freezes of the print payload**, extending the prose record rather than editing it in place, plus glossary updates so “Prose Snapshot” becomes the prose species of a family **Note Snapshot**.

---

## 11. Recommended solution

Ship the prose snapshot *product* on every note that already has a dedicated `bob ref create` print kind. Freeze that kind's real reading object write-once (`SourceStore` / member bundle / single file, plus `projected.md`). Drive it with one family command and the `gs` sheet already in Bob Ledger Tools. Show history in the same derived folio cabinet, with a census that knows records from words. Join the 17 non-prose `ref/notes/` editions on day one. Leave ordinary notes, dailies, hubs, refs, and notebooks off the shutter.

That is smaller than “ALL”, larger than “copy the prose store onto albums”, and it matches how Bryan already reads his own vault.

---

## 12. Provenance and limits

Independent report for swarm suffix `__grk`. Peer reports from this swarm were not opened or read. Facts re-verified this turn: `NoteKind` in `classify.rs`; prose archive hook in `create.rs`; `cabinetSnapshotsApplies` prose gate; `ref/notes/` `source_note` census (27 editions); `.bob/prose-snapshots/` (five `sase_blog_contents` versions, 112K); `sase_blog.md` `type: [[project]]`; track edition `sase_blog_zettel_section_close_261211` (`source_note` a track path, 3 highlights); album edition `sase_blog_zettel_261208` (73 highlights). Highlight counts are frontmatter `highlights_count` on those notes, not a new measurement of PDF quality. No Obsidian UI was prototyped this turn. The figures were rendered and visually reviewed under the Highlights PDF config.
