# Universal creation timestamps and safe item conversion

Independent design research by **cdx**, 2026-12-14.

**Recommendation:** build a shared creation-metadata contract and one compact “Change item” chooser. Use `created_at` for precise creation timestamps on newly authored tasks and note bullets; retain the existing date-only task `created` field for compatibility. Keep storage, presentation, and conversion semantics separate. Do not replace every historical note prefix with a purported creation datetime.

This is a good direction, but the literal “one field everywhere” implementation would currently break working consumers. The compatibility cost is observable, not hypothetical.

## 1. What the request actually includes

I read the requested block through `bob query`, selecting `file.lists` in `bob.md` by block ID. The task says:

> All note bullets and tasks should use the same (`create`?) property for their creation datetime!

Its child requirement asks to rework `Ctrl+Shift+T` to prompt for an action, such as splitting out a task, converting to a note, or turning a note bullet into a task requirement. Its links point to:

- `bob.md#^revert-datetime-notes`: reconsider the recently added note datetimes, potentially with configuration or a grace period.
- `bob.md#^datetime-shorthands`: render note datetimes more compactly.
- The antecedent `bob.md#^note-bullet-datetimes`: stamp notes added after a task's creation, but not notes authored with the task.

This is about **list-item creation metadata**, not creating new property-card notes or adding YAML properties. I consulted the neighboring task text, current implementation, and relevant decisions independently. I did not read another swarm researcher's report, transcript, or conclusions.

The task is a direction rather than a complete implementation plan. Its missing decisions are consequential: what “created” means after conversion; whether a date prefix describes writing time or an event; what “all bullets” includes; and whether compatibility with Tasks remains required.

## 2. Findings that change the design

### There are already several distinct time meanings

| Current object or operation | Existing representation | Meaning or limitation |
| --- | --- | --- |
| Newly captured task | `[created::YYYY-MM-DD]` | Task creation day; widely consumed |
| Notebook note and some section bullets | `[created::YYYY-MM-DD]` | Item creation day |
| Note appended to an existing task | `*YYYY-MM-DD HH:MM* — text` | Normally the write minute, but may be explicitly backdated |
| Dated record note | Same italic lead; optional agent name | Can describe the observation/event rather than creation |
| Work, Schedule, Rotten, Cancel, Reopen log entry | Dedicated timestamped lead | Managed history, with its own accepted contract |
| Note-file frontmatter | `created: YYYY-MM-DDTHH:mm:ss±ZZZZ` | File/note identity; not a child bullet's birth |
| Note split into a task | New task gets today's `created`; old lead stripped | Explicit creation of a task identity |

Evidence: `docs/capture.md` “Task-note stamps”; `src/native/note_stamp.rs`; `docs/notebooks.md`; `docs/task-split.md`; `src/native/capture_project_note.rs`; `decisions:task-log-entries-are-stamped-at-write`.

The current note writer converts a typed date-only prefix to `00:00`. The display contract treats that value as “no time given.” Therefore neither a legacy `00:00` nor a backdated lead can safely be reclassified as an exact creation instant. The current split helper also strips an agent-signed lead, making author preservation a concrete consideration when redesigning conversions.

### Compact rendering is already implemented

`docs/date-marks.md` and the plugin's `136-stamp-marks.js` already implement:

- Time today; `yesterday` or a calendar day later.
- Exact datetime on hover and original bytes on copying.
- Muted, smaller typography, tabular digits, and source reveal when the caret enters the stamp.
- Shared rendering in Live Preview and Reading view, with rollover updates.

The linked shorthand request should therefore be evaluated against the implementation now present. A new timestamp project should extend this renderer, not introduce another chip system. I verified source presence; I did **not** verify deployment or appearance on every host.

### Changing `[created::]` to a datetime breaks Tasks compatibility

Bob's native Tasks-compatible parser accepts an exact date for this field: `DATE_VALUE` is `^\d{4}-\d{2}-\d{2}$`, and `set_date` refuses other forms. Upstream Tasks likewise uses a date-only `createdDateRegex`. Its serializer consumes recognized metadata from the **end** of the description. This creates a second hazard: placing an unfamiliar field after the recognized task fields prevents those preceding fields from being consumed.

I ran two focused, read-only probes:

1. Extracted the actual upstream regex helper and creation-date expression from the opened Tasks checkout and executed them with Node.
2. Created an isolated four-row temporary vault with `taskFormat: dataview`, queried it with installed `bob 0.9.0+17.gf3f35b3`, and removed it afterward. No live vault file changed.

| Row's metadata tail | Upstream created regex | Native Tasks `created on 2026-12-14` |
| --- | --- | --- |
| `[created::2026-12-14]` | Matches | Included |
| `[created::2026-12-14T08:28:00-05:00]` | Does not match | Omitted |
| `[created_at::2026-12-14T08:28:00-05:00] [created::2026-12-14]` | Matches | Included |
| `[created::2026-12-14] [created_at::2026-12-14T08:28:00-05:00]` | Does not match | Omitted |

The native DQL probe recognized both ISO timestamp fields as dates, independently of ordering. **Dataview compatibility does not imply Tasks compatibility.** These probes do not constitute a full Tasks edit/recurrence round-trip test; that remains a release gate.

Upstream Dataview documents both ISO datetime support and a further trap: tasks inherit page fields. A child's apparent `created` may therefore be its note-file's frontmatter value. A migration must inspect the item's own source spans, never assume a query value proves a line-local timestamp. [Dataview data types](https://blacksmithgu.github.io/obsidian-dataview/annotation/types-of-metadata/), [task and list metadata](https://blacksmithgu.github.io/obsidian-dataview/annotation/metadata-tasks/).

## 3. Is this a good idea?

**Yes, as an information-model and interaction cleanup.** A common typed representation makes querying, copying, displaying, and preserving item history much easier. A visible action chooser can resolve the growing ambiguity among notes, independent tasks, and requirements.

The feature becomes a bad trade if it turns into a compulsory timestamp on every generated line, a sweeping historical rewrite, or a replacement for every existing date contract. The user's discomfort may be mostly visual; solving that by changing history would be disproportionate.

Three boundaries should remain explicit:

1. **Creation versus occurrence.** “Dinner on December 1” and “I wrote this on December 14” are different facts.
2. **Content identity versus task identity.** Splitting an old observation into a new task must not make retrospective task statistics claim that task existed before the split.
3. **Presentation versus stored history.** Hiding a same-session timestamp is a display choice. Omitting the timestamp permanently because a timer has not expired is a data policy.

I would not use a temporal grace period to decide whether to store creation metadata. It produces arbitrary differences between otherwise identical items and cannot reconstruct the suppressed times later. A visual suppression rule can provide quietness without this ambiguity.

## 4. Storage options and chosen compromise

| Option | Advantage | Main cost | Assessment |
| --- | --- | --- | --- |
| Put ISO datetimes in `created` everywhere | One familiar field | Breaks Tasks and date-only Bob readers; affects rewrites and queries | Reject for this feature |
| Rename everything to `create` | Literal fit to the tentative name | New vocabulary plus migration; no interoperability gain | Reject |
| Keep date-only `created` and existing italic leads | Smallest change | Continues two representations; no universal precise field | Useful low-cost fallback if the problem is purely visual |
| Universal `created_at`, retaining task `created` | Precise queryable metadata while preserving current consumers | Extra raw bytes and a consistency rule | **Recommend** |
| A hidden timestamp database keyed by every bullet | Clean Markdown | Requires stable IDs everywhere and a second history store | Reject |

The recommended adjustment is **one universal precise field, not exactly one physical field on every task**. `created` remains a compatibility date for task consumers. For a newly created task both are written together from one creation event. No new `create` alias should be introduced without actual legacy data requiring it.

Example new source, showing the placement constraint:

```markdown
- Check the retry limit [created_at:: 2026-12-14T08:28:17-05:00] ^retry-note
- [ ] #task Implement bounded retries [created_at:: 2026-12-14T08:29:03-05:00] [created:: 2026-12-14] ^bounded-retries
```

The extension belongs before the recognized trailing task metadata cluster. Keep `^block-id` last under the existing identity rules. Do not naively append the new field at end-of-line. Existing placement helpers for freshness and other custom fields need explicit coverage for this field too.

### Canonical meaning

`created_at` records the birth of the independently authored item represented by this row. It is not last edit, ingestion, scheduling, completion, or the date the text describes.

- Fresh Bob-authored items receive one offset-bearing timestamp from the gesture's clock snapshot.
- Edits, moves, sorting, tidy, archival, and reopening preserve it.
- A split creates a new task and therefore gives the new task a new birth timestamp. The source stub retains the original item's creation metadata. The backlink explains lineage without pretending the old note was already a task.
- A pure note/requirement representation change preserves the item's birth metadata.
- New imported items follow each importer's existing source-date policy. A trustworthy source creation instant can supply the timestamp; a known source day stays day precision. Do not substitute the import minute for a preserved upstream creation day.
- A duplicate made as a new item gets a new creation timestamp; moving the original does not.

Prefer `YYYY-MM-DDTHH:mm:ss±HH:MM` for new exact timestamps: offset-bearing ISO/RFC 3339 spelling, seconds retained in source, minutes shown in the UI. A numeric offset distinguishes repeated wall-clock times during daylight-saving transitions. Use Bob's configured timezone and its existing injectable clock rather than a second host-local clock. [RFC 3339](https://www.rfc-editor.org/rfc/rfc3339).

Readers must represent uncertainty explicitly: `instant`, `legacy-local-minute`, `day`, `unknown`, and `conflict`. Legacy day precision does not mean midnight. Do not invent seconds or offsets for old entries. A new exact timestamp at midnight remains a real time; the legacy `00:00` convention must not leak into the new representation.

Where a task has both a precise timestamp and `created`, validate agreement in its recorded creation zone. Existing imported or ambiguous legacy pairs require diagnosis, not last-writer-wins correction. Preserve existing task-date semantics until that ambiguity has been resolved. Calendar queries remain calendar queries; timestamp ordering uses instants rather than lexicographic comparison across offsets.

### Authorship and event dates are separate

A legacy signed prefix contains an author as well as a date. Replacing it with only `created_at` would discard information. For newly authored signed notes, use a separate `created_by` field supplied by Bob's existing agent-signature resolver; put it before the task metadata tail when applicable. Render its robot/name cue only where authorship exists. This is attribution metadata, not proof of authenticity.

Retain explicit backdated note leads as observation/event dates in the first release. They may coexist with a newly known creation timestamp. Show the observation date where it is meaningful; keep the creation instant in the item's metadata treatment. Do not assign every old lead to `created_at`, and do not design a universal event-date schema merely to ship this feature.

## 5. What “all note bullets and tasks” should mean

Use Bob's existing anatomy classifier, not a regular expression over every Markdown list.

| Row | New creation metadata? | Reason |
| --- | --- | --- |
| Ordinary task or nested subtask born through a Bob writer | Yes | Independent work item |
| Authored note bullet, including nested notes and notes authored with a task | Yes | Consistent coverage; one gesture may stamp many rows identically |
| Notebook and authored record-note bullets | Yes | Same authored-item concept |
| Requirement | Passive provenance only, as discussed below | Does not become a task |
| Continuation paragraph on the same list item | No additional stamp | Same item |
| Drawer heading, managed link, Gmail wire, generated catalog/projection | No | Structure or projection rather than independently authored content |
| Managed task-log row | Existing contract remains | Its timestamp records a managed event |
| Google-owned description, historical imported excerpt | Preserve source policy | Do not claim Bob authored the source |
| Arbitrary list inside prose, code, or a quote | No automatic rewrite | Author-owned content and examples |

“All” should mean **all supported Bob authoring paths for eligible items**, not immediate retroactive coverage of every file editor. Plain Enter, paste, mobile typing, and external file edits are outside today's scaffold-stamping mechanism. Inventory them and give each an explicit support state. Do not quietly deploy a background observer that restamps edits. A later content-aware typing extension can cover more paths, but must distinguish new items from continuations and support normal undo.

The task's previous exception for notes written alongside a new task should disappear from storage: stamp those notes with the same gesture time. Suppress redundant visual labels instead.

### Requirement provenance is an explicit policy change

Today requirements intentionally have no `[created::]` or task lifecycle fields. My recommendation is to permit **passive `created_at`/`created_by` provenance** on a requirement while retaining every existing no-lane, no-freshness, no-scheduling, no-Task-Link rule. Never emit the task-compatible `created` field on a requirement.

This is a deliberate extension of the current requirement contract, not a loophole based on a new spelling. Its purpose is lossless note ↔ requirement conversion. It changes no independent task identity or task statistics. If that extension is not accepted, the chooser must not offer a conversion that silently drops provenance; keep the timestamp work independently shippable.

## 6. An intuitive and quiet interface

### One visual language, using the renderer already present

Use the existing date-mark scale, muted text, tabular numerals, exact tooltip, and caret reveal. Keep tasks' familiar Created mark and give note metadata the same typography. Do not paint a second date when `created` and `created_at` describe the same birth: one visible mark exposes both exact time and compatibility date in its tooltip.

Suggested appearance, with illustrative text glyphs:

```text
□ Implement bounded retries                         + 08:29
  • Check the retry limit
  • Verify the server cap                            11:42
```

The first note was authored with the parent and its redundant label is suppressed. The later note shows its own time. Suppression is computed from equal known creation instants within the structural parent/child context; it does not delete metadata or infer equality from a shared calendar date. An extracted or separately displayed note shows its own stamp because that context is absent.

Keep labels beside the text in normal flow, not at a fixed right edge that breaks on wrapping. The spacing above only illustrates hierarchy. At narrow widths the label may wrap with the item. Do not move stored trailing fields to artificial leading positions through fragile editor decorations.

Use today's time, yesterday, month/day, and a year when needed. No ticking “17 seconds ago” counters. Keep old, occurrence-oriented prefixes using their existing leading treatment until explicitly migrated. This permits a transitional visual distinction without rewriting history.

Provide an inspectable full value on focus as well as hover; source reveal and copy must return absolute metadata. A field conflict stays visible with a focused explanation rather than being hidden behind an apparently successful shorthand. Unknown time is not an error badge on every legacy note.

I would initially reuse the existing session date-mark toggle. Add a persistent compact/expanded preference only if real use demonstrates the need. Avoid a large matrix of per-row-type timestamp settings.

### `Ctrl+Shift+T`: “Change item”

Use one small keyboard-first action card, titled with a shortened excerpt of the selected item. Keep the underlying editor position and selection intact until apply.

```text
Change item
“Check the retry limit”

  Split into task       Create independent work; leave a link here
  Make a requirement    Met when “Implement retries” closes

  Enter choose     Esc back
```

Use plain names: “Split into task,” “Convert to note,” and “Make a requirement.” The user should not need to know a property name or a planner operation.

| Current selection | Actions |
| --- | --- |
| Authored note beneath a task | Split into task; Make a requirement |
| Requirement | Split into task; Convert to note |
| Task headline | Choose child notes to split; Convert to note when safe |
| Drawer title | Choose entries to split |
| Notebook/section note | Split into task with a valid task-home destination; no requirement without an owning task |
| Managed row | Explain its owner; do not fall through to an ancestor and transform it |

`Enter` chooses an action or confirms its current consequence preview; it does not write merely by opening the chooser. Use arrows or Ctrl+N/P, Tab for ordinary focus movement, and existing scoped picker selection conventions. Esc, `q` outside text inputs, and Ctrl+[ back out through the same route. Restore focus on cancel; land on the result on success. These focus behaviors follow the [WAI-ARIA modal-dialog pattern](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/).

For speed, keep a named direct **Split into task** command that users can bind, backed by the same operation. Do not silently remember a different destructive default between invocations. Counted/visual selections get one chooser and one atomic batch; a mixed selection lists incompatible rows instead of partially applying.

### Conversion consequences are part of the design

- **Split:** retain the existing link stub, backlink, anchor relocation, destination rules, and NEW-task behavior. Keep old creation/authorship on the source stub; stamp the new task at split time. Do not inherit the source note's old date as task birth.
- **Note → requirement:** identify the owner and move the branch into the requirement zone. A note inside a Notes drawer cannot become a true requirement merely by adding a checkbox there. Show the new location and preserve descendants, anchors, and passive provenance.
- **Requirement → note:** move it into the owner's note home. A branch containing requirements needs a branch-aware conversion preview; do not accidentally turn remaining children into unmanaged checklists. Implement whole-branch conversion with explicit counts or refuse it until supported.
- **Task → note:** start with ordinary open tasks that can be demoted without orphaning dependencies, relations, task links, child tasks, managed history, or special identities. Preserve the item's creation metadata and anchor. Name any blocker and route complex cases to existing merge/move tools. Never implement this as “strip every task field.”
- **Reversibility:** one local editor transaction for a local transformation; the existing guarded cross-note write/Undo mechanism for multi-file operations. Undo must not overwrite subsequent external edits.

Do not expand this first release to project/reference/event/Gmail/recurring-task demotion or closed-task history erasure. Disabled actions should explain the specific constraint. This keeps the chooser truthful without disguising a large lifecycle redesign as a keyboard tweak.

## 7. Implementation shape and rollout

Build this as a shared Rust temporal model with explicit JavaScript conformance vectors, extending current modules rather than inventing a generic property framework.

The normalized read model should retain value, precision, source span, representation, author, and ambiguity. Return a separate task creation-day projection where relevant. Use exact source spans so formatting changes preserve unrelated bytes. A malformed or duplicate field prevents timestamp-changing operations on that item; it need not prevent unrelated note viewing.

The most relevant implementation seams are:

| Area | Starting points |
| --- | --- |
| Canonical parsing, old lead compatibility | `src/native/note_stamp.rs`, `task_fields.rs`, `task_log_stamp.rs` |
| Shared clock/offset formatting | `src/native/capture_project_note.rs`, `config/day_timezone.rs` |
| Capture writers | `capture/plan.rs`, `capture/sub_bullet.rs`, `capture/notebook_note.rs`, `capture/notebook_create.rs`, `capture/task_blocks.rs` |
| Other item births | `records/render.rs`, `records/notes_section.rs`, `gkeep/render.rs`, `ref_tasks/line.rs`, `books/plan.rs`, Gmail/gcal writers |
| Split/merge and conversion safety | `task_split/plan.rs`, `task_merge`, existing anatomy/layout helpers |
| Readers that must agree | `dataview/tasks/task.rs`, `freshness`, `stats/index.rs`, `notebooks/scan.rs`, alias/ID/title cleaners |
| Obsidian writers | `task-status-cycler/src/030-task-toggles.js`, `141-plugin-open-line.js`, `199b-open-line-plan.js`, note-stamp twins |
| Display | `bob-ledger-tools/src/136-stamp-marks.js`, date-mark renderer and source-reveal adapters |

A writer checklist is more valuable than a huge regex replacement. Existing native and plugin code differs in where it creates, strips, and preserves metadata.

Recommended sequence:

1. **Readers and compatibility first.** Add the precision-aware model, new-field display, and preservation support. Establish Tasks parse/edit/serialize and native DQL tests. Keep emitting current source until these pass.
2. **New writes.** Capture one clock instant per committed gesture. Update every supported writer and projection together; add field-order assertions. Authoring a scaffold captures the time of first nonblank content, keeps that instant through later blur/finalization, and prunes empty scaffolds without a timestamp. Existing edits never rearm birth tracking.
3. **Conversions and action chooser.** Reuse the current split and transaction mechanisms. Ship the restricted, fully previewed matrix above. Keep this independently reviewable from timestamp storage.
4. **Optional migration, after usage.** Offer an audited preview over explicit files with conflict counts and a guarded apply. Do not run it as incidental nightly maintenance.

For a capture preview, distinguish its provisional “would create now” stamp from the final commit event. Freeze the instant within each actual write batch and do not call the clock once per bullet. A test-controlled clock must make both paths deterministic.

The Mac remains a renderer of Bob's spans/previews, per `decisions:mac-capture-is-a-thin-client`; do not add a second timestamp grammar there. Capability-gate presentation changes and coordinate supported host versions before enabling a writer format that older clients might mishandle. Existing capture latency budgets remain binding; no per-keystroke vault scan or timer per bullet is justified.

### Migration rules

- Existing date-only `created` remains readable and keeps its day precision.
- No creation time is inferred from filesystem ctime/mtime, containing-note frontmatter, Git checkout time, today's date, or an ancestor's timestamp.
- Legacy italic leads remain legacy note/event stamps unless their creation meaning is independently established.
- Preserve signed provenance, anchors, children, whitespace outside edited spans, and source line endings.
- Duplicate/conflicting values are reported, not resolved by choosing the earliest value or whichever field comes first.
- Imported source timestamps retain their source meaning. An importer update must not reset existing values.
- Roll back new-writer enablement independently of the tolerant reader. Keep new stored metadata readable even if the new chooser is disabled.

## 8. Acceptance evidence worth requiring

This change warrants semantic and integration tests, not only screenshot updates.

1. **Compatibility:** Tasks created-day filters, urgency where applicable, edit/serialize, close/reopen, recurrence, native Tasks queries, and Dataview queries retain dates and the extra field. The probe's “extension after created” failure becomes a regression case.
2. **Meaning:** real midnight, date-only unknown time, legacy `00:00`, backdated event notes, imports, offset changes, and repeated DST wall-clock times remain distinguishable.
3. **Birth rules:** one batch has one instant; later notes get their own; empty scaffolds write nothing; changing focus does not refresh creation; revisiting an item preserves its stamp.
4. **Conversions:** whole branches and links survive; split produces a genuinely new task date; passive provenance survives note/requirement changes; illegal task homes and protected task types refuse without partial edits.
5. **Migration:** a second run is a no-op; a stale file aborts apply; unknown values and agent names are never dropped or invented.
6. **Presentation:** light/dark themes, narrow panes, wrapping, zoom, keyboard-only use, source reveal, selection crossing a field, copying, Reading view, embeds, midnight rollover, and plugin-off readability.
7. **Performance:** measure the affected capture lanes before/after under `decisions:capture-keystrokes-have-latency-budgets`; visible-only rendering and shared rollover scheduling.

No new application code was implemented in this research. I verified source contracts and small isolated compatibility probes. I did not run the Obsidian UI, test the installed Tasks plugin interactively, inspect the screenshot linked by the shorthand task, or verify the Mac client's decoder. Those are validation limits, not reasons to assume compatibility.

## 9. Requirement adjustments, explicitly called out

| Original direction | Recommended adjustment | Why |
| --- | --- | --- |
| Same property, possibly `create`, for creation datetime | Universal `created_at`; retain date-only task `created` | Demonstrated ecosystem compatibility; do not rename for aesthetics |
| All bullets | All independently authored eligible items through supported writers; exclude structure, logs, generated content, and arbitrary prose lists | Avoid false provenance and conflicting ownership |
| Notes written with a new task need no date | Store their shared instant; suppress redundant labels contextually | Consistent data without visual repetition |
| Revert timestamps or use a grace period | Keep metadata; solve noise in rendering | No timer-based holes in history |
| Existing datetime lead is a creation datetime | Keep occurrence dates and unknown precision distinct | Backdating is already supported |
| One conversion hotkey | Context-sensitive chooser plus a retained direct split command | Discoverability without sacrificing an expert path |
| Convert note to requirement | Allow only passive provenance on requirements; keep task fields forbidden | Lossless conversion requires an explicit contract extension |
| Generic task-to-note conversion | Restricted safe subset first; preview blockers and retain complex flows | Prevent broken links and erased lifecycle history |

## 10. Evidence and governing constraints

Source snapshots inspected:

- **bob-cli:** `f3f35b3ebe7fadf3484a7a3473f0e5fe2ae9f5a8`; installed probe binary `0.9.0+17.gf3f35b3`.
- **bob-plugins:** `d61306de7716f61788863816bdfecc5ed4991b0c`.
- **Upstream Tasks:** `57b1fcb08b3261388c667c818e1e8009ff9931e9`, opened through `sase repo open` and inspected locally.
- **Vault input:** read-only `bob query` of the four named task blocks on 2026-12-14. The linked image was not inspected.

Checkable source anchors:

- [Bob note-stamp grammar](https://github.com/bobs-org/bob-cli/blob/f3f35b3ebe7fadf3484a7a3473f0e5fe2ae9f5a8/src/native/note_stamp.rs).
- [Bob Tasks-compatible date parsing](https://github.com/bobs-org/bob-cli/blob/f3f35b3ebe7fadf3484a7a3473f0e5fe2ae9f5a8/src/native/dataview/tasks/task.rs).
- [Bob split contract](https://github.com/bobs-org/bob-cli/blob/f3f35b3ebe7fadf3484a7a3473f0e5fe2ae9f5a8/docs/task-split.md).
- [Date/stamp rendering contract](https://github.com/bobs-org/bob-cli/blob/f3f35b3ebe7fadf3484a7a3473f0e5fe2ae9f5a8/docs/date-marks.md).
- [Current note/task conversion helper](https://github.com/bobs-org/bob-plugins/blob/d61306de7716f61788863816bdfecc5ed4991b0c/plugins/task-status-cycler/src/030-task-toggles.js).
- [Current note scaffold finalization](https://github.com/bobs-org/bob-plugins/blob/d61306de7716f61788863816bdfecc5ed4991b0c/plugins/task-status-cycler/src/141-plugin-open-line.js).
- [Tasks Dataview serializer](https://github.com/obsidian-tasks-group/obsidian-tasks/blob/57b1fcb08b3261388c667c818e1e8009ff9931e9/src/TaskSerializer/DataviewTaskSerializer.ts) and [reverse metadata parsing](https://github.com/obsidian-tasks-group/obsidian-tasks/blob/57b1fcb08b3261388c667c818e1e8009ff9931e9/src/TaskSerializer/DefaultTaskSerializer.ts).

Governing decisions consulted: `decisions:task-block-anatomy`, `decisions:task-reqs-are-met-with-their-task`, `decisions:task-log-entries-are-stamped-at-write`, `decisions:notebook-routes-write-notes`, `decisions:q-and-ctrl-bracket-mirror-esc`, `decisions:mac-capture-is-a-thin-client`, and `decisions:capture-keystrokes-have-latency-budgets`. The requirement-provenance extension is the deliberate contract adjustment; changing managed logs or allowing tasks inside notebooks is not part of this recommendation.

## Recommended solution

Proceed with **precise shared creation metadata, restrained rendering, and explicit transformations**. Adopt `created_at` for new authored items while preserving the existing task `created` date and its required field ordering. Keep historical uncertainty and occurrence dates intact. Extend the date-mark renderer already in place so the common case shows one quiet mark, with exact detail available on inspection.

Make `Ctrl+Shift+T` a small “Change item” chooser over proven operations: split creates a new task with a new birth time and preserves the source's provenance; note/requirement changes preserve identity; unsafe demotions explain their blockers. Ship readers first, new writers second, and conversions as a distinct reviewable step. Defer mass migration.

The resulting feature should feel simpler because it exposes less machinery while preserving the distinct facts in each item's history.
