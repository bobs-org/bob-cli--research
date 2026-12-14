# Prose snapshots: preserve the writing, then make a reading copy

Independent research by **cdx**, 2026-12-13. Task: `bob.md#^prose-note-snapshots`.

**Recommendation:** build this feature. Make a snapshot an immutable copy of the authored Markdown, and make a reference/PDF/reading task a linked output of that snapshot. Keep **Create a reading task** enabled by default, as requested. Put creation in the prose `=` editor and history in a restrained Snapshots cabinet. Preserve the source before starting the PDF work, report partial outcomes honestly, and make retries reuse the same snapshot and reading request.

The central implementation mistake to avoid is running `bob ref create` against a live note and subsequently copying that note. Those operations can capture different versions. The existing reference source store also preserves *projected rendering input* for ordinary vault-note snapshots, not the original note. Neither is a sufficient implementation of the requested Markdown archive.

## 1. Scope, evidence, and independence

I retrieved the task through a read-only `bob query` restricted to `file.path = "bob.md"` and snapshot-related task text. Its requirements are:

- Add the ability to snapshot prose notes.
- Expose previous snapshots in a new **Snapshots** cabinet on prose cards.
- Offer an intuitive, nondefault way to snapshot without creating a new reference task through `bob ref create`.
- Add the action to the prose card editor opened with `=`.
- Reuse `bob ref create`, with `-f reread` if needed, and save the current Markdown in a snapshot directory.
- Allow work alongside `bob-cli-x5`, associated with `^zettel-albums`, where practical.

This is a research/design recommendation, not an implementation plan submitted through SASE. I did not read, locate, or request the findings of the other swarm researchers. I inspected the task, audited project memory, local source and documentation, and the external primary sources cited below. I did not change the vault, run a real reference creation, benchmark the proposed feature, or validate a prototype in Obsidian.

Source baselines:

- **bob-cli:** `cbb309e5ebd2b60753b3da38d350635709c97111`.
- **bob-plugins:** `f3be246d6d0ed58c868c417a79516fd47248c134`, opened through `sase repo open`.

These observations describe those checkouts, not whatever may land concurrently. The task's mention of x5 establishes a coordination constraint; this report does not claim to have inspected that epic's current implementation.

## 2. Is the idea good?

Yes. A deliberate snapshot provides two useful affordances that ordinary saving does not: a recognizable point in the writing's development, and a stable edition to reread or annotate. It fits Bob's existing author-owned prose and reference workflows unusually well.

It should remain a deliberate action. Creating a task for every save, formatter run, or note departure would turn editing into backlog production. A snapshot is also not a declaration that the prose is complete or published. Avoid adding completion percentages, draft-status taxonomies, or automatic promotion of notes.

The task combines **preservation** with **a new commitment to read**. That is reasonable as the default, but the two outcomes need separate identities and visible states. Otherwise a failed renderer looks like lost history, a retry makes duplicate tasks, and a finished reading task can misleadingly look like a finished piece of writing.

The most relevant external precedent is Scrivener: its snapshots preserve individual documents at chosen revision points, with optional names that help the author recognize milestones. That supports a small, named-history surface rather than an autosave timeline. [Literature & Latte: taking snapshots](https://www.literatureandlatte.com/blog/use-snapshots-in-scrivener-to-save-versions-of-your-projects).

Scrivener also offers comparisons and encourages preserving the current version before rollback. Those are useful later directions, but this task does not require building a complete restoration system in its first release. Read-only access and exact Markdown export already make the saved writing recoverable. [Literature & Latte: compare and restore](https://www.literatureandlatte.com/blog/how-to-manage-compare-and-restore-snapshots-in-your-scrivener-projects).

Obsidian File recovery fills a different role. Its snapshots are device-local, stored outside the vault, and expire under configurable retention; the documented defaults are five-minute spacing and seven days. It therefore does not satisfy durable, vault-synced editorial milestones. [Obsidian File recovery](https://obsidian.md/help/plugins/file-recovery). Obsidian Sync has its own version history, but project memory explicitly says that Sync is retired in this vault in favor of `bob vault-sync`; enabling another sync system would be the wrong dependency. [Obsidian Sync history](https://obsidian.md/help/sync/version-history); audited `obsidian.md` memory.

Git remains valuable underneath this feature. It supplies synchronization and recovery, but repository-wide commit history is a poor primary interface for selecting a particular draft and deciding whether to reread it. Do not replace Git, expose a branch graph, or implement a second general-purpose version-control system.

## 3. What the existing implementation gives us

| Finding | Design consequence | Evidence |
| --- | --- | --- |
| Prose means author-owned writing; `[[article]]` remains a supported alias. Formatting changes layout/numbering, never words. | Archive exact original bytes, including frontmatter, comments, and line endings. Do not format as a side effect of snapshotting. Support both type spellings. | `docs/prose.md`; `decisions:prose-notes-are-owned-prose` |
| `bob ref create` already accepts vault notes, chooses an eligible area/project ancestor, renders a dated PDF, and normally files a reference plus reading task. | Reuse this pipeline and its parent resolver; do not put the reading task into the prose note. | `docs/highlights-create.md`, “Vault note targets”; `create_vault_note_route` |
| A second same-day capture can need reread handling; a new-day capture has an ordinary dated name. Queued and filed duplicates have different force behavior. | Snapshot identity cannot be the date, filename suffix, or a blind `-f` retry. In particular, replacing a queued PDF must never erase a saved snapshot. | `docs/highlights-create.md`, same-day behavior and “Recapture” |
| Snapshot planning already carries `source_markdown`, `source_digest`, and `projected_markdown` separately, using a cached `SourceStore`. | There is an excellent seam to preserve the raw source and render the same captured input without a second live-root read. | `src/native/highlights_ref/note_snapshot/plan.rs`; `classify.rs` |
| Existing `.bob/ref-sources/.../source.md` is write-once, but the normal snapshot route stores projected Markdown. `-M` stores original note bytes, with different rendering behavior. Source-store failure can currently be a warning. | Do not mistake this for a raw-draft archive, and do not switch all snapshots to `-M` just to preserve text. Raw-source persistence must be required for the new feature's success. | `docs/highlights-create.md`, “Saved Markdown”; `src/native/highlights_ref/source_store.rs` |
| `create` can exit successfully with a PDF queued in local, gitignored `xlib/` when intake cannot run. | Exit zero is insufficient to tell the UI “reading task created.” Track saved, queued, filed, failed, and sync-pending outcomes distinctly. | `docs/highlights-create.md`, “Create-time intake”; `decisions:references-are-ingested-at-birth` |
| `ref create -j/--json` currently requires dry-run. | The editor needs an actual mutation-result protocol. Do not parse colored human stdout or assume existing JSON covers writes. | `src/native/highlights_ref/create.rs:681` |
| A current-format open reference without a reading task has an `open_ref_without_task` diagnostic. Reference residence is tied to its selected task. | A generic “make a normal ref but omit its task” option is a broader reference-model change than it sounds. | `docs/ref.md`, JSON diagnostics; `decisions:reference-parent-is-projected-eagerly` |
| Prose cards and cabinet providers are passive. The existing Prose cabinet paints a warmed model without spawning Bob or writing. | Keep snapshot discovery in a controller/API, with the cabinet consuming cached results. No subprocess or vault scan from a paint callback. | `docs/reference/plugins/prose-card.md`; plugin `241tc-plugin-cabinet-prose.js` |
| Prose conversion already saves the editor, checks affected open buffers, uses preview fingerprints, and has guarded writes. | Reuse those patterns for the save barrier and stale-input handling; adapt the transaction primitives rather than inventing unsafe copies. | plugin `030-plugin.js`; `docs/prose.md`, “Provenance and write safety”; `vault_rewrite` |

The source store is a useful **precedent**, not a complete reusable snapshot subsystem. Its warning-on-store-failure behavior and reference-specific layout cannot simply become the durability contract for authored drafts.

## 4. Requirements I would retain or adjust

| Requirement | Recommendation | Reason |
| --- | --- | --- |
| Creation in `=` | **Retain.** Add a visible **Save snapshot…** action to the prose editor. Preserve the existing initial title focus. | It is a note-level operation, naturally adjacent to authored metadata. |
| Snapshots cabinet | **Retain.** A derived, folded history cabinet, without a generated section in the Markdown body. | Keeps writing clean and uses the established property-card family. |
| New reference task by default | **Retain.** A checked **Create a reading task** control, with the resolved parent visible. | This is an explicit user requirement and the feature's rereading use case. |
| No-task alternative | **Clarify and narrow.** Recommend **Snapshot only** = preserve Markdown, with no PDF, reference note, task, or queued intake. | This is a deliberate requirement adjustment. It gives a fast, dependable checkpoint without introducing a new class of taskless references. The control must say “Save Markdown only; no PDF or reading task.” |
| Reuse `bob ref create` | **Retain the command and shared implementation**, but let a prose snapshot service freeze the source before rendering. | A shell wrapper around a live-note create followed by `cp` cannot guarantee matching versions. |
| Copy Markdown to a directory | **Strengthen.** An immutable, checksummed, synced record, outside note discovery, with stable identity and request deduplication. | A file copy alone does not define rename, retry, corruption, or cross-host behavior. |
| Capture the current Markdown | **Strengthen.** Save pending editor changes and capture precisely the confirmed bytes. Never silently fall back to older disk content. | This is the version the author believes they are preserving. |
| Full restoration and automatic snapshots | **Defer.** Ship read-only viewing/copy/export. No autosnapshot policy, pruning, branching, or in-place rollback in v1. | None is required by the task, and rollback brings link repair and stale-buffer hazards. |

The no-task interpretation is the main product choice to confirm at implementation planning. If “no task” must still produce a PDF, add a clearly named **Snapshot + PDF** archival output in the hidden snapshot store, outside reference intake. That would cost rendering time and another output lifecycle, but still avoids an invalid taskless v2 reference. I would not make that third mode part of the first release unless it is actually needed.

## 5. The interaction design

### Creation: one small decision

`=` continues opening the prose editor as today. **Save snapshot…** opens a focused child stage:

```text
Save snapshot
Why I built SASE

Label     [ Before rewriting the introduction             ]
          Optional; the date identifies an unnamed snapshot.

[x] Create a reading task
    PDF + reference · task in SASE Blog

                         Cancel    Save snapshot + reading task
```

Unchecking the control changes the primary button to **Save snapshot only** and replaces the helper text with **Save Markdown only; no PDF or reading task.** Keep the control visible; do not bury it under an overflow menu or overload a force option. Start checked on each new action. A previous exceptional choice should not silently change the requested default.

The existing parent resolver supplies the task home. If no eligible home exists, show a focused parent choice for the reading mode; snapshot-only should still work. Do not let a missing prose summary block preservation merely because the formatter has a finding.

Creation should not ask a second confirmation for its ordinary additive action. Enter activates the visibly labeled primary button; closing the stage before submission writes nothing. After submission, closing the panel or navigating away must not cancel an accepted durable operation. Preserve focus and cursor position in the writing note.

Use **Saved snapshot · preparing reading copy…** after source durability is established. A later **Reading task created in SASE Blog** is a separate success. Never display both as accomplished at the first subprocess launch.

A second click while busy is ignored for that request. If the source matches a prior snapshot, show **Same text as “First complete draft.”** Offer the existing snapshot and an explicit **Create another reading task** path. Content equality is not proof that rereading again is unwanted, but it should not manufacture extra tasks accidentally.

### History: a quiet cabinet, not a dashboard

```text
▸ Snapshots   3

▾ Snapshots   3                                      + Save
  Before rewriting the introduction
  Today, 19:42 · Reading task ready                    Read PDF  ···

  First complete draft
  Dec 11, 08:15 · Read                                 Read PDF  ···

  Dec 08, 21:06
  Snapshot only                                       View      ···
```

The labels and times above are illustrative, not observed vault data.

- Use the existing cabinet frame, typography, spacing, hover treatment, and parent hue. A restrained history/stack icon is sufficient. The writing's title remains visually dominant.
- Row title first; timestamp and output state on a muted second line. Unnamed rows use the timestamp as their title. Never lead with hashes, filenames, hostnames, or `__vN`.
- Reading status comes from the linked reference/task. **Read** means the reading task is complete; it says nothing about whether the prose is finished.
- The primary row opens snapshot details. **Read PDF** is an explicit action through the existing reference/PDF opener. Snapshot-only entries remain equally accessible through **View**.
- Details provide a read-only Markdown view and **Copy Markdown / Export Markdown**. Preserve exact source in the export. Rendered previews must not execute stored commands, queries, or plugin fences.
- Start folded. With zero snapshots, show a compact empty state when expanded: **Save a version before your next rewrite.** Keep the creation affordance discoverable without a large permanent prompt.
- Show a small recent set, such as five entries, with **View all snapshots** opening a searchable history view. Do not put an independently scrolling list into the prose card.
- Use the cabinet framework's rung assignment. Preserve existing Outline/Prose behavior and test `-`, `--`, and numbered picks instead of inventing a new global shortcut.
- `Esc`, `q`, and `Ctrl+[` share the existing back-out dispatch, with the usual text-input exception for `q`, as required by `decisions:q-and-ctrl-bracket-mirror-esc`.
- Full labels and timestamps must be accessible to keyboard and screen-reader users. State needs text as well as color. Test long labels, dark and light themes, narrow panes, zoom, reduced motion, and missing APIs.

No progress score, timeline graph, colorful milestone badges, or per-row array of destructive buttons is needed. The visual quality comes from a clear hierarchy and from stable layout during loading.

## 6. Data and implementation design

### Identity and storage

Use a dedicated store, for example:

```text
.bob/prose-snapshots/<prose-id>/<snapshot-id>/
    source.md
    snapshot.json
    events/<event-id>.json
```

`source.md` contains the exact UTF-8 note bytes, including frontmatter, comments, BOM if present, and existing line endings. `snapshot.json` is immutable capture metadata: schema version, snapshot ID, prose ID, timestamp with offset, source path at capture, label, byte length, full SHA-256, request ID, and requested reading mode. The content itself is authoritative; a cached list index must be rebuildable.

Use collision-resistant IDs independently of wall-clock time and display labels. A timestamp-only filename is not safe under repeated clicks, concurrent hosts, or clock adjustments. One manifest per snapshot avoids a shared append/replace hotspot. `events/` records reading-request outcomes with unique files, so successful source preservation does not require rewriting its immutable manifest.

**Recommended identity addition:** a managed `prose_id` in the live note, assigned lazily through a guarded typed operation on first snapshot, then preserved through renames and moves. It is an identity field, read-only in the Property Editor with its owner explained, consistent with `decisions:card-editors-cover-authored-type-fields`. No vault-wide migration is needed. Initialization happens before the final save/capture boundary, and the archived bytes include the assigned ID. This one-time metadata write is another explicit requirement addition; the action must not rewrite the prose body.

Copying a note with its ID must not silently attach two live notes to one history. Refuse ambiguous ownership and provide an explicit way to start a separate history. Concurrent first snapshots on disconnected hosts can initialize different IDs; keep both histories recoverable and report the ambiguity after sync rather than choosing a winner or deleting one. This is a real remaining complexity of lazy IDs and should be covered by a focused prototype before committing the schema.

A path-only design is smaller but would depend on every rename being observed on every host. Given the reliability goal, I would pay for stable identity. Historical paths remain provenance, not resolution authority. Inlining/deleting a prose note must not delete its saved history; recovery can list orphaned histories by captured title/path. Extraction creates a new note/history, not an implicit transfer of a parent's snapshots.

Keep `.bob/prose-snapshots` out of Bob's note walkers, search/task sources, formatting, catalogs, and automatic reference intake. Add explicit Git allowlisting for JSON metadata, following the existing ref-source precedent, and verify it with the actual ignore rules. These are durable user data, not plugin cache files. Do not auto-prune in v1.

Full-file storage is the simplest first implementation. As an illustrative calculation, 100 notes × 20 checkpoints × 50 KB is roughly 100 MB before Git compression; that is not a measurement of this vault. Measure actual usage before adding deduplication, garbage collection, or a separate blob database. PDF growth is a separate cost and is one reason for making source-only checkpoints inexpensive.

### One capture boundary, two outcomes

1. **Settle the editor.** Finish relevant property edits; save the active buffer without requesting an extra format pass; verify the saved bytes agree with the captured buffer. A failed save refuses. CLI callers capture disk bytes and receive that explicit contract.
2. **Freeze and validate.** Resolve the prose identity, capture bytes once, compute the full digest, and validate the expected preimage under a bounded local write lock. Keep archive eligibility independent of optional rendering findings.
3. **Publish the snapshot atomically.** Stage files on the same filesystem, flush them, verify lengths/digests, then publish using no-replace semantics. Readers treat incomplete staging directories as pending/recoverable, never valid snapshots. An accepted request ID returns the same record on retry; the same ID with different bytes/options refuses.
4. **Run the reading path, when selected.** Render from the frozen root input through the shared reference pipeline. Do not re-resolve the live prose note after rendering starts. Preserve source-note provenance and add a snapshot ID to the reference/PDF metadata so a completed reading can be rediscovered after a lost response or rename.
5. **File through existing intake.** Retain `bob_sync.lock → scan.lock`, destination rechecks, and scoped commit behavior. Snapshot creation itself must work without waiting for a remote pull, pandoc, or XeLaTeX. Do not nest another lock-taking CLI invocation inside an already-held maintenance lock.
6. **Persist the result.** Record filed reference/task identities, queue location/host when applicable, or a typed failure with a retry route. Sync state is separate from local source durability and local reference filing.

The source checkpoint and reading output are intentionally not one all-or-nothing operation. If rendering fails, **the writing is still saved**. If source publication fails, do not create a reading task and claim that a snapshot exists. The existing `vault_rewrite` supplies valuable guarded-write/recovery patterns, but its online pre-sync and Git-worktree requirements should not be imported wholesale into a fast local checkpoint.

There is a subtle embedded-content boundary. The immutable promise covers the **one prose note**, not every linked note or attachment. A reading copy can expand embeds and stage assets using the existing renderer. For an accepted reading request, freeze those renderer inputs/dependency bytes before releasing the request for a later render or retry; otherwise the same snapshot could acquire a different PDF when an image or embedded note changes. Record the renderer settings/version and dependency digests. A later explicit reading request from a source-only snapshot may use then-current dependencies, but must disclose that limitation; do not pretend it captured a whole-vault historical edition.

### Idempotency and synchronization

The operation's request ID must extend through raw capture, PDF preparation, reference intake, and result reporting. A crash after intake commits but before the UI receives the result must rediscover the existing linked reading, not allocate another `__vN` and task. Put the snapshot/request identifier into durable reference metadata, not just a transient plugin map.

Keep reference naming/reread allocation in the reference engine. The new editor always requests an additive reading; it never selects overwrite. Explicitly handle queued duplicates: existing force semantics can replace a queued target, so retry must reconcile the request's own output instead of issuing bare `-f` against the source. Reserve output identity under the intake lock and refuse an unrelated occupant. Across hosts, unique snapshot/request identifiers must prevent two captures from claiming one output; presentation numbering is not a lock.

Git merges independently named snapshot directories naturally in the common case. Validate a received manifest and source before exposing it. A missing file is **Snapshot unavailable on this device**, not an empty snapshot; a digest mismatch is **Snapshot damaged**, with writes/export refused. Never merge two different payloads under one ID or silently repair archived source from the current note.

Sync may be pending after local success. Say **Saved on this device · sync pending** when known; do not promise availability on all hosts merely because the subprocess exited zero. Queued `xlib` output is host-local under the existing contract, while the preserved Markdown can sync independently.

### CLI and plugin boundaries

Keep a Rust snapshot service shared with `ref create`; do not implement storage grammar, parent resolution, or duplicate policy in JavaScript.

Suggested public surface, **all new behavior below is a proposal**:

- A prose-source `bob ref create NOTE` records the raw snapshot and follows the current reference defaults. Preserve existing non-prose routes and explicit overwrite semantics; overwrite must never mutate an already saved raw snapshot.
- Add `-Q/--snapshot-only`, restricted initially to prose-note inputs. It bypasses PDF/ref/task creation and intake entirely. `Q` appears free in the inspected create interface; verify inherited flags before reserving it. Incompatible rendering/task/output flags should refuse with a teaching message rather than be silently ignored.
- Add a small `bob prose snapshots` noun group: bare invocation defaults to a flag-only, read-only `list`; `list -n/--note NOTE` filters history, and `show ID` exposes one verified snapshot. Use the established `-f/--format` conventions and short aliases for public long flags.
- Supply a versioned write-result contract for the editor, extending `ref create` JSON beyond its current dry-run restriction or through a narrowly scoped internal operation. Return snapshot identity, digest, source state, reading state, reference/task identity, and sync/queue state. Do not overload legacy ArticlePlan v1.

The public semantics matter more than these exact spellings. Follow `cli_rules.md`, including alphabetical help, short aliases, permanent old command aliases, and read-only bare-group behavior. CLI/JSON incompatibilities, if any become unavoidable, require the project's `!` convention; do not change release versions manually.

The `bob-articles` plugin can own the snapshot controller alongside its existing prose API. The property editor launches the action; the ledger-tools cabinet consumes a versioned cached model. Refresh on note activation, explicit history open, operation completion, and relevant sync invalidation, with bounded refresh while the history is open. Rendering itself remains passive and stale async results must not attach to a different note.

Hidden paths are not ordinary Obsidian `TFile`s: the documented Vault API only exposes visible files, while hidden-folder access requires the Adapter API. Therefore do not populate history with `getMarkdownFiles()` or assume normal file events cover its metadata. Prefer Bob's verified read API, with lifecycle refreshes; a local Adapter read is an implementation option only if it preserves the same validation contract. [Obsidian developer Vault documentation](https://docs.obsidian.md/Plugins/Vault).

## 7. Failure behavior that makes this trustworthy

| Situation | Required result |
| --- | --- |
| Unsaved editor change; save fails | Nothing captured; explain that the current draft could not be saved. Never archive older disk bytes as success. |
| Note changes after the capture boundary | The accepted snapshot retains the captured bytes; later writing is untouched. |
| User clicks twice or retries after a lost response | One snapshot and at most one reading task for that request. |
| Markdown store cannot be written/verified | No successful snapshot and no new reading task. |
| Pandoc/XeLaTeX fails | Snapshot saved; **Reading copy failed · Retry**. Retry uses frozen inputs. |
| Intake locks/network are unavailable | Snapshot saved; **Waiting to file on <device>** when queued. No invented reference/task link. |
| Reference filing succeeds but push fails | Reading task exists locally; report sync pending. Retry synchronization, not creation. |
| Source-only snapshot is followed by `bob ref scan` | It remains source-only; no PDF in `xlib`, hence no deferred task surprise. |
| Note moves or its title changes | Same history through stable identity; capture labels and original path remain historical. |
| Reference is renamed/deleted/overwritten | Raw snapshot remains intact; follow the stable snapshot association or show the missing reading copy. |
| Plugin reloads or user closes the panel | Saved work remains discoverable; completion cannot repaint the wrong note. |
| Source metadata/blob arrives incompletely through sync | Explicit unavailable state, with refresh/retry; never silently hide known history. |

## 8. Delivery shape and acceptance criteria

Implement a narrow vertical feature, not a cross-repository rewrite:

1. **Prove the core seam:** freeze one prose source, persist/verify it, render that exact root input, and retry after a simulated post-intake crash without duplicating the reading task. Resolve lazy note-ID ownership before treating the schema as settled.
2. **Ship the full requested path:** the `=` action, the checked reading option and source-only alternative, typed outcomes, the Snapshots cabinet, exact Markdown viewing/export, and cross-host sync handling.
3. **Add later only when justified:** paragraph/word comparison, snapshot-label editing, restore-as-new-note, then guarded in-place restoration. A future destructive restore must snapshot the current draft first, show a real diff, validate the current preimage, and address removed/renamed heading links. It should not blindly paste old `parent`, identity, or extraction metadata into a changed live note.

This is feasible alongside album work if the implementation adds a prose-specific orchestration module and a cabinet provider, then makes small integration edits. The shared `highlights_ref/create.rs`, snapshot renderer, property editor, and cabinet registry are likely merge hotspots. Agree interface ownership and land small shared changes before parallel consumers; do not change album/track/record snapshot semantics incidentally. Existing source has a cached source/planning seam, so a new renderer is unnecessary.

Essential automated checks should exercise contracts rather than mirror implementation:

- Exact round trips for frontmatter/comments, tabs, Unicode, BOM, LF/CRLF, and legacy `[[article]]` notes; missing-summary findings do not prevent saving.
- Freeze-then-edit proves archived source and renderer root input agree while the live note retains the later edit.
- Fault injection around publication, render, intake commit, and response delivery; retry never produces a duplicate task.
- Same-day and new-day capture, queued duplicates, identical-content deliberate rereads, ID collision, and independent two-host snapshots.
- Fresh-machine Git checkout retains the history; ignore-rule checks cover both Markdown and JSON. No archive file appears in prose discovery, tasks, catalogs, or ref intake.
- Note rename/move, duplicated identity, deleted source note, and missing/corrupt snapshot records.
- Editor tests cover focus restoration, back-out key parity, default mode, source-only selection, typed partial outcomes, and stale callbacks after note switch.
- Screenshot review covers folded/empty/loading/history/failed states, dark/light themes, narrow panes, and cabinet keyboard order. Review source and PDF access with a real prose note containing links, comments, code, and an image.

Performance goals should be measured, not asserted: source-only saving should feel immediate on ordinary notes; history listing should be scoped to one prose ID; a card repaint should perform no subprocess, filesystem walk, or hashing. Benchmark representative history sizes before choosing pagination/cache limits. No performance numbers in this report are measured results.

## 9. Governing decisions and source map

Audited governing records:

- `decisions:prose-notes-are-owned-prose`: author ownership, canonical and legacy eligibility.
- `decisions:reference-sources-are-preserved-write-once`: existing preservation model; this proposal adds a separate raw-draft domain.
- `decisions:references-are-ingested-at-birth`: normal reference filing, lock order, local queue fallback.
- `decisions:reference-parent-is-projected-eagerly`: task residence and reference parent must agree.
- `decisions:card-editors-cover-authored-type-fields`: editor ownership and read-only managed identity.
- `decisions:q-and-ctrl-bracket-mirror-esc`: panel keyboard behavior.

Key repository evidence, pinned to the inspected revisions:

- [Prose contracts and write safety](https://github.com/bobs-org/bob-cli/blob/cbb309e5ebd2b60753b3da38d350635709c97111/docs/prose.md).
- [Reference creation, note snapshots, saved-source and reread contracts](https://github.com/bobs-org/bob-cli/blob/cbb309e5ebd2b60753b3da38d350635709c97111/docs/highlights-create.md).
- [Reference task diagnostics](https://github.com/bobs-org/bob-cli/blob/cbb309e5ebd2b60753b3da38d350635709c97111/docs/ref.md).
- [Source/projection planning](https://github.com/bobs-org/bob-cli/blob/cbb309e5ebd2b60753b3da38d350635709c97111/src/native/highlights_ref/note_snapshot/plan.rs) and [cached source reads](https://github.com/bobs-org/bob-cli/blob/cbb309e5ebd2b60753b3da38d350635709c97111/src/native/highlights_ref/note_snapshot/classify.rs).
- [Reference source store](https://github.com/bobs-org/bob-cli/blob/cbb309e5ebd2b60753b3da38d350635709c97111/src/native/highlights_ref/source_store.rs), [create integration](https://github.com/bobs-org/bob-cli/blob/cbb309e5ebd2b60753b3da38d350635709c97111/src/native/highlights_ref/create.rs), and [guarded vault rewrite](https://github.com/bobs-org/bob-cli/blob/cbb309e5ebd2b60753b3da38d350635709c97111/src/native/vault_rewrite/mod.rs).
- [Prose plugin save and conversion handling](https://github.com/bobs-org/bob-plugins/blob/f3be246d6d0ed58c868c417a79516fd47248c134/plugins/bob-articles/src/030-plugin.js).
- [Passive derived Prose cabinet](https://github.com/bobs-org/bob-plugins/blob/f3be246d6d0ed58c868c417a79516fd47248c134/plugins/bob-ledger-tools/src/241tc-plugin-cabinet-prose.js) and [Prose Card foot adapter](https://github.com/bobs-org/bob-plugins/blob/f3be246d6d0ed58c868c417a79516fd47248c134/plugins/bob-ledger-tools/src/249o-plugin-prose-note-card-foot.js).

These GitHub links are citations to files read in the authorized local checkouts, not sources fetched through the web. External primary documentation was checked during this research; the product examples inform the recommendation but do not establish that the proposed implementation already works.

## 10. Recommended solution

**Implement an immutable Markdown snapshot with a linked, optional reading copy.** Preserve the requested default of creating a reference task, keep the source-only choice visible, and use the existing prose editor and cabinet design language. Reuse the reference renderer/intake and source-caching seams, while adding a dedicated raw-source store, stable note/snapshot identity, and a versioned result contract that survives retries and partial failure.

The first release should let Bryan confidently save a draft, find it later, recover its exact Markdown, and reread its PDF when requested. It should not require an automatic backup policy, a taskless-reference migration, a new renderer, or a rollback engine. The design succeeds when saving feels like one small action, history stays quiet until needed, and every visible success corresponds to data that is actually preserved.
