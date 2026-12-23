# Let a task become a note under a heading

**Independent design research · bob-cli-152 · cdx · 23 December 2026**

**Build it.** Keep `>` destination-driven. A task can move to a task home, merge into another task, or become a bullet under a heading. Extend the last operation to **existing records, notebooks and prose notes**. Start with the Question record in the screenshot. Let the picker supply `#Notes` in one selection. A pasted bare record should pause with that same choice.

The decision worth Bryan's attention is **what happens to the source**. Today's section merge cancels it. In this example the source is a reading task, so that can also tell reference sync to mark the reading abandoned. Show both changes before submission. If the goal is only to save the reference, offer the ordinary linked note as a separate draft edit that keeps the task open.

## What the screenshot actually shows

I read the original task attachment via Bob's digest-checked, read-only image endpoint. The Mac panel shows `@dev+ref-athena-root-disk-failure-forecast >` followed by an existing record in `question/`. The small question mark over the route is display decoration, as confirmed by Mac `CaptureRecordPresentation.swift::CaptureRecordRouteAdornment`. The red outline surrounds an **added, dated bullet containing the source marker and arrow verbatim**. The panel says Ready and offers Capture. It has already found the record. It has lost the operation.

Two details affect the design.

- The targeted source lookup returned a Ready task whose title is a wikilink to a chat reference. Read-only Dataview showed the reference has status `ready`, parent `dev` and an embed of this exact task. The Question record already links to a **different** task. Keep that backlink, Ask, Answer, Topic and Area intact. The useful new content is the linked title of the reading task.
- The linked, blocked Ctrl+Shift+M task explicitly asks for migration into a note bullet under an H2, including creating a missing H2 and working within the same file. That supports section semantics. It does not establish that Bryan wants to abandon this particular reading. The keymap is separate work.

The vault sample gives a practical order of operations. Read-only counts by `type.file.name` showed 358 records, including 3 in `question/`, and at the vault root 10 albums, 39 notebooks and 2 prose notes. These counts use `file.folder = ""` for root files and `type.file.name = "record"` for records, before validity checks. Offer ten album entry points and search one album at a time. Hundreds of individual records would bury the short list of task homes.

## Reproduction and evidence

I used the installed `bob 0.10.0+210.g0ad02d1` matching bob-cli `0ad02d1579d435f4c48159a521b1d9ee8b423e3a`, grammar 58, and inspected Bob Mac Capture `76b4b6812a7e9f925ca63646eef64f80d14e625c`. The screenshot shows slightly earlier builds. I ran `capture-parse`, `capture-complete` at the UTF-8 end cursor and `capture --dry-run --no-clip` in disposable synthetic vaults. I made no capture or sync calls against Bryan's vault. The table records actual results.

For a small reproduction, use area notes `dev` and `work` with `## Tasks`, a `^read` task in dev titled `[[ref/chat/demo|Disk forecast]]`, notebook `lab`, prose `story`, a dated album `question` with fields `ask` and `answer`, and an existing `question/disk_life.md` record with those fields populated and `## Notes` and `## Evidence`. The failure reproduced with both canonical `[[record]]` plus parent and a legacy noun-typed fixture. Prefix each destination with `@dev+read > `. Quote the whole draft at a shell.

| Destination or variation | What Bob does today |
| --- | --- |
| `@work`, `@work#ideas` | Moves the live task, or merges as a plain bullet, creates Ideas and cancels the source, respectively. Same-note `@dev#ideas` also merged. |
| `@question/disk_life` | Parses `record_update`, body `@dev+read >`, no diagnostic. Dry run adds `- *2026-12-23 13:10* — @dev+read >`. No source mutation. |
| A missing source, duplicate source, two distinct sources or `@dev+read> ` followed by that record | Still previews a literal note. Source checks and the glued-arrow diagnostic are bypassed. |
| Same record with child `- answer:: more` | Also proposes changing Answer to `more`. It is unsafe to repair only the displayed bullet. |
| `@question/` or `@question/^test` | Takes the record creation path. With required fields it asks for data. With both fields optional it planned new `question/dev_read.md` or `question/test.md`. |
| `@question/disk_life#Notes` or `@question/disk_life#"New Evidence"` | Refuses `transfer_destination_marker`. This gives a useful migration boundary. |
| `@lab`, `@lab#ideas`, `@lab+other` | Refuse `notebook_holds_no_tasks`, even though section and named-note suggestions appear. Ordinary `Note @lab#ideas` succeeds. |
| `@story#ideas` | Parses `task_merge` and suggests Ideas, then fails `merge_section_reserved`. Ordinary `Note @story#ideas` succeeds. |
| `@que` then `@question/di` | Offers “New question” with `question/ `, then an existing record. Both continuations point at the field walk. |
| Configured `@1q` album scope | Ordinary `@1q` expanded to `@question/`. After `>` it was treated as a move to `1q` with an irrelevant `+` hint and no rows. |

A second control used a linked `#ref` title, an unchecked requirement, nested text and `[[#^other]]`. A section merge into `@work#notes` preserved the reference link in the clean title, qualified the local link to `[[dev#^other]]`, left the original block in place with a Cancel Log, **and copied the unchecked row**. That last byte sequence fails both `record_checkbox` and `notebook_checkbox`. Simply removing the type check would create invalid notes.

## The interaction I would ship

### One rule you can read in the draft

Keep `@` for the place, `/` for an album's record and a glued `#` for a heading. Keep the existing task and drawer forms. Where the UI shows a human title, the draft still contains the exact route. In a transfer, a **bare note never changes from a move into a cancellation because its type changed**. Require the section to be visible in the final text for the new destinations.

| After `@dev+read >` | Action |
| --- | --- |
| `@work` | Move, under today's area and open-project rules. |
| `@work+plan` or `@work+plan#research` | Existing merge into task or drawer. Keep `> +query` as the vault task selector. |
| `@work#research` or `@dev#research` | Existing section merge, including same-note support. |
| `@question/` | Choose an existing record. No create row, field requests or trailing space. |
| `@question/disk_life` | Exact record found. Show **Use Notes** and **Choose section**. This is the screenshot state. No write yet. |
| `@question/disk_life#Notes` | Merge into the record's Notes. Create the H2 if safe and missing. |
| `@question/disk_life#evidence` or `@question/disk_life#"Field Tests"` | Select or explicitly create a record H2. |
| `@lab#hardware` | Merge into the notebook's Hardware section using its note conventions. |
| `@story#sources` | Merge into an explicitly selected prose H2. Include the permanent `[[article]]` alias. |
| Bare `@lab` or `@story` | Prompt for `#section`. No top-of-file insertion or fallback to the owner. |
| `@question/^new`, `@lab+other`, `@question/disk_life+id` | Explain that a transfer needs an existing note and a section. A notebook bullet ID identifies a note. |

**Requirement changes.** I would narrow “other note types” to places with an authored section writer. Keep the left side task-only. Do not add arbitrary paths, live checkboxes in knowledge notes, new files, field updates, transfers into notebook sub-bullets, or reverse note-to-task conversion. An album is a chooser, never its generated catalog. Exclude track pages, references as destinations, root and bank hubs, day/period templates, archives, hidden/generated paths and unknown types. A reference **link** as payload is central to this case. A reference **file** as a destination would require its own rules for preserving managed annotations, embeds and generated regions.

**Second adjustment.** I would explicitly complete the pictured draft with `#Notes`. Implicit Notes would save five letters and a hash for typists, but it would turn a previously successful record update into a destructive merge on replay. The picker can supply those characters. The grammar-58 CLI refused the canonical new record form in my probe. The old bare form becomes an actionable incomplete transfer on updated Bob. This is still a breaking language correction. I would reconsider bare shorthand only if Bryan explicitly accepts that replay risk.

### From the keyboard

1. At `> @` keep familiar home ranking. Label rows by result, such as **Move · Work**, **Merge into a section · Lab**, **Choose record · Questions ›**. Keep empty-query browsing compact and search across these groups by the existing matching rules. Don't flatten the record catalog or show “New question”.
2. Choose Questions. Insert `@question/` and show the existing title-first list for that album. Give each row a quiet second line with the stem and one distinguishing field when available. For a record row, **Tab** accepts the visible “Use Notes” path, inserting `@question/disk_life#Notes`. Typing `#` after a resolved stem opens its H2 list. For a pasted exact bare record, offer the very same Tab edit. If Notes is ambiguous or unsafe, offer the section list instead.
3. Notebook and prose rows continue at `@stem#`. For every section menu, list eligible H2s in document order with the resolved file above them. Distinguish **Create “Field Tests”** from an existing heading. A near miss offers the real heading. Quoting can request the precise new title, never bypass reservations or ambiguity. After an exact token, drop selection so further typing is safe.
4. A picker acceptance edits only the draft. An active picker consumes its acceptance key. Return on the settled transfer card performs **Merge**. Esc backs out one level and retains the text. Preserve the existing bulk Capture footer, with one consequence-bearing card per transfer. Never let a keystroke both choose a record and cancel work.

Use the existing purple merge arrow, muted source locator and first-touch section diff. Give the destination the strongest typographic emphasis. Cut the middle of a long path before cutting the title or heading. The preview should fit the current panel where the screenshot spent four rows on irrelevant schema fields.

```text
  MERGE AS NOTE                                      1 task
  Disk forecast                            Ready → Cancelled
  dev.md · ^ref-demo
      ↓
  Question    How long will the disk last?   ›   Notes
  question/disk_life.md
    +  Disk forecast                                   link

  Reading status can change to Abandoned on sync.
  [ Keep task and add link ]                       [ Merge ]
```

Here “Disk forecast” represents the rendered wikilink. The expandable exact diff preserves its destination and alias. Show **New section** only on creation. On a managed reading, use the explicit **Merge and Cancel Reading** label in the final confirmation. Let the heading, status transition and consequence speak without color. VoiceOver reads the source count, target title, heading, creation state and cancellation effect once. Keep the old card visible but inactive while recomputing. Never show a green added row containing the literal transfer as the success state.

For the pictured single linked title, **Keep task and add link** should replace the draft with the ordinary note `[[ref/chat/demo|Disk forecast]] @question/disk_life`. I verified that form previews the linked bullet. Offer this only when Bob can generate and reparse a lossless link-only alternative for Notes from a single title with no authored children. It previews afresh, never submits. No new copy operator. If unavailable, the warning and an ordinary-capture example suffice.

This follows [Obsidian's file and heading address model](https://help.obsidian.md/links) and [Apple's guidance on alerts](https://developer.apple.com/design/human-interface-guidelines/alerts). Prefer an inline consequence for routine merges. For the unusual reading-status effect, require explicit confirmation. The first Return may open that review, but a repeat must never accept it. Do not claim Undo without a tested inverse.

## Implementation boundaries

All paths below are relative to bob-cli unless marked Mac. These are design recommendations. The experiments above exercised the current binary.

### 1. Give the arrow ownership before destination interpretation

The strict paths in `src/native/capture_language/draft.rs:1415–1457,2197–2230` and editor path in `editor_parse.rs:3330–3349` try records first. `record.rs:504–571,839ff` accepts a trailing album route and treats the preceding bytes as title or note. The transfer scanner then never sees them. Independently, `transfer.rs:544ff` expects the ASCII root route alphabet from `markers.rs:387`. A slash fails that test. For notebooks `notebook.rs:1777` already steps aside for operators, then `draft.rs:2383ff` and `editor_parse.rs:3398ff` reject notebooks on **either** side.

Use one shared, span-aware decision on the masked parent line. Reuse `scan_transfer_line` and `task_sources.rs`. Give its claimed valid, incomplete and invalid results precedence over the record claim for a leading task-source run and arrow, including the scanner's existing near forms. Keep escaped and unclaimed items on their existing literal paths. Audit the singleton, batch, `item.rs`, editor, completion, pending and rewrite calls together. A guard just around the successful record update misses creates, malformed lines and editor-only claims.

- Preserve `A > B @question/`, route-first record prose, fields containing operators, blockquotes, inline code, wikilinks, opaque recipe text, forced destinations and list restrictions. Keep `@@` from absorbing transfers. For literal text, `@question/disk_life` followed by a child `- @dev+read >` worked in my probe. Pin the existing escape behavior with tests.
- Parse an album destination only in the right-hand slot. Keep distinct dir, original stem, selector and exactness, with absolute half-open UTF-8 ranges. Enforce one safe stem component, the existing update alphabet and album policy. Also require a round-trippable path and heading for provenance. Refuse or safely encode link delimiters that could change the target. Do not globally broaden `is_route_token`. Keep `<`, task sources and unrelated paths unchanged. Audit `is_single_destination_token` since `<` uses it for teaching rewrites.
- Distinguish `@album/` needing a record, an exact resolved bare record needing a section, and `#` needing a selector. Unmatched prefixes may filter the menu but can never pick a file at commit. Invalid album, missing or ambiguous record, `tracks`, unsafe paths, child bullets, repeated sources, bad suffixes and trailing text must yield specific errors and **zero writes**. A disabled or damaged album cannot make a claimed transfer into prose.
- Keep notebook rejection for sources and task-shaped destinations. Permit only the section form for notebooks. Known taskless bare targets need contextual guidance. A pure lexical scanner lacks that information. Pass the resolved need and item index forward instead of relying solely on `capture/transfer_pending.rs:10–92`, which re-scans raw text and reconstructs four forms.

### 2. Resolve the file and the heading once

Create a small resolved section value with canonical relative path, note kind, display title, real heading, existing/create state, insertion range and writer policy. Separate syntactic shape (`section`) from destination species (`record`, `notebook`, `prose`, existing home). Resolve against the staged batch. Use this value in section discovery, validation, insertion, preview and retry identity. Share pure rules across calls, re-resolving on fresh inputs before commit.

| Target | Source of truth and writing rule |
| --- | --- |
| Area or project | Keep `task_merge/containers.rs:210–405` and its structural and reserved H2 rules. Leave `task_move/plan.rs:1543ff` unchanged. Move eligibility and section eligibility are distinct. |
| Record | Resolve the album with `capture_record.rs` and use `records::resolve_update_target` plus `capture/record_note.rs` staged lookup. Match the exact, unique folded stem in that album, validate membership, kind, parent and symlink rules, preserve the stored spelling. Never use a vault-wide basename fallback. Extract the selector logic from `record_note_inputs_with_sections`, including ambiguity and near-miss errors. |
| Notebook | Use `capture_language/notebook.rs::resolve_notebook_section` and `capture/notebook_note.rs` for placement, its own near-miss tolerance, duplicate guards and `[created::YYYY-MM-DD]` on new note roots. Insert after the previous note’s entire subtree. |
| Prose | Honor `[[prose]]` and `[[article]]` and the prose heading model in `docs/prose.md`. Resolve a unique real H2, accounting for owned numbering. Preserve the raw heading for links. Do not run formatting or renumber the document. For new prose H2s require an explicit create choice or quoted title. Refuse a structural ambiguity, mixed type or unsafe body. |

For records, I would treat canonical `## Notes` as the ordinary note destination, including the album's dated and agent-signing policy. Use named-section rules elsewhere. This is a deliberate choice for the new transfer form. I verified that ordinary dated updates stamp the root while a current explicit `- #Notes` group writes an **unstamped** child. Keep those existing forms unchanged. Use the existing Notes insertion position and reject duplicate normalized Notes headings before the writer's first-exact match. Preserve the record's YAML, walk line and other sections. Share the album preimage guard and final index staging from `capture/record_note.rs:467–650,967ff`. An unchanged retry must skip even incidental index repair.

### 3. Use explicit section merge for the transaction

`capture/transfer.rs::plan_transfer_item` currently decides move from `destination.kind == Note`, resolves paths and calls `plan_explicit_merge`. Keep that fork. Feed the typed section into the latter with the record context available from `capture/plan.rs`. The generic `resolve_transfer_note` can resolve paths but cannot establish album ownership. Don't make `task merge -i … -s …` implicitly bypass a record writer by deleting the area/project guard. Expose shared section planning there only when it can honor the same writer and guards. The separate keymap can later consume the same resolved destination and consequences. Keep `decisions:task-move-never-advances-the-walk` in scope for that work.

1. Resolve and validate all sources in typed order. Retain canonical deduplication, overlapping-source refusal, closed-source and retry rules, recurring and open-subtask checks, project open-work restrictions and existing special-task policies. Reject a section merge with any open dependent, including ID-less or inherited dependents, via `merge_section_has_dependents`. There is no new task to wait on. Report outstanding prerequisites.
2. Reuse `task_merge/payload.rs` for the clean title, copied authored body, anchor stripping, local-link qualification, fenced code and indentation. Exclude managed edges, logs and direct SASE recipes. A section receives the answer as ordinary content under existing merge rules. Do not invoke Question completion or modify record fields. Do not interpret copied `+stem`, `%c`, tags or `key::` text as fresh capture input.
3. Add a destination-specific insertion step **after** the shared copy and repair pass, at the non-task branch of `prepare_task_merge`. Use the native note writer for placement and stamping with already-prepared multiline fragments. `records/render.rs::RecordNoteInput` models text and flat child strings. Converting arbitrary task bodies through it would risk flattening tables, paragraphs, code fences or nested notes. Factor out the heading placement and lead rendering instead. Verify the inserted bytes in context.
4. **First release safety choice.** If the resulting copy contains real checkboxes outside code, refuse the whole new note transfer and identify the source and first offending row. Offer an existing task target for live work. Reuse `notebooks/rules.rs` and `records/check.rs:485ff` predicates. Avoid silently losing requirement state, inserting closed subtasks, or changing existing area/project semantics. A later, explicitly previewed conversion to plain text can cover this case if usage warrants it.
5. Preserve cancellation in place, original ID and body, prune affected open ledger links, retain recorded history and emit no task successor offer for a section. Store one managed Cancel Log reason per source, e.g. `📥 merged into [[question/disk_life#Notes]]`. Use canonical path and heading in `task_merge/retirement.rs::section_log_matches` and `stage_section_provenance`. The former currently re-resolves via project drawers. Confirm a retry by managed log identity, never by title or matching prose. If the resolved identity changed, refuse. Mix unchanged and new sources without duplicating earlier copies.
6. Keep staged merge reads, membership, write ordering, album edits and rollback under `CaptureBatchPlanner` and `capture/relations_merge.rs::{load_staged_snapshot,stage_merge_plan}`. A later item sees earlier edits. Include a record created by an earlier, valid standalone item only through its staged identity. One bad source, changed file, missing album or failed install aborts the whole batch. Do not chain a records command and a task cancellation.

**Reading tasks need a specific consequence.** Detect the managed association with `ref_residence.rs` and `ref_tasks/select.rs`, never the `ref-` prefix alone. A section merge leaves the original tombstone and managed embed at the old address. No reference reparenting, PDF edits or eager status write. `docs/highlights-ref-sync.md:2214–2257,2449–2479` maps a selected cancelled reading to `abandoned`, subject to sync conflicts. A link copied into a plain note carries no reading-task identity. If selection is ambiguous, surface the conflict. For a reading task in a new section destination I favor a guarded confirmation using the existing capture digest pattern (`--agent-todos`, `--mail-close`). Return one batch-level explanation and confirmation token from dry-run. A public option for passing it back needs a short alias and generated help. Bind it to the affected source identities and preimages, resolved destination and effect, excluding volatile render time. Recompute at submit. Missing or stale confirmation must write nothing and show the current consequence. Cover the direct CLI too. This costs a confirmation for a real lifecycle change, while ordinary transfers stay fast.

### 4. Keep picker, preview and submit in agreement

- `capture_complete/engine.rs:138–151,551–560,1571–1620` handles record assists early and attaches generic album continuations even when transfer scoping ran. `transfer_assist.rs` does nothing for `DestinationRoute` and adds the `+` hint for every bare note. Give the transfer role control of **both** row eligibility and continuations. Preserve `> +`, source filtering and ID assignment. Offer taskless kinds only on the destination side. Keep digit scopes out of this first change unless their parser proof and continuations also work in this slot.
- Reuse record targeting and ranking but disable creation, field-walk flags and record-body rewrites in the transfer slot. Return Bob-authored replacement ranges and cursor positions, preserving a suffix already typed. A heading selection must insert a glued selector, never the existing record group's nested bullet template. Check `capture_language/rewrite.rs` for the existing `.` and `,` aliases, separator changes and `@@` absorption. Do not invent a new shortcut.
- Keep `schema_version: 1` and bump to the next capture grammar revision (59 if still free). Mark the behavior break with `!` and publish a literal-text migration example. Complete forms should remain `task_merge` with `transfer.destination.kind = section`, `merges[].target.kind = section`, canonical path, actual section and creation flag. Add optional destination species, title and consequence data. Preserve `transfer_source`, `transfer_arrow`, `transfer_destination`, `transfer_pending`, `task_blocks` and `section_blocks`. Teach `capture/task_blocks.rs::SectionBlockTracker::finish` to locate typed sections using the right heading rules. It currently calls `project_h2_drawers` for both images and can miss valid headings. Reconcile the final preview after any walk and album staging.
- Mac `Sources/CaptureCore/CaptureTransferPresentation.swift` already displays this shape. `CaptureTransferFailurePresentation.swift` supports pending sources and forms. In `Sources/BobMacCapture/CapturePanelModel.swift`, `isRecordCompletion` treats `record_target` or any `record` object as a Record Card. `cachedRouteCompletion` and `CaptureRecordRouteCache` can add a trailing space and start field entry. Mark transfer-owned results explicitly, bypass generic cached successors, and route those rows through the transfer UI before record handling. Keep field editing out of this flow. Test cached and cold behavior, stale results, VoiceOver and key repeat. Only Bob interprets syntax and writes.
- Coordinate rollout. Mac's `CaptureGrammarGate.minimumRevision` is 15. A feature flag alone cannot catch a pasted bare draft which older Bob reports as an ordinary record. Ship the CLI fix first, then raise the new app's submit floor to the fixed revision with a clear update message and draft retention, unless a backported safe refusal is explicitly available. Raising the floor blocks even ordinary capture with an old binary, a deployment cost worth avoiding through CLI-first installation. Older clients with new Bob must be able to fail safely at confirmation. Old client plus old CLI retains the defect. Update the capture, merge, record, notebook, compatibility and Mac protocol contracts, generated help where applicable and the transfer guide. Require the documented build, docs and macOS checks for future changes.

### 5. Performance evidence

I timed process launch through JSON decode in a Linux x86-64 test directory with the same fixed source, one target record and varying numbers of additional small records in the same album. Each cell is the median of seven sequential invocations after two warmups, in milliseconds. These are directional observations on the **old behavior**, with filesystem caches warming naturally. They do not measure a prototype or Mac p95.

| Additional records | Parse bare record | Complete `@question/di` | Dry-run accidental update | Dry-run control `@work#notes` |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 13.2 | 10.5 | 17.0 | 18.4 |
| 200 | 16.6 | 25.1 | 24.5 | 30.2 |
| 1,000 | 26.6 | 130.2 | 51.9 | 82.4 |

There are two concrete risks. `capture_complete/records.rs::target_menu` clones the folder rows and calls `resolve_update_target` for every record **before** checking the query. `records/catalog.rs::lookup_stem` scans and folds the folder each time, making this path quadratic in album size. The resolver also checks symlinks. Separately, `capture/relations_merge.rs::load_staged_snapshot` walks and reads the link-repair set, including unrelated Markdown. Do not invoke it to decide whether a menu opens.

Reuse a validated warm summary by folder and a once-built folded-stem map with explicit collision buckets. Match titles and stems in memory, retain safety checks, revalidate the chosen file before mutation. Read only the selected record body for H2 suggestions. Share one guarded snapshot and overlay per batch for settled planning. Patch relevant caches on commit. Avoid additional per-key processes. Measure record counts and actual opens along with time. Compare before/after via `scripts/dev/bench_capture` and Mac `Scripts/capture-perf-report`, with large unrelated folders too. Respect picker open ≤100 ms, local filtering ≤16 ms, settled preview ≤150 ms and first post-commit parse ≤25 ms at Mac p95. A budget miss or over 20% regression blocks landing under `decisions:capture-keystrokes-have-latency-budgets`.

## Alternatives and decision tests

| Option | Benefit | Deciding cost |
| --- | --- | --- |
| Let every Markdown file hold live tasks | Bare destination keeps the verb Move | Breaks residence, review and checkbox invariants. Records and notebooks would fail their own checks. |
| Bare record silently means merge into Notes | Shortest exact input, matches the pictured gesture | Reinterprets already-valid note text as cancellation. A reading task makes that especially costly. |
| Only copy a link, keep all sources open | Good for citations and active reading | Leaves triage unfinished and cannot migrate a task with notes. Keep this as the explicit alternative. |
| A new operator, type prefix or global file chooser | More room for future file kinds | Duplicates route discovery, invites managed targets, and still requires fixing the old parser. |
| **Explicit section, supplied by the picker** | Reuses the existing merge verb, visible place, validation and cancellation history | One extra acceptance for a fully pasted bare destination. Worth it for an unambiguous commit. |

### Acceptance checks for the implementation

1. **Screenshot fixture.** Model a real `#ref` task, managed embed and existing Question linked to a different task. Bare route is pending. Tab yields `#Notes`. A guarded merge lands exactly one linked bullet with the expected stamp, one tombstone and one provenance entry. Verify the original backlink, fields and reference parent/embed survive, with the reading consequence visible. The link-only edit instead leaves the source byte-identical.
2. **No false success.** Sweep every UTF-8 character boundary in that input and a bulk version. Never yield a record create/update once the arrow is claimed. Include glued arrows, missing or duplicate IDs, extra fields, explicit new stems, quoted multiword headings, apostrophes, accented stems, existing suffixes and a preceding emoji. Keep the `record_claims_before_transfer` prose control in `capture_language/tests/record.rs`.
3. **Destination rules.** Test exact, missing, duplicate and near H2s in records, notebooks and both prose type spellings. Include numbered prose, quoted exact create, structural headings, fenced examples, CRLF, no final newline, a noncanonical Notes spelling, corrupt albums, case collisions, symlinks, traversal, track paths and identical stems in two albums. Verify that the scanner, completion, preview and writer agree.
4. **Semantic preservation.** Include a rich source with tables, local links, code containing checkbox-like text, a recipe, logs, answer and attachments. Check leading and nested checkboxes outside code refuse. Include dependent, recurring and project-with-open-work refusals. Run record and notebook checks on synthetic results. Confirm that no task is born in a taskless note.
5. **Transactions.** Compare dry-run to commit at a fixed time. Retry, mix old and new sources, merge twice into one newly created H2, update a record earlier and later in the batch, and test same-note area merges. Race a changed source, changed heading, retyped destination and changed album. Inject a later installation failure and verify all involved files byte-for-byte. Extend `tests/cli/capture/{transfer,complete_transfer,record}.rs` and `src/native/task_merge/tests.rs`.
6. **Clients.** Replay identical JSON fixtures in CaptureCore and the app, including partial and missing fields, warm cache, stale callback, mouse and keyboard selection, mixed bulk, long paths, dark/light appearance, VoiceOver, old CLI and old client. Validate docs and compile the Mac targets with their repository checks. This research included source inspection and executable CLI probes only.

### Governing decisions

- `decisions:capture-sigils-say-where-what-how`, `decisions:route-scopes-cover-task-homes` and `decisions:mac-capture-is-a-thin-client` govern syntax, eligibility and ownership.
- `decisions:notebook-routes-write-notes`, `decisions:record-section-bullets-select-record-h2s`, `decisions:prose-notes-are-owned-prose` and `decisions:album-tracks-are-stored-projections` govern note content. `decisions:vault-root-is-path-canonical` and `decisions:bank-hub-is-path-canonical-never-area` keep hubs out.
- `decisions:reference-parent-is-projected-eagerly`, `decisions:questions-file-before-done`, `decisions:task-deps-are-depends-on-links`, `decisions:task-reqs-are-met-with-their-task` and `decisions:task-owned-sase-blocks` govern source effects. Read the latter with the later answer-zone rule.

## Recommended solution

**Extend section merge.** First fix the transfer claim so an attempted transfer can never quietly become a record edit. Deliver the Question-record path end to end, then notebooks and explicitly chosen prose H2s through the same interface. Keep bare task moves, source grammar and existing task/drawer merges intact.

For the screenshot, selecting the record should produce `@dev+ref-demo > @question/disk_life#Notes` in the abbreviated example. Show the linked title going into Notes and the reading task changing to Cancelled. Make the choice to keep reading equally clear. The draft says where the note will land. The preview says exactly what will happen to the work.
