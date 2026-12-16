# Better recurring tasks · Last time and every time

**Independent design research for Bryan · cdx · 16 December 2026**

Scope — `bob.md#^better-recur`, including the merged `^recur-task-anatomy`

**Build it.** A weekly review should open with the instructions I need every week and a link to what I actually did last week. Closing it should take the same keystroke it takes today. When I leave myself a note about this particular week, it should stay here.

My proposal is **Previous** for history and **Repeat this line** for reuse. Bob should make the first automatic, let me mark the second once, and show me the exact result before I commit a pin. Obsidian Tasks still decides when the next occurrence happens.

## What the request covers

I read both task blocks with `bob query` against `bob.md`. The active task asks for an automatic link to the previous completion and preservation of task anatomy. Its note explicitly brings pinned sub-bullets back into scope. The canceled merge source points back to this task. I matched the linked archived Keep item via read-only `bob gkeep list`. Its title repeats the request, with zero body lines, list items or attachments reported. There is no specification there for a pin gesture, inheritance policy, history search, or a new scheduler.

### What I would change in the requirements

| Original intent | Proposed boundary | Why |
| --- | --- | --- |
| Auto-link the previous completion | Link the new occurrence to the exact Done block that produced it, once per managed spawn, including PRE and POST. Begin prospectively. | Same title, cadence and even completion day can belong to different runs. |
| Preserve anatomy | Preserve the full original. Rebuild only the explicitly pinned instructions, active requirements and necessary structure on the next task. | A copied Work Log, dropped step or live dependency would misrepresent the new run. |
| Pin sub-bullets | Pin a line. Offer a shortcut to mark the current eligible contents of a branch. Future additions stay local by default. | Appending a dated observation under a reusable step should be safe. |
| Better recurrence | Include a prerequisite safety fix for Bob paths that can write Done without spawning. No new recurrence language, series database, blanket migration or daily prompt. | A silently lost next task is the most expensive failure here. |

The tradeoff is visible opt-in for reusable requirements. A newly added requirement can easily be specific to this run. I would leave it local, show **This time** in the preview, and make **Repeat all requirements** one action. That is a design choice worth testing with Bryan.

## What would actually improve day to day

On 16 December I queried the local vault with `bob query -f json -t 'is recurring'` and counted the ungrouped task rows once. The native Tasks view was configured for Dataview and the `#task` filter. I checked child presence independently with a Dataview query over `file.tasks` using `t.repeat AND length(t.children) > 0`.

| Observation | Consequence |
| --- | --- |
| 24 open occurrences. 21 in `gtd_daily.md`, 2 in `recur.md`, 1 in `dev.md`. 19 PRE/POST. | Test the morning walk first. A solution limited to the RECURRING review group misses most use. |
| Every open occurrence was scheduled and Blocked at the snapshot. None had a block ID, Tasks ID, dependency or child. | Requiring a pre-existing anchor gives zero coverage here. A new modal on every close would tax the common case. |
| 20 rules contained `when done`, 4 followed fixed dates. One open row already carried `fresh::`. | Preserve both clocks. Check for leaked metadata even on simple rows. |
| 14 descriptions exceeded 120 characters, the longest reached 470. 12 contained an inline run or copy chip pattern. | Try moving stable instructions and chip payloads out of long titles. Keep chip shortcuts working from the title. |
| 1,573 Done and 6 canceled occurrences. Only 3 of the 1,579 had any children, only 1 a block ID. Of 215 December completions through the snapshot, 214 were PRE/POST. | There is little evidence for elaborate template management or a trustworthy historical backfill. A permanent extra visible row per chore would be costly. |

The length measure counts the Tasks `description` string including Markdown. The child count captures only what survived in this vault. It cannot tell us whether people wanted more structure or which keys produced those completions.

## The interaction I would ship

Consider **Start last week's review draft**, one of the Monday routines. Today a prompt and instructions can occupy the title. Here is how I would shorten it, using a sample prompt. Imagine viewing it on Monday, December 14. Nothing in the vault was edited.

~~~text
[ ]  Start last week’s review draft       ⟲ Mondays    ⧗ today    ↶ Dec 7
     ◇  Read the daily summaries first                             ⌖
     ▱  Instructions
        •  ⧉ Weekly prompt                                         ⌖
        •  Dec 14 — Thursday’s summary needed a correction.
~~~

The little `⌖` here stands in for an outline pushpin. The diamond, tray, dot, task type ink and existing cadence remain familiar. **The pin changes what repeats, never what the bullet is.** Use the same thin monochrome strokes and baseline as the date marks. Put the pin immediately after its text in the actual view so it follows wrapping. No badge on unpinned prose. The previous date is subdued and underlined on hover or keyboard focus. The scheduled date remains the strongest temporal cue.

- **See last time.** Click `↶ Dec 7` or choose **Previous occurrence** on the Task Card to jump to the actual task, with normal jump-back. Hover or focus shows the full completion date, witnessed minute if present, and source. Never count this as answering the walk. On the first run there is no empty indicator.
- **Choose what repeats.** From a task or its child use `Ctrl+Shift+P` → **Repeats**. I propose plain `r` inside the card for a single recurring task. Keep Schedule selected by default and leave `Ctrl+R` alone. Also expose **Repeat this line** in the child context menu and command palette. No new global chord. Open on the originating child when possible.
- **Work normally.** Edit the pinned text on the open occurrence to change future runs. Unpin to keep the text here and stop copying it. Deleting a line from the current task ends its reuse. Editing an old occurrence never edits a newer one. No propagation backwards.
- **Finish normally.** `Ctrl+Enter` closes and advances exactly as the existing gesture would. No extra card, no new success toast, no automatic jump to the future task. On an ordinary task with no children aim for a single new visible detail after the first completion, the small Previous link.

~~~text
Repeats                                         Mondays · when done
Start last week’s review draft

  NEXT TIME                                          2 pinned
  ◇  Read the daily summaries first                    Pinned
  ▱  Instructions
     •  Weekly prompt                                  Pinned
  ───────────────────────────────────────────────────────────
     •  Thursday’s summary needed a correction         This time

  Previous occurrence                                  Dec 7 ↗
  Space  Toggle pin       Enter  Save        Esc  Discard
~~~

This is a stage of the existing card. Keep the real outline order and indent. Show the **Next time** projection on demand when selections are interleaved. Preview the actual planner output, including which headers survive and what happens to stamps. No invented future date, especially for `when done`. Arrow keys and Ctrl+N/P move. Space stages changes, Enter saves once, Esc/`q`/Ctrl+[ back out through the usual handler. Pin edits neither stamp freshness nor resolve a review. Give pins real accessible names such as “Repeat this step every Monday, pressed”. On a closed task show what repeated as read-only history.

**Compactness is a release criterion.** Store a real child link. On a folded task, or a history-only task in compact display, project that same link alongside the cadence. Where the row is expanded, render it once in place as `↶ Previous · Dec 7`. Show the raw row when editing or selecting across it. Only collapse a history-only child when its accessible link works, selection and Vim movement remain correct, and no authored line is hidden. Otherwise fall back to the one native link row. At narrow widths keep a labelled arrow with a focus tooltip. Never take over the cadence click that currently reveals its raw field. See `docs/date-marks.md`, `docs/task-anatomy.md`, and bob-plugins `docs/task-card.md`.

## The Markdown contract

Proposed source just after completing the December 14 occurrence, before Bob groups the future row under Blocked. This shows Tasks' default order. The dates and IDs are illustrative.

~~~markdown
- [ ] #task Start last week's review draft [repeat:: every week on Monday when done] [created:: 2026-12-14] [scheduled:: 2026-12-21]
  - ⟲ **PREVIOUS:** [[#^draft-20261214|2026-12-14]]
  - [ ] Read the daily summaries first 📌
  - **Instructions**
    - `copy[Weekly prompt]: Draft from the daily summaries.` 📌
- [x] #task Start last week's review draft [closed_at:: 2026-12-14T08:32] [repeat:: every week on Monday when done] [created:: 2026-12-07] [scheduled:: 2026-12-14] [completion:: 2026-12-14] ^draft-20261214
  - ⟲ **PREVIOUS:** [[#^draft-20261207|2026-12-07]]
  - [ ] Read the daily summaries first 📌
  - **Instructions**
    - `copy[Weekly prompt]: Draft from the daily summaries.` 📌
    - *2026-12-14 08:28* — Thursday's summary needed a correction.
~~~

### Previous is a frozen historical link

One direct, childless, non-embedded wikilink in the managed-links zone, after the other managed lines. Give it `link/previous` with `origin=frozen`, like MOVED. The closed task keeps its own older pointer. Starting with A, the third close must produce **D → C → B → A**, one edge per generation. There is no stored next pointer, series UUID, heading dependency or date-based join.

Preserve a unique existing source `^id`. Otherwise silently mint one **on the closing task** inside the same edit, using Bob's block ID machinery with a short date component and collision fallback. Test identical titles on the same day and IDs occupied by non-task bullets. Never move an old ID to the new row. Leave the new occurrence idless until something needs to address it. This is an explicit exception to interactive ID confirmation for authored relations. It is closer to Bob's silent mention IDs.

A plain [Obsidian list-item block link with an alias](https://help.obsidian.md/links) works without Bob. Use the Tasks completion date as the alias, or `Previous` when the date is disabled. The target block is authoritative. Treat disagreements as stale display data. Never fill in a missing completion from the schedule. Keep navigation by identity even when the title, rule or file changes. After archiving the example, the link can become `[[done/review_done#^draft-20261214|2026-12-14]]` if the source was `review.md`. Leave the actual path and collision suffix to archive's link repair.

Exclude this line, even a damaged reserved header, from mention and relation mirrors, successor offers, dependency scans, embedded completion, Pomodoro consumption, split/merge payload, note filing and task-edit gestures on the link. Keep ordinary path and anchor repair enabled. A damaged line stays visible with a diagnostic. A user can still follow a normal link. Never infer a missing target by title.

### Pins select content, independently of its role

Use one standalone terminal `📌` separated by whitespace, before a recognized req minute or trailing `^anchor`. A pin is a modifier on an eligible row under a recurring task. It never changes drawer identity, requirement text, row keys, chip payloads or anchor placement. Recognize only the structural position outside escapes, code, links and comments. Allow `\📌` as literal prose. A literal inside a copied prompt remains literal. Match the same grammar in Rust and the JS twins. Show the source pin when editing.

| Row | New occurrence | Old occurrence |
| --- | --- | --- |
| Active `[ ]` requirement, including nested | Copy only if pinned, still `[ ]`. Strip req birth minute and child ID. | Bytes remain `[ ]`. Owner Done makes the diamond filled. |
| Pinned note, instruction, ordinary resource link, inline copy/run chip | Copy explicitly selected lines in order. Keep pins and literal payload. Remove only a proven Bob note stamp on the new copy, as shown in preview. | Keep exact original text, date, children and ID. |
| Drawer | Recreate the verbatim bold header once if it has selected children. Bulk action pins current eligible rows. | Remains intact. No marker in its title. |
| Dropped `[-]`, carried `[>]`, excluded descendants, split stubs, nested `#task`, ordinary checkboxes under notes | Do not resurrect, reset or clone these. Stop at task boundaries. | Preserve as history or their own work. |
| Logs, dependency lines, BLOCKS, MOVED, LINKS, LINKED FROM, mail wires, previous link | No copies. Generate one fresh Previous from the witnessed close. Normal derived state may be recomputed. | Existing machinery retains its normal responsibilities. |
| Ambiguous or unsupported pinned content | Explain before writing. Offer unpin or edit. Never partially copy an expressly selected branch. | No change on failed validation. |

For a nested selection, the card shows and pins the required authored ancestor path too. A drawer is structural and only needs its title. Unpinning a parent shows the descendants that will also lose their pins. Later notes beneath that parent are local until explicitly selected. A raw orphan pin needs correction. Preserve sibling order, prevailing indentation and line endings. Recompute note homes with the usual layout rules, including Notes on a req-owning task. Do not manufacture empty drawers. When a split or conversion would turn a pinned row into an ineligible one, show that loss of repeat behavior before applying it and remove the marker from any resulting stub.

For v1, disallow pinning signed notes, live task-block references, embeds that can trigger another close, managed stubs, ambiguous multi-line prose and fenced content. Keep them on the original. A bare ID on an otherwise eligible line stays on the old copy alone. Reject a branch with internal references to stripped anchors instead of silently redirecting those references. Prefer a link to a normal note for a shared long procedure. A future “repeat checklist” mode would need its own reset semantics.

### Why spend a row on history?

I tried three encodings against the installed CLI in a disposable Dataview-format vault. Each case used an idless recurring root with a requirement, a Notes drawer and a link to an identified Done task. I kept one other historical link constant. Results are deltas over that control.

| Candidate | `task tidy` preview | `task reconcile -d` | Native Tasks description |
| --- | --- | --- | --- |
| As-yet unregistered `⟲ **PREVIOUS:**` child | Filed as a note | +1 mention, minted a source ID | Clean |
| Bare aliased link inline | No move | +1 mention, minted a source ID | Included the link |
| `[previous:: [[…]]]` before the Tasks suffix | No move | No extra mention | Included the field and link |

The inline field is the strongest alternative. It saves a physical row and avoids mentions via the Dataview field exclusion. But Tasks carries unknown description text forward, so an unmanaged close could give the new task a plausible, **wrong** grandparent. Also, a link on a title can suppress `⌘↵`'s task-wide command-chip fallback under the dispatch rules in bob-plugins `docs/bob-chips.md` (“Which command chip ⌘↵ targets”). The child design keeps titles clean and degrades to a missing edge on a normal unmanaged spawn above. It needs reader work **before** any writer ships.

In a separate `bob task archive -n -f json` preview with two old generations, the destination already owned `^r-weekly`. Bob planned `^r-weekly-1` and one inbound link repair in the live note. This tests the planner only. Assert the actual resulting links, alias bytes and second-run no-op in integration tests. See `docs/task-archive.md` §§ Link repair and Exact replay, `docs/task-relations.md` §19 M2–M5.

## How to implement the close safely

### Keep one calendar authority

[Obsidian Tasks' recurrence guide](https://publish.obsidian.md/tasks/Getting+Started/Recurring+Tasks) distinguishes scheduled cadence from `when done`. Its [public API](https://publish.obsidian.md/tasks/Advanced/Tasks+Api) can transform a supplied line and path in memory. I verified these behaviors in the opened upstream checkout, with a cross-check of pairing and API signatures at the 8.7.0 tag. I did not identify the exact installed Obsidian build.

- `src/Api/TasksApiV1.ts`, `src/Api/index.ts` and `src/Commands/ToggleDone.ts` expose `apiV1.executeToggleTaskDoneCommand(line, path)`. The result is Markdown. The API takes one head line. It has no child outline and no explicit destination-status argument.
- `src/Task/Task.ts` around `toggle`, `handleNewStatus`, `createNextOccurrence` and `putRecurrenceInUsersOrder` explains the details. Transition into a DONE-type status can produce a next row. The new row loses its block link, Tasks ID and dependencies, gets Tasks' chosen status and dates, and otherwise inherits from the old task. `src/Statuses/Status.ts` distinguishes canceled from DONE. `src/Task/OnCompletion.ts` can remove the completed instance.
- By default the new head goes above. A setting can put it below. The ordinary editor transformer replaces a line (`src/Commands/CreateEditorCallback.ts`). If the resulting order is **closed head, open head, original children**, Markdown makes the original children belong to the open task. Merely copying pins after that write can transfer this run's entire history and duplicate its instructions.
- Tasks' date reference selection (`src/Task/Occurrence.ts`) and Bob's “earliest valid date is here” review rule solve different problems. Do not use the review date to calculate recurrence. An overdue fixed-series successor can itself be due. Keep it visible. Do not fast-forward missed dates.

### Prefer an in-memory pair over repairing a live edit

Bob's active editor path currently invokes a Tasks **set-status** command, then patches close minutes and settles the note. The minute planner accepts line deltas of 0 or 1. The close verifier probes the old line or old line plus delta. A handful of copied children invalidates that model. A post-write observer also cannot reliably distinguish two equal adjacent tasks, a paste, a sync replay or an undo.

Implement a recurring-specific path in Task Status Cycler, before the ordinary command and local fallback, and leave ordinary closes alone.

1. **Capture.** After existing guards and any async confirmation, read the live editor or target note. Identify one eligible open recurring owner, its block extent, indentation, head, all children, status and document version. Verify the actual task and parsed recurrence, ignoring prose and inline code. The substring safety check in `src/native/task_complete/mod.rs` alone cannot authorize a spawn. Snapshot the clock once. Validate old ID uniqueness and the pin projection. Refuse a known delete-on-completion conflict before mutating.
2. **Ask Tasks in memory.** Give the API the source head and real path, with the closing ID attached if needed. The vault query's status settings show Todo, Next and In Progress lead to `x`, but **Blocked `?` leads to Todo**. A naive toggle would just unblock. For an already-authorized explicit Done on `?`, test an in-memory copy with only the checkbox changed to Todo, preserving every date and field. The reviewed implementation bases recurrence on the new status and whether the old status was DONE. Require parity against the installed set-Done command on disposable fixtures before enabling that adapter. Do not clear a future schedule, write an intermediate status, guess custom cycles or toggle a live line twice. If parity fails, keep this unsupported with a specific explanation until a verified set-status integration exists.
3. **Validate the result.** Require exactly one Done owner retaining its ID and one distinct open recurrence, in either order, same indent and intended content. Compare parsed fields allowing Tasks' normalization. Reject unexpected IDs, stale close fields, mismatched rule, extra heads and malformed payloads. No synthesis by adjacency. A single returned line might mean a toggle to Ready, an invalid recurrence, deletion, or no further date. Do not invent a successor. For intentional final completion, explain how to end the repeat in Tasks and close once. Keep a no-history deletion policy explicit and outside this feature.
4. **Build both blocks.** The Done head receives a witnessed `closed_at` only under the existing date/minute gate. Attach its original subtree intact. Build the open head from Tasks' result. Preserve title, tags, configured priority, recurrence and Tasks dates. Strip only recognized occurrence-specific metadata, including copied `created_at`, `closed_at`, `fresh`, `keeps` and `unblocked`. Do not synthesize birth minutes, duplicate dependency IDs, carry a ledger assignment or blindly scrub unknown prose. Add one Previous line and the projected children. Join the two complete blocks in Tasks' requested order.
5. **Commit once.** Recheck the original block bytes and identity after every await. In the active note use a single editor transaction for the replacement and, where applicable, the existing pure settle plan. In another note use the same pure planner inside guarded `vault.process` against its live bytes. No disk write behind a dirty editor. A refused recurring plan must return a distinct handled failure so callers never fall through to the local checkbox writer. Guarantee one undo for the source occurrence pair. Existing cross-note recovery remains separately guarded.
6. **Finalize once.** Track the closed ID and actual spans through reordering. Retain the existing API's head delta where required, add explicit occurrence locations for upgraded callers, and keep the open row out of the completed set. Settle groups and derived Blocked as today. Keep deferred settle for cycling. Run ordinary link retirement, recovery, successor offers, cursor and walk logic once, even when the old task just acquired an ID. The routine's new occurrence is never an implicit Pomodoro pick. Sticky lanes and links stay with the work they referred to. A later Today decision is explicit. A failed settle can be retried without a second spawn.

This approach adds a version-sensitive adapter. Make the first engineering deliverable a comparison between the installed Tasks command and the in-memory API, across statuses, settings and date boundaries. The alternative is to keep the set-status command and capture its exact replaced range plus preimage synchronously, then compose a verified follow-up before settle. Only use that fallback if a real editor test proves correct ownership and one-step undo for both insertion orders. Never run both writers on a real close.

### Close paths need an explicit policy

| Entry point | Proposed behavior |
| --- | --- |
| `Ctrl+Enter` on the source, checklist `completeTaskAtCursor`, single cycle into Done | Shared planner. Include PRE/POST at launch. Keep their existing group, last-PRE crossing, rapid-key guard, and distinction from a due RECURRING row. |
| Transcluded or linked task, same or different note | Apply in the resolved source through the same planner. If the live buffer cannot be proven current, leave it open and offer **Open source**. Exclude Previous from close/reopen dispatch. |
| Counted cycles or multi-target close | Preflight all targets first. Plan disjoint blocks from original coordinates bottom-up. Refuse overlapping or unsupported sets before any mutation until the batch path has parity. |
| Explicit capture `!note:id`, relation close, successor close, restore | Retain existing recurring refusals. Keep the Mac a thin client. No parallel Rust calendar engine. |
| Pomodoro selection / embedded close in Rust | Add a recurrence guard before tree descent and before any Done rewrite. Reject an explicit conflicting selection atomically with the target and remedy. For implicit embedded work, leave the occurrence and its subtree open, report it, and preserve the normal record of work. Ensure preview and commit agree. |
| Reschedule, snooze, Today link, pin edit, cancellation, project cancellation and recovery | No spawn or history edit. Respect existing cancellation routes. A future “skip this run” needs a separate product decision. |
| Raw checkbox, Tasks modal, sync, paste, third-party or mobile edit outside Bob | Outside the managed guarantee. Prefer default new-above ordering on these surfaces. Do not silently reconstruct ancestry later. Warn that below-order settings can reparent all children outside Bob. Offer explicit two-block repair with source/target preview if needed. |

**An observed loss path.** I ran `bob capture -d -f json` in a disposable vault against one `[*] #task File review [repeat:: every week] [created:: 2026-12-09] [scheduled:: 2026-12-16] ^weekly` and a running Pomodoro with one task link. I fixed `BOB_NOW` at December 16, 09:40. The outcomes matter for scope.

| Draft and link | Observed preview |
| --- | --- |
| `!sample:weekly` | Exit 1, directs completion to Obsidian |
| `x!1` with `[[sample#^weekly]]` | Exit 0, embedded, `* → x`, no task warning |
| `x` with `![[sample#^weekly]]` | Same Done transition |
| `x` with plain `[[sample#^weekly]]` | Worked, `* → /`, appropriate to keep |

The reason is visible in `src/native/capture/task_complete.rs` around 275, `capture_pomodoro_close/linked_tasks.rs::apply_embedded_trees`, and `task_complete/tree.rs` around 519 and 636–660. The latter two recurrence guards are restricted to `RootPolicy::Explicit`. The CloseLink writer can set Done and a date without a spawn. This is a concrete gap in an otherwise sensible delegation to Tasks. It warrants a targeted fix with this work. Treat any changed public capture outcome as a compatibility decision, document it and mark a CLI/JSON break with `!` if applicable.

## Reliability and rollout

**Undo and reopen are different.** Immediately undoing a managed close should restore the exact original block, including absence of a newly minted ID. A later reopen can create two live branches. Never delete an edited successor. If an incoming Previous link exists, offer **Open current occurrence** instead of reopening its predecessor. If Bob cannot safely rule out an existing successor, explain and require an explicit repair decision. Keep archive restore's existing recurring refusal. A cancellation that never spawned remains distinct from a completion. Do not promise cross-note or cross-device atomic undo.

**Recover without guessing.** A repeated key on the same snapshot, a changed buffer, two conflicting edits or a duplicate ID must never cause a second spawn. Use a per-gesture guard and compare-and-replace locally. That cannot serialize offline devices. After sync, surface multiple heads pointing at one predecessor, duplicate anchors, cycles, invalid targets, and pins under invalid ancestors as diagnostics. Never auto-delete a branch. A missing edge by itself can also mean the first run. A repair action should require explicit source and destination and refuse an existing different edge. Do not traverse a series, read archived notes or perform a vault-wide search on every keystroke.

**Keep the implementation small enough to trust.**

1. **Prove the writer and fix loss paths.** Run an installed-Tasks parity spike in a throwaway Obsidian vault. Guard Rust CloseLink and JS local fallback/linked routes first. Keep calendar behavior, requirement derivation and the review queue unchanged.
2. **Install readers before writing new Markdown.** In bob-cli start with `src/native/task_children.rs` (`ManagedLinkKind`), `task_anatomy.rs`, `task_block_layout`, `task_dependencies/mod.rs::is_managed_link_line` and `task_relations/mentions.rs::is_edge_line`. The latter is a separate check. Give Previous its own branch before the LinkedFrom catch-all. Add malformed-header cases. Teach tidy, split, move, archive, reconcile and JS twins. Put shared role and projection vectors alongside `tests/fixtures/task_anatomy`. Confirm reader compatibility on all synced hosts before enabling writes. An old tidy can misfile the new row.
3. **Integrate and pilot.** In bob-plugins work in `plugins/task-status-cycler/src/`, particularly fragments 143, 150, 160, 180, 190 and 199f. Use the existing settle provider. Wire Navigation Hotkeys' checklist caller (535), Task Card key model (314), Ledger Tools' anatomy/date decorations and existing Bob Chips. Use a versioned capability for the new planner. Keep the projection pure and share expected bytes between implementations. Leave Mac Capture grammar alone. Rollback disables new writes first and retains the readers.
4. **Try three real shapes for a week after fixture testing.** One daily PRE with no children, one chip-heavy review, one fixed-date occurrence simulated overdue. Do not migrate all the long titles automatically. Check whether anyone had to retype an instruction, whether any local note leaked and whether the no-child walk became visually taller. Zero mistaken history links, duplicate heads, involuntary prompts or lost next tasks is the bar.

### Acceptance tests that decide whether to ship

| Case | Expected evidence |
| --- | --- |
| Three generations, edit title, unpin one note, append a new note | Exactly one live task, one hop to each exact predecessor. No growth in copied descendants. Past bytes preserved except ordinary managed repair. |
| Both Tasks insertion orders, no ID, duplicate titles, collision in archive, same-day catch-up | Old body stays with old owner. Link resolves after regroup, source move, archive, suffix rename and archive rerun. |
| Fixed intervals, `when done`, month-end, midnight, early completion on `?`, already-due next | Match Tasks command dates and statuses before settle. No invalid birth or close minute. No freshness or keep stamp. |
| Nested requirements, drop/carry, drawers, task boundary, log subtree, code-literal pin, tabs, CRLF | Exact projection and old body. Req diamonds derive their state. Second tidy/reconcile has no history-induced edits, ID mints or mention mirrors. |
| PRE, last PRE, POST, RECURRING, linked source, successor jump, counted cycle | Same walk landing and notices as today. One close, no added owner audit for recurring reqs. No hidden auto-pull-in. |
| Missing Tasks/provider, delete policy, malformed output, stale note, repeated key, undo/redo, sync fork | Safe refusal or explicit recovery. Never a partial pair, a silently dropped pin, or an inferred duplicate. |
| Live Preview, Reading, raw source, plugins disabled, narrow width, dark/light, Vim and keyboard-only | One legible history affordance. No lost native note dots, busy status tint, double glyph, unreachable link or broken `gy` / `⌘↵`. |

### Alternatives and evidence limits

[Things](https://culturedcode.com/things/support/articles/2803564/) separates the repeating template from actionable copies. That is attractive if several future instances must coexist or editing a step “just this once” is common. Today it would add a second place to maintain text and a new sync identity. [Todoist](https://www.todoist.com/help/todoist/features/reset-a-sub-task-in-todoist-V6SRBGPw0) offers reset on completion, with limits on depth and preserved ordering. Bob already has requirements whose state follows the owner. Use that property and preserve hierarchy. A generic `LINKS: previous` relation would add an editable edge, mirrors and label semantics to every routine. A dedicated history link has a narrower job.

Evidence base — bob-cli `93eeda0d`, bob-plugins `b1814c0e`, upstream obsidian-tasks `57b1fcb0` with key pairing and API checks at tag `8.7.0` (`5fd7cbd9`). Disposable CLI previews used `bob 0.9.1+58.g02f9dc3`. I checked the relevant capture close, task tree, tidy, hooks, archive and native query code for differences from that revision. Those paths were unchanged. These were read-only queries and synthetic previews. The UI sketches, proposed grammar, API adapter, full archive round trip and undo behavior still need verification in Obsidian.

Governing Bob decisions include `decisions:recurring-occurrences-walk-when-due`, `decisions:ctrl-enter-leaves-pre`, `decisions:successor-jump-parks-the-walk`, `decisions:task-block-anatomy`, `decisions:drawers-keep-their-names`, `decisions:task-reqs-are-met-with-their-task`, `decisions:requirements-carry-their-birth-minute`, `decisions:task-lines-carry-birth-and-close-minutes`, `decisions:task-deps-are-depends-on-links`, `decisions:today-is-read-from-the-ledger` and `decisions:unblocked-tasks-are-offered`. In particular, `docs/task-requirements.md` §7 and the recurring guard in `task_complete/req_close.rs` already keep recurring owners out of the ordinary close audit. Preserve that fast path.

## Recommended solution

**Ship Previous plus per-line pins, starting with the morning walk.** Have Tasks calculate the two heads in memory, then let Bob commit two complete blocks together. Keep every historical detail on the completed task. Give the next task one quiet link back and only the instructions Bryan explicitly chose to repeat. Make the common close effortless and make a failed close unmistakable. Revisit a separate template only if real use shows people repeatedly changing pinned content for one occurrence and then having to put it back.
