# Snapshots for every Bob note

**Independent design research · cdx · 15 December 2026**  
For `bob.md#^all-notes-support-snapshots` · Decision requested before implementation

**Yes. Give every vault note one way to keep a version.** Press `gs`, optionally name the moment, and press Enter to keep it and get a reading task. Shift+Enter keeps just the Markdown. A month later, opening the row answers two different questions. *What did I have in the file?* And, if I printed it, *what did I actually read?*

The distinction matters most on a page that looks simple. A track can still say “Old plan” on disk while its records already say “New plan.” Both are real. Keep the page exactly, tell me the reading copy comes from the records, and let me inspect either afterward. The feature earns its place when a failed print on Tuesday can be retried on Friday without Friday's edits leaking in.

## What the task commits us to

I read the target and its two linked tasks through read-only `bob query`. The headline asks for **all** types. Its sole requirement tentatively suggests the notes with custom `bob ref create` rendering. The completed `^prose-note-snapshots` asks for a cabinet, an optional no-task choice, and the normal reading flow by default. The linked `^equals-key-group` was canceled because `gs` and `gb` already exist. Preserve those learned gestures. The details below are design recommendations.

### Explicit requirement changes

| Change I recommend | Reason |
| --- | --- |
| Use the existing **vault-note boundary** for eligibility. Let the renderer determine what prints. | A notebook gets the ordinary projection. A specialist-only rule would exclude it and many other genuine Bob notes. |
| Make a **version** the exact target file. Attach zero or more dated **reading copies** to it, each with its own frozen print inputs. | One file can yield several distinct readings. An album member or embed can change while the target is untouched. |
| Preserve **Markdown only** literally. It requires no task home, album validation, other files, PDF tools, or intake. | It must work when the print path is broken. It saves a stored track page or album declaration only. The sheet says exactly that. |
| Put the full feature on the explicit snapshot path. Keep existing direct non-prose `ref create` behavior initially. | Silently archiving raw private text for every ordinary export expands retention and sync beyond the current operation. Existing prints should still be discoverable. |
| Limit the first release to deliberate capture, history, comparison, copying and printing. | Restoring a generated page, old task state, a bank ledger or a reference bundle in place can undo unrelated work. No bulk backfill, automatic checkpoints, pruning or new renderer per type. |

## Evidence that changes the design

### What Bob does today

The prose contract already has the right sequence. Preview is read-only in the CLI. A write saves exact bytes, checks them, then optionally prints and files. An unchanged latest version is reused. A return from A to B to A gets three versions. A label is immutable. A damaged copy never borrows the live file. The plugin can close on `version_kept` and report the print outcome later. See `docs/prose.md` under “Snapshots”, `src/native/prose/{snapshots,snapshot_write,recover,diff}.rs` and `tests/cli/prose_snapshot.rs`.

Three details prevent simply deleting the prose check.

1. **The print source can be much larger or smaller than the file.** `highlights_ref/note_snapshot/plan.rs::plan_snapshot` holds both raw `source_markdown` and `projected_markdown`. The latter expands embeds, filters content and gets rewritten again during image preparation. `create.rs::persist_snapshot_store` saves that projected input under `.bob/ref-sources`. A copy of that store cannot promise the original note, comments, hidden material or YAML.
2. **Today's digest changes meaning by route.** In `note_snapshot/album.rs:918–938,1327` the album and sorted member hashes feed one digest. `album_projection.rs:149–319,896` selects a record, subtree or section and still returns the album digest. Ordinary and prose paths use the target bytes. The current prose join by note, hash and capture time, plus the queue lookup by hash in `prose/snapshots.rs`, can misidentify readings outside prose.
3. **Printing can change the note.** `note_snapshot/visibility.rs::is_self_snapshot` suppresses confirmed self-references from area/project PDFs. The reading task still belongs in the Markdown if the chosen home is this note. The archive operation itself must leave the note alone. The UI should name the filing side effect separately.

### Small experiments, including actual PDFs

I used synthetic Markdown, fixed `BOB_NOW` at 11:30 on December 15, the installed `bob 0.9.1+17.g2a10fd6`, Pandoc 3.1.11.1 and XeLaTeX. I compared raw SHA-256 prefixes, `bob ref create -d` output, generated `source.md` inputs, and a filed reference. The relevant Rust directories matched the inspected checkout at `c1cbd7b82`. The experiments cover the current CLI. The proposed UI still needs usability testing.

| Target | Target file SHA, unchanged | Reported source SHA before → after editing **only** the south record | Actual projected Markdown SHA after |
| --- | --- | --- | --- |
| `docks.md` · two records | `735722f6` | `f02c5b6a` → `02e04036` | `8684a473` |
| `docks/north.md` · one record | `85a9cc51` | `f02c5b6a` → `02e04036` | `06ef452b` |
| `docks/tracks/section/north.md` · one record | `ee00c9bc` | `f02c5b6a` → `02e04036` | `a522bdfc` |

All three PDFs rendered. Only the album's projected text contained the edited south sentence. The track printed the north record and omitted the stored stale heading. **A queue match on that shared digest could tell me my track was printed when only the album was queued.** A raw hash alone has the opposite problem. It misses the changed album contents.

- **Delayed printing.** I kept prose containing `![[insert]]` using `-m -w`, edited the embedded note, then printed `-s v1 -w`. The kept root was exact. The saved print input contained the replacement text. `create.rs::create_prose_reading_copy` seeds the root into `SourceStore` and resolves other inputs at print time. A first print from text-only history must disclose that timing. A retry of an already prepared reading should reuse its inputs.
- **Self-filing.** On a lowercase area with a TODO section, actual intake appended one reading task. The file went from `40f4b055` to `fe6de269`. A second preview showed one omitted self-snapshot and still one open task. Another fixture planned one home and filed in the fallback inbox. Report the **actual** home on success. Never infer it from preview.
- **Ordinary path.** A notebook rendered as `note` with its area parent. A bare root without a parent refused the PDF with exit 2. From inside the fixture, the existing directory `docks/` took precedence over bare `docks`. Passing `docks.md` worked. Plugins should pass an exact vault-relative file through a vault-only resolver.

**Test isolation finding.** One nested fixture lacked its own Git root. Bob's vault worktree check accepted the enclosing project, and inline intake committed and pushed synthetic files there. I staged their removal and verified the resulting tree against the pre-test tree. Tracked separately as `bob-cli-yx`. Require canonical vault root equality before any vault Git mutation. Git distinguishes membership from the [top level of the working tree](https://git-scm.com/docs/git-rev-parse). Run write tests only inside a verified disposable Git root with a local fixture remote and no external push path.

### How common are identity problems?

A read-only native DQL sample of `file.path, type, created, source_note, source_markdown` returned 7,401 rows. Grouping case-folded file stems gave **402 repeated stems across 878 rows**. Only 2 of 18 area rows, 12 of 39 notebook rows and 207 of 313 record rows had a nonempty `created` value. Just 99 of those record stamps occurred once within that type. Under `ref/notes/`, 26 rows had a source-note link, 23 also a source pointer. Four linked to albums and four to projects by exact current path.

The sample counts metadata. The classifier would need to check eligibility separately. The native query warned of ambiguous links. Missing or moved targets and generated pages can skew coverage. They are enough to reject basename identity, a mandatory creation stamp and indiscriminately treating every `source_note` anywhere under `ref/` as a snapshot. Use the birth catalog and renderer route as evidence when available.

### Useful precedents

[Obsidian File recovery](https://obsidian.md/help/plugins/file-recovery) already offers automatic device-local snapshots, change inspection and copying. [Google Docs version history](https://support.google.com/docs/answer/190843?hl=en) makes deliberately named moments findable among revisions. Borrow the optional name and one-click comparison. Bob's distinctive value is a chosen version that travels with the vault and stays connected to what was read and annotated. Git alone is valuable for recovery but cannot identify an unsynced draft or the exact projected reading reliably.

## The experience I would ship

### One familiar gesture

Keep `bob-ledger-tools:open-prose-snapshot` working. The Obsidian test reproduces the vault's `gs` mapping with that command ID. Change its displayed name to **Snapshot this note** and widen its gate. Preserve the Prose editor's Snapshot row. Add the same action to existing note editors where they edit the target. Leave `=` alone when it edits a different object, such as a track's schema. The palette, Command Mode and `gs` work even without a property card. Every sheet also has **History**. A cardless note must never need a card to reach old text.

The two existing Highlights command IDs open this sheet for eligible notes, with the closed-history variant visibly preset. Preserve `-C` semantics, including legacy Source sections on album editions. That extra confirmation for non-prose Highlights commands is an intentional UX change. Keep direct CLI automation available. Unknown CLI capability, unavailable provider, mobile or an excluded path gets an honest explanation or the unchanged legacy action under its own name. A command promising a kept version must never silently fall back to just exporting.

### The first screen

```text
  SNAPSHOT     AREA                                    History  3    ×
  Harbor

  v4   1 task added · 2 completed since v3
  ┌──────────────────────────────────────────────────────────────────┐
  │ Before winter planning                                           │
  └──────────────────────────────────────────────────────────────────┘
  Reading copy      12 open tasks · 7 closed omitted          Options
  Reading task      Harbor  ·  adds a task here               Change

  [ Keep + create reading task   ↵ ]      [ Markdown only   ⇧↵ ]
```

The title is the note, the label holds the caret, and the single primary button says what Enter will do. Use the card's existing hue for the small type marker and primary action, the normal text color for the title, tabular numerals for versions and the existing inset tray for options. Use one quiet summary and one decision per line. Keep counts out when unavailable. Count changed tasks only with unambiguous IDs and a Bob-owned comparison. Otherwise say “8 lines changed.” In narrow panes put actions on two full-width lines and wrap the destination before hiding a qualifier.

For a generated page the **same** middle rows would read

```text
  North piers                                      TRACK · Docks
  Stored page unchanged since v2

  Reading copy      6 records · 1 updated · 2 hidden notes omitted
                    Uses records. The stored page is out of date.
  Reading task      Harbor                                Change

  [ Print updated reading   ↵ ]              [ Stored page only ]
```

Here **Stored page only** is disabled because v2 already holds those bytes. If the file changed, Shift+Enter would save that page. Offer **Open v2** when unchanged. For a changed album, the secondary label is **Album file only**. A plain note uses **Markdown only**. Give the secondary button an accessible description saying no PDF, reference or task. Keep the same two gestures everywhere.

- **Preview.** Open instantly into a stable layout. Show “Checking saved text…” and disable submission until the relevant preview is current. Preserve the label if a save or validation fails. Never replay a queued Enter after the plan changes. A missing home gets **Choose task home**. Shift+Enter remains usable. Expose only supported options in a disclosure. An ordinary profile should explicitly describe any unfiltered hidden lines.
- **Unchanged.** Offer **Create reading task for v3** if there is no reading, **Open reading** if there is one, and a secondary explicit **Print again**. This changes prose's automatic primary “Print again” choice to prevent accidental duplicates. A pending copy gets **Waiting to file**. No added label, surprise task or new version for an identical capture.
- **Only a self-reading task changed.** Say “Only the reading task was added.” Default to opening the existing reading. Offer **Keep current Markdown** explicitly for the new exact bytes. Limit this shortcut to a provable single managed insertion using the filed task identity and previous bytes. A hand edit, child note or uncertain match is a real change. Never strip content from the archive.
- **After Enter.** Close and restore the caret on verified keep. “v4 kept” precedes “Ready to read · Open”, “Waiting to file” or “v4 safe · Print failed · Retry”. If the sheet closes early, let the one request finish. Show a durable row action as well as the toast. A lost result triggers a lookup by operation ID before offering another print.

### Finding the moment again

```text
  ▾  Snapshots      3 versions · latest yesterday           + Snapshot
     v3   Before winter planning     Dec 14 · 16:30       Open reading
          2 readings                 Latest includes closed tasks
     v2   First pass                 Dec 11 · 09:05       Retry print
     v1   Dec 9 · 14:22              Markdown only        Print…
          Earlier reading · Dec 3    Text not kept        Open ref
```

Keep the existing cabinet order and numbering algorithm. Snapshots comes above Outline when present and always before Properties. Show the latest five rows, then **Show older**. Mount only on verified history. No empty cabinet, sticker on every note, or extra line in the stored body. Preserve folds for the session. If history arrives during a numbered pick, cancel or finish that pick against its original stack before changing rungs. On notes with no cabinet, History in the sheet shows the same rows. Keep existing prose numbering, including legacy positions. On new histories give only verified or previously kept versions an ordinal. Group unmatched earlier readings separately.

Click a row for a read-only viewer. Click its reading button for the reference and annotations. Expand “2 readings” for dated options, coverage and destination. Label the pages **Saved file**, **Changes since**, **Changes in**, and, when available, **Reading text**. Keep prose section-aware diffs, with a raw comparison available for YAML or formatting. Other notes start with a line diff including frontmatter, folded context and exact source copy. On an album or track, compare two reading texts separately from the stored page. Compare captured member lists by route when available. Do not imply an album declaration diff explains record edits.

Default to inert text for historical tasks, embeds, queries and commands. The current version sheet (`241tq-plugin-cabinet-snapshot-sheet.js:419–426`) calls Obsidian's `MarkdownRenderer` with the live path. A faithful historical view must not execute a Dataview query, toggle a task, expand a current embed, run a Bob command or fetch new media. Render an allowlisted static preview from kept material, with explicit links labeled “Open current note.” Show a source view even when preview fails. Exact file export preserves CRLF and BOM. Clipboard text is for pasting.

Keep older/newer buttons and `[` / `]`, visible focus, a real close button, layer-by-layer Esc / `q` / Ctrl+`[` and the existing text-entry exception for `q`. Keep Tab available for focus navigation in the new sheet. Use labeled tabs and arrow keys in a new viewer, retaining existing prose shortcuts where feasible. Announce progress politely. Use underlining and strikeout alongside color. Follow the [WAI dialog pattern](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) and [WCAG guidance on color](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html).

## Coverage without a second type registry

Use `SnapshotTarget::VaultNote` from `src/native/highlights_ref/note_snapshot/classify.rs` with a vault-only entry point. Separate `can_keep`, `can_print`, effective profile, task home and reasons. `NoteKind` is a routing hint. The final plan determines the actual reading. Plugins should never reimplement these decisions.

| Target | Exact file kept | Reading behavior |
| --- | --- | --- |
| Prose and legacy article | Existing prose version | Existing typography, section diff and word drift. Preserve the normal parent preference and old CLI aliases. |
| Area, project, terminal project | Complete Markdown including closed tasks, logs and catalogs | Existing task projection, omitted counts and optional closed content. A terminal project can print but cannot receive the task. Show a valid ancestor or picker. |
| Album | Declaration and stored index | Print the current ordered edition. Show scope, selected count, hidden count and stale index warnings. Never assume the callout contains all members. |
| Record | This record including fields and private bullets | Print one card with album context. If resolution falls back to ordinary text, disclose it and require an explicit choice before that broader view prints. |
| Track | Stored generated page | Print from source records, preserving subtree order. No regeneration or repair on capture. If unavailable, offer keeping the file and explain repair. Plain printing of stale text is a distinct explicit choice. |
| Notebook, daily and period notes, root, bank, references, untyped and future types | Exact in-vault Markdown when the classifier admits it | Ordinary projection unless Bob selects a specialist. Show the recipe and destination. A reference captures its note, never its linked PDF as the original. A dashboard captures its query source, never the current screen. |
| PDF, URL, external Markdown, non-member or excluded file | No snapshot | Keep existing import/export commands. Reject ambiguity, escapes and dot directories, `_conflicts`, `_generated`, `_templates`, `lib`, `xlib`, `lit_review`. |

Respect the classifier even on an explicit path. An excluded file can still be imported through the separate plain-Markdown path. Treat generated history such as `ref_history/` as read-only input. If admitted by the classifier, a deliberate snapshot copies their bytes without promoting them to live references or task homes.

**Visibility is part of the preview.** Record-family editions hide eligible `#hide` bullets by default. Ordinary, notebook and task-bearing notes do not have the same guarantee today (`bob-cli-w2`). Offer an accurate warning before printing those notes or block the risky option until the shared predicate is available. Keep raw text private to the synced vault and explain on first use that even omitted material remains in exact Markdown. Hide balances, private excerpts and task text in cabinet summaries by default. No global auto-save or external upload.

## Implementation design

### Keep three identities separate

| Identity | Equality | Stored evidence |
| --- | --- | --- |
| Version | Exact bytes of one target, compared only with its latest kept version | Stable ID, canonical vault-relative path with extension, optional creation stamp, kind at capture, timestamp with offset, host, label, byte count and full raw SHA-256 |
| Prepared reading | One specific interpretation of a version | Version ID, effective profile and options, date and title, selected scope, provenance, frozen projected Markdown, prepared media, expected coverage, full bundle digest |
| Filed reading | A particular PDF, reference and reading task, potentially one of several for the same preparation | Print request ID, preparation ID, existing reference source pointer, birth PDF digest and current reference lookup |

A reading can fail before a PDF exists. A reference can move or disappear. Neither should change the version. Version IDs are scoped by their store and subject. A preparation holds that fully qualified key. Use `vN` only for human display and input shortcuts resolved once. Never equate `v4` with `__v4` in a PDF name.

**Reuse the current implementation by extraction.** Split the verified publication, lock, scan, ordering and Git helpers out of `src/native/prose/snapshots.rs` and `snapshot_write.rs`. Keep prose ownership, formatting, word counts, outline data, `articles` alias and section diff in the prose adapter. Keep the v1 store and public JSON readable and writable as today. The new service dispatches prose to the same store. Avoid a migration and avoid two histories if a note changes type. Check both stores by full path and known aliases before selecting a writer. Preserve earlier kinds on their rows.

For other kinds use a separate, versioned hidden tree. An illustrative layout is

```text
.bob/note-snapshots/
  versions/<path-hash>/<id>/original.md
  versions/<path-hash>/<id>/snapshot.json
  readings/<id>/reading.json
  readings/<id>/projected.md
  readings/<id>/assets/<digest>.<ext>
```

Hash the canonical vault-relative path for lookup, retaining the full path in the manifest and checking it on every match. Give IDs enough random entropy for two disconnected hosts. Keep full hashes for verification. Derive order by capture time plus stable ID and make same-host time monotonic. Under a short subject lock re-read the latest, stage on the same filesystem, sync, verify bytes and schema, publish without replacement, sync the parent, then release. A crash can leave staging for doctor, never a partially usable version. Do not change an existing manifest as jobs progress. Avoid a mutable synced catalog.

Keep exact-path matches unless identity contradicts the manifest. For new kinds follow a move only with strong corroboration, such as the original gone plus a unique creation stamp and a verified prior path or matching bytes. A date alone is weak. A copy must never steal an existing history. Detect changes of type, stamp or generation at a reused path and show uncertain history separately. Without an intrinsic ID, indistinguishable path reuse cannot be solved perfectly. Allow a manual, previewed association later. Old history remains accessible by ID or original path after deletion. For prose, retain the existing rename rules.

### One capture, two independently reportable results

1. **Resolve and preview.** The desktop service pins the initiating file and editor, saves, reads back bytes and checks the open buffer, including the existing BOM and line-ending rules. Use `saved_note::read` for the transient zero-byte save window (`bob-cli-y4`). Hash the actual file bytes. The CLI preview does no writes. Return the expected root hash and a separate token for any proposed reading, including scope, options, relevant dependency fingerprints, resolved home and warnings. Do not silently save other open notes. Warn when a referenced open buffer differs from disk.
2. **Keep.** On commit, recheck the pinned target and expected raw digest before publication. If stale, preserve the draft label and offer Refresh. Reuse the newest verified identical version. Emit `version_kept` only after verification. Markdown only stops here. Publication and Git status are distinct. Report “Kept locally · sync pending” if rules or locks prevent committing. Pause Git operations on a root mismatch.
3. **Prepare the reading.** Seed the saved root into the existing loader. Split content planning from the mandatory parent in `project_vault_note`. Reuse the existing album resolver, note projection and `assets::prepare`. Capture effective flags, as-of date, source routes and fingerprints including membership, selected members, omission counts, link decisions, image bytes and any generated diagram inputs. Recheck the dependency set and preview token before printing. If anything material moved, keep the root and ask to preview the changed reading. Re-enumerate album membership to catch additions and deletions. Refuse a mixed or unstable capture.
4. **Freeze before invoking the expensive renderer.** Persist the post-asset `projected_markdown`, prepared media, renderer settings and coverage metadata in an immutable, verified companion. Hash a canonical, length-delimited inventory of logical paths, content digests and effective options. Bind the preparation to the version. Preserve the current raw/composite `source_note_sha256` meaning and the projected `source.sha256`. Neither alone is an edition key. Store only what is needed to reprint, avoiding entire copies of unrelated records and hidden bodies from linked files. Keep generated links as captured. Tell readers that following a link opens today's target.
5. **File.** Reuse `create_snapshot_plan` after the input boundary, including profile rendering, coverage and clipping checks, stamping, code/link catalog, reference birth and existing intake locks. Supply the frozen inputs, never a path that restarts live projection. Keep `.bob/ref-sources` as the existing source for code copy and PDF provenance. Carry optional version, preparation and request IDs through the typed source catalog and queue evidence, verified against the correct source pointer and birth PDF. Validate reuse of a store keyed by birth stem plus projected hash. If an unchanged projection could reuse another request's catalog, persist a separate immutable receipt keyed by request and birth evidence. Never retag old content.
6. **Retry precisely.** If a prepared reading exists, retry that exact input after verification. A missing renderer is retriable. If a bundle is missing or damaged, stop and explain what is unavailable. If preparation itself never finished, offer **Prepare reading now** and show current dependencies. The same rule applies to a first print from Markdown only and pre-feature prose history. Historical prose keeps its stored bytes, while the proposed reading preview names any dependencies resolved now. A stale generated track can be inspected as saved, then freshly interpreted by explicit choice. Changing layout tools can change pagination. Retain the filed PDF for exact appearance and annotations.

**Avoid churn.** Compute equality of a proposed reading from target version, effective scope and meaningful displayed content/assets. Compare a normalized view before volatile timestamps and generated counters are added, and retain visible changes to scheduled lanes. On date-only drift, default to opening the existing reading and offer a fresh dated print explicitly. If equality is uncertain, show what changed and let the person choose. Use the exact bundle digest for verification, never a fuzzy comparison. Editing a nonselected sibling should not produce a new north reading solely because the album-wide hash changed.

**No silent replacement.** `bob-cli-y5` documents that the existing prose path always requests reread, which can replace a queued same-day PDF. Lock by stable version and preparation, recheck filed and pending requests, and reserve names across both the library and the local queue under the intake allocator lock. Treat an identical pending request as queued. Allocate a free reread suffix for a different request and preserve its lineage on eventual intake. Until that works, refuse the second print and retain both versions with **Print when filed**. Don't pass overwrite. For a remote host's unresolved claim say “Waiting for another device” and offer an explicit separate copy only. Local locks cannot guarantee globally exactly-once printing while offline.

### Interfaces and integration points

The proposed `bob snapshot` group contains commands that operate on deliberate note versions. Keep the existing `bob prose snapshot`, `snapshots`, `diff` and direct `ref create` contracts, refusal codes and existing aliases. The new surface previews writes by default. These are separate examples. The last assumes a prepared reading ID returned by a previous request.

```sh
bob snapshot take harbor.md -l "Before planning"
bob snapshot take harbor.md -l "Before planning" -w
bob snapshot take root.md -m -w
bob snapshot take docks.md -P harbor -S North -w
bob snapshot history harbor.md -f json
bob snapshot show harbor.md v2
bob snapshot diff harbor.md v2 v3
bob snapshot retry "$reading_id" -w
```

A `take` preview can also select a kept version using `-s/--snapshot` for a new reading and `-a/--again` for another deliberate copy. `show` writes verified original bytes only. `diff` with no endpoints defaults to latest kept → live and accepts a buffer. Keep familiar short/long option pairs, including `-e/--expect`, `-m/--markdown-only`, `-P/--parent`, `-w/--write` and the supported print filters. Refuse conflicting options. Keep internal preview and operation tokens out of the user-facing flag list. Wire help, completions, JSON docs and examples together.

Use a versioned, capability-detected response. A proposal for the essential facts is

```json
{
  "schema_version": 1,
  "command": "snapshot.take",
  "note": "docks.md",
  "profile": "album",
  "version": {"id": "v-id", "ordinal": 2, "state": "unchanged"},
  "reading": {
    "id": "edition-id", "request_id": "request-id", "state": "queued",
    "scope": "North", "records": 6, "hidden_omitted": 2,
    "planned_home": "harbor.md", "task": null, "ref": null
  },
  "sync": "committed",
  "warnings": []
}
```

Preview adds capability and refusal reasons independently for keep and print. Exit 0 for success, preview, reuse or a verified queue entry. Exit 1 when text is safe but the requested reading is incomplete or busy. Exit 2 for invalid requests or a failure to keep. Do not create a second task on a timeout. Return actual filed paths when available. Maintain the existing prose wire keys through an adapter.

- **Rust.** One reusable service, one `note_snapshot` projector, one reference intake path. Keep automatic prose archive behavior including its current warning-only direct export failure and explicit-output exception (`create.rs:3842–3877`). Make explicit Snapshot fail closed on archive failure. Show verifiable earlier note-derived PDFs as **Text not kept** when no original exists. Never recover originals from projected Markdown. Existing Git recovery can be extended only for exact single-file digests. A composite album digest cannot prove the bytes of a declaration.
- **Desktop.** In bob-plugins at `3644128e6`, extract the save/hash/serialization and progress plumbing in `bob-articles/src/036-prose-snapshot-service.js` to a shared desktop provider available without prose formatting. Keep `api.prose` as an adapter and retain old CLI fallback for prose. Reuse Ledger Tools' `241to`–`241tt` models, sheet, cabinet, parent picker and notices. Wire `bob-project-tasks/main.js` and `bob-command-mode/src/160-sheet-rank.js` to the same feature-detected command. Avoid two writers. No new Mac Capture integration is needed.
- **Scale.** Never add `scan_stored_versions` plus a full `scan_reading_copies` to every card, edit or fold. Build a disposable per-vault history index from manifests and reference headers once in the background, patch it after writes, and invalidate on change, sync or focus return. Hidden paths may not emit normal vault events. Revalidate the active note on explicit open. Paint cached data only. Page five rows and verify full text on demand. No index is authoritative.
- **Sync.** Extend the vault ignore allowlist for manifests and prepared assets, mark exact-byte payloads `-text`, exclude all staging and locks and keep hidden stores out of walkers. Test the actual allowlist with `git check-ignore`, `git check-attr` and a fresh clone. Doctor should flag invalid hashes, broken associations, interrupted preparation, ambiguous paths and missing Git rules. Preserve old data. Budget storage by measuring bytes per retained read, especially image-heavy albums. A verified second copy of print input costs space. Only add cross-version deduplication if actual growth warrants it.

## Critique and rollout

The biggest risk is shipping a beautiful history that quietly lies. Matching a PDF by time and hash is tolerable as a conservative legacy heuristic after exact path resolution. It is too weak as the new contract. Automatically treating task additions as edits by the author would also make people distrust the cabinet.

| Alternative | What it buys | Where it loses |
| --- | --- | --- |
| Browse Git and existing references only | Little new storage | Cannot prove what a failed print tried to read. Named points between syncs and original album files can be missing. |
| Widen the prose type check | Fast initial coverage | Carries prose discovery, basename fallback and word metrics into notes with very different semantics. Replaying live dependencies changes readings. |
| Save every transitive input on every keep | Strong reconstruction potential | Copies unrelated private notes and media. Even a simple checkpoint requires a healthy dependency graph. |
| Keep exact files, freeze only requested readings | Lightweight text-only checkpoints and honest retries | One more artifact to verify and sync. A later first print needs a fresh preview. This is the trade I would choose. |

### Delivery sequence

1. **Prove the boundaries.** Add fixed-clock fixtures for the cases below. Address the Git root guard and queued overwrite before enabling more automatic writes. Confirm the save-gap helper is used. Capture baselines for cold note open, warm sheet preview and a large image-heavy album.
2. **Deliver file history across all kinds.** Extract the store, publish the additive CLI and a read-only history viewer with raw diff, then connect the sheet and cabinets. Keep prose behavior and older clients green. Ship this independently if needed, clearly labeled **Keep Markdown** wherever reading support is incomplete.
3. **Enable readings by demonstrated fidelity.** First ordinary, area and project, then album, record and track. Add immutable prepared inputs, current-home reporting and safe queue reservations before enabling each. Reuse the same preparation for explicit prose snapshots. Preserve old records as text or legacy readings with honest limits.
4. **Verify in Obsidian.** Extend `scripts/obsidian-prose-snapshots-e2e.cjs` in bob-plugins to cover the real command ID, both hotkey paths, a cardless file and one generated track. Check keyboard-only operation, light, dark, forced colors, 320-pixel width, zoom, stale cache, disabled Bob Prose, older CLI and focus restoration. Measure the warm path against the baseline. Require zero process spawns from card paint and folding.

### Tests that should decide release

| Exercise | Pass condition |
| --- | --- |
| Same stem in two folders, same bytes on two hosts, a copied creation stamp, rename, delete and path reuse | No cross-assigned reading or silent history theft. Old versions remain retrievable. Sync order only changes displayed numbering. |
| CRLF, BOM, no final newline, intentionally empty file, in-place save gap, changed buffer after preview | Exact byte round trip or an explicit stale refusal. Never keep a transient empty save. |
| A → B → A, double Enter, killed publisher, corrupt original, partial asset, lost response | Three deliberate versions, one per simultaneous identical keep, no falsely ready reading and no fallback to live bytes. |
| Keep an area and file in itself, then add a child note under the new task | First reopening explains the managed insertion. The child edit is visible and can be kept. PDF keeps existing self-filter behavior. |
| Print album, record and track from the same album, then edit an unrelated sibling, a selected member and the stored track independently | No cross-match. Only real changes affect the corresponding view. The stale page never supplies a record-derived PDF. |
| Fail after freezing, then edit or remove an embedded note, image, album member and task destination | Retry prints the verified frozen content or clearly refuses. A destination change requires a valid filing choice. A first print from text-only history discloses current inputs. |
| Two same-day offline prints, concurrent retry, later intake, reference rename and overwrite | No queued PDF lost. Each reading leads to the right annotation target or an explicit unavailable state. No guessed task success. |
| Clean clone, ignored metadata, symlinked root, nested non-repository, sync during capture | Verified payloads survive a round trip. A local-only result is visible. An enclosing repository's index, HEAD and remote remain untouched. |

### Decisions and evidence for the implementer

The binding precedents are `decisions:prose-snapshots-are-archive-first`, `decisions:prose-notes-are-owned-prose`, `decisions:reference-sources-are-preserved-write-once`, `decisions:references-are-ingested-at-birth`, `decisions:reference-parent-is-projected-eagerly`, `decisions:album-tracks-are-stored-projections`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:q-and-ctrl-bracket-mirror-esc`, `decisions:vault-root-is-path-canonical` and `decisions:bank-hub-is-path-canonical`. Keep `bob albums sync` the only track writer. A snapshot is never a reason to adopt a note as prose or turn a hub into a task home.

For implementation details start with bob-cli `docs/{prose,highlights-create,vault-git-sync}.md`, `src/native/highlights_ref/{create,source_store,recapture,birth}.rs`, the `tests/fixtures/note_snapshot/` projections and `tests/cli/prose_{snapshot,diff}.rs`. For interaction parity use bob-plugins `docs/{prose-card,cabinets,bob-articles,bob-project-tasks}.md`. The experiments above exercised the CLI and real PDF generation. The layouts, new commands, performance checks and rollout are proposals. I did not run a live Obsidian session or a multi-device sync trial.

## Recommended solution

**Build one Snapshot sheet for every eligible vault Markdown note.** Keep `gs`, Enter for the reading flow and Shift+Enter for an exact file alone. Make the most useful moment easy to name and easy to find later. Keep the cabinet quiet until there is history. A saved version should always answer “what was in this file?” and each reading should preserve “what did Bob prepare for me to read?” Start with exact file history everywhere. Expand printing only when the retry, queue and self-filing tests hold. The test I would insist on is simple. Fail a print, edit a record, then retry. The old reading must still contain the old record.
