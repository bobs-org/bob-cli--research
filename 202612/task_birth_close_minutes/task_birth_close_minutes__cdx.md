# Task creation and closure times: precise records, quiet marks

Independent research by **cdx**, 2026-12-14. Subject: `bob.md#^task-create-close-times`.

## Recommendation at a glance

Build this feature. It is a useful refinement of Bob's existing task and note history, especially for recalling what happened earlier today and avoiding redundant timestamps on immediate follow-up notes. Keep it small in the interface: **today shows the clock; earlier days show the date; full precision is available on inspection.** Use `+ 19:15`, not `+1915`.

Do **not** put a datetime into `[created::]` or `[completion::]`. Preserve the date fields that Tasks, Dataview queries, and Bob already use. Add optional, offset-bearing timestamp companions, put those companions **before the entire Tasks metadata suffix**, and render the date plus its companion as one mark. Cancellation should receive the same treatment.

The hard part is writer coverage and lifecycle semantics, not formatting. A feature that stamps capture but misses editor creation, recurrence, reopen, or automated closes will look finished while producing unreliable history. Ship the reader and lifecycle contract before enabling writers broadly.

## What the task actually requests

I read the target through `bob query`, selecting its block ID and child items. The task asks for:

1. Automatically storing creation time for every newly created task.
2. Displaying creation time when rendering the creation date, with `+1915` in place of `+today` offered as an example rather than a requirement.
3. Using creation time to decide whether a new task note needs a timestamp: add one iff the current minute differs from the task's creation minute.
4. Storing completion time as part of the same change.

This is a requirements sketch, not an existing implementation plan. The assessment below critiques that sketch and supplies a proposed design. I did not read any other report or researcher transcript from this swarm. No vault content or production source was changed.

## What exists today, and why it matters

### Date fields are a compatibility boundary

Bob writes dates in fields such as `[created::2026-12-14]` and `[completion:: 2026-12-14]`. Its native Tasks representation stores these as `NaiveDate`; the parser reads recognized fields from the end of a task description and stops at an unknown field. The date mark renderer likewise recognizes strict date-only values. Simply adding `T19:15` or ` 19:15` would affect parsing, queries, rendering, recurrence, and downstream readers. See local evidence E1–E3 below.

This is also an upstream limitation, not just a Bob implementation detail. Tasks explicitly documents that it does not support storing times in task date fields. [Tasks grouping documentation](https://publish.obsidian.md/tasks/Queries/Grouping).

Dataview can represent ISO datetimes in **other** inline fields. Its documentation distinguishes an ISO datetime using `T`, which becomes a date object, from a space-separated datetime, which becomes text. That makes a separate ISO field practical, but does not make changing the established Tasks fields safe. [Dataview field types](https://blacksmithgu.github.io/obsidian-dataview/annotation/types-of-metadata/).

I ran a small experiment against the actual `createdDateRegex` extracted from the opened upstream Tasks checkout, using Node's TypeScript stripping. It produced:

| Input at the end of a task description | Upstream created-date regex matches? |
| --- | --- |
| `[created:: 2026-12-14]` | Yes |
| `[created:: 2026-12-14T19:15:00-05:00]` | No |
| `[created:: 2026-12-14] [created_at:: 2026-12-14T19:15:00-05:00]` | No |
| `[created_at:: 2026-12-14T19:15:00-05:00] [created:: 2026-12-14]` | Yes |

This was a focused executable regex check, **not** a full Obsidian integration or serialization test. Source inspection confirms the suffix-reading loop in both upstream Tasks and Bob. The field-order problem deserves a regression test before implementation is accepted.

### The visual language already exists

`docs/date-marks.md` defines quiet creation marks, resting closed-task marks, familiar date labels, accessible exact-date tooltips, and caret-local source reveal. Its newer stamp section already uses:

- Today's note/log stamp → `16:39`.
- Yesterday's stamp → `yesterday`.
- An older stamp → `Dec 8`.
- Exact time → tooltip.

That is a better foundation than introducing a new relative-age grammar, a new badge family, or always-visible full timestamps. The same document intentionally excludes datetime-valued creation fields from the current canonical mark matcher. Extend the model deliberately; changing a formatter alone will not do it.

One subtlety: current note-stamp rendering treats `00:00` as an unknown-time sentinel because day-only backdated notes are converted to that value. **Do not transfer that convention to the new task timestamp fields.** Midnight is a real creation or completion time. Missing precision must be represented by an absent companion.

### Notes already have a birth exception

The current note contract says notes written with a new task have no timestamp, while later additions lead with `*YYYY-MM-DD HH:MM* — `. Capture implements this through batch identity, including task identities moved within a draft. The editor's open-line scaffold has a corresponding `creationNote` exemption and stamps eligible additions when the scaffold is flushed. See E4.

The requested same-minute exception is therefore an extension of an existing concept. Preserve the transaction-based exemption: task creation and its initial notes must not acquire different semantics because a large operation crosses a minute boundary.

### A task does not always mean every checkbox

A nested `#task` is an independent task. An ordinary requirement checkbox derives its met/moot state from its owner and is not completed independently. It must not gain lifecycle timestamps just because it is checkbox-shaped. Managed log rows, Gmail wires, drawer headers, and nested note content must also remain outside the note-stamp decision. This follows `decisions:task-block-anatomy` and `decisions:task-reqs-are-met-with-their-task`.

### Creation and completion have source-specific meanings

Google Keep import already derives `[created::]` from the source note's creation timestamp in Bob's configured day zone. Recover that known time for new imports rather than replacing historical creation with import time.

Calendar tasks are a different case. Existing decisions deliberately allow a task first written today to be completed on the historical note day. A sync write at 14:07 is not evidence that an old meeting finished at 14:07. `decisions:ended-synced-meetings-are-born-done` and `decisions:past-day-sync-closes-bob-filed-meetings` preserve that distinction.

Also, Dataview task fields can inherit page fields. The queried target exposed a page-level creation value on its children; that is not evidence of those children's creation times. Lifecycle readers must inspect fields explicitly present on the task line, not blindly trust an inherited `t.created` or `t.created_at`. [Dataview task metadata](https://blacksmithgu.github.io/obsidian-dataview/annotation/metadata-tasks/).

## Is this a good idea?

Yes, with a bounded promise: **accurate recorded minutes where Bob knows them, and honest date-only history elsewhere.** It improves same-day recall without changing task behavior. It also gives the note-stamping rule a durable basis across app restarts and capture surfaces.

I would resist three expansions:

- **A productivity metric.** Creation-to-completion elapsed time includes waiting, sleep, imports, and reopened work. It is not work time; Pomodoros remain the work-time source.
- **A complete audit trail.** The current row represents the latest state. Reopen/close cycles require a distinct history design if every cycle must be retained. Do not add a lifecycle event store just to show a clock beside a date.
- **A promise of omniscience.** An arbitrary external editor, an offline plugin, or an old client cannot produce an accurate creation/closure instant that Bob did not observe. Inventing one at the next scan makes data look precise while making it false.

The feature is worthwhile, but “all tasks” makes this a cross-writer change, not a small capture patch. The right trade is broad coverage of supported Bob actions, conservative fallback outside that boundary, and no mass migration.

## Explicit adjustments to the requirements

| Adjustment | Why I recommend it |
| --- | --- |
| Preserve existing date fields; add optional timestamp companions | Prevents a breaking Tasks/date-query change. |
| Include cancellation time | Done and cancelled are both closure outcomes; asymmetry would be surprising. |
| Define “all tasks” as new task identities and transitions created through supported Bob writers, including their recurrence adapters | Excludes unknowable external history without weakening normal workflows. |
| Keep initial task-and-notes operations unstamped even across a minute boundary | One creation action should have one result. |
| Same-minute suppression applies only when creation precision is known and trustworthy | A legacy date does not establish a minute. |
| Preserve authored/backdated stamps and agent signatures | A visual-noise optimization must not erase provenance. Agent-authored additions should retain a signed lead even in the same minute. |
| Show clock time inline only today; use a colon | Fits existing note/snooze display and keeps older rows compact. |
| Keep historical automated closes date-only unless their effective close minute is explicitly defined | Sync time and completion time are different facts. |
| Do not backfill legacy minutes or infer them from file timestamps | Shared notes, edits, moves, and imports defeat such inference. |
| Defer full close/reopen history and duration analytics | They introduce substantially different requirements. |

These are proposed changes to the brief, not claims that they have already been approved or implemented.

## Proposed storage contract

Use three optional inline fields:

| Existing date | Optional companion | Meaning |
| --- | --- | --- |
| `created` | `created_at` | Known creation minute of this task identity, respecting an established source creation date |
| `completion` | `completed_at` | Known effective minute of the current Done transition |
| `cancelled` | `cancelled_at` | Known effective minute of the current Cancelled transition |

Canonical timestamp value: `2026-12-14T19:15:00-05:00`. Truncate to minutes; emit seconds as `:00`, without claiming second-level precision. A full date plus numeric UTC offset is longer than `19:15`, but identifies the minute unambiguously across midnight and daylight-saving repetition. This format uses RFC 3339's offset-bearing datetime shape. [RFC 3339](https://www.rfc-editor.org/rfc/rfc3339).

Use Bob's configured timezone, falling back according to existing Bob policy, for new timestamps and their associated dates. Capture a single clock context once per logical write operation; pass its instant, day, minute, and offset through planners. Do not create separate `now()` values for every child, field, or client. The existing `env::current_datetime` returns a naive local datetime: recovering an offset later during the repeated DST hour is ambiguous. Extend the clock context at the point where the actual instant is still available.

Example storage; these are single task lines on disk:

```markdown
- [ ] #task Call the dentist [created_at:: 2026-12-14T19:15:00-05:00] [created:: 2026-12-14] ^dentist

- [x] #task Call the dentist [created_at:: 2026-12-14T19:15:00-05:00] [completed_at:: 2026-12-14T19:42:00-05:00] [created:: 2026-12-14] [completion:: 2026-12-14] ^dentist
```

**Ordering is part of the contract.** All new timestamp companions precede the entire recognized Tasks metadata suffix, including ID/dependencies, priority, recurrence, and date fields. The block ID remains last. Do not insert a companion directly after its date or append it at the end. A central suffix-aware writer is safer than unrelated string appends in each command.

The companions remain ordinary inline data to Dataview and description content to upstream Tasks. Bob must remove them from human-facing title/alias/search projections where it already removes machine metadata. In rendered Tasks results, the companion may reside in the description DOM while the date mark is a separate span; the renderer needs an explicit join, not an assumption of adjacent DOM nodes.

### Validation and ownership

- A timestamp is authoritative only when explicitly present on this task, syntactically valid, unique, and consistent with its date and applicable status.
- A date without a companion is a fully valid day-precision value. It is not a migration warning.
- `completed_at` is inactive outside Done; `cancelled_at` is inactive outside Cancelled. Managed transitions remove stale closure fields, rather than merely hiding them.
- The timestamp's recorded local calendar date must agree with its companion date. A manual date correction must clear or update the precise companion in the same edit.
- Duplicate, malformed, or conflicting precision must remain inspectable as source; do not hide it behind a successful-looking time mark. Fall back to the valid date, expose the problematic companion, and make repair available through existing diagnostics/inspection patterns.
- Two valid timestamps on the same minute are equal at this feature's precision. Do not fabricate ordering from write sequence or seconds forced to zero.
- An older close timestamp than creation is not automatically corrupt: retrospective calendar task creation can validly occur after its recorded completion day.

The price of companion fields is duplicated date information and lifecycle cleanup. It is worth paying for compatibility, provided one helper owns the pair operations. Do not add a second hidden source of truth in a database or journal.

## The intended interface

At rest, keep the same glyphs, baseline, spacing, and subdued tones as today's date marks. The only new thing the user learns is that a clock means today. Use tabular numerals and the existing mark scale. Do not add colored clock pills, new task-card chrome, or a constantly ticking “3 minutes ago” counter.

For a fixed illustrative today of December 14, 2026:

| Stored fact | Inline mark | Inspection text |
| --- | --- | --- |
| Created today at 19:15 | `+ 19:15` | `Created Mon, Dec 14 at 19:15 · today` plus `UTC−05:00` |
| Created today, time unknown | `+ today` | `Created Mon, Dec 14 · time not recorded` |
| Created yesterday at 09:12 | `+ yesterday` | `Created Sun, Dec 13 at 09:12 · yesterday` plus offset |
| Created Dec 8 at 20:22 | `+ Dec 8` | Exact date/time and offset |
| Done today at 19:42 | `✓ 19:42` | `Done Mon, Dec 14 at 19:42 · today` plus offset |
| Cancelled today at 08:05 | `⊘ 08:05` | `Cancelled Mon, Dec 14 at 08:05 · today` plus offset |
| Created today exactly at midnight | `+ 00:00` | Genuine midnight, not unknown |
| Done last year | `✓ Dec 8, 2025` | Exact known minute on inspection |

A typical rendered block:

```text
□ Call the dentist                         + 19:15
  • Ask whether the new insurance is accepted.
  • 19:18 — They need the member number first.

✓ Call the dentist                         + 19:15   ✓ 19:42
```

On the following day, the two marks become `+ yesterday   ✓ yesterday`; inspection retains both exact minutes. This follows the existing shorthand philosophy. Do not merge the marks into a duration or imply the 27-minute interval was work.

Use `19:15` rather than `1915`: the colon makes the token recognizable as time, matches existing stamps, and costs one character. The plus/check already identifies the event, so another clock icon is redundant.

### Interaction and accessibility

- Live Preview, Reading view, Tasks results, and Bob task detail surfaces should share the same label model.
- Hover provides the full date/time. Keyboard focus or an existing task-detail action must expose the same content; touch should be able to inspect it without relying on hover.
- Accessible text says the event, date, time, and zone; `+ 19:15` alone is not the accessible name.
- Cursor entry reveals the actual source fields. Date and companion ranges may be disjoint; never hide intervening prose or an active caret merely to make one visual mark.
- Closed-row quiet styling remains, with readable contrast in light/dark/high-contrast modes.
- Reuse existing midnight relabel and wake/show refresh mechanisms. Exact times do not require per-minute UI timers or vault writes.
- Historical display uses the recorded date and offset. If a timestamp comes from a different day-zone convention, retain a date label at rest and show its explicit zone on inspection rather than silently presenting a misleading bare local clock. Do not rewrite historical dates when timezone configuration changes.

Raw Markdown necessarily gets longer. That is the largest aesthetic cost of this storage option. Keeping both fields on the task line makes the record portable; the renderer should absorb the added complexity, not push it into a new user workflow.

## Exact rule for note bullets

Use one shared semantic helper, with conformance vectors for Rust and JavaScript:

1. **Existing explicit stamp:** preserve it. Preserve backdated or signed input and existing conversion behavior. Never strip an authored timestamp because it happens to match creation.
2. **Initial notes in the same creation operation:** keep the current no-stamp rule, even if the operation crosses a minute boundary. Apply any separate writer requirement for agent attribution.
3. **An agent-authored addition:** retain the signed timestamp lead; same-minute noise reduction does not outrank provenance.
4. **Otherwise, a new human note on an existing task:** suppress its automatic lead only when a valid explicit `created_at` proves that its creation and this write are in the same absolute minute.
5. **Unknown, legacy, ambiguous, or invalid creation time:** add the normal note timestamp. Never interpret missing time as `00:00` or compare only the day.

Compare truncated instants, not just minute-of-hour or a string such as `19:15`. Yesterday at 19:15 is a different minute. The two 01:30s during a DST fall-back are different minutes. The current minute is sampled at the defined write/commit point, not when a modal was opened.

For editor notes, preserve the existing scaffold and isolated undo behavior; resolve the owning task through the anatomy classifier, including notes under requirements, drawers, and a project's `## Notes`. For capture, use planner task identity rather than a stale file path after a move. Only eligible authored note roots get stamped; nested note content and managed rows retain existing behavior.

| Case | Result |
| --- | --- |
| New task and its notes submitted together | No redundant automatic note stamp |
| Human adds another note at 19:15 to a task created at 19:15 today | No automatic stamp |
| Same task, note committed at 19:16 | Stamp `19:16` |
| Legacy task has only today's creation date | Stamp; minute is unknown |
| Task was created yesterday at 19:15; note added today at 19:15 | Stamp |
| Note already contains a valid backdated or signed lead | Preserve it |
| The note is moved, tidied, split, or merged later | Preserve existing note bytes; do not restamp history |

The calendar-minute boundary creates an intentional discontinuity: additions one second apart can fall in different minutes, while additions 50 seconds apart can share one. This matches the request and is predictable. I would not substitute a rolling 60-second grace period or an additional preference.

## Lifecycle behavior that must be decided before coding

| Operation | Required behavior |
| --- | --- |
| Ordinary Bob task creation | Write creation date and precise companion once, from one operation clock. |
| An empty editor task scaffold is abandoned | Preserve existing removal behavior; leave no durable phantom task. Define the surviving task's birth at the existing scaffold creation gesture, not a later file scan. |
| Move, archive, rename, promotion preserving identity | Carry original creation and closure fields unchanged. |
| Split/promote a note into a new task | New task identity gets the operation's creation minute; do not reuse the parent task's birth or mislabel the note's old stamp as task creation. |
| Merge source into another task | Target retains its own creation; retiring source gets cancellation time for the retirement action. Carried notes preserve their stamps. |
| Done/cancel on an open task | Write exactly one relevant date/companion pair; clear the incompatible close pair. |
| Repeat an already-applied action/retry | No timestamp refresh or duplicate companion. |
| Reopen | Preserve creation, clear the active closure date and companion together, preserve existing logs. |
| Re-close after reopen | Record this new close minute. This does not promise a complete prior-close history. |
| Undo/redo | Restore the captured before/after bytes, including timestamps; redo does not mean “close now again.” |
| Bulk close or project cancellation | One gesture clock across affected tasks and logs. Existing project-cascade restoration must clear precise cancellation alongside the date. |
| Lane/freshness/scheduling changes | Do not touch creation or closure timestamps. |
| Requirement becomes met/moot | No independent lifecycle field; state remains derived. |
| Recurring task closes | Closed occurrence receives close time; next occurrence gets its own creation time and no inherited closure timestamps. |

### Recurrence is a release gate

Upstream Tasks constructs the next occurrence by spreading the previous task object, then resetting its known date/identity properties. Custom companions live in the description, which is copied. Without a Bob adapter, the next occurrence can inherit an old `created_at` or `completed_at` even though its standard dates are new. See E7.

Date agreement catches some copies, but not two occurrences created on the same day. Therefore validation alone cannot solve this. Stamp/clear precise metadata around the actual recurrence operation while the old and new rows are known. Exercise every supported close path, including rendered task-checkbox actions and Tasks-backed editor actions, or deliberately retain date-only precision for an unsupported path. Never market recurrence coverage until that is verified. Avoid a nightly heuristic that pretends to reconstruct the birth after the fact.

### Imports and automated closure

- **Keep:** use the valid source creation instant, localized consistently with the existing creation-date policy. If the source lacks a trustworthy minute, preserve only the known date. A fallback import clock must not be advertised as the missing original creation time.
- **Fresh Bob tasks from mail, references, chapters, or calendar:** select the creation source explicitly per writer. Preserve established source-date semantics; where creation means Bob task birth, stamp the operation clock. Initial imported descriptions remain initial notes.
- **Past calendar closes:** preserve note-day completion. For this release I recommend no precise completion companion for retrospective automatic closes. Introducing event-end precision is reasonable later, but it needs a declared choice between meeting end, buffered end, and clipped ledger end, plus provenance for an inferred result.
- **User-authored backdated operations:** set a precise close only if a full effective minute is actually supplied. Never combine an old date with today's wall-clock hour.
- **Reconcile/sync:** must not refresh a timestamp for an unchanged state. An observer's detection time is not historical creation time.

This consciously narrows “store completion time” to “store every known completion minute,” rather than manufacturing uniform precision.

### Honest limits of plain Markdown

A raw external reopen and same-day re-close can leave an old companion that still looks date-consistent. No date-pair validator can discover that history from the final line alone. Supported Bob actions must own cleanup; live adapters may use before/after transactions; arbitrary external edits remain outside the precision guarantee. Document that manual lifecycle edits should remove the affected precise field. Do not add a global watcher that silently stamps every old row it encounters.

Similarly, sync conflicts should use the existing vault reconciliation and conflict preservation paths. Do not resolve competing task timestamps by choosing the larger value or assuming it proves the winning status transition.

## Alternatives considered

| Approach | Benefits | Problems | Verdict |
| --- | --- | --- | --- |
| Datetime directly in `created`/`completion` | One value, shortest conceptual model | Breaks date-only Tasks grammar; changes equality/filter behavior; broad reader migration | Reject while Tasks compatibility remains required |
| Date plus `created_time:: 19:15` | Short, readable raw Markdown | Cannot identify repeated local minutes or a time-zone shift by itself | Viable only with an explicitly narrower local-wall-clock promise |
| Date plus offset-bearing `*_at` | Preserves old queries; precise minutes; self-contained | More source bytes; duplicated dates; lifecycle cleanup and recurrence adapter needed | Recommend |
| Hidden HTML comment on the task line | Less visible outside Bob | Custom parser; weak query access; source and rendering surprises remain | No clear advantage over inline fields |
| One managed child metadata row | Avoids suffix placement | New anatomy role and mark; moves/merges/reqs must carry it; task-level queries need a join | Too much structure for three facts |
| Sidecar journal/database keyed by task identity | Full history possible | IDs not universal; identity/sync/deletion semantics; external Markdown becomes incomplete | Reserve for a real lifecycle-history project |
| Infer timestamps from Git/file metadata | No new writers | Shared-note edits and sync do not establish task birth/close minutes | Reject as automatic truth |

If raw Markdown length proves intolerable in daily use, the defensible simplification is time-only companions with documented DST limitations. It is not replacing Tasks' existing dates with datetimes and hoping consumers tolerate them.

## Implementation direction and acceptance

This is sequencing guidance for a later implementation plan; no changes are implemented by this report.

1. **Freeze semantics and vectors.** Specify precision, field placement, zone policy, date agreement, unknown values, status transitions, note suppression, and recurrence. Include accepted and rejected strings and source ranges.
2. **Build readers and pure pair operations.** Add a typed task timestamp parser and suffix-aware insert/remove helpers. Mirror only the small editor-side semantics through shared vectors. Keep existing date consumers date-only. Extend caches/JSON additively where precision is exposed.
3. **Cover lifecycle writers.** Wire one clock context through native and plugin creation, close, cancel, reopen, recurrence, split/merge, and project cascade. Do not begin with a background retrofit job.
4. **Extend rendering and note decisions.** Join the optional precision into the existing date mark and implement the note predicate on capture/editor paths. Handle Tasks-rendered DOM explicitly; provide an accessible inspection route.
5. **Verify compatibility before enabling all writers.** Install the read support before writes create unfamiliar fields on other clients. Older clients can retain useful date-only behavior, but old writers may preserve stale precision; mixed versions must be covered by the transition policy.

Starting points to audit, not an exhaustive writer list:

| Area | Existing files/modules |
| --- | --- |
| Capture birth and note additions | `src/native/capture/plan.rs`, `capture/sub_bullet.rs`, `note_stamp.rs` |
| Native close/reopen/cancel | `task_complete/tree.rs`, `capture/task_complete.rs`, `capture/task_toggle.rs`, `task_cancel/line.rs` |
| Project cascades/restore | `src/native/project_cancel/`, `task_complete/project_close.rs` |
| Other creation/retirement | `task_split/plan.rs`, `task_merge/`, `gkeep/render.rs`, `gmail/capture.rs`, `gcal/`, reference/chapter writers |
| Editor birth and note scaffolds | `task-status-cycler/src/030-task-toggles.js`, `199b-open-line-plan.js`, `141-plugin-open-line.js`; `bob-ledger-tools/src/030-snippets.js` |
| Editor project/split writers | `bob-navigation-hotkeys/src/110-project-seed.js`, `111-project-seed-reqs.js`, `257-task-split-apply.js` |
| Date marks and Tasks DOM | `bob-ledger-tools/src/136-date-marks.js`, `266-plugin-date-marks.js`, `267-plugin-date-marks-tasks.js` |
| Calendar-day readers | `dataview/tasks/task.rs`, `periods/brief.rs`, `ref_tasks/dates.rs`, `capture_related/corpus.rs`, `gkeep/ledger.rs` |

Mac Capture should consume Bob's resolved preview/display facts, not implement its own timestamp semantics. A JSON change must account for independently installed client/server versions. Per-keystroke work should remain bounded to the relevant row or already loaded draft; no vault scan is needed to compare a task's birth minute. Apply the existing capture performance budgets.

### Required evidence before calling it done

- **Compatibility:** date-only Tasks filters, recurrence, DQL date equality, archival/period calculations, and metadata-order permutations retain their intended behavior. Round-trip through actual supported Tasks actions, not regex tests alone.
- **Lifecycle:** every supported creation/close writer has a contract test; reopen and undo restore clean pairs; repeated operations are byte-stable; multi-task operations share a clock.
- **Recurrence:** next occurrence has fresh creation and no previous close companions, including same-day recurrence and both configured placement orders.
- **Clock:** 23:59→00:00, real midnight, differing host zones, configured Bob zone, repeated DST hour, and delayed modal commit.
- **Notes:** new-task operation, same-minute addition, next-minute addition, unknown creation, signed/backdated note, req/drawer/project note ownership, clipboard content, and moves within one capture batch.
- **Rendering:** Live Preview/Reading/Tasks parity, full inspection without hover, caret editing and undo, malformed/duplicate metadata, narrow width, dark/light/forced colors, wake after midnight, and plugins-off legibility.
- **Migration:** legacy vault files remain unchanged; no file-ctime/mtime inference; imports preserve source meaning; conflict handling retains existing guarantees.
- **Performance:** appropriate before/after capture measurements; visible-date refresh does not scan or rewrite the vault.

I have not run the production test suites, installed/deployed plugins, exercised macOS UI, or validated the whole proposal in a live Obsidian session. Research validation here consists of repository/source review, the read-only task query, documentation verification, and the focused upstream regex experiment. These limits are especially material for recurrence interception and joining companion metadata in Tasks-rendered results.

## Evidence and governing constraints

Inspected repository revisions:

- **bob-cli:** `2f5437d2fa51433c25cc7135e6a34cecea8f7f19`.
- **bob-plugins:** `22e43ec87696003f3328d43f1856f16899df8beb`.
- **Upstream obsidian-tasks:** `57b1fcb08b3261388c667c818e1e8009ff9931e9`, opened through `sase repo open`. This is an inspected upstream checkout, not a claim about Bryan's installed Tasks version.

Local code evidence, paths relative to the named repository:

- **E1 — current storage:** bob-cli `src/native/capture/plan.rs:7277` (`format_task_line`), `task_complete/tree.rs:263` (remove completion), `:290` (add/replace completion), and `task_cancel/line.rs` (cancellation pair's current date-only writer).
- **E2 — native date parsing:** bob-cli `src/native/dataview/tasks/task.rs:227` (`TaskDate`), `:731` (suffix loop), `:763` (recognized Dataview keys). `src/native/periods/brief.rs:1976` explicitly documents the unknown-trailing-field problem.
- **E3 — current rendering:** bob-cli `docs/date-marks.md`, especially Label grammar, Stamps, and fixture DN7; bob-plugins `plugins/bob-ledger-tools/src/136-date-marks.js:34` (canonical fields).
- **E4 — note stamping:** bob-cli `src/native/capture/plan.rs:7057` (`stamp_capture_note_block`), `capture/sub_bullet.rs:244`, `note_stamp.rs:63`; bob-plugins `task-status-cycler/src/199b-open-line-plan.js:890` and `141-plugin-open-line.js:211`.
- **E5 — source/zone:** bob-cli `src/native/gkeep/render.rs:387` (`created_date_in`) and `src/native/env.rs:563` onward (configured timezone; naive local projection).
- **E6 — task birth/identity:** bob-cli `src/native/task_split/plan.rs:338`; bob-plugins `task-status-cycler/src/199b-open-line-plan.js:21`, `030-task-toggles.js:276`, `bob-ledger-tools/src/030-snippets.js:38`.
- **E7 — upstream constraints:** obsidian-tasks `src/TaskSerializer/DataviewTaskSerializer.ts` (date regexes and end anchoring), `DefaultTaskSerializer.ts:299` (deserialize loop), `src/Task/Task.ts:391` and `:463` (status changes and next-occurrence copy).

Relevant SASE records were read through audited memory access. The recommendation preserves:

- `decisions:task-log-entries-are-stamped-at-write`: one gesture stamp, existing minute log syntax, legacy history unchanged. New task companions do not widen the log grammar.
- `decisions:task-block-anatomy` and `decisions:task-reqs-are-met-with-their-task`: use the shared classifier; do not stamp every checkbox.
- `decisions:task-lanes-are-sticky`: lifecycle precision does not change lane behavior.
- `decisions:project-cancel-takes-its-work`: cascade and guarded restoration remain authoritative.
- `decisions:ended-synced-meetings-are-born-done` and `decisions:past-day-sync-closes-bob-filed-meetings`: historical completion dates retain their intended meaning.
- `decisions:mac-capture-is-a-thin-client` and `decisions:capture-keystrokes-have-latency-budgets`: Bob owns semantics; clients render bounded, authoritative results.

The source task was read by block ID with `bob query`, including its children. The report does not use inherited page creation metadata as task-birth evidence, and no peer swarm report was consulted.

## Recommended solution

Implement **optional offset-bearing `created_at`, `completed_at`, and `cancelled_at` companions alongside unchanged calendar-date fields**, with the companions placed before the Tasks suffix. Treat missing precision as valid unknown history. Record one minute per operation, preserve source semantics for imports, and require lifecycle and recurrence coverage before broad rollout.

Render the pair as **one existing date mark: `+ 19:15` or `✓ 19:42` today, a compact date on older days, and the complete timestamp on accessible inspection**. Extend note stamping with the requested same-minute suppression only when the minute is known, while preserving the birth-operation exemption and explicit provenance.

This meets the useful intent of the task without compromising Bob's date queries, inventing historical facts, or turning task rows into timestamp dashboards. The result should feel like a small, natural improvement; the rigor belongs underneath it.
