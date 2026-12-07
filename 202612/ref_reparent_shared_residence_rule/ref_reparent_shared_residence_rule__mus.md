# Easier ref-task reparenting: research and recommended design

Scope: make it much easier to reparent ref tasks — the user's proposal is a
new `bob ref reparent` command for the core operation, plus automatic
reparenting of the ref note when its reading task is moved (e.g. via
`Ctrl+Shift+M` in Obsidian). This report critiques that plan, maps the
current machinery, and recommends a concrete shape.

## Terms (read via `sase memory read`)

- **Reference note**: `type: "[[ref]]"` file under `ref/`; holds no open
  tasks; shows its reading task through a managed embed one blank line below
  the H1. Frontmatter `parent` is projected from where the reading task lives
  (a `done/` archive maps to that file's `parent:`).
- **Reference task / reading task**: the single source-level `#task #ref`
  checkbox in the reference's parent (area, project, or inbox) note, with a
  trailing `^ref-<slug>` block ID (`-vN` for rereads). Legacy in-note `^ref`
  trackers are the v1 shape.
- **Task relation**: directed link on `LINKS:` / mirrored `LINKED FROM:`; inert
  unless labelled. Distinct from a Pomodoro task link.

## Governing decisions (from `sase memory read roster:decisions`)

- `decisions:reference-ids-follow-file-stems` — a reference's recorded `id`
  equals its note stem (`_N` suffix only for collisions). `bob ref rename`
  re-keys the id; the `^ref-…` block ID stays so Today, Task Links, and
  Depends-On links keep working.
- `decisions:reference-renames-keep-identity` (partly superseded) — rename
  preserves `id`/`^ref` identity; V1 refuses annotated/legacy/intake refs.
- `decisions:task-move-never-advances-the-walk` — `Ctrl+Shift+M` never advances
  the `]s` walk; it follows the moved task and parks the walk.
- `decisions:recurring-occurrences-walk-when-due` — schema 13 retired
  REFERENCES; refs use ordinary groups. `decisions:review-walk-is-tiered` puts
  REFERENCES in the shared queue.
- `decisions:task-lanes-are-sticky`, `decisions:projects-block-from-prj-line`,
  `decisions:unblocked-tasks-are-offered` — lanes/blocking semantics any move
  must preserve.
- `decisions:open-pomodoro-names-follow-task-links` — writers keep open names
  in agreement; `bob task reconcile` repairs names, never task fields.
- `decisions:mac-capture-is-a-thin-client` — Mac Capture never parses notes or
  writes the vault; it renders what `bob` returns.
- `decisions:reference-sources-are-preserved-write-once`,
  `decisions:references-are-ingested-at-birth` — reparent must not touch the
  write-once source store or the ingest path.
- `decisions:album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`
  — the closest UX precedent: sibling reorder is cheap, structure change is an
  explicit named-destination gesture with preview. Reparent is a structure
  change and should look like one.

## Current state: what "reparent" means today

A modern (v2) ref note has three coupled pieces of residence state:

1. The reading-task line in the parent note, e.g.
   `- [*] #task #ref [[ref/blogs/managed_agents|Title]] [fresh:: …] ^ref-managed-agents`
   in `sase.md` (observed in the live vault).
2. The ref note's frontmatter `parent: "[[sase_ref]]"` (observed:
   `parent: "[[sase_ref]]"` on `ref/papers/ea_graph.md`, whose
   `bob ref show -f json` reports `"parent":"sase"` from residence).
3. The managed embed in the ref-note body, one blank line below the H1:
   `![[<task-path-without-md>#^<id>]]` (see `src/native/ref_tasks/embed.rs`
   `find_managed_embed`, and `docs/highlights-ref-sync.md` §"Reading tasks in
   parent notes (v2)").

The sync engine is the authority on the coupling
(`src/native/highlights_ref/reading_plan.rs`,
`src/native/highlights_ref/sync.rs`, `src/native/highlights_ref/projection.rs`,
`src/native/ref_library/mod.rs`):

- `parent` is **rendered from residence and excluded from the sync snapshot**
  (`projection.rs`: "parent never joins the sync snapshot"), so refiling the
  task repoints the parent "without reading as a two-sided edit".
- The embed is healed when missing, stale, or deleted; authored material
  around the slot is preserved.
- `ref_library/mod.rs` reports `parent_mismatch` ("frontmatter parent …
  ≠ residence …; the next scan sets it") and derives the `list`/`show` row
  `parent` from **residence when a v2 task is selected**, else frontmatter.
- `close_date`, status, `blocked`/`blocked_by`, and the reading lane all key
  off the selected task line (`src/native/ref_library/status.rs`,
  `docs/ref.md` §"Reading state").

Consequences verified against code and docs:

- **Hand-editing `parent:` alone never reparents.** The next scan resets it to
  the residence. This is by design (single source of truth), but it makes the
  current UX feel broken: the most discoverable edit is a no-op.
- **Moving the reading task *does* reparent, but lazily.** Both
  `bob task move` and the Obsidian `Ctrl+Shift+M` path move the task line and
  repair block links (including `![[dest#^id]]` embeds when the ref note is in
  the repaired set — `docs/task-move.md` §"Identity and reference repair"
  explicitly lists `ref/` among repaired notes). Frontmatter `parent`,
  however, is **not** repaired: `src/native/task_move/transplant.rs`
  `hidden_markdown_indexes` puts frontmatter lines in the hidden set, and
  `repair_moved_fragment` only rewrites wiki/markdown links plus dependency
  metadata. So after a move the row reads from the new residence (correct in
  `list`/`show`) while the stored `parent:` stays stale until the next
  `bob ref scan` / `bob tick` heals it. `bob ref doctor` currently shows zero
  `parent_mismatch` rows in a clean vault, confirming the heal converges — but
  there is a stale window, and neither mover tells the user a heal is pending.
- **The Ref Card `=` editor refuses `parent` edits**
  (`plugins/bob-navigation-hotkeys` docs `docs/ref-card.md`: "any edit to
  `id`, `status`, `parent`, `ref_type`, pointers, hashes, or
  `pipeline_version` — is refused"). The File-name row even teaches
  `bob ref rename <stem> <NEW>`; there is no equivalent teaching for
  reparenting. Users who open the card looking for "move this reading to
  another project" hit a wall.
- **The Obsidian move planner knows nothing about refs.**
  `plugins/bob-navigation-hotkeys/src/250-task-move.js`
  `planTaskMoveAcrossFiles` rewrites `[[note#^block]]` links and Depends-On
  IDs across `otherContents`, but has no `ref`/`parent`/`embed` concept
  (grep for `ref` in that file hits only `referenceOptions`/`prefix`).
  Whether the embed is repaired depends on whether the caller included the ref
  note in `otherContents`; the `parent:` field is never touched. So
  `Ctrl+Shift+M` on a reading task today is a task move plus, at best, a link
  repair — not a reparent.

## Critique of the proposed plan

The user's two-part plan — (1) a `bob ref reparent` command owning the core
operation, (2) reuse of that logic to auto-reparent on task move — is the
right shape. Critique and adjustments:

**What is good.**

- A noun-scoped command under `bob ref` follows the CLI rules (nest only under
  a noun with a stated membership rule; `bob task <verb>` is reserved for
  vault-wide task-line rewrites, while this operation is ref-membership-scoped
  even though it moves one task line). It also matches the `bob ref rename`
  precedent: rename owns the file-stem/id coupling, reparent should own the
  residence/parent/embed coupling.
- Reusing one core for CLI + auto-heal avoids the two-engine drift that
  produced today's stale window (task-move repairs links; scan heals parents;
  neither owns the whole invariant).
- Not touching the PDF marker is correct and should be an explicit guarantee:
  residence is excluded from the sync snapshot, so reparent needs no
  `--write-pdf` path and is safe for annotated refs (unlike rename V1, which
  refuses them).

**What needs adjusting (requirements changes).**

1. **Do not build reparent as "move + later scan". Build it as one guarded
   commit.** A thin wrapper that runs `bob task move` then `bob ref scan`
   would be two commits, a stale window, and a scan that may do unrelated
   work or hit dirty-guard refusals on other PDFs. The core must move the task
   line, set `parent:`, and repoint the embed **atomically in one
   `bob_sync.lock`-guarded write** reusing the task-move planner plus the
   ref-sync writer's residence-only allowance
   (`reading_execute.rs::frontmatter_change_is_residence_only`).
2. **`bob task move` should auto-reparent; `bob ref reparent` should be the
   ergonomic resolver over the same core — not two cores.** When the task-move
   engine detects that a moved block is a selected reading task (exactly one
   open v2 candidate for that ref), it should apply the ref-note edits in the
   same commit. `bob ref reparent REF PARENT` then becomes: resolve REF →
   reading task → source note, validate destination, call the shared core.
   This satisfies "use that same logic to automatically re-parent" without a
   plugin-spawned `bob` or a second commit.
3. **Scope the MVP to open v2 reading tasks; refuse the rest with guidance.**
   Closed/archived tasks (`done/`), multiple-open ambiguity
   (`multiple_open_ref_tasks`), legacy v1 trackers (point at
   `bob ref migrate-tasks`), intake-queued PDFs without notes, and annotated
   vs unannotated need explicit refusal tables. Do not silently pick a winner
   among ambiguous tasks, and do not move archived tasks (that is
   `bob task restore` territory).
4. **Do not move annotation follow-ups.** Existing follow-up tasks stay where
   they are; only the *default* for future unqualified follow-ups changes
   (they file into the reading task's residence —
   `docs/highlights-ref-sync.md`). Moving existing follow-ups would rewrite
   unrelated work and break the "reparent changes one membership" invariant.
   Document this loudly; it will be the most-asked question.
5. **Handle rereads as families, one note at a time.** A `(vN)` reread has its
   own task and its own `earlier:` lineage. Reparenting the family root must
   not drag rereads along implicitly. Support repeat invocation per ref, and a
   batch form for "these N refs → one parent" (the common topic-refile case),
   but never "this ref + all its rereads" as a default.
6. **Type inheritance is not free.** Moving a task to a note with a different
   `task_type:` chain relocates its live Task Link via the D8 rule
   (`docs/task-move.md` "Moving a task … relocates its live Task Link").
   Reparent must surface `relocated[]` exactly like `task move -f json` does,
   and refuse nothing on type grounds (type creations always apply) while
   reporting the relocation. This is the subtlest behavior to preserve.
7. **Keep `bob ref rename` and `bob ref reparent` orthogonal.** Rename changes
   stem/paths/id; reparent changes residence/parent/embed. A combined
   "move + rename" is out of scope for V1; the two commands compose by running
   sequentially (order-independent, since rename keeps `^ref` and reparent
   keeps `id`/stem).

## What the core operation must do (checklist)

For one ref note `R` with selected reading task `T` (`^ref-<slug>`) in source
note `S`, destination parent note `D`:

- Validate: `R` resolves unambiguously (same resolver as `show`/`rename`:
  path, stem, id, URL, arXiv/DOI, exact title); exactly one open v2 task;
  `D` is an area or eligible project (existing `## Tasks`, or area gets one
  appended; closed `^prj`/Done/Canceled refuses with the reopen hint, matching
  `task move` and `capture-targets`); `S ≠ D`; `D` not under `done/` (source
  under `done/` only via restore); destination block-ID collision gets the
  next suffix (CLI) — the Obsidian path uses refuse-on-collision so authored
  destination IDs stay stable.
- Move `T`'s block (with children, reqs, drawers, managed Depends-On/BLOCKS/
  LINKS lines, logs) to the end of `D`'s `## Tasks` intake, preserving status,
  priority, schedule, `[fresh::]`/`[keeps::]`/`[unblocked::]`, tags, and
  without stamping freshness or running reconcile (same as `task move`).
- Rewrite canonical `[id::]` and exact `[dependsOn::]` tokens to the new path
  + final block ID; repair inbound links vault-wide (body only, never
  frontmatter except the one authorized `parent:` edit), including `done/`,
  daily notes, and `ref/` embeds — reusing `transplant.rs` repair.
- In the same commit, on `R`: set frontmatter `parent: "[[D]]"` (route form,
  matching `resolve_parent` display) and repoint the managed embed to
  `![[D#^<id>]]` in its designated slot (blank line below H1; heal if missing
  rather than duplicating). No other ref-note bytes change; no PDF marker
  write; no source-store write.
- Blocked-project rule preserved: destination with blocked `^prj` accepts only
  `[?]` tasks; report `blockedOnDestination`/`recoveredOnMove` counts like
  task move.
- Output: human (colored) lists task, `S → D`, embed + parent edits, block-ID
  renames, per-file link/dependency counts, commit SHA, reconcile hint, and a
  verify line (`bob ref list -P <D>` / `bob ref show <REF>`). JSON schema v1
  mirrors `task move`: `ok`, `dry_run`, `moves[]`, `renamed_block_ids[]`,
  `repaired_files[]`, `needs_reconcile`, `relocated[]`, `git.{mode,pre_sync,
  commit,post_sync}`, `applied_paths[]`, `deferred_paths[]`,
  `recovery_directory`, `error`.
- Git/lock behavior identical to `task move`/`rename`: shared
  `bob_sync.lock` maintenance lock, pre/post vault-sync with `--offline` opt,
  `--dry-run` plans without locking/syncing/writing, scoped single commit
  `bob ref reparent <ref> -> <parent>`, partial-apply reporting with recovery
  directory (no replay of selectors).

Refusals (each with the fix): ambiguous REF; unknown REF; REF without note
(intake-queued); legacy v1 tracker (`run bob ref migrate-tasks`); zero or
multiple open candidates (`multiple_open_ref_tasks` — keep one, delete
copies); closed/archived task (`restore`, not reparent); `S == D`
(`move_same_note`); terminal/unknown destination (reopen hint); destination
block-ID collision handling per surface; non-canonical `[id::]`; nested or
`^prj` selection (reading tasks are never `^prj`, but guard anyway).

## Interfaces to update or add

| Interface | Change | Why |
| --- | --- | --- |
| `bob ref reparent <REF> <PARENT>` (+ batch `-t` form) | **New.** Dry-run by default? No — follow `rename`: live by default, `-d` previews. `-f human\|json`, `-o/--offline`, `-b/-r/-l/-x` dir overrides like siblings. | The core operation with an ergonomic REF resolver. |
| `bob task move` (CLI) | **Auto-reparent** when a moved block is a selected reading task: apply the two ref-note edits in the same commit; report them as `reparented[]`. No new flag. | Closes the stale window for every CLI mover including capture inbox-routing (`--inbox-route` reuses this engine). |
| `Ctrl+Shift+M` (bob-navigation-hotkeys `250-task-move.js` + inbox-route `255`/`655`) | **Auto-reparent** in the vault-batch planner: when `movedBlockIds` intersects a reading task, include the ref note's `parent:` + embed edit in the same multi-file change set. | The user's headline ask. Same-commit, no `bob` spawn, no lock change on the plugin side. |
| Ref Card `=` editor (`docs/ref-card.md`) | Add a read-only "Lives under" row that opens the reading task (exists) **plus** a File-name-style row that copies `bob ref reparent <stem> <PARENT>` into Command Mode. Keep refusing direct `parent:` edits. | Discoverability without breaking the managed-field rule. |
| `bob ref list -P`, `bob ref show`, `bob ref find` | No behavior change; verify they read residence (they do). Add `reparent` examples to `docs/ref.md`. | Users verify with the same commands they already use. |
| `bob ref today`, `bob ref create -P` | No change; note that `today` and future follow-ups follow the new residence automatically. | Avoids scope creep. |
| `bob task archive` / `restore`, `bob projects cancel`, capture `> @dest` bullets | No change in V1 except: document that archiving/cancel flows do not reparent refs, and capture move bullets on reading tasks get the same auto-reparent as `task move`. | Prevents surprise refiles from lifecycle commands. |
| Bob Mac Capture Refs panel + Rename card | V1: no new card; rows already come from `bob ref list` so they reflect the new parent on next refresh. Consider a follow-up "Move to…" affordance calling `bob ref reparent` (thin client — panel never writes). | Honors `decisions:mac-capture-is-a-thin-client`. |
| Docs | `docs/ref.md` (command table + identity note), `docs/task-move.md` (auto-reparent paragraph), `docs/highlights-ref-sync.md` (residence section: scan-heal becomes the backstop, not the path), CLI reference via `just docs-gen`, gate via `just docs-check`. | Required by `docs.md` routing. |
| Shell completion + help | Alphabetical placement (`recatalog`, `rename`, `reparent`, `show`…), every long option gets a short alias, colored human output (`cli_rules.md`). | Consistency gate. |
| JSON contract | Versioned envelope; `!` mark if the change ships as a contract break (it should not — additive subcommand). Never edit `Cargo.toml` version / `CHANGELOG.md` (daily train, `decisions:bob-cli-releases-ride-a-daily-train`). | Release-train compliance. |

## Alternatives considered

- **Extend `bob task move` only, no new command.** Cheapest, and it does close
  the staleness bug. Rejected as the whole answer because REF resolution
  (stem/id/URL/DOI/title) and ref-note edits deserve a discoverable home, and
  `bob task <verb>` is reserved for vault-wide task rewrites — a ref-scoped
  membership change reads better under `bob ref`. The recommendation keeps the
  auto-heal in `task move` *and* adds the wrapper.
- **Wrapper as `move` + `scan` in sequence.** Rejected: two commits, unrelated
  scan work, dirty-guard interference, longer stale window. Single commit or
  nothing.
- **Reparent by editing `parent:` frontmatter and letting scan move the
  task.** Backwards: the task is the source of truth, the frontmatter is the
  projection. Moving the projection and hoping the task follows inverts the
  invariant sync already enforces.
- **Also relocate the ref note file under a per-parent folder.** Rejected:
  `ref/<type>/` is by material type (papers/blogs/chat/…), not by parent
  topic; `bob ref rename` deliberately keeps the reference-type directory
  stable. Residence is a task location, not a file location.
- **Drag-and-drop / vertical-drop reparents in the album outline sense.**
  The album decision is instructive but opposite: there, drops deliberately do
  *not* change parents without an explicit structure gesture. Reparent here
  *is* the explicit structure gesture, so it should require a named
  destination + preview — which is exactly what `-d` + the picker provide.

## Edge cases that must be tested

- Reading task with live Pomodoro Task Link under today's open entry (D8
  relocation: backlog stays, agreeing stays, running sole-entry renames,
  shared entry gains `+ TYPE`, else move/create placeholder).
- `[?]` task → blocked project (allowed) vs Ready/Next/Pending → blocked
  project (refused with the `Ctrl+Shift+M`-promotion hint).
- Task carrying `[id::]` with dependents elsewhere (tokens rewritten;
  `LINKED FROM:` mirrors updated via block-link repair).
- Destination already contains the block ID (suffix vs refuse per surface).
- Archived closed task, ambiguous duplicates, v1 tracker, intake-only ref,
  annotated ref (must succeed — no PDF write), reread `(vN)` (single note
  only), missing embed (heal, don't duplicate), prose around the embed slot
  (preserve), fenced `^ref` lookalikes (ignore).
- `NO_COLOR`, `--format json` single-object-on-stdout, `--offline` local
  commit, lock contention (`--retry-timeout`), partial-apply recovery text.

## Recommended solution

Ship **one shared core + two surfaces**:

1. **Core**: `reparent_reading_task(R, D)` in `bob-cli`, built by composing
   the `task_move` planner (`plan.rs`/`transplant.rs`) with the ref-sync
   writer's residence-only edit (`reading_execute.rs`,
   `reading_plan.rs::residence`, `embed.rs`). Single `bob_sync.lock` hold,
   pre/post sync, guarded writes with quiet-period retry, one scoped commit.
   Reused verbatim by both surfaces below — this is the "same logic" the user
   asked for.
2. **Surface A — `bob ref reparent`**: `bob ref reparent <REF> <PARENT>
   [-d] [-f human|json] [-o]` plus a batch form
   `bob ref reparent -t <PARENT> <REF>…` (mirroring
   `bob task move -t`; many refs → one parent is the realistic bulk case).
   Live by default like `rename`; `-d` previews. Alphabetical help placement,
   short aliases for every long option, colored output, versioned JSON,
   `docs-gen`/`docs-check` updates, no version/CHANGELOG edits.
3. **Surface B — auto-reparent on task move**: `bob task move` (CLI) and the
   Obsidian `Ctrl+Shift+M` vault-batch planner detect moved reading tasks and
   apply the same two ref-note edits in the same commit, reporting
   `reparented[]`. No flag, no second commit, no `bob` spawn from the plugin.
   `bob ref scan` remains as the backstop healer (`parent_mismatch` path) for
   hand edits and races, not the primary path.

This is a good idea with the adjustments above: it replaces a lazy,
two-system convergence (move now, scan heals later, card refuses to help)
with one explicit, previewed, single-commit membership change that is
intuitive (named destination, dry-run), reliable (guarded write, refusal
table, no PDF touch, scan as backstop), and beautiful (colored report, one
verify line, card teaching the command). The plan's instinct — command first,
then reuse its logic for automation — is right; the correction is that the
"command" must be a thin resolver over a shared core, and the "automation"
must be that core running inside the move commit, not a follow-up scan.

## Open questions for Bryan

- Batch shape: is `-t PARENT REF…` sufficient, or do you also want
  "all refs under parent X → parent Y" (project-split case)?
- Should `bob task move` auto-reparent silently or with an opt-out
  (`--no-reparent`)? Recommendation: always on, reported — the scan would do
  it anyway.
- Should existing annotation follow-ups ever follow a reparent? Recommendation:
  never in V1.
