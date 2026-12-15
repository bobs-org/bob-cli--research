# Snapshots for all note types: design research

Researcher: `mus` · 2026-12-15 · task `^all-notes-support-snapshots` in `~/bob/bob.md`

## The ask, in one paragraph

Bryan wants the prose-snapshot ability generalized: any note type that gets a custom
rendering when `bob ref create` targets it should also support snapshots. The task as
written is one sentence plus a `DEPENDS ON ^prose-note-snapshots` link. It names no
store, no CLI, no card, no diff, and no default for the reading copy. This report
critiques that thin spec, scopes what "all notes" should actually mean, and recommends
a unified design that stays intuitive, reliable, and beautiful.

## Sources consulted

- `~/bob/bob.md` `^all-notes-support-snapshots`, `^prose-note-snapshots`,
  `^zettel-albums`, `^equals-key-group` (`=s` snapshot sketch).
- `docs/prose.md` "Snapshots", `docs/highlights-create.md` "Vault note targets" and
  "Album editions", `docs/ref.md`, `docs/vault-git-sync.md` "Prose snapshots",
  `bob prose snapshot/snapshots/diff --help`, `bob ref create --help`, `bob --help`.
- Code: `src/native/prose/snapshots.rs`, `src/native/highlights_ref/create.rs`,
  `src/native/highlights_ref/note_snapshot/classify.rs`,
  `plan.rs`, `transclusion.rs`, `view.rs`, `album_projection.rs`.
- Memory: `decisions:prose-snapshots-are-archive-first`,
  `decisions:reference-sources-are-preserved-write-once`,
  `decisions:prose-notes-are-owned-prose`,
  `decisions:cabinets-absorb-catalogs-at-render-time`,
  `decisions:card-editors-cover-authored-type-fields`,
  `decisions:album-tracks-are-stored-projections`,
  `decisions:reference-parent-is-projected-eagerly`; glossary `Prose Snapshot`,
  `Prose Note`, `Record Note`, `Notebook`.
- Prior swarm outputs reused as ordinary sources (not peer reports for this round):
  `research:202612/prose_snapshot_editions/prose_snapshot_editions__final.md` and
  `__mus.md`, plus `research:202612/prose_albums_snapshots_guide/`.

## How things work today

**Prose snapshots are archive-first.** `bob prose snapshot NOTE -w` freezes the note's
exact bytes once, publishes a write-once folder under
`.bob/prose-snapshots/<stem>/<version-id>/` (`original.md` + `snapshot.json`), then
renders the Highlights PDF *from those frozen bytes* and files the reference note and
reading task through the normal intake. `-m/--markdown-only` keeps just the text. The
ordinal `vN` is display-only; the folder id is stable. `bob ref create` on a prose
note auto-archives the same way (warning, not refusal, when the archive fails). See
`decisions:prose-snapshots-are-archive-first` and `docs/prose.md`.

**Every vault note already gets a reading snapshot.** `bob ref create <vault-note>`
projects any member note to a dated PDF + reference note + reading task. `NoteKind`
in `classify.rs` is the taxonomy: `Ordinary`, `Prose`, `Area`, `Project`,
`TerminalProject`, `Album`, `Track`, `Record`. Area/project editions condense tasks,
logs, and `## Projects` catalogs; album/track/record editions print cards, rows, and
story order; prose gets the `PROSE` kicker and real footnotes; ordinary notes keep the
plain Obsidian projection. Same-day repeats refuse (`already captured`, `-f` rereads
as `<stem>__vN`); new-day repeats are ordinary dated creates. Only dot-directories,
`_conflicts/`, `xlib/`, `lib/`, `lit_review/`, and excluded dirs refuse.

**So the missing piece is the source archive, not the PDF.** For non-prose notes there
is no `.bob` copy of the exact input bytes, no `snapshots` inventory joining archive
with readings, no `diff`, and no Snapshots cabinet outside the Prose Card. The `ref`
reading already answers "what did I file to read"; nothing answers "what did this
note say, byte-exact, when I chose to keep it".

**Cards, cabinets, editors.** The Snapshots cabinet on the Prose Card is derived, never
a stored `## Snapshots` section (`decisions:prose-notes-are-owned-prose`,
`decisions:cabinets-absorb-catalogs-at-render-time`). `gs` opens the Snapshot sheet;
`=` is the species-editor key and every authored type-specific key needs a typed `bob`
op (`decisions:card-editors-cover-authored-type-fields`). The cancelled `=s` sketch
(snapshot) and `=S` (beats sheet) point at the same `=`-editor home.

## Critique: good idea, thin spec

Snapshots for more than prose are a good idea. Bryan already hand-versions posts, and
the same impulse applies to notebooks (field logs), records (facts under test), and
area/project notes before a big triage or quarterly reset. A chosen, named, immutable
copy with a discoverable cabinet beats ad-hoc `stem_v2.md` siblings and beats digging
through vault git from Obsidian.

But the one-sentence spec ("any custom-rendering type should support snapshots?!")
would, built literally, create six traps:

1. **It conflates two snapshot concepts.** The source archive (write-once bytes) and
   the reading edition (dated PDF + task) are different objects with different
   lifecycles. For prose the swarm already split them; the same split must hold
   everywhere. A task-note snapshot filed as a reading task by default would pollute
   the reading queue the way prose filing would have.
2. **Not all `NoteKind`s deserve the same snapshot.** Authored notes (prose,
   notebooks, records, ordinary notes) version cleanly. Task-state notes
   (area/project, daily/period) version task checkmarks, lanes, and generated
   catalogs — useful before a reset, noisy as a daily habit. Generated notes (album
   tracks as stored projections per `decisions:album-tracks-are-stored-projections`)
   should not be snapshotted directly at all; snapshot the album. Library notes
   (`ref/`, `lib/`, frozen history) and excluded dirs must refuse.
3. **The store name does not generalize.** `.bob/prose-snapshots/<stem>/` is correct
   for prose and wrong as a home for area snapshots. Either the new store is unified
   (one namespace, kind recorded in the manifest) or prose keeps its store and the
   new store covers everything else — but shipping per-kind stores
   (`.bob/area-snapshots/`, `.bob/record-snapshots/`, …) fragments history, doctor
   checks, git rules, and completion for no benefit.
4. **The CLI has no home for "any note".** `bob prose snapshot` refuses non-prose
   (`not-prose`) by design. Duplicating `snapshot/snapshots/diff` under every noun
   (`bob areas snapshot`, `bob notebooks snapshot`, …) is sprawl that breaks the
   noun-membership rule in `cli_rules.md`; stuffing everything under `bob prose`
   lies about the noun. A unified entry point needs a stated membership rule.
5. **Diff does not generalize for free.** `bob prose diff` groups by prose sections
   and ignores bob-owned section renumbering. That model is wrong for task notes
   (checkbox churn, condensed logs, Scheduled/Waiting-on lanes) and for albums
   (index order, hidden-note filtering, `-C/-U/-S` flags change the projection).
   A byte diff of source Markdown on a project note reads as noise; a diff of the
   projected reading misleads about what was actually kept.
6. **Volume and retention.** Prose versions already accumulate with no pruning (the
   accepted cost in the archive-first decision). Daily/period and area notes churn
   orders of magnitude faster. A literal "snapshot anything, same-day repeats take
   `_N`" rule invites hundreds of near-identical area snapshots with no discovery
   story and real git-sync weight.

None of this kills the feature. It scopes it: build one unified source archive for
authored and task-state notes, with kind-aware reading defaults and kind-aware diff,
and explicitly defer or refuse the generated and library kinds.

## What "all notes" should mean

| Kind | Snapshot the source? | Reading copy default | Notes |
| --- | --- | --- | --- |
| Prose (`[[prose]]`) | Yes, exists | Snapshot + task (keep) | Unchanged; canonical precedent |
| Notebook (`[[notebook]]`) | Yes, first to add | Markdown only | Closest to prose: authored bullets, no tasks; highest value, lowest risk |
| Record (`[[record]]`) | Yes, second | Markdown only | Authored facts + notes; snapshot the record, never the album's projection of it |
| Ordinary note | Yes | Markdown only | Vault notes with no type; plain projection path already exists |
| Area / project (incl. terminal) | Yes, with care | Markdown only | Useful before resets/triage; diff must be task-aware; never auto-file a reading task |
| Daily / period notes | Defer | — | Churn too fast, task-state semantics unclear; revisit only with retention story |
| Album (`[[album]]`) | Defer | — | Edition already exists via `ref create`; source archive of the album note is low value until notebooks/records land |
| Track (stored projection) | Refuse | — | Generated file with one writer (`decisions:album-tracks-are-stored-projections`); snapshot the album instead, with a teaching refusal |
| Ref / `lib/` / `xlib/` / frozen history / excluded dirs | Refuse | — | Library outputs, not sources; existing exclusion list already refuses most |

The task's "custom rendering" test is therefore necessary but not sufficient: every
included kind has a custom rendering, but track/album/daily also do and should still
be deferred or refused for the reasons above.

## Options considered

| Option | Shape | Verdict |
| --- | --- | --- |
| A. Literal: extend `bob prose snapshot` to every `NoteKind` | Same store, same flags, `not-prose` deleted | Reject: store name lies, CLI noun lies, task-note defaults wrong |
| B. Per-noun clones (`areas snapshot`, `notebooks snapshot`, …) | N stores or one store, N CLIs | Reject: CLI sprawl, N cabinets/sheets to keep in sync, violates prefer-one-writer |
| C. Rely on `ref create` dated readings only | No source archive for non-prose | Reject: no byte-exact history, no diff, no markdown-only checkpoint; repeats the mistake the prose swarm already rejected |
| D. Sibling version files (`stem_v1.md`) | Visible copies + links | Reject: stem collisions, index/search noise, the ad-hoc naming problem being solved |
| E. Unified source archive + kind-aware CLI/cabinet/diff (recommended) | One store, one writer, per-kind defaults | Accept: one mechanism, honest UX per kind |

## Adjustments to the requirements (every departure called out)

| Task requirement | Disposition |
| --- | --- |
| Any custom-rendering type supports snapshots | **Scoped, not literal.** Include prose (exists), notebooks, records, ordinary, area/project. Defer daily/period and album; refuse tracks, refs, library, excluded. |
| Implies `bob ref create` + copy pattern | **Keep the archive-first reversal** from `decisions:prose-snapshots-are-archive-first`. Freeze bytes → publish write-once → render reading from frozen bytes. Never copy after rendering. |
| Silent on reading default | **Kind-aware default.** Prose keeps Snapshot + task. Every newly included kind defaults to Markdown only; filing a reading stays an explicit opt-in per snapshot. This inverts nothing for prose and avoids queue pollution everywhere else. |
| Silent on store | **One new unified store** (name at plan time, e.g. `.bob/note-snapshots/`), with `kind` in the manifest. Keep `.bob/prose-snapshots/` working (read + doctor + `--print` + `diff`) and unify the read path (`snapshots` lists both, prose rows identical). Migrate prose writes only when the plan proves zero-downtime rename hooks + git-rule migration; otherwise keep two stores behind one read API permanently. |
| Silent on CLI | **One new entry point** with a stated membership rule ("any member vault note except the refused kinds"), e.g. `bob note snapshot/snapshots/diff` or `bob snapshots` — exact noun at plan time under `cli_rules.md`. Keep `bob prose snapshot/snapshots/diff` as permanent hidden aliases with byte-identical behavior for prose (never hard-rename). |
| Silent on cards | **One Snapshots cabinet per included card family**, derived (no stored catalog in task notes either — task bodies are live lanes, not owned catalogs). Prose cabinet unchanged. Notebook/record/area/project cabinets follow the same quiet-folio look: count + age + drift, newest first, `md only` vs reading chips. |
| Silent on diff | **Kind-aware diff.** Prose keeps the section model. Notebooks/records/ordinary reuse it (headings + bullets fold the same way). Area/project diff is task-aware: group by lane/section, checkbox transitions as moves not delete+add, condensed logs ignored, generated catalogs excluded. Album/track diff stays out of v1. |
| `=s` sketch (from `^equals-key-group`) | **Adopt with the editor rule.** Snapshot is a named action surfaced three ways per card: card button, command palette/mode entry, and the `=`-editor Snapshot row (`=s` as its shortcut, `gs` as the global door where free). No bare-key-only design; each card's `=` editor owns its Snapshot row per `decisions:card-editors-cover-authored-type-fields`. |

## Recommended solution

### Store: one unified write-once archive

- New store root (plan-time name; `.bob/note-snapshots/` is the working proposal):
  `<root>/<stem>/<version-id>/original.md + snapshot.json`, same version-id grammar
  (capture minute + 12 hex digest), same manifest fields plus `kind` (`prose`,
  `notebook`, `record`, `note`, `area`, `project`) and the same `mode`
  (`reading` / `markdown_only`). Same immutability, digest-verify-on-read,
  `.tmp`-stage-then-rename, per-note lock, and vault-git `-text` discipline as
  prose. Doctor covers both stores; missing git-rule lines warn per store.
- Terminal projects snapshot as `project` (eligibility variant only, matching
  `classify.rs`). Records snapshot even when the parent album does not resolve
  (falls back to the ordinary-note projection, same as `ref create`); the manifest
  records the fallback.
- Refusals mirror prose (`label-multiline`, `note-not-found`, `conflict-copy`,
  `unreadable`, `stale-text`, `store-busy`, `history-unreadable`, `not-kept`) plus
  `not-snapshot-note` (track, ref, library, excluded, daily/period while deferred)
  with a teaching hint naming the right action (snapshot the album; read the dated
  edition; not available for daily notes in v1).
- Unchanged text mints nothing (names the existing version); labels are one-line
  and immutable; no prune/delete/restore-in-place in v1 (restore = freeze current,
  then apply old body — same as prose).

### CLI: one writer, kind-aware, JSON from day one

```bash
bob note snapshot AREA_PROJ_NB_REC  -w              # markdown-only checkpoint
bob note snapshot AREA -l "before reset" -w          # labelled
bob note snapshot NOTE --read [-P parent] -w        # explicit reading copy
bob note snapshots [NOTE]                            # unified inventory
bob note snapshots NOTE --print v2 > old.md
bob note diff NOTE [FROM] [TO]                       # kind-aware diff
```

- Preview-by-default with `-w` (matching `extract`/`inline`/`prose snapshot`),
  `-e/--expect`, `-l/--label`, `-P/--parent` (reading mode only), `-f human|json`,
  `-s/--snapshot`, `-a/--again`, `-r` recovery where meaningful. Exact flags settle
  at plan time under `cli_rules.md` (alphabetical options, short aliases, excellent
  `-h`, hidden-alias permanence for every `bob prose snapshot*` spelling).
- Reading mode reuses the existing intake: same parent resolution (newest reading's
  parent, else the create resolver), same `earlier:` lineage, same `-C/-M/-U/-S`
  projection flags passed through, same `queued` / `elsewhere` / `busy` states.
  The only deliberate asymmetry with prose: `--read` is opt-in everywhere except
  prose, where the sheet keeps Snapshot + task as the Enter default.
- `bob ref create <non-prose-note>` also archives source bytes first (as it already
  does for prose), so one history exists regardless of entry point. A dry run names
  the version it would keep. Archive failure warns and continues with the PDF (same
  contract as prose), except `-o` outside the library skips the archive.

### Editor and card UX (the beauty budget)

- One named action ("Snapshot note"), three doors per included card: card button,
  command palette/mode entry, and the `=`-editor Snapshot row with `gs` as the
  global shortcut. The sheet mirrors the prose Snapshot sheet: label field focused,
  dry-run truth before commit (next version, word/bullet/task delta, resolved
  parent, same-day `__vN` when reading), two explicit buttons with consequence
  lines. For non-prose the primary button is **Markdown only** and the secondary
  is **Snapshot + reading task** — the reverse emphasis of prose, stated in plain
  words so the outcome is never ambiguous.
- Snapshots cabinet per card, same quiet folio as prose: closed header (count,
  latest age, drift), newest-first rows (ordinal + date, label, delta, reading chip
  `✓ N notes` / `○ to read` / `md only`), primary row opens the read-only version
  sheet (Full text / Changes since, copy/export, `[`/`]` to step). Mounts only when
  history exists; rank above Outline where prose set the precedent, or the card
  family's equivalent non-disruptive slot (plan verifies each card's existing rung
  and `--` behavior, same as the prose rank-58 check).
- Plain-Markdown readers still see nothing stored in the note: cabinets stay
  derived, per `decisions:cabinets-absorb-catalogs-at-render-time`. No hand edits,
  no `## Snapshots` section in task notes.

### Reliability contract (turn these into tests)

| Situation | Required outcome |
| --- | --- |
| Buffer save fails | Nothing written; never archive stale disk bytes |
| Note edited during render | Archive keeps frozen bytes; live note untouched; PDF matches archive |
| Render/intake fails | Version kept; typed failure + Retry from frozen input |
| Double-click / retry after lost response | One version, at most one reading task |
| Archive unverifiable or store busy | No success claimed; no reading task created |
| Track / ref / library / excluded target | Teaching refusal, exit 2, nothing written |
| Daily/period target (v1) | `deferred` refusal naming the v1 included kinds |

## What to build first

1. Unified store + `bob note snapshot -m` (markdown-only) for notebooks, then
   records, then ordinary, then area/project — in that order. Each kind ships with
   its cabinet + version sheet + `--print` before the next kind starts.
2. Kind-aware `diff` (section model for authored kinds; task-aware for
   area/project).
3. `--read` delegation to the existing intake as a follow-up, not in the MVP.
4. `bob ref create` auto-archive for the newly included kinds (same contract as
   prose).

## Open questions for the plan

- Exact unified store name and whether prose writes migrate or stay dual-store
  behind one read API (rename-hook + git-rule migration risk vs permanent two
  stores).
- Exact CLI noun (`bob note …` vs `bob snapshots …`) and its stated membership rule
  under `cli_rules.md`; confirm no collision with `capture-*` frozen names.
- Cabinet rank per card family (verify each card's existing rungs like the prose
  rank-58 check) and mobile/split-pane behavior for old versions (read-only sheet
  first, same as prose).
- Whether area/project snapshots need a retention or cap story before daily/period
  notes can be reconsidered (currently: no).
- Whether snapshot labels also accept `--message` from agents (proofread/rewrite
  flows) or stay interactive-first.

## Bottom line

Build it, but not literally as written. The one-sentence "every custom rendering
gets snapshots" is directionally right and mechanically wrong: tracks, library
notes, and daily churn must be excluded or deferred, task notes need markdown-only
defaults and a task-aware diff, and the store and CLI need one unified home instead
of N clones. Ship a unified write-once archive with kind-aware defaults behind one
writer, one cabinet pattern per card, and the same archive-first reliability prose
already paid for. That keeps the feature instant, offline-safe, and beautiful —
and leaves the heavy print pipeline for the day Bryan actually wants to read the
frozen text in Highlights.
