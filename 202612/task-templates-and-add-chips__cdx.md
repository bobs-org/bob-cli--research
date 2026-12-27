# Task templates and Add chips

**Design research for bob-cli-18s · cdx · 27 December 2026**

**Build this.** The useful unit is a named way to create one or more ordinary tasks. The chip is a shortcut to it. In the morning review, Bryan should be able to ask for the week first, see exactly which drafts are missing, and request them in the right order with one confirmation. A second use for that week should take him to the work already underway. A walk, in contrast, should be easy to add twice.

[Try the offline interaction demo](task-templates-and-add-chips__cdx.html) in a browser. Focus starts on **Week draft**. Press Ctrl+Enter, then Enter. Try the week again, simulate the day agent finishing, and add two walks. Reset and disable the private route to see a refusal. **Capture** demonstrates the second entry point. The demo uses fictional state, including an available private route. It has no connection to Bob, SASE or the vault.

## What changes in the brief

| Decision | Reason |
|---|---|
| Call the definition a **task template**, the inline control an **Add chip**, and today's `%t` feature a **bulk template** in the UI. | “Add” sits comfortably beside Copy and Run. A template can make one task or a set. “Saved task” suggests an existing checkbox, “recipe” already means several things here, and “routine” implies tracking. |
| Preserve `%t` and its shelf. Share discovery, keep identities separate. | `%t` applies one pattern to rows of input. The requested action applies one configured definition to a single occasion, often with zero input and several different outputs. |
| Scope Ctrl+Enter to the actual chip. One gesture for a simple local add. One extra Return to request agents or accept consequential changes. | Ctrl+Enter already completes the recurring reminder and can advance the review. A note must never be able to turn an ordinary close into a hidden agent request. |
| Let one invocation target one existing task home. | Support “here” and configured destinations. Independent homes for each output, arbitrary file paths, insertion at the caret and implicit inbox fallback add risk without helping the pilot. Bob can still update Today and managed links. |
| Ask for one-off work from a recurring reminder. Omit an empty SASE block. | Recurring rows cannot dispatch. A tag alone can request direct work. Empty recipe text is an error in ordinary capture. |
| Migrate the day and week **conditionally**. Preserve human review, interactive copies and scheduled recurrence. | Creating the right checkboxes is only half of this pilot. An agent must have a valid destination, authority to draft, and a way to finish on the correct subject. |
| Keep routine tracking separate. | The linked `linked-forever-tasks.md` explicitly asks for counts, alert badges and daily/period reporting. Quick creation covers its on-demand portion only. An added walk is no evidence that anyone walked. |

## Start with the morning

The supplied `image-1.png` highlights **summary prompt** at the very end of an already long line, next to recurring and date marks. The screenshot also shows the week, a terminal copy, purple command chips and a review footer. An extra row of badges on each task would make the checklist harder to scan. Replace the clause telling Bryan to launch an agent with a short verb and object. Keep the completion condition visible.

```text
□  PERIODS  Summarize yesterday   [＋ Day summary │ Agent]
            Done when the agent runs or the summary already exists.

□  PERIODS  Start last week’s review   [＋ Week draft │ 2 agents]
            The week needs Sunday’s summary first.
```

On Monday 28 December, opening **Week draft** before anything has run shows this card.

```text
Day, then week                              gtd_daily
Private review project · athena · @xlarge

  1   Summarize 27 Dec 2026                 Ready
  2   Draft 2026-W52                        After 1 lands

Both requests appear in Today. Checklist stays open.

                   Esc Cancel   [Add 2 tasks & request agents ↵]
```

On success, keep focus on the source row, show **Added 2 · week waits for day** with **Open** links, and leave both reminders open. “Requested” is truthful even if the owning machine is asleep. The existing row says done once running or already drafted/edited. Bryan can then close it normally. Avoid a green check that looks like the parent was completed. For a subject already requested, the plus becomes a document glyph and the caption says **Added** or **Waiting**. A repeat opens the existing result. A missing or stale status never authorizes a new request.

### What the two surfaces should feel like

- **Obsidian desktop.** Write `` `add:week-review` `` or choose **Add task** in the existing Mod+Shift+Y chip editor. The editor searches definitions and shows the real label, count, destination and agent consequence. Save a stable key only. Alt+click edits, Shift+click previews, click activates. A separate **Bob · Add from template…** palette command opens the same picker anywhere, with assignable commands for pinned keys. A frequent ordinary task can be one assigned chord.
- **Keyboard targeting.** Ctrl+Enter activates only a single caret within the source span or the explicitly focused widget. In Vim, include the opening through the last closing backtick, exclude the position after it. A selection, multiple carets or an ambiguous hit over a chip stops with guidance. On a task title outside the chip, even with one chip, Ctrl+Enter keeps its normal close behavior. No “only chip in task” inference. Offer a bindable **Focus Add chip** action for a walk landing, using the sole chip on that row or a chooser. Paint the ring and `⌃↵ Add` hint only when the same resolver owns the gesture. The footer should then suppress its competing “done” hint. After returning, place the caret on the task text outside the chip when safely re-anchored. Ignore held keys until keyup and guard against an immediate second press closing the row.
- **Mac Capture.** Keep Control-T on today's shelf. Show a **Task templates** tab with a visible Tab hint and pinned shortcuts. Control-T, Option-2, Return selects and confirms a pinned week with three keystrokes after opening the panel. Tab, then a digit or search, works without Option. Option shortcuts are shelf-only, fixed by config and layout-aware. Never remap existing plain shelf digits or letters by recency. In the new tab a digit selects, Return confirms the fully resolved preview, and Esc backs out. From a nonempty editor, hold the original draft, selection, undo history, checkout and stash untouched behind the card. Restore them on cancel, failure or success. Hide on success only for an initially empty editor. Keep Control-Return's Open behavior in the normal panel. No editor text is silently appended to an agent request.
- **Consistent consent.** The only direct chip writes are validated, single, non-agent, unscheduled tasks in the source home with no other effects. For batches, remote homes, agent/recipe effects or unexpected changes show the compact preview and require a fresh Return. Keep the ordinary TODO digest confirmation and route questions. Esc, Ctrl+[ and q outside text fields cancel. If a picker needs time to resolve, show the selected label immediately, disable commit until current, and never let an early key repeat authorize a changed preview.

### Visual language

Use the existing two-part Bob chip geometry. A solid deep jade well with a plus and a softly tinted text face distinguishes creation from blue Copy and accent Run. A quiet hairline separates the **Agent** or **2 agents** suffix. For multiple manual tasks show **×3**. An unloaded dynamic definition says **Agents…** until Bob knows the count. Drop redundant verbs and destination clutter in the line. On focus show the actual destination, planned titles and wait reason as soon as verified. Never allow user-authored display text to disguise an agent action.

Start at `.92em`, medium weight, inherited baseline, the existing 10% tint and a 24px well where the line permits. Keep glyph plus first word together. Use theme variables with separate dark ink, a visible focus outline, text alongside color and no layout shift while pending. Respect reduced motion. In Reading view use a real button with an accessible name, Space/Enter and polite feedback. Preserve editor text entry in Live Preview. Test wrapping, narrow panes, zoom, high contrast and the pink Blocked section shown in the screenshot. See the [WAI button pattern](https://www.w3.org/WAI/ARIA/apg/patterns/button/) and [target size guidance, including inline controls](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html).

## What already works

I read the original task, its screenshot and linked snapshot. A read-only Dataview query returned 32 rows for `gtd_daily.md`, including repeated occurrences. I counted prompts by purpose. The parent chain is `gtd_daily → gtd → root`. I inspected the source and config revisions below, then probed the installed `bob 0.10.0+304.g32af21d`, grammar 64. The installed build differs from the checkout. No vault content was changed.

**The deciding experiment.** A temporary, isolated fixture contained a `work` area, a FIX slot in an open day, and an existing `^old`. I used only parser and dry-run operations. This ordinary two-item capture already expresses the essential relationship.

```text
@work^day-x Draft day %o:agent

@work^week-x Draft week ~-|"starts after" %o:agent
```

| Probe | Observed result | Design consequence |
|---|---|---|
| Both wait and successor settings include `starts after` | Two fresh Next tasks, both linked under FIX. The second relation reports `agent_wait.state=waiting`, `reason=agent_requested`, locator `work.md#^day-x`. | Show Today and the agent wait separately. Use the existing outgoing relation from week to day. |
| Same pair with only the successor setting | Dry run still succeeds and links both. No `agent_wait` verdict. | Verify the configured hold and actual staged verdict before arming. A successful dry run alone cannot prove sequencing. |
| Pair without IDs vs day alone without ID | The relation minted both IDs for the pair. The single preview returned `ok` with `agent_handoff.needs` missing `block_id`. | Reserve IDs explicitly, check needs and never rely on a relation to make an agent task valid. |
| Second ID changed to `old` | Item 2 failed with a duplicate block ID. | Never bake a permanent task ID into a repeatable template. |
| Bare `%sase:` vs a model-only tail on both rows | Empty tail refused with `incomplete_sase_block`. `%sase: %m:@xlarge` previewed successfully and retained the wait. | Use no block for defaults. A nonempty recipe belongs in the trusted definition when needed. |
| `::` and `::walk`, `%t:walk`, `Walk %t` | First two need `task_link`. Third reports `unknown_directive`. Last needs `template_row`. | A named selector need not change capture text syntax at all. |

These are preview observations. I did not run a live write, dispatch or period review. Repository tests in `tests/cli/capture/{agent_links,agent_waits,draft_refs,agent_needs,sase_blocks}.rs` cover the relevant component behavior. I exercised cancellation, repeat use, sequential and paired requests, held-day release, the disabled route, theme switching and the shelf controls in headless Chromium, including a 386 px view. The demo uses a focused widget in place of an editor caret and groups separate walks for display. Its right pane explains the state changes and belongs only in the demo.

### Why separate the definitions

`%t` expands the first item over later values, including several values per line for `{0}`. The local shelf saves the block, discards the inputs, keys it by content, touches entries on use, and trims them to a capacity of 0–36. Mac checkout may replace a definition when an edited draft succeeds. That is useful history. A chip stored in a recurring note must survive edits, reordering, eviction, a cleared shelf and use on another machine. Preserve `capture-templates list/show/save/delete/clear`, `--template-origin`, `-E` and the shelf file unchanged. Never auto-promote a recent capture to a runnable definition.

[Obsidian Templates](https://obsidian.md/help/plugins/templates) sets the expectation of inserting text at the cursor. “Add” signals that Bob files real tasks instead. [Todoist’s example of applying one or many tasks to an existing project](https://www.todoist.com/help/todoist/product-updates/whats-new-january-december-2024-cueCuXy76) supports a single noun for both sizes. [Things’ guidance on irregular repetition](https://culturedcode.com/things/support/articles/2693493/) explains the value of separate, on-demand copies. Ordinary snippet expansion remains excellent for editable prose. Duplicating a live task risks stale IDs, logs, ownership and completion metadata. A Run chip sequence can stop halfway, and Command Mode expressly excludes free-text capture.

## A small contract Bob can own

**Proposed configuration**, separate from `copy.templates` and `agent_card.recipes`. Store it in Bob’s existing selected config, distributed through the same dotfiles workflow. Use an ordered list for discoverability and explicit, stable keys and shortcut slots. A missing definition stays unavailable on that device.

```yaml
capture:
  task_templates:
    - id: walk
      label: Add walk
      slot: 3
      home: gtd_daily
      tasks:
        - text: Take a walk
    - id: handoff
      label: Prepare handoff
      home: here
      tasks:
        - id: draft
          text: Write handoff
          requirements: [List open questions]
        - text: Check handoff
          depends_on: [draft]
    - id: day-summary
      label: Day summary
      slot: 1
      home: gtd_daily
      review: yesterday
    - id: week-review
      label: Week draft
      slot: 2
      home: gtd_daily
      review: last-week
```

The two `review` entries illustrate a **built-in Bob preset** for the pilot. They use the same task planner after resolving subjects. They require the private review integration described below. The preset resolves just the two period subjects needed here. For ordinary definitions, start with literal text, simple notes/requirements, permitted tags, optional nonempty SASE payload, local `depends_on` or `starts_after` references and an explicit `agent: true` per task to request work. Accept exactly one of `tasks` and `review`. Task-local IDs die after expansion. Reject duplicate keys, slots or local IDs, missing references, self-edges and cycles. Enforce bounded sizes, plain single-line titles and closed fields. Return diagnostics on the affected definition and keep ordinary captures usable. Never guess on a duplicate key or reuse a deleted key for different work.

Why typed data? A saved free-text draft is appealing for expert authoring, but this interpreter can also close tasks, run sessions, edit other tasks, queue URLs and read the clipboard. A chip promises **add**. Limit the possible writes by construction. Lower the typed data to existing new-task intents, or emit a canonical draft and assert strict parse and semantic round-trip before planning. Reject new modes, unintended task tags, injected Markdown structure, destructive relation labels and extra operations. Recipe bytes stay opaque to Bob. No shell, interpolation, arbitrary template nesting, duplicated vault checkboxes, automatic schedule or editable action text inside notes. Later a **Save as task template** helper can export sanitized config from a draft, stripping IDs, logs and claims and asking explicitly about any agent effects.

### API and transaction

1. **Discover.** Add a read-only sibling under the existing template group, e.g. `bob capture-templates tasks -f json`. Return a version, capabilities, config revision, IDs, labels, slots, home policy, count or range, agent effects and per-entry diagnostics. Keep raw recipes out of the catalog. Cache this on panel show/config change. Query the vault for a selected preview, never per visible chip or typed letter.
2. **Resolve.** A proposed `bob capture --task-template KEY` (`-K`) invocation, exclusive with free text and competing capture flags, uses the same dry-run and JSON paths. Add private client arguments for source context, chosen home, expected revision/preview and invocation ID. A chip supplies only a key. For `here`, use the proven originating note, even in an embed. A Mac panel without a source asks once using Bob’s existing route picker. Fixed homes resolve strictly as configured. Reject missing, ambiguous, closed or unsuitable homes. No arbitrary note creation, taskless root, period notes, projected files or inbox for agents.
3. **Plan.** Resolve one clock and one destination snapshot. Allocate fresh IDs with Bob’s block-ID reservations, checking the live home, staged siblings and archive as appropriate. Map local references to these actual IDs. Reuse draft-local `~-` or `~^id` with `|"starts after"`, and `&` for real blocking. Neither may silently bind a missing local name to disk. Preserve row order and let the normal writer place tasks, requirements, recipe, mirrors and day links. Compare the settled result with the promised task count, roles, tag/recipe changes and wait states. Refuse the whole batch if they disagree.
4. **Preview and commit.** Return ordinary `captures[]`, `agent_handoff`, `agent_todo` and `relation_updates[]` plus an additive template result with resolved subjects, existing outcomes, targets, consequential effects and a revision bound to the preview. One dry run when needed, then one real capture. Re-resolve on commit and compare the key, config, source, normalized effects, IDs, owner, wait policy, destination and subject preconditions. Exclude volatile display timestamps. Reject drift with a fresh preview. Keep the signed-agent refusal, existing home/name and TODO gates. Never “fix” a refusal by omitting a requested tag or wait.
5. **Recover.** Reuse the single staged `CaptureBatchPlanner` and guarded `commit_capture_batch`. Its preimage checks and rollback are valuable. They do not provide crash-proof, cross-device exactly-once execution. Serialize competing submissions locally. Hold the activation until settled, coalesce click/key repeats and reuse one invocation ID on transport retry. Bind a local receipt to the resolved IDs and recheck after a lost reply. If a commit is uncertain or partial, offer **Inspect created tasks** and withhold automatic retries. A subsequent intentional activation gets a new ID for a walk. Never advertise generic Undo that could erase edited work or race a claimed agent.

### Client boundaries

- In `bob-chips` extend the grammar, author card, Live Preview and Reading renderers. Copy the source verification and protected-folder policy from command chips. With unknown provenance, a stale source span, protected content, mobile, missing capabilities, or no writer, show a disabled reason. Author labels and note text cannot pick argv or bypass confirmation. Unknown keys retain readable source. A template-dependent failure consumes a recognized activation. When the renderer is disabled, the token is inert source. A narrow syntactic guard in the cycler can still prevent closing a row under a recognizable but unavailable Add token.
- Route both Ctrl+Enter entry points through one synchronous claim before the normal close/walk branch in `task-status-cycler/src/{140-plugin-vim,160-plugin-completion}.js`. Keep bank, gap, requirement, picker and modal owners intact. Use the same resolver for eligibility, hint and execution. The command check path performs no work. An async error never replays the original toggle. Keep `gy` and Meta+Enter unchanged. Save dirty editors, re-read source immediately before work and refresh by identity after grouping moves the row. Never replace an unsaved buffer. Use the Command Mode writer queue via a narrow typed adapter with save/invalidations. Keep arbitrary capture and template protocol commands excluded from note-authored Run text.
- In Bob Mac Capture, extend `SavedTemplateShelf.swift` and the typed `CaptureCore` models, sharing presentation and the existing process client. A separate state for a selected task template prevents accidental checkout, Command-S replacement, Backspace deletion, Clear Templates or stashing of a request. Do not parse capture text, load YAML, compute dates or write notes in Swift. Older clients keep their old list. Older binaries disable only the new controls. Check for both listing and writer support.

## A safe migration for gtd_daily

**The main risk is an apparently successful launch that cannot produce the draft.** The checked-in Bob config has `starts after` in both `successor_labels` and `agent_wait_labels`, and `athena` as default writer. The SASE config selects `@xlarge` by default. Its explicit route map has no `gtd_daily` entry. The three notes in that parent chain exposed no `sase_project` or `project_name_aliases` in my query. The read-only preview on screenshot line 22 returned `route: null`, owner `athena`, local refusal `wrong_machine` and arming refusal `recurring`. The route for a new one-off task remains unverified.

Two conditions must hold before a live request replaces a prompt.

1. **A verified private destination.** Separate the Bob task home from the SASE project. Choose an enabled private project explicitly, ideally via a scoped recipe override for these requests, and verify output visibility, writer machine, effective model, inherited instructions and route via sase-bob. The machine overlays can allow public stores. Personal review context should stay private. A blanket mapping for all of GTD is too broad. The existing `sase bob preview` requires a saved task locator. Add a read-only proposed-task check using the same resolver and exposure policy in the bridge, or keep the pilot unarmed until an equivalent narrow, prevalidated integration exists. The dispatch owner still rechecks. Keep SASE imports and macro interpretation out of Rust. This project check must not run on keystrokes.
2. **A worker allowed to finish.** Ordinary dispatched workers are told never to edit the vault. A copied prompt worked in a different context. The period workflow requires a guarded write, and the period docs also specify a note-only commit for a period, unlike a day. Establish an explicit, trusted period contract in sase-bob, analogous in scope to the question-answer exception. Permit only the pinned subject’s brief and guarded draft through Bob, with the correct host and commit/queue authority. Keep note content quoted, never force a redraft, never grant arbitrary vault access. Have the bridge verify the resulting subject and stored draft before a done return. If this authority cannot be established, retain the copy control. A larger model or extra prose in a task cannot supply it.

### One subject, one request

Resolve once using Bob’s date and ISO calendar. Persist the **absolute** subject and required result in the one-off task. A worker delayed until Tuesday should still draft Sunday. A weekly request needs the Sunday ending that week even when invoked late. Use distinct, deterministic subject identifiers such as `^review-day-20261227` and `^review-week-2026-w52` for this preset. Share them between day, week and recovery entry points. Guard the live home and archive. Validate the identity and expected subject of a match, including move/rename history when available. On an unrelated collision, duplicate, unknown/moved task or conflicting sync, stop and show candidates. Do not suffix a review ID and launch another. Re-read actual output state before acting on the presence or absence of a task. A single designated creation host or centrally coordinated reservation is needed for a hard multi-device guarantee. Start the pilot on one authoring machine.

| At activation | Outcome |
|---|---|
| Subject already has the intended summary or Review, including human edits | Offer **Open draft**. Never infer permission to regenerate from the absence of a task. A reflection by itself need not disallow a first draft. Handle partial period content explicitly. |
| Day missing, no request, day chip | Create one dated request. If a request already exists, show that task. |
| Missing week and missing Sunday, neither requested | Preview both. Create day and week together, with the outgoing week → day `starts after` link and its mirror. |
| Day already requested and valid, week missing | Create only the week with the exact resolved existing day locator. Show its current wait. If the day is verified complete and the summary is present, create the week alone. |
| Existing weekly request, failed/declined day, canceled prerequisite, or an apparently done day with no summary | Surface existing work and a repair or redo path. Never create a second pair or bypass missing input. Verify Sunday’s output in the worker too. |
| Missing note, changed date, invalid label policy, wrong subject, stale config or unknown route | Write nothing from the stale plan. Explain the issue and offer re-preview or the original copy route. |

`starts after` holds the **agent** before pickup. It does not make the task Blocked. A successful agent in Review or a checked-off day can release the wait. That is why the week worker must still check the summary. A partial result does not count. Use `Depends On` when Bryan must personally review the prerequisite first. Keep the summary and week model preference through the configured default or an intentional `%m:@xlarge` recipe. For a direct request with no override omit the block. An explicitly addressed machine-only fence is a distinct valid case. There is no need for an empty anonymous fence.

### Replace by intent

| Current copy purpose from the live area | Disposition after verification |
|---|---|
| PRE **Summarize yesterday** | First pilot. Add the day chip beside the old copy for one cycle, then remove redundant launch prose and the old copy once verified. |
| PRE **Start last week’s review draft** | Second pilot. Use the day-aware week chip. Preserve the recurring rule and the user's independent completion gesture. |
| POST **Weekly review** emergency prompt | Keep while validating. Later reuse the exact same week resolver with the existing result first. Preserve the instructions to correct, reflect and set intentions. |
| Quarter and year PRE prompts and review fallbacks | Keep initially. The quarter may share work with the week, and the year explicitly depends on the Q4 review. Verify those human decisions before generalizing. |
| Terminal acknowledgment and existing command chips | Leave alone. They support interactive terminal work or an already distinct Run action. |

Change only matched live reminders in a future, separately authorized migration. Dry-run the exact before/after and preserve tags, dates, recurrence and prose outside the clause. Keep the chip on the description line so the normal recurring spawn carries it. Test the next occurrence. Prevent accidental activation from completed history and archives. A rollback restores the original prompt clauses and disables new actions, without deleting created tasks or removing a wait rule while tags are outstanding.

## Delivery and evidence

**First prove ordinary creation.** Ship the catalog and strict planner against fixtures, then the picker and inline chip on desktop and the Mac shelf integration. Test a walk twice, a two-task manual handoff once, an invalid second task, simultaneous duplicate activations, a lost response, a stale unsaved editor and a renamed home. Verify no unexpected writes or partial agent requests. Exercise plain `%t`, zero-capacity and corrupt shelves, old clients, plain `:` search, disabled plugins, stale embeds, blocked rows, Vim and command dispatch, last PRE and the next occurrence. Run shared JSON vectors through Rust, Swift and plugin tests. An old-client combination must leave the reminder usable.

**Then prove the review path.** Use a disposable private fixture through capture, agent requests and bridge qualification. Verify precisely one day is dispatchable, one week waits with no bead, both can appear in Today, a partial day holds, an accepted draft releases the week, and a second activation from either surface adds zero. Repeat across midnight, ISO W53 and the year boundary, with edited content, a missing Sunday, owner unavailable and mismatched machine config. A single missing wait verdict or an inability to save the period safely blocks migration. Verify review completion does not silently advance the checklist. Have Bryan compare the pilot against actual copy-and-launch for a Monday cycle before retiring either fallback.

Keep local filtering within the Mac p95 **16 ms** lane, first picker within **100 ms**, ordinary settled preview within **150 ms** and first post-commit parse within **25 ms**. Measure before and after on Mac, separate slow dispatch checks from that typing path and respect the 20% regression gate. Use the project check runner, plugin source build and validation, and the Mac repository's pre-landing and landed CI checks for any Swift changes. This research did not measure native app latency.

### Where to verify the findings

Paths refer to the source revisions inspected. Decision IDs are Bob’s governed memory references.

| Source | Evidence |
|---|---|
| bob-cli `21e50e82` | `docs/capture.md` at lines 1067, 1672–1848 and 4752–4820. `capture_templates/{command,store}.rs`, `capture_language/{template,sase_block}.rs`, `capture/{batch,commit,mod,agent_needs,agent_waits}.rs`, `capture_block_ids.rs` and `catalog/table.rs` under `src/native`. `docs/task-relations.md` section 24 on agent waits. `docs/recurring-tasks.md` for reminder carryover. `docs/periods.md` and `src/native/periods/{calendar,draft}.rs` on ISO subjects and protected writes. `docs/develop/capture-performance.md` for budgets. |
| bob-plugins `327dfce3` | `docs/{bob-chips,bob-command-mode,task-card,bob-navigation-hotkeys}.md`. `plugins/bob-chips/src/067-command-policy.js`, `075-command-activate.js` and `077-command-keymap.js`, plus the two cycler handlers above. |
| bob-mac-capture `8ca55d24` | `docs/{saved-templates,keyboard,protocol}.md`. `Sources/BobMacCapture/SavedTemplateShelf.swift` and `Sources/CaptureCore/CaptureSavedTemplates.swift`. |
| sase-bob `76a92e72` | `docs/commands.md` under Route and Preview, `docs/dispatch.md` under Waiting, Draft and Question beads. `src/bob_sase/scan.py`, `models.py::_recipe_block`, `task_types.py` and `draft.py`. |
| chezmoi `09505b42` | `home/dot_config/bob/config.yml` and `home/dot_config/sase/sase*.yml` for wait labels, owner, model, routes and exposure settings. Checked-in defaults are not proof of each owner’s live configuration. |

Governing decisions for the implementation team include `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:capture-sigils-say-where-what-how`, `decisions:same-capture-dependencies`, `decisions:agents-wait-on-their-tag`, `decisions:agent-tasks-land-in-today`, `decisions:machine-owns-agent-request`, `decisions:task-owned-sase-blocks`, `decisions:task-card-agent-stage`, `decisions:task-todos-ask-but-never-block`, `decisions:bob-owns-recurring-occurrence-spawn`, `decisions:ctrl-enter-leaves-pre` and `decisions:q-and-ctrl-bracket-mirror-esc`.

## Recommended solution

Build **task templates** and **Add chips** on the existing capture transaction. Keep `%t` for bulk input. Make a walk a one-gesture repeatable add. Make the week a preview of exactly the missing requests, tied to the correct Sunday, with one explicit confirmation and a way back to existing work. Prove private dispatch and guarded draft delivery before retiring the day and week copy prompts. Keep routine tracking and the higher-period review decisions separate.
