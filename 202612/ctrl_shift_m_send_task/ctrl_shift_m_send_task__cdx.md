# Ctrl+Shift+M · File a task under a heading

Independent design research by cdx · bob-cli-16l · 25 December 2026

**Build it. Keep moving a task as fast as it is today. Make filing it as a note an equally visible choice with an explicit preview of the cancellation.** From a task in Dev, press **Ctrl+Shift+M**, type **#ideas**, and press **Enter**. See the bullet under **Dev › ## Ideas**, including whether Bob will create the heading. Press **Enter** again to file it. Land on the bullet, ready to write.

The most important distinction is what survives. A move keeps a live task. Filing an ordinary task copies its title and authored material and leaves a cancelled, addressable original. Filing a reading in a section leaves the reading alone and adds a link. A single button labelled “Move” for all three would teach the wrong lesson on the very first use.

## The interaction I would ship

Keep the command ID `move-tasks-to-note`, its binding and count. Rename the visible command **Move or merge tasks**. Use one picker. Let the destination determine the action. No extra question before a familiar move, no new global shortcut, and no requirement to know capture syntax.

### 1. Start where the cursor is

```text
  Move or merge                                    1 task    Add source…
  Benchmark startup                                      Dev · ^bench

  ⌕  Find a note or type # for a section here

  This note   Dev                       [# Section here]  [In task…]

  Move task
  › Office                       office.md                       Move ↵
    Release                      release.md                Waiting · Move

  File as a note
    Lab                          lab.md                  Notebook · Review
    Questions                    question/                 Pick a record ›
    Essay                        essay.md                 Pick a section ›

  [Section in Office]   [+ Find task]   [↑↓ Choose]   [↵ Move]   [Esc Close]
```

The **This note** line is a persistent shortcut outside the results. Keep the original eligible move rows first, in their existing order, with their schedule and status details. Keep keyboard focus in the search field and the original default move selected. Loading more results must never change what Enter will do to an already selected row. If there are no other homes, the shortcut still works. If the source file cannot receive sections, explain why right there and keep other destinations searchable.

- **Here.** An initial `#` in the empty filter always means the source note, even while another row is highlighted by default. A click on **Section here** does the same thing. Opening that list shows the existing eligible headings before typing. Use **In task** to browse other tasks in the source note. Show the source when it matches a typed search, with **Pick a section** as its action.
- **Elsewhere.** Type `office#` or select Office and activate **Section**. A unique route, exact route or deliberately selected row can bind a suffix. If `off#` could mean two notes, keep the section intent, show both paths and have Enter choose one. Never drop the suffix and perform a move. With a blank filter, the footer's **Section** button acts on the selected row. Label it **Section in Office** to distinguish it from **Section here**.
- **Inside a task.** Initial `+` finds a task across the vault. `office+` narrows it to Office. On a task row, Enter reviews a merge as a requirement, while `#` or **Drawer** opens that task's drawers. A notebook's `+` lists its named bullets. On an album, Enter or `/` opens existing records. On a record, Enter reviews its Notes destination and `#` browses its sections.
- **For practiced hands.** Accept an optional leading `@` and a pasted single right-hand address such as `@question/life#evidence`, using Bob's parser. Reject extra items, arrows, directives and incomplete input with a local explanation. Sources come from the selection. Text pasted here can never become a capture draft. Show the canonical address in muted type on review for learning and verification.

### 2. Pick a section or name one

```text
  File as a note                                   Benchmark startup
  Dev  ›  Sections                                              Back

  ⌕  ideas

  › ＋ Create ## Ideas                                       New heading

  The new section goes at the end of dev.md.
  [↵ Review]    [Esc Back]
```

The path stays fixed while only the last field changes. Derive the preview from the raw query, since the base picker's `getQuery()` lowercases it. Inside a title field, spaces and punctuation are text. Preserve case. Display existing headings as written with their actual level, with an unambiguous path when titles repeat. An empty list says **Type a heading to create it here**. If there is no match and creation is valid, select the single **Create ## Ideas** row. The heading and bullet will be written together on confirmation.

Prefer an existing exact match. For `futur` near **Future Work**, put the existing row first and show Bob's suggestion. Offer **Use exact spelling…** as a deliberate alternative, with Shift+Enter as a discoverable accelerator, only if Bob validates the exact form. This opens review, never a write. For free text such as `Q4 iOS`, preview the literal spelling. For a capture slug such as `future-work`, show the resolved title. Do not offer a duplicate when an exact heading exists. Show an ambiguity or protected-heading error in place and keep the filter editable. Never invent a section called Tasks to get around a refusal.

### 3. Show the actual outcome

```text
  File as a note                                  Dev  ›  ## Ideas
  dev.md                                                @dev#ideas

    ## Ideas                                            new heading
    • Benchmark startup
       • Test cold launch

  Benchmark startup                            Ready → Cancelled
  1 note copied · Original and history stay in Dev

  [Esc Back]                                   [↵ Create & file note]
```

Keep this review in the same frame. Render a small excerpt of Bob's planned Markdown with the actual indentation, links and any stamps. Give the rest of a long block a disclosure. Show a short line for each affected source and a separate warning for consequential effects. A reading-only review says **Link Disk I/O · stays Ready**, with **Add link** as the action. A mixed review can say **File 2 notes and link 1 reading** with **2 tasks will be cancelled**. Explicitly identify stopped agents, removed Today links, redirected dependents, abandoned prerequisites, successor warnings and checkbox conversions when present. Avoid a generic “Are you sure?” dialog.

Enter and click always select the same labelled action. For a filing or merge, one activation requests review and a fresh activation on that review confirms. Ignore key repeat, composition events, double clicks across stages and Enter while loading. Never queue a commit behind an unresolved preview. For an ordinary move the familiar Enter still moves. If Bob reports that everything is already there, show **Already filed** or **Already linked** and an **Open** action. Skip the writer and Undo.

**Visual treatment.** Stay in the existing `bob-cnp` shell. Use its spacing, corner radius, typography and theme variables. Give the route and title the strongest weight, the path muted ink and the effect a short right-aligned verb. Use a single accent on the selected row, a small outlined plus for creation, the ordinary dot for notes and a link glyph for readings. Reserve warning color for the specific consequential clause. Keep action buttons in the footer or header, outside listbox options. At narrow widths wrap path and warnings below the title. Keep one scroll region, a steady input position and no animated rearrangement when remote results arrive.

**Keyboard and accessibility.** Arrows and Ctrl+N/P navigate. Tab reaches visible actions. Esc pops one stage, restoring its prior query, selected identity and scroll. At the root it closes and restores cursor and scroll. Ctrl+[ follows Esc everywhere, as does q outside text fields. Handle these in the modal scope as well as the input. Retain normal caret movement, text selection and IME entry. Label the input and list, expose the active option by stable ID, announce settled consequences politely, and restore focus deliberately after a refusal. Give each action a text name in high contrast and with icons disabled.

Obsidian already teaches [# for headings here and elsewhere](https://help.obsidian.md/links). Its [Quick switcher](https://help.obsidian.md/plugins/quick-switcher) offers a separate exact-name gesture and [Note composer](https://help.obsidian.md/plugins/note-composer) explains the source's fate before merging. These are good precedents for the shortcuts and the review. The [WAI combobox](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/) and [modal dialog](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) patterns inform selection, focus containment and return.

## What “all of >” should cover

Use these as acceptance cases. The picker displays names, paths, and outcomes. The address column describes equivalents for testing. The completed dependency bob-cli-152 is already reflected in capture grammar 62 and later. The scope is one ordered transfer to one destination.

| Capture destination | Picker path | Result for an ordinary source |
| --- | --- | --- |
| `@office` | Office → Move | Keep the live task and repair identity, references and links. Same home refuses. |
| `@office+demo` | Office → Task → Prepare a demo | Add a requirement and copy authored material beneath it. Retire the source with a merge relation. |
| `@office+demo#sources` | That task → Drawer → Sources | Keep the destination task. Append a title bullet and body in its existing or newly created bold drawer. |
| `@release+prj#ideas` | Project task → Drawer → Ideas | Write in the project's H2 with a task endpoint, merge relation and task dependency behavior. |
| `@dev#ideas`, `@office#ideas` | Here or another area/project → Section | Add a title bullet and nested body. Create the eligible H2 if absent. Record the destination in the source's Cancel Log. |
| `@question/life`, `@question/life#evidence` | Questions → Disk life → Notes or Evidence | Use the existing record. Default Notes can be created before other sections. Honor album dating, signing, indentation and index updates. |
| `@lab`, `@lab#ideas` | Notebook → Top or Section | Place a dated note above the first H2 or in the section, creating the latter when needed. |
| `@lab+cloning` | Notebook → Under note → Cloning | Append an unstamped child of that identified note. |
| `@essay#early` | Prose → Section | Add a plain bullet. Existing eligible deeper headings keep their level. New headings are H2s. Bare prose requires a section. |

The target's identity matters even when the Markdown looks alike. **Project › Ideas** is a note section. **Project › Project task › Ideas** is a drawer. The latter can inherit dependents and cancel a reading. Put the owner visibly in the breadcrumb. Never substitute one for the other to get past a refusal.

For note destinations, Bob links a recognized reading to its reference, preserves its existing status, original notes, dependents and schedule, and deduplicates references already linked there. Into a task or drawer the same reading merges normally. A bare task move updates its residence, managed embed and frontmatter parent together. Mixed batches need per-source results. A row hint that says “becomes a note” is insufficient.

### Adjustments to the brief

1. **“Always” means easy access to every legal destination.** Never discard a dependency to force a conversion. When a source has live dependents, name the affected task and offer **Choose a task instead** with sources intact. Preserve the engine's refusals for cycles, open subtasks, recurring sources, unsafe project retirement, closed endpoints and invalid sections. A blocked task move and an ineligible merge are different decisions. Keep reading exceptions and idempotent retries.
2. **“A note bullet” describes the result at the destination.** Keep the cancelled source and its authored notes as capture does. Preserve code, links and nesting through Bob's copy rules. Only record, notebook and prose destinations flatten copied checkboxes. Managed children and direct SASE recipes stay off note bullets. Task merges retain recipe conflict checks, answer adoption, requirement depth and first-requirement handling. A question merge never files an answer as Done.
3. **Only create missing containers.** Create headings and drawers on the confirmed write. Keep albums as gateways to existing records. No new files, records, notebook parents or arbitrary Markdown targets. Never offer generated catalogs, fake fenced headings or status sections as area/project destinations. Preserve each note type's resolver, including prose's richer heading support.
4. **Preserve counts and add optional sources.** The cursor task plus the next N selected by `N<Ctrl+Shift+M>` remains the default. Show actual count and any clamping. A compact **Add source…** action opens a task search for additional notes and explicit ordering. Show each chosen identity, allow removal and preserve order through review. Reject duplicates, ancestor/child overlap and self-targets as a unit, never silently shrink a merge to its valid subset. No requirement to rewrite the left side by hand.
5. **Keep the expanded actions desktop-only until Bob can run elsewhere.** Keep all existing local moves working independently. An unavailable or outdated provider should explain the missing feature and leave the sources untouched. Do not fall back from a failed section choice to a bare move.

Leave `<`, relation authoring, arbitrary capture text, mass rewrites and a general-purpose heading editor out of this command.

## What I verified

I inspected bob-cli `8996147f3` and bob-plugins `a350707fe`, the input task and linked task, and Bob's decisions. I used the installed `bob 0.10.0+253.g5284715` (grammar 63) for isolated `capture-complete`, `capture --dry-run` and `task merge --dry-run` probes with temporary synthetic Markdown, isolated home/config, a fixed clock and the repository's task status fixture for the line checks. The inspected merge, capture and completion implementation paths were unchanged between that binary's revision and this checkout. The mockups are proposals. I did not open a live Obsidian session, benchmark a production vault or change vault files.

| Probe | Observed result | Design implication |
| --- | --- | --- |
| From `dev:bench` to `@dev`, `@dev#future-work`, `@dev#brand-new` | `move_same_note`, reuse **Future Work**, create **Brand New** | Exclude only the same-file move action. |
| `@dev#futur`, `@dev#"Future"`, `@dev#tasks`, duplicate `## Notes` | Near-duplicate refusal, exact creation, reserved refusal, ambiguous refusal | Keep warnings, exact intent and identity separate from fuzzy ranking. |
| `@dev#"Q4 iOS"` versus `task merge -i dev -s` with one argument `Q4 iOS` | Capture kept **Q4 iOS**. The CLI proposed **Q4 Ios**. Literal quote characters in the argument became part of that heading. | Translating selectors to `-s` loses intent in areas/projects. See `task_merge/command.rs::merge_container`, which tests `into_raw` for quoting, and `note_place.rs::literal_selector` for taskless notes. |
| `relations.merge_labels` set to `[folded into]`, same task target via both routes | Capture returned `folded into`. Standalone merge returned `merged into`. | Reuse capture's selection of the configured label. `task_merge/command.rs` supplies its fallback at both plan sites. |
| `@dev+read @dev+bench > @lab+cloning` and reading to `@dev+time#sources` | Notebook got a reference link then a child title with nested detail. Only the ordinary source cancelled. The drawer cancelled the reading. | Count `linked`, `merged` and `unchanged` separately. |
| Add a dependent on `dev:bench` | Section and notebook refused with `merge_section_has_dependents`. A task target reported the dependent redirect. The mixed record batch refused too. | Offer a task path without guessing one or applying half of the batch. |
| Unscoped `> @` with a root prose note | No Essay route. `> @essay#` listed Drafts and its H3 Early. | Include prose explicitly in discovery. Ordinary route inventory alone is incomplete. |
| Same-file `@dev#ideas` with Tasks before the new H2 | `merges[0].target.line` was 25, final `section_blocks[0].line` was 29. Neither denotes the new bullet. | Resolve placement after capture's final settle. |
| A fenced `## Notes` at line 7, a real one at 11 | The merge descriptor pointed to 7. The section preview started at 11 and showed the intended insertion. | A naive first heading or title match is unsafe for landing. |
| `## Future Work` containing `### Hidden` | The area section preview appended after the H3's last bullet, inside that subsection in the outline. | For parity show the real insertion context, including a trailing subheading. If direct H2 children are required, change the shared placement policy first. |

**Position on subheadings.** I favor inserting directly under the chosen H2, before the first real subheading, for area/project section merges. That is a change to existing capture behavior. Keep the shared behavior for this shortcut unless that change is approved for both surfaces. Include the trailing-subheading fixture either way. See `src/native/capture_drawers.rs::h2_section_end_line` and `h2_insert_position`.

The high-value regression fixture is tiny. Put a fenced example of the target heading before a real heading, an identical old bullet under it, and the source under Tasks in the same note. Repeat with the heading after Tasks and with a new heading. Check the precise newly added bullet, the retained source and the return jump. Searching for the first matching title cannot pass this test reliably.

## Implementation judgment

| Option | What it buys | Where it falls short |
| --- | --- | --- |
| Widen the existing move list or edit Markdown in JavaScript | Small first change | The mover transplants live tasks. It lacks cancellation, reading-link, record index and section semantics. A second writer would duplicate the riskiest logic. |
| Drop the user into capture with the sources prefilled | Fastest way to expose the grammar | Requires spelling routes and IDs, exposes unrelated commands, and changes the common move, focus and review behavior. Useful as a prototype. |
| Wrap `bob task merge` v1 for every new target | Existing task command shell, guard and offline commit | Its Obsidian bridge requires a task ID on both ends. The CLI selector and label differences above, missing final bullet coordinates and incomplete undo coverage require changes anyway. |
| **One picker backed by the existing move path and a typed adapter to capture's transfer planner** | Preserves familiar moves, supports the whole destination language, shares actual bytes and consequences with capture | Requires coordinated Rust and plugin work and a compatibility check. This is the trade I would take. |

### Where to make the change

**Navigation owns the session.** In `bob-plugins/plugins/bob-navigation-hotkeys/src/` follow `615-plugin-counted-task-move.js` and `640-plugin-notes-and-task-move.js:475–502,675–850`. Leave Pomodoro bullet/entry dispatch, requirement refusal, managed reference embed reparenting and both physical and command count routes intact. Keep `240-cancel-and-lanes.js::collectTaskMoveDestinations` and the inbox route picker restricted to moves. Add a transfer model alongside those rows. Avoid changing what the shared collector returns.

`discoverMovableObsidianTaskTargets` refuses a starting `^prj` and skips later ones. `buildTaskMoveRanges` coalesces overlapping subtrees. Keep that behavior for moves. Construct the merge request from the original individual task identities, before coalescing. Provide a transfer-only entry on actual `^prj` rows so a book reading can be linked or an eligible project task explicitly merged. Never enable a bare move for that row. Preserve ordinary counted skips. Let Bob decide legality for nested sources, project work, closed readings and recurring rows. Keep merge target searches open-only. Never turn an explicit closed-source refusal into a relation-only write.

**Keep one modal alive.** `200-filtered-picker-modals.js:375–404,531–590` closes before opening the chosen item and its close callback may settle review. Use in-place stages with `closeBeforeOpenItem` disabled for navigation and review. Hand ownership to the legacy move synchronously at its terminal action. A single session owns the review lock and exact-once settlement through loading, ID prompts, offers and apply. Reuse the active-picker and repeated-key guards. Capture the immutable origin, editor, raw task lines, scroll, source order and selection keys. Invalidate responses on source, query, stage, note revision or session change.

**Bob owns discovery and resolution.** Reuse `src/native/capture_complete/transfer_assist.rs`, `capture_complete/candidates.rs` and `task_merge/note_sections.rs::NoteSections`. Expose a scoped, additive read interface for structured picker queries if needed. Ask for eligible routes including the prose inventory in `capture_targets.rs`. Do not assume a configured scope digit. Scope each subsequent list to the chosen note, task or album. Return stable paths, target kind, IDs, human title, level, create intent, disabled reason, consequence, and canonical selector including exactness. Resolve literal multiword input server-side. Existing completion replacements vary from `future-work` to `#sources` to `@question/life`. Honor replacement ranges and UTF-8 byte units if using that API. Never reconstruct an address by concatenating labels.

Keep local filtering instant. Fetch the current level once, ask Bob to resolve new titles after typing settles, and run the full planner on deliberate review. Keep previous rows visible but inert when stale. Use one in-flight request and the latest pending query per lane. Do not hydrate all bodies or run a full merge scan per arrow. Measure warm vs cold and long lists on desktop. For changes to shared capture lanes, benchmark before and after against `decisions:capture-keystrokes-have-latency-budgets`. A useful local filter target is p95 within 16 ms.

**Give Ledger Tools a separate versioned `api.taskTransfer`.** Keep `bob-ledger-tools/src/174-plugin-task-merge-api.js` v1 compatible for Links. Its locator builder skips missing or duplicate sources, its destination requires a block ID and its failure decoder drops recovery details. Its navigation consumers `305-relation-stage-copy.js` and `429a-relation-merge-commit.js` assume cancellations and can short-circuit a linked-only preview as unchanged. Share the desktop JSON transport, ID prompt, offered-link picker and notice components. Implement transfer-specific outcome handling.

For new writes I would add a narrow `bob task transfer` adapter patterned on `src/native/task_relate.rs` and `src/native/capture/relation_gesture.rs`. This is a proposed interface. Share the staged-write conversion, lock, guard, scoped local commit and recovery machinery. Feed exactly one validated `CaptureKind::Transfer` to `plan_capture_batch_from_items` through `plan_with_pull_in_using`. Factor shared validation out of `capture_language/transfer_destination.rs` so typed inputs and pasted targets both pass the same note-type and selector checks. Keep `capture/transfer.rs::plan_transfer_item` and `plan_explicit_merge` authoritative. Pass only validated values via argument arrays or structured stdin. Keep the new interface additive, with the existing public option alias, help and generated documentation conventions. Document the shortcut in the plugin reference and the shared guarantees in the transfer contract.

Use the legacy `650-plugin-move-commit.js` and `655-plugin-inbox-route.js` for ordinary active-note moves, including counted ones. This preserves ID-less subtrees, blocked-project promotion, reference residence, Today link handling and jump history. An explicitly extended, cross-file source list takes the single Rust transfer path for moves too, with review and capture's move restrictions. Never loop over independent commits. If pursuing a single writer later, require the existing interactive move vectors to pass first.

### Preview, confirm and recover

1. **Identify.** Resolve ordered `{path, block_id}` sources and a typed destination. Never use a basename alone where multiple notes match. Defer missing-ID prompts until a destination requires them. Reuse the approved block-ID flow with raw-line guards. Prompt for sources in order, then an ID-less target task if exposed. Explain that confirmed IDs are independent edits and survive a later cancel. Re-read the source after minting. Ordinary moves need no new ID.
2. **Prepare.** Save and verify relevant open editors. Refuse disagreeing duplicate views or save failures. Reuse `429c-relation-disk-snapshots.js` to read uncached disk bytes. Dry-run the exact request. Include resolved target, per-source outcomes and consequences, abbreviated final block previews, offers, warnings, proposed landing, `planned_paths` and `write_images` with before/after hashes from the actual write plan, following `task_relate.rs:448–490`. Save any additional affected open editors and replan until stable, with a bounded retry and explicit refresh on drift. This includes the daily note, album index, dependents, mirrors and repaired links.
3. **Review.** Use `241b-agent-stops-nav.js` only for sources Bob will actually cancel. Treat a missing reference that makes an apparent reading cancel as a prominent warning. Make any hand-off choice visible before final confirmation. Reuse the successor picker for optional selections, show **None** by default and preview again with stable offer keys. Its Esc means no picks and returns to review. Nothing auto-links or submits. Preserve an explicit supported Ctrl+J jump pin. Keep input and all sources on errors.
4. **Commit what was reviewed.** Return a Bob-issued expected revision bound to the ordered identities, exact target and selector, relevant input versions, affected paths, choices and meaningful consequences. Replan under the maintenance lock and compare before every guarded apply, including retries. Allow the writer to stamp the actual minute, but re-review a day rollover or changed effect. Revalidate the live view and source before handing off. Use offline mode like the existing desktop integration. Hold one apply at a time. Do not hide failure details or retry an unknown result blindly.
5. **Land.** Report a new final `landing` with vault-relative path, 1-based line of the first newly inserted payload and a witness to check against the applied bytes. Carry insertion ranges through final settle. Extend `task_merge/payload.rs:766–905` for note places, which currently return no origins, and use the mapping in `task_merge/plan.rs::forward_insertion_origins` and capture's final block trackers. Distinguish the payload from a new heading, log line or adopted answer. Avoid regex title searches. If validation fails, open the verified container or note with a notice. A navigation failure must never rerun the write.
6. **Park and return.** For a landed source, park before opening the destination using `537-plugin-review-move-park.js` and `650-plugin-move-commit.js:459–506`. Do not use the Links stage's completion settlement. Never auto-advance `]s` or mark a still-live reading answered. Keep `]s` and `[s` neighbor resume through line shifts. Ctrl+O returns to the remapped original task on conversion, the unmodified source on link, or the removal seam on move. Ctrl+I returns to the result. Preserve same-file jumps. A deliberate successor jump wins after all writes. Keep `referenceFollows` copy specific to actual moves. Dismissal, refusal and unchanged outcomes release the lock without consuming a review answer.
7. **Undo or explain.** `429a` saves only source and target preimages. For a multi-file change, follow `429b-relation-move-commit.js::relationMoveBuildUndoRestores` and `654-task-undo-notice.js`. Offer **Undo filing** only with complete matched snapshots for every applied file. Recheck all open buffers and disk bytes before restoring anything. A changed path blocks the whole undo. Document that restoring files cannot restart a stopped agent. Preserve applied and deferred paths, recovery directory and commit status even on errors. For a partial write, identify what landed and where to inspect it. No success toast or second submission. For timeouts verify state first. [Obsidian's Vault guidance](https://docs.obsidian.md/Plugins/Vault) covers individual file updates. The multi-file operation needs Bob's write guards and recovery order.

## How to decide it is ready

- **Parity.** Build a table-driven suite for every address above. Compare preview and committed bytes against the equivalent `>` transfer at a fixed clock, including mixed readings, exact spelling, nondefault labels, re-runs and record index effects. Use `tests/cli/capture/{transfer,transfer_notes,complete_transfer,complete_transfer_notes}.rs` and `tests/cli/task_merge.rs` as baselines. For ordinary moves retain plugin fixtures, including blocked projects, nested overlaps, missing IDs and repaired references.
- **Intent.** Test existing, missing, near, duplicate, reserved, fenced and deeper headings. Cover spaces, quotes, accents, emoji, CRLF, duplicate basenames, stale selections and title collisions. Check dependent refusal, cycles, open children, recurring and project sources, recipe conflicts, answer handling, offers, missing reference and ID prompt cancellation. Assert no transfer writes on refusal.
- **Reliability.** Delay and reorder responses, change source or destination in another pane, edit a dependent between preview and apply, double-press Return, drop the CLI, simulate partial writes, then change only the album index before Undo. Verify no subset restore. Assert all-linked executes once, all-unchanged never writes, and the same-note case is one staged file. Verify park, jumps and lock release after success, refusal, no-op and cancellation.
- **Experience.** In a disposable Obsidian fixture, ask someone to file a task here, create an H2 elsewhere and move a task normally without teaching the syntax. Before Return, have them predict the source's fate. Require zero additional actions for the existing move and zero note-name keystrokes for the same-note case. Check light, dark, narrow, large-text, keyboard-only and pointer layouts. Extend the plugin's `scripts/test-navigation-hotkeys-task-move*.cjs`, `test-navigation-relation-merge.cjs`, `test-navigation-relation-move-commit.cjs` and `test-ledger-tools-task-merge.cjs` coverage.

### Sources and governing decisions

The contracts are `docs/capture.md` under “Moving and merging tasks with `>`”, “Transfer section blocks” and “What rows after > will do”, `docs/task-merge.md` §§1–11, `docs/task-move.md`, `docs/task-relations.md` ML2 and its `task relate` JSON contract, and the plugin's `docs/bob-navigation-hotkeys.md` and `docs/agent-stops.md`.

Governing decisions include `decisions:task-move-never-advances-the-walk`, `decisions:q-and-ctrl-bracket-mirror-esc`, `decisions:task-pickers-toggle-closed-with-cmd-x`, `decisions:successor-jump-parks-the-walk`, `decisions:unblocked-tasks-are-offered`, `decisions:reference-parent-is-projected-eagerly`, `decisions:task-block-anatomy`, `decisions:task-deps-are-depends-on-links`, `decisions:task-reqs-are-met-with-their-task`, `decisions:task-owned-sase-blocks`, `decisions:questions-file-before-done`, `decisions:project-cancel-takes-its-work`, `decisions:drawers-keep-their-names`, `decisions:notebook-routes-write-notes`, `decisions:record-section-bullets-select-record-h2s` and `decisions:prose-notes-are-owned-prose`.

## Recommended solution

Ship **one destination picker with a visible “Section here” action and a leading `#` shortcut**. Keep Enter on an ordinary home exactly as fast as today. For a new destination, let Bob show the resulting bullet, requirement or link and the source's fate before a deliberate confirmation. Use the existing capture transfer planner behind a guarded desktop adapter, then focus the actual inserted line and park review. Prove the same-file and cross-file H2 cases first, especially when creating a heading, then release the full destination matrix only after mixed batches, stale previews and whole-operation Undo pass.
