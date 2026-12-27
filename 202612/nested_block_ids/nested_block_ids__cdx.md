# Keep the link when a bullet becomes a task

Independent design research for **bob-cli-18w** · cdx · 27 December 2026

**Build this using one ordinary Obsidian block ID per named line.** I want to copy a link to one requirement, make it a task a week later, then put it back under the original task. Someone who pasted that link into a design note should land on the same piece of work throughout. A stable, readable `^empty-input` already gets us most of the way there. The missing pieces are a consistent naming gesture, precise selection, duplicate prevention, link repair in every client and a real inverse to promotion.

## What I would change in the brief

1. **Make “local” describe ownership and selection.** Search for the child within one task. Allocate its actual ID across the containing Markdown file. This deliberately gives up two identical stored `^test` IDs under different tasks in the same file. The same spelling in two different files is fine. Two identical `[[db#^test]]` links have no room to say which parent was meant.
2. **Keep the literal ID whenever possible.** For new conversions, a collision stops the write and offers a specific alternative. Only an accepted rename can change an existing ID. Cross-file moves can also change the path in a link. Promise preservation of the *target* for supported links inside Bob's reach. There is no way to rewrite a URL in an email already sent.
3. **Make demotion an explicit move.** Ordinary Merge must keep the cancelled source and all the historical links pointing at it. Reusing that source's ID on its copy would violate the existing contract. Give eligible tasks a separate “Make a requirement” or “Make a note” action that moves the original.
4. **Keep IDs optional.** Name on demand. Leave the existing vault alone. Preserve the difference between citing a line and putting a task on today's ledger.

## Evidence from Bob and Obsidian

I inspected bob-cli `d03fa4029` and bob-plugins `327dfce31`. I used the installed `bob 0.10.0+307.g21e50e8` for dry runs against disposable synthetic notes with isolated configuration. The split, requirement, note-scan and archive sources match the inspected checkout. Plugin observations below use the plugin’s JavaScript functions through `scripts/navigation-hotkeys-harness.cjs` with Obsidian stubbed. I did not exercise the desktop or mobile renderer.

### Parent and child can already coexist

[Obsidian's internal links documentation](https://obsidian.md/help/links) distinguishes an individual list item, which can take a trailing ID, from an entire structured block, which uses a separate line. [Its list examples](https://obsidian.md/help/syntax) show nested checkboxes. [Block embeds](https://obsidian.md/help/embeds) use the same target. A [nested-list example in the Obsidian forum](https://forum.obsidian.md/t/link-to-a-sentence-in-nested-block-or-a-nested-block/103898) illustrates why correct indentation matters. These support using a native anchor on each list head. The exact extent shown by an embed still needs a real-client check.

```markdown
- [ ] #task Ship import ^ship
    - [ ] Validate rows ^qa
        - [ ] Accept an empty file ^empty-input
            - Example from support ^sample
    - **Notes**
        - Design ^design
            - Palette ^palette
```

* `src/native/note_tasks.rs:165–181,287–351` indexes each live line. Only a parsed task gets a task identity. A different child ID leaves `ship` alone. A repeated ID produces `Duplicate`. `task_reqs.rs:405–414,475–507` already separates the anchor from the text and from the close card's key. `req_instants.rs` puts a witnessed birth minute before the anchor.
* In this shape, `bob task split -d -f json db:ship` lists Validate rows, Accept an empty file and Design. Selecting the second reuses `empty-input`, leaves a `[>]` link and carries the child. Selecting Design reuses `design`. Matching Palette fails with `split_match_missing`. The cursor on a deeper note selects the enclosing candidate, which can be a whole requirement. This distinction is intentional in sections 1 and 2 of `docs/task-split.md` and fixtures SP2 and SP32–50.
* The plugin's Copy card resolved the task as `ship` and the selected bullet independently as `qa` or `sample`. A bare requirement returned `none` for the bullet. Its bare child note returned `no-id` with naming enabled. See `docs/copy-card.md`, Navigation Hotkeys `101e-copy-card-bullet.js:126–255` and `641-plugin-copy-card.js:300–338`. Block ID Prompt already supports adding to one list head with children (`133-plugin-block-id-naming-api.js`). `Ctrl+6` operates on the line, or a link under the caret.
* A read-only native `bob query` sample found 1,766 checkbox rows tagged `#task`, 1,402 with an ID. Among their immediate children excluding further `#task` rows, 0 of 67 checkboxes and 3 of 1,791 other rows had IDs. All three had a differently named parent. One level deeper, through non-task children, 0 of 2,889 rows had IDs. This measures list syntax, including managed content, without inferring demand. Dataview has a simpler parser than Bob's anatomy classifier and accepts underscores too. Use these counts only to size migration risk.

<details>
<summary>Reproduce the aggregate sample without exposing any note text</summary>

Run this DQL through `bob query --format markdown --query-file -`. For grandchildren, replace the child flatten with `FLATTEN t.children AS p`, `WHERE !contains(p.tags, "#task")`, then `FLATTEN p.children AS c`. The owner counts come from grouping by a constant immediately after filtering `t` and counting rows and non-null `t.blockId` values.

```text
TABLE WITHOUT ID Role, length(rows) AS Children,
  length(filter(rows, (r) => r.c.blockId != null)) AS Anchored,
  length(filter(rows, (r) => r.c.blockId != null AND r.t.blockId != null AND r.c.blockId != r.t.blockId)) AS DistinctPair
FROM -"done" AND -"_conflicts" AND -"_generated"
WHERE length(file.tasks) > 0
FLATTEN file.tasks AS t
WHERE contains(t.tags, "#task")
FLATTEN t.children AS c
WHERE !contains(c.tags, "#task")
GROUP BY choice(contains(file.tasks.line, c.line), "checkbox", "other") AS Role
```

</details>

### Failure cases to fix before advertising support

| Probe | Observed outcome | Implication |
| --- | --- | --- |
| Capture `New @db^ship` with child `- [ ] Req ^qa` and grandchild `- Detail ^tip` | Preview preserves all three. Replacing `^qa` with `@qa` raises a second-route error. A child `^qa` alone also leaves an unnamed parent unnamed. | Keep the native spelling. `@` already routes. |
| Put `^ship` on the requirement too, use an existing different row's ID, or repeat `^qa` on siblings | Capture dry runs accepted each duplicate. A subsequent task lookup can become ambiguous. | Validate all anchors after expanding and staging the draft. |
| Give two sibling requirements `^qa` and split one | CLI returned success. Its reported task line was the remaining sibling. | Check the source before extracting. Never pick the first match. |
| Put a fenced `- Example ^qa` above a real `^qa` requirement and split it | CLI reported line 2 inside the fence as the new task and cursor. | Locate on the final Markdown index and check the role. |
| Split two daily requirements, `Validate` then `Duplicate ^validate`, into an empty inbox | Both planned tasks got `validate` and both stubs linked there. | Reserve every incoming explicit ID before the first mint. |
| Carry into a file already containing the head ID, or only its descendant ID | Both CLI previews accepted the collision. With a resident `^qa` the JS plan produced two `^qa` task lines and landed on the resident. | Check the entire moved branch against the destination. |

The assignments in `src/native/task_split/plan.rs:275–346` and Navigation Hotkeys `257-task-split-apply.js:472–518` take a supplied anchor unconditionally. Rust `locate_line` at 1736 and JS `taskSplitLocateLine` at 370 search raw lines. These results are from plans, before persistence. They identify unsafe plans without assuming every front end would finish the write.

### A release test for links across notes

```text
2026/20261227.md
- [ ] #task Ship ^ship
    - [ ] Validate ^qa
        - Example [[#^ship]] ^example

mac_inbox.md
## Tasks

watcher.md
See [[2026/20261227#^qa|why]] and [[2026/20261227#^example]].
```

On `bob task split -o -d -f json 2026/20261227:ship -n 1` I saw **two** planned repairs in `watcher.md` and **one** in `mac_inbox.md`. The plugin's `planSplitBullets` on this shape returned only the daily note and inbox. The extracted note literally read `Example [[#^ship]] ^example`. That link now looks for Ship in the inbox. If the inbox already has a different Ship, a successful click is worse than a broken link.

The required result is `[[mac_inbox#^qa|why]]` and `[[mac_inbox#^example]]` in the watcher, `[[2026/20261227#^ship]]` inside the moved note and a daily stub targeting `mac_inbox#^qa`. Rust has much of the repair path at `task_split/plan.rs:470–674` and `task_split/tests.rs:325–392`. JS `257-task-split-apply.js:618–685` stages the two notes, and `656-task-split-persist.js` guards writes. Guarding a partial set of edits cannot fix references missing from the plan.

## The design I would use

### One address, two scopes

A line may have one final space-delimited `^id`, with ASCII letters, digits and hyphens, preserving case. Prefer short lowercase words for suggestions. Keep a requirement's optional `[created_at:: …]` immediately before the ID and a note's existing lead intact. Adding, renaming or copying a child ID changes no dates, lane, active work, task status or title. No parent ID is required to name a child. Retain Split’s existing exception for a generated mention, which may name an owner during promotion.

The canonical address is the resolved note path plus the stored ID. The current owner is the nearest structural `#task`, including a nested task. The task-local operation “find this child” requires a unique match in the file **and** membership under that owner. If a child moved to a new owner, an old scoped edit refuses. A normal link keeps working. This separation lets an owner change its title, ID or indentation without forcing a rename of every child.

| Alternative | What it buys | Why I would pass |
| --- | --- | --- |
| `@foo` | Easy to type and repeat per task | Already a route in Capture. Obsidian cannot follow it. Existing prose and handles acquire meaning. |
| `^^foo` or `^parent/foo` | Looks related to a block link | Outside the native ID alphabet. `^^` also has a meaning in Obsidian block search. Every copy, preview and repair would need Bob. |
| `[local:: foo]` plus a stored anchor | Genuine repeated local names and a separate public address | Two pieces of metadata to reconcile through edits, moves, copies and promotion. A good fallback only if repeated authored short names become essential. |
| Always `^ship--foo` | Native and apparently scoped | Length, unnamed owners, arbitrary existing dashes, stale prefixes on moves. Use an owner word as a suggestion on collision, with no special parsing. |
| A durable UUID registry or redirect note | Could route external permalinks through Bob | A new service or metadata store, sync conflicts and stale destinations. A stub also changes what an embed shows. Revisit only for an explicit external permalink requirement. |

### Give the Copy card the smallest possible change

Use the existing `Cmd+Y` (`Ctrl+Y` on Linux) card. On a requirement, leave `I` and `K` attached to the owner. `B` always means the current list item. Make the divider and row label specific, with the owner's title above it. Here is the relevant slice of the card with focus on the child row.

```text
TASK          Ship import
  I   Block ID                      ship
  K   Task link                     [[db#^ship]]

◇ REQUIREMENT    Validate rows › Accept an empty file
  B   Requirement link              [[db#^empty-input]]
```

For a bare requirement, show `[[db#^…]]` and “Name first”. `B` opens the existing prompt with a selected suggestion built from the child's own words. Return saves and copies. Escape before saving changes neither the note nor the clipboard. A failed clipboard write after saving says “Named ^empty-input · copy failed · B to retry”. `Ctrl+6` still names or renames without copying. Keep the rename validation and undo guards in Block ID Prompt (`110-plugin-block-id-submit.js`, `155-block-rename-writes.js`, `157-block-rename-follow.js`). Check Markdown destinations as well as wikilinks before permitting a rename. Use the same flow for a deep note with its existing dot and “Bullet link”. Retain canonical basename/path escaping and the current unaliased clipboard format. Authors can add `|example` themselves.

Keep the outline quiet. In Live Preview use the existing diamond, dot, birth mark and carried arrow. Show the raw suffix on the caret line. No extra badge per line. Use the existing muted monospace treatment in the card and show the full path in accessible text. A duplicate row stays disabled, saying “^qa appears twice in db.md · lines 8 and 31”. Make jumping to each claimant possible. No global rename can decide which one a pre-existing link meant. Require an explicit choice of occurrence and review ambiguous links before disambiguating.

Extend name-and-copy to real authored requirements, including dropped ones that still have a history worth citing. Leave `[>]` and link-only stubs alone. They already point at the promoted task. Preserve existing copy support for other named lists. Exclude managed rows, drawer headings, logs, answers, task-owned fences, checklists in notes, quotes and code from **new** naming or conversion behavior. Decide eligibility from Bob's role and parent chain. Never loosen the no-checkbox guard globally.

### Promotion should say exactly what will move

Keep `Ctrl+]` for eligible note ↔ requirement changes. The existing toggle already preserves `^n` while translating a timed note lead (`scripts/test-task-status-cycler-req-toggle.cjs:296–321`). `Ctrl+Shift+]` is a separate section-oriented task toggle with a requirement guard (Cycler `160-plugin-completion.js:219–235`). Keep that distinction.

Use `Ctrl+Shift+T` as today on a requirement, first-level note or drawer entry. On a deeper authored note head, where the current gesture would take an ancestor, offer a compact choice. It must work identically on named and unnamed notes.

```text
Make a task                              Ship import
  ◇  Accept an empty file                whole requirement · 1 note
  •  Example from support                this note only
                                          ↵ make task    Esc cancel
```

Keep the whole-branch row selected for existing users. Show the branch's real size. “This note only” includes its own descendants, never its siblings. Offer the same exact selection in the split picker by expanding a branch. Preserve existing count, range, ordinal and match behavior, including overlap refusal. Keep the original action for body continuations. For CLI parity, add an exact child selector such as `bob task split db:ship --child sample -d` (`-c/--child`), plus an extension of the existing hidden `--bullet-ref LINE:DIGEST` picker path for unnamed picks. Both must require the expected owner and role. Do not silently broaden `-n` or `-m`.

After carrying the second requirement above, the important lines look like this. The example assumes generated mentions are enabled.

```markdown
- [ ] #task Ship import ^ship
    - [ ] Validate rows ^qa
        - [>] [[#^empty-input|Accept an empty file]]
    - **Notes**
        - Design ^design
            - Palette ^palette
- [ ] #task Accept an empty file [created_at:: 2026-12-27T12:00] [created:: 2026-12-27] ^empty-input
    - 🪢 **LINKED FROM:** [[#^ship]] (💬 mentions)
    - Example from support ^sample
```

`[[db#^empty-input|empty file]]` and `[[db#^sample]]` survive untouched. The first becomes eligible for the existing task ring, the second remains a normal link. The original requirement’s birth minute, if present, stays on the stub. The task is born now. Splitting just Example instead would leave `- [[#^sample|Example from support]]` under the requirement. Keep anchored descendants and rebase their indentation. Preview or refuse if reparenting would activate a checklist as requirements, a bold note as a drawer, or a nested fence as a task recipe. This is especially important for the new deeper selections.

### Make the way back obvious

On a carried `[>]` stub or a split-note stub, let `Ctrl+Shift+T` open **Bring task back…**. Today these refused gestures offer a safe place to add a preview. The stub under the cursor supplies the destination, the resolved task supplies the current text and branch. This works after a restart or a title edit. Use a selected target explicitly. A link-only note can also be hand-written, so never infer provenance from the alias or delete a task on the first keypress.

```text
Bring task back                         db › Ship import
◯  Accept an empty file                 ^empty-input
                       ↓
◇  Validate rows › Accept an empty file
   1 note moves with it   ·   2 links stay valid

   Leaves Ready · met when Ship import closes
                                     Enter move    Esc keep task
```

Offer the same operation as **Make a requirement…** or **Make a note…** from a task, with a target picker for tasks created independently. Prefer a matching stub as a *suggestion*. Require destination selection if several candidates exist. When selecting a new home, insert a direct requirement or use the existing note-home rules. When returning to a stub, replace that precise row. Refuse a different owner's matching carry stub left hanging, an occupied stub with new children or its own anchor, cycles and stale picks. Never consume an arbitrary prose reference. After a move the cursor follows the child and a guarded Undo restores the previous state. Keep the ordinary Send/Merge defaults.

**A useful first boundary** is an ordinary open Ready task returning to an open owner in the same note. Support leaf tasks and branches containing authored notes and eligible requirements. Keep their current titles, body, IDs and order. Restore notes from a generated Notes drawer when returning under a requirement. Keep the original stub's valid requirement minute on return. If the original stub had no minute, preserve that absence. Apply the normal witness rule to a newly filed requirement. A newly filed note uses the usual note-stamp rule. Show the task-only fields being removed. No new timestamps are invented for the old bullet. A plain stub cannot reconstruct a stripped note signature, formatting or fields. Only guarded Undo promises the exact previous bytes.

Before accepting, prove the conversion preserves every authored child role. A task with child requirements may return as a requirement within the depth limit of 16, measured at the deepest resulting requirement. Returning it as a note would turn those requirements into a checklist, so refuse. Reject nonrepresentable drawers, nested real tasks, recipes, logs and task-only metadata until there is a lossless policy. For a note with a checkbox descendant, check the resulting classification in *both* directions.

A task with active or historical ledger entries, dependencies in either direction, authored relations, scheduling, agent bindings, or a special lifecycle such as recurrence, project, reference, question or event has obligations that a bullet cannot carry. Refuse with the first concrete reason, e.g. “Deploy waits on this task · remove that dependency first”. An owner already closed by the successor card cannot take a pending requirement back without being reopened first. Offer ordinary Merge separately when its own checks permit it, explaining that links will follow the cancelled original. Never silently close an owner, move an edge to it, consume a time record or reinterpret a managed link. Generated mention mirrors are rebuildable. Ordinary prose references can stay.

This is the key tradeoff. `docs/task-merge.md` §2 and MG3 deliberately keep `^id`, notes and history on the retired task and strip live anchors from the copied payload. See `src/native/task_merge/{payload,retirement}.rs`. That is a useful operation even after this feature ships. Use an explicit opt-in path through the Bob filing backend (for example `bob task merge --demote req -i db:ship db:empty-input -d` with `-m/--demote req|note`, one source, a task destination and an optional guarded stub selector). Require that the source already has a unique anchor for this first version. Give demotion its own planner and result, with no fallback to normal merge. Keep capture `>`, `<` and effectful labels unchanged. An out-of-date client must never send a destructive substitute.

## How to keep links trustworthy

### Treat block resolution and task eligibility separately

A normal reference navigates to a uniquely identified line of any supported role. A task action must independently prove that the target is a real task. Keep `req_link` in Capture and the independent requirement guards in the plugins. `@db:qa` refused with the owner's name in my probe. A note target such as `@db:sample` should likewise teach that a note cannot be planned. No fallback to the enclosing task. A child ID never enters draft dependency lookup (my `&^qa` probe returned `local_ref_unknown`), `[id::]`, a task picker, a lane, a dependency or a close offer merely by existing.

Re-evaluate the target role after each conversion. The existing task ring appears on eligible prose links when the target becomes a task and goes away on return. Refresh derived mentions under the existing policy, including changes to which task owns the linking prose. Preserve the stub back-link only while justified. Keep real task-only references out of the operation in either direction. Check for previously invalid ledger, dependency and relation links that promotion would unexpectedly activate. See `docs/task-link-marks.md`, `docs/task-relations.md` §19.2 M4 and `tests/cli/capture/reqs_existing.rs:379–399`.

### Five checks for a safe conversion

1. **Resolve once against original text.** Reuse `note_tasks::scan`, `task_reqs::forest_for_note` and `task_anatomy::anatomy_for_note`. Retain occurrences by path, ID, line, role and nearest owner. Keep structural row keys and expected bytes for stale checks. Do not use the anchor as a unique edit token on its own. Keep code, quotes, comments, frontmatter and opaque payloads out of child discovery. Reserve other live Obsidian anchors, including standalone whole-list IDs, when checking uniqueness.
2. **Reserve before minting.** Check every moved ID occurs once in its source. Compute destination occupants after cuts, then reserve all incoming head and descendant IDs across the batch. Mint missing names last, using the appropriate file's set for each, including an ID-less owner that needs a mention. A same-file move frees its own occurrence. Reject an ambiguous source. Do the same validation for Capture after routing, fan-out and drawer placement. Existing unrelated damage should neither block a new ID elsewhere nor be repaired silently.
3. **Resolve conflicts explicitly.** When naming a new line, use existing suggestions (`qa` → `qa-2`). When moving an existing ID, use the existing move allocator (`qa` → `qa-1`, skipping reserved incoming IDs). Show “^qa is taken in inbox · use ^qa-1 and update 3 links” or cancel. A noninteractive conversion refuses until the mapping is explicitly approved or the user resolves it. Preserve existing Move and Archive policies (`docs/task-move.md`, `docs/task-archive.md`). Recheck the preview on apply. Do not write an unapproved suffix after a retry.
4. **Repair from old addresses to final addresses.** Compute the full map before inserting text. Preserve same-file links byte-for-byte if the address survives. Across notes, update resolved inbound wiki links, embeds, aliases and supported Markdown links, including daily, archive and bystander files. Qualify pathless references back to targets that stayed behind. Keep co-moved links relative where safe. Respect Bob-owned fields and digests, leave literals alone, and preflight ambiguous or unsupported *affected* references. Fail with paths if correctness cannot be established. External links, arbitrary YAML, strings in code and manual cut-and-paste fall outside the guarantee.
5. **Verify and commit together.** Rescan final buffers after layout and settling. Require exactly one live destination per moved ID, the right role and owner, and the expected endpoint for every repaired link. Use those rows for cursor and descendant move maps. Compare all relevant preimages before writing, include open buffers, roll back guarded partial writes and surface recovery paths if rollback is unsafe. Single-buffer edits get one undo step. Multi-file Undo verifies *all* saved postimages. Park the walk and preserve jump history.

Share `task_move/plan.rs` identity validation and `task_move/transplant.rs` helpers `rename_fragments`, `repair_moved_fragment`, `repair_vault_postimages` and `repair_owned_postimages`. Build maps per source path to avoid conflating two sources with the same spelling. Keep dependency-token validation for real task edges separate from ordinary navigation. The current split map skips a target when dependency encoding fails (`plan.rs:504–520`). Such a case needs navigation repair or a specific refusal.

## Delivery and verification

**Start with correctness.** Freeze the failure cases above in `tests/fixtures/task_split/vectors.json` and copy them to Navigation Hotkeys. Keep the existing SP, RQ, anatomy, close-card and merge cases intact. Fix lookup, reservations and role checks in Rust and JS, including Close Card carry and pull-in, before enabling more ways to name things. In Capture treat child anchors as line-owned data, leave the parent grammar alone and surface targeted duplicate diagnostics in dry run and submit. Keep previews cheap through per-touched-note indexing. Mac Capture renders what Bob reports. No Swift parser or new routing sigil.

**Then deliver the common loop.** Add `B` for bare requirements, exact deep selection and same-note demotion. Preserve fast single-buffer Split. Use the existing desktop filing flow for demotion, including a dry run and changed-file list for Undo. Recheck expected owner, role, branch text and target location immediately before apply. If more than one file would change, show the file count. Keep mobile navigation and copy native. Disable unavailable mutations with a reason.

**Cross-note repair is the largest cost.** Prefer one Rust repair planner for daily split, carry and demotion. For desktop Split and Carry, pass unsaved editor text to the Rust planner and return proposed edits with their expected original text. Let the existing editor transaction apply them. For a filing operation such as demotion, use the existing Bob writer after verifying the affected buffers agree with disk. Refuse an unsaved conflict. Keep a single writer per operation. CLI runs use Bob's guarded write path. Until a client can prove the same result, refuse affected cross-note conversions with a specific explanation. Do not silently leave stale links. Existing instant task moves remain in the plugin. Extend their conformance fixtures. In particular, keep task-only lists of promoted project members separate from the full set of relocated anchors used to repair ordinary links. Verify the following cases before claiming parity.

| Area | Required evidence |
| --- | --- |
| Real Obsidian | On disposable notes, check tabs and spaces, parent, req, deep note and sibling IDs. Follow same-file and cross-file links, aliases and embeds in Live Preview and Reading view, with Bob on and off, after reopen, on desktop and mobile. Check the target line as well as the preview. |
| Identity | Property test that every moved anchor resolves exactly once and every previously resolvable supported reference still names the corresponding line. Include same-title siblings, ID-less owners, stale keys, mixed line endings, adjacent fences, comments, literal mid-line carets and quoted examples. Test the Prompt's broader token regex at `015-prompt-block-id-naming.js:376` against the strict trailing parser in `collect_done/transform.rs:566`. Treat ambiguous legacy forms conservatively. |
| Role changes | Carry and return the example, then repeat with just Sample. Verify stable anchors and updated rings and mirrors, original req minute, exact destination, correct descent, no task-only leakage, no unintended close and stable results after tidy and reconcile. Include duplicate stubs and unrelated same-ID tasks in another file. |
| Other writers | Check rename, move, archive/restore, project promotion/reversal and merge copies. Include anchors in project `## Notes` and drawers, beyond `convertedChildTaskLines` in Navigation Hotkeys `667-plugin-project-promotion.js:105`. Reversal indents task lines (`210-rename-and-line-context.js:775–807`), so test that independently from returning a requirement. |
| Copy versus move | In recurrence, an intact moved recipe keeps IDs. A reset copy must leave the original IDs on the record. `task_recur/spawn.rs:1350–1390` strips IDs on requirement heads. Exercise an anchored *note* inside a reset branch too. Preserve code samples. Keep MG3 and MI4 for tombstones. |
| Recovery | Edit a bystander after preview, fail the second write, undo after an unrelated edit, and sync a concurrent rename versus return. Refuse or surface a recoverable conflict. Check `vault_block_merge/proof.rs:174–255` for the ID-count and task-preservation checks. Replaying the same selection must never create a second task. |

Relevant decisions for implementation are `decisions:task-block-anatomy`, `decisions:task-owned-sase-blocks`, `decisions:questions-file-before-done`, `decisions:task-reqs-are-met-with-their-task` and `decisions:requirements-carry-their-birth-minute` for roles and writes. The capture and link boundaries come from `decisions:capture-sigils-say-where-what-how`, `decisions:same-capture-dependencies`, `decisions:mac-capture-is-a-thin-client` and `decisions:task-deps-are-depends-on-links`. Preserve `decisions:filing-a-task-goes-through-bob`, `decisions:bob-owns-recurring-occurrence-spawn` and `decisions:sync-merges-task-blocks`. Document the deliberate additions to the split and filing contracts. Keep task links distinct from plain block references.

## Proposed glossary strand for the approved feature

Suggested key `glossary:local-block-id`. The wording below assumes the ownership clarification and return action are accepted. Publish with the feature.

> **Local Block ID**
>
> A name on one [[task-requirement]] or [[note-bullet]] under a task. In `- [ ] Accept an empty file ^empty-input`, `empty-input` names that requirement. The nearest enclosing `#task` owns it. A nested task starts its own scope.
>
> *Local* tells Bob where to look when you select a child. Obsidian still needs the ID to be unique in the whole note. `[[db#^empty-input]]` goes straight to the child. The parent keeps its own ID. A child needs no ID until you want to refer to it.
>
> A name gives the line an address and no independent status. A requirement is still met or moot with its owner. In the Copy card, `B` copies the bullet link and `K` copies the owner's [[task-link]].
>
> When [[task-split]] makes the child a task, the ID travels with it and the old position holds a link. Bringing it back moves the ID onto the child again. Moving between notes can change the link path. A collision needs a choice before conversion. [[task-merge]] keeps the original ID on the cancelled source and files a copy.

## Recommended solution

**Ship native `^id` anchors, task-scoped selection and a guarded way back.** Make the first acceptance test a single pasted `[[db#^empty-input]]` link. Follow it to the requirement, carry that requirement, follow the same link to the task, bring it back, and follow it again. The parent and the deeper example must remain independently reachable throughout. Then run the three-file fixture and its collision variant. If either client can land on the wrong row, fix that before expanding the feature. Revisit a second namespace only if repeated short names under different tasks prove valuable enough to warrant two identities.
