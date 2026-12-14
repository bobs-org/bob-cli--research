# Prose-note snapshots: design research

Researcher: `mus` · 2026-12-14 · task `^prose-note-snapshots` in `~/bob/bob.md`

## The ask, in one paragraph

Bryan wants versioned snapshots of prose notes (v1, v2, …): a `=` action in
the prose-card editor that freezes the current Markdown, a "Snapshots" cabinet
in the prose card that lists previous snapshots, and an implementation that
reuses `bob ref create` (with `-f reread` when needed), with an opt-out so a
snapshot does not always file a new ref reading task. The parallel
`better-prose-notes` requirement phrases the same need as "versioned files
created and linked via a new cabinet". This report critiques that plan and
recommends a cheaper, more reliable shape.

## Sources consulted

- `~/bob/bob.md` `^prose-note-snapshots`, `^better-prose-notes`,
  `^builtin-zettel-prose-support`, `^zettel-albums` (the sibling epic this
  work may parallel).
- `docs/prose.md`, `docs/ref.md`, `docs/highlights-create.md`
  (vault-note snapshot route), `docs/books.md` (Chapters cabinet),
  `bob ref create --help`, `bob prose --help`.
- Memory: `decisions:prose-notes-are-owned-prose`,
  `decisions:cabinets-absorb-catalogs-at-render-time`,
  `decisions:album-tracks-are-stored-projections`;
  glossary `Prose Note`; roster scan for prose/ref/cabinet/snapshot
  decisions.
- `bob-plugins/plugins/bob-articles/src` (prose editor ownership) and the
  vault layout (`~/bob`, `ref/`, `sase_blog*` version files).

## How the pieces work today

**Prose notes** are author-owned free-form Markdown (`type: [[prose]]`,
`[[article]]` legacy alias). bob owns section numbers and layout, never words
(`decisions:prose-notes-are-owned-prose`). A prose note holds no `#task`,
`^prj`, or `^ref`. It has a required one-line `summary:` (≤140 chars).

**`bob ref create <vault-note>`** does not version prose. It renders a
*reading* snapshot: a projected PDF filed under `lib/`, a reference note
under `ref/`, and a reading task parented to an area/project, committed and
pushed through the intake locks. Repeats are governed by the reread family:
same-day second snapshot refuses (`already captured` / `already queued`
unless `-f`); bare `-f` files `<stem>__vN` beside earlier readings with an
`earlier:` lineage list; `-f overwrite` replaces in place. Dry runs list
`earlier:` readings and nag about still-`ready` zero-highlight readings.
The whole pipeline assumes pandoc + XeLaTeX, intake locks, pulls/pushes, and
a human who later *reads* the output in Highlights.

**Cabinets** render bob-owned stored catalogs at render time; the stored
callout stays byte-for-byte bob's and nothing hides without a working cabinet
(`decisions:cabinets-absorb-catalogs-at-render-time`). Precedents: the
`## Notebooks` catalog (`bob notebooks sync` owns content, Bryan owns
position), the reference-note `## Chapters` catalog absorbed into a Chapters
cabinet, and album tracks as stored read-only projections with one writer
(`bob albums sync`).

**Editors:** prose formatting is CLI-owned; the Obsidian plugin sends the
buffer to bob and applies returned line edits as one undoable transaction.

## Critique: good idea, wrong reuse

Snapshots are a good idea. Bryan already hand-versions (`sase_blog_v1_draft.md`,
`sase_blog_0_legacy_notes.md`), which proves the need and proves the current
answer (sibling files with ad-hoc names) does not scale: no ordering, no
provenance, no discovery surface. A first-class snapshot answers "what did
this say yesterday / before the agent rewrite / before I cut that section"
without reaching for git. It also composes with the zettel-album work: frozen
v1/v2 drafts are exactly what a writing workflow wants to keep beside a live
note.

But routing snapshots through `bob ref create` as the storage mechanism is
the wrong reuse, for four reasons:

1. **Wrong cost.** Every snapshot would pay the heaviest pipeline bob has:
   projection, pandoc, XeLaTeX, intake locks, pull/commit/push, PDF
   companions. A writer mid-draft wants a ~50 ms freeze, not a print job.
   Capture-latency budgets exist precisely because editor paths must stay
   cheap.
2. **Wrong semantics.** `ref create` files something *to be read*: a library
   note, a reading task in a lane, `earlier:` lineage, unread-hints. A prose
   snapshot is something *already written* at a point in time. Filing a
   reading task per draft pollutes the reading queue with self-assignments,
   and the `earlier:`/reread family (`<root>__vN`, `ready` + highlight counts)
   answers "which reading is next", not "what did v2 say".
3. **Wrong default.** The plan makes "file a ref task" the default with an
   opt-out. It should be the reverse: snapshotting a draft you are actively
   writing should never enqueue you to read it. The reading-task side effect
   needs an explicit opt-in per snapshot ("also file for reading"), not a
   flag to suppress the default.
4. **Wrong storage.** `ref/` is the indexed reading library; snapshot copies
   do not belong in the library index, the `ref list` queue, or `ref find`
   results. They belong beside (or beneath) the prose note, excluded from
   scans the way `_conflicts/`, `xlib/`, `lib/` and generated pages already
   are.

A smaller point: triggering "with the `=` keymap" underspecifies the UX.
`=` needs a stated mode, a command-palette/command-mode name, a card button
for discoverability, and a conflict check. A bare key is not a design.

## Adjustments to the requirements

1. **Split the feature in two.** (a) *Prose snapshots*: cheap local Markdown
   freezes with a Snapshots cabinet. That is the feature being asked for and
   should stand alone. (b) *File-for-reading*: an explicit opt-in that pipes
   one frozen snapshot through `bob ref create` exactly once. Do not build
   (b) into the snapshot path; call it from the snapshot command when asked.
2. **Invert the ref-task default.** Snapshots create no ref note, no PDF, no
   reading task unless the user passes `--read` / presses the explicit
   file-for-reading action. Delete the "opt-out of the default task"
   requirement; replace it with "opt in to filing".
3. **Do not store snapshots as ref rereads.** No `<root>__vN` family, no
   `earlier:` list, no `ready` status for snapshots. Snapshots get their own
   namespace and catalog (below).
4. **Do not gate on the zettel-album epic.** The task notes say this can run
   in parallel with `bob-cli-x5` "as much as possible (but not more so)".
   Keep it that way: snapshots touch prose notes + one cabinet and need no
   album schema. The only shared surface is the cabinet look, so coordinate
   on visuals, not on implementation order.
5. **Name the keybinding fully.** If `=` is wanted, specify mode + fallback
   (command-mode entry, card button) rather than shipping a bare key.

## Options considered

| Option | Store | Read path | Verdict |
|---|---|---|---|
| A. Status quo: `ref create` per snapshot | PDF + ref note + task | Ref Card / Highlights | Reject: cost, queue pollution, wrong semantics (§above). |
| B. Git history only | commits | `git log` | Reject as the feature: invisible in Obsidian, no per-snapshot note, no cabinet. Keep git as the durability backstop, not the UX. |
| C. Sibling version files (`stem_v1.md`) | vault root beside note | links | Reject: stem collisions, scan/index noise, ad-hoc naming is the problem being solved. |
| D. Snapshot subdir + owned catalog + cabinet (recommended) | `<note>.snapshots/` w/ catalog | Snapshots cabinet | Accept: cheap, discoverable, follows Notebooks/Chapters precedents. |
| E. `_generated/` projections | generated dir | Track-style page | Reject: snapshots are source Markdown to diff/restore, not rendered projections. |

## Recommended solution

### Storage

- Each prose note `path/to/stem.md` owns a sibling directory
  `path/to/stem.snapshots/` (exact name TBD; alternatives:
  `path/to/.snapshots/stem_*` if dot-directories prove friendlier to
  existing exclusion rules — verify against the `excluded-directory`
  list and the sync-exclusion doc before building).
- One snapshot is one file:
  `stem_YYYYMMDD[_N].md` (`BOB_NOW`-driven date; `_2`, `_3` on collision,
  same convention as `ref create` naming). Content is the byte-exact
  Markdown copy plus a small frontmatter provenance block
  (`snapshot_of`, `snapshot_at`, `source_sha256`, optional one-line
  `message:`), never reformatted.
- The prose note carries a bob-owned stored `## Snapshots` catalog
  (newest first: link, date, word count + delta vs. current, message),
  maintained by exactly one writer (`bob prose snapshot` / `bob prose sync`),
  rendered by the new Snapshots cabinet per
  `decisions:cabinets-absorb-catalogs-at-render-time`. No hand edits to the
  catalog; scanners skip the snapshot dir like other generated/skip paths.
- Snapshots are committed with the note in one commit (cheap text, no PDF,
  no locks beyond the normal vault write path).

### CLI

New subcommand (per CLI-rules conventions; exact flags at plan time):

```bash
bob prose snapshot <NOTE> [-m "cut the lede"] [--read [-P parent]]
```

- Default: freeze Markdown, append the catalog row, commit. No PDF, no ref
  note, no task. Sub-second, offline-safe.
- `--read`: after freezing, run the equivalent of
  `bob ref create <snapshot-file>` once (vault-note route with explicit `-P`
  when needed). This is the only path that creates library state, and it
  says so.
- Refusals reuse existing prose codes (`not-article`, `holds-tasks`,
  `holds-anchor`, `excluded-directory`); same-day repeats never refuse —
  they take the next `_N` suffix, because two drafts in one day is normal
  for prose (unlike print snapshots).

### Editor / card UX (intuitive and beautiful)

- One named action ("Snapshot prose note"), surfaced three ways: Prose Card
  button, command-mode/palette entry, and the `=` keybinding as a shortcut
  for that action (with a stated mode and a conflict check), not as the
  action's identity.
- The action prompts for an optional one-line message (empty is fine) and
  confirms with the frozen name — never a silent write.
- The Snapshots cabinet lists newest first with date, word-count delta, and
  message; each row offers *Preview*, *Diff vs. current*, and *Restore as new
  snapshot* (restore never overwrites the live note; it freezes the current
  note first, then applies the snapshot body). No in-place revert.
- Keep the cabinet visually consistent with the Chapters/Notebooks cabinets;
  plain Markdown readers still see the stored `## Snapshots` list.

### Reliability notes

- Atomic write (temp + rename), byte-exact body, SHA recorded, idempotent
  rerun yields the next suffix rather than clobbering.
- Snapshot dir excluded from prose scans, capture routing, library indexes,
  and sync-exclusion hazards; verify each exclusion explicitly during the
  plan (this is the likeliest bug farm).
- JSON output for the snapshot command from day one so the plugin and
  command-mode share one contract; add the usual dry-run/preview before
  write.

## What to build first

1. `bob prose snapshot` (freeze + catalog + commit) with tests.
2. Snapshots cabinet rendering the stored catalog.
3. Editor action (`=` + button + command entry) calling it.
4. `--read` delegation to `bob ref create` as a follow-up, not in the MVP.

## Open questions for the plan

- Exact snapshot directory name and its interaction with Obsidian sync
  exclusions and the `excluded-directory` refusal list.
- Whether snapshot messages also accept a `--message` from agents
  (proofread/rewrite flows from `better-prose-notes`) or stay interactive.
- Cabinet placement relative to future zettel-album surfaces (coordinate
  visuals only).

## Bottom line

Build prose snapshots, but build them as cheap Markdown freezes with an
owned catalog and a cabinet — not as `ref create` rereads. Make "no reading
task" the default and filing-for-reading an explicit opt-in. That keeps the
feature instant, offline, and beautiful, follows the Notebooks/Chapters
single-writer precedents, and leaves the heavy print pipeline for the day
Bryan actually wants to read a draft in Highlights.
