# Google Keep launches with `##` and a project boundary

Independent research by cdx for `bob-cli-15x` · 24 December 2026

**Build this in bob-cli.** The examples show two ways to arm the same task. A Keep label or a typed marker answers “should an agent handle this?” The position of `#+sase` answers “where does the recipe start?” Those questions need separate answers. The existing parser uses one run of tags for both. A simple token rename can silently turn a planning request into direct work.

## What the two screenshots establish

I viewed both bead attachments through audited reads. The title field is empty. The first two body lines are `foobar` and `- Some note..`, followed by a blank line. The label chips are the same in both images.

| Task input | Final line | Visible label names |
| --- | --- | --- |
| `attachment:bob-cli-15x/image-1.png` | `#+sase #grill #plan ##` | `#`, `+sase`, `grill`, `plan` |
| `attachment:bob-cli-15x/image-2.png` | `#+sase #grill #plan` | `#`, `+sase`, `grill`, `plan` |

**The visible trigger chip has one hash.** Matching only the raw string `##` in the label array would miss the second example. Both images also show both macro invocations in the text. Neither demonstrates a macro that exists solely as a label.

For a normal `sase.md` stem match, both notes should yield `route.agent = true`, `route.task = "foobar"`, a default machine and `route.recipe = "#grill #plan"`. The following shows the relevant part of the expected sync output, omitting generated identity, dates and the Keep link.

````markdown
- [ ] #task foobar #agent
	```sase
	#grill #plan
	```
	- Some note..
	- 🏷 grill, plan
````

The last row preserves ordinary label metadata under the current renderer. Dropping either macro chip or reversing their order must leave the recipe identical. These are equivalent requests for the same *content*. Two different Keep note IDs still represent two tasks.

## What I verified

I used bob-cli `88ffba244`, sase `5196bbe0c`, sase-bob `f4851c67b` and the adapter's pinned gkeepapi 0.17.1 source at `1a94b25c`. The installed Bob used for read-only experiments was `0.10.0+247.g8054e65`. Its Keep module and Python adapter match the checkout. The SASE runtime reported `37a0cc609` and core `1f8ebdabc`. The analyzer, task compiler and macro processor files cited below match between that host revision and the SASE checkout.

### The adapter preserves both channels

I supplied synthetic raw Keep nodes and label records to gkeepapi, called Bob's `serialize_note`, then repeated after a cache dump and restore. The two text variants and the four label names survived separately and unchanged. A literal two-hash label also survived. See `scripts/gkeep_adapter.py:402–418,572–598`, gkeepapi `src/gkeepapi/node.py:1087–1110,1139–1214` and `src/gkeepapi/__init__.py:1210–1238`. The label container associates IDs with names. It provides no positions or argument text for reconstructing calls. [Google Keep's label instructions](https://support.google.com/keep/answer/6191044?co=GENIE.Platform%3DAndroid&hl=en) also show that users can attach and remove labels separately. The screenshots supply the chip spelling. I did not inspect a live Google response.

### Reproducing the parser failure

I ran `bob gkeep list -s keep -f json` with a snapshot-only fake adapter, an isolated open `sase.md` project, a fresh state directory and `gkeep.sync` enabled. The last four rows below use the *old* trigger to isolate what would happen if the implementation only renamed the token.

| Last line after the same task | Labels | Observed state | Observed recipe |
| --- | --- | --- | --- |
| Image 1 | As pictured | `new`, agent false | absent |
| Image 2 | As pictured | `new`, agent false | absent |
| `#+sase #grill #plan #sase` | `sase`, `+sase`, `grill`, `plan` | `waiting` | empty string |
| `#+sase #grill #plan #sase` | none | `problem` | `apart` |
| `#+sase #grill #plan` | `sase`, `+sase`, `grill`, `plan` | `waiting` | `#grill #plan` |
| `#sase #+sase #grill #plan` | none | `waiting` | `#grill #plan` |

In `src/native/gkeep/tags.rs:246–359,374–415`, `main_group` first looks for a contiguous group covering all typed kinds. If none exists, it discounts kinds also supplied by labels. When both separated kinds have labels it can return `None`, sending the entire text to the task. Without labels the same separation produces `apart`. Adding label aliases alone therefore cannot fix both images.

### Testing the downstream boundary separately

I constructed the expected Markdown task in temporary fixtures, read it with `bob agents requests -f json` and passed the schema 3 record to sase-bob's `decide_sase_block` with the real static analyzer, a synthetic project catalog and simulated ready capabilities for planning. No agent was submitted. The ordinary label row and note stayed in the snapshot. The exact block had two resolved macros in order, one planning marker, mode `plan`, size `large` and no refusal. Two controls showed why a test of the mode alone is insufficient.

| Fence payload | Mode | Start of Bob's SHA-256 revision |
| --- | --- | --- |
| `#grill #plan` | `plan` | `7f9d267f834f` |
| `#grill #plan ##` | `plan` | `131b4d1324a2` |
| No fence, same labels in the snapshot | `direct` | absent |

**Substitution with inert stand-ins.** In a read-only, two-entry test catalog, `#first_demo #second_demo` expanded to `ONE TWO`, a leaked marker produced `ONE TWO ##`, and adding the second invocation again produced `ONE TWO TWO`. I analyzed the pictured names statically and did not run the user's macros. These separate probes cover today's reader and the proposed output. End-to-end coverage of the new syntax requires the parser change.

## Rules I would adopt

| Situation | Recommended result |
| --- | --- |
| Whole word `##` in title, body or checklist, or exact trimmed label `#` or `##` | Set one launch flag. Repeated markers and matching labels are idempotent. Remove consumed controls from the rendered task and recipe. |
| `Fix ## now` followed by `#+sase #plan`, or `Fix #+sase #plan ##` | Both yield `#plan` with task text `Fix now` or `Fix`, respectively. Separation of the trigger never causes `apart`. |
| `Fix #+sase #plan` with no trigger | File as an ordinary project task. Keep `#plan` literal. A `plan` label alone cannot arm it. |
| Trigger without a project | Retain the plain-note hint, updated to `## needs #+project`. No handoff. Preserve the existing exclusion of agent-intent notes from URL clipping. |
| The project exists only as a `+sase` or `#+sase` label, with a trigger in text or labels | Preserve the labels-only route. All text left after removing controls is task data. There is no textual boundary for a custom recipe. A named machine can still require an empty fence. |
| `Fix #+sase #@apollo #plan ##` | Write `sase @apollo` as the opener and `#plan` as the payload. A matching machine label produces the same owner. |
| Missing task name | Keep current prose fallback, image/drawing allowance and `no_task` when only controls or macros remain. |

### Explicit adjustments and trade-offs

- **Interpret “anywhere” as independent placement, with a guard against pasted Markdown.** Use the existing whole-word gaps, including zero-width separators. A lone text `#`, `###`, `##word`, `word##`, `##:` and escaped or code-quoted forms stay literal. I would also ignore controls inside fenced and inline code and ignore the opening and closing hashes of a nonempty [Markdown heading](https://spec.commonmark.org/0.31.2/#atx-headings). Preserve `## Heading` even with a project label. Allow a marker-only line and an explicit control sequence such as `## #+sase`. This narrows an unrestricted text match. A real trigger label still arms a note containing headings and leaves those headings intact. Bob already has `markdown::atx_heading`, `MarkdownIndex::fence_at_byte` and `task_dependencies::inline_code_spans`.
- **Reserve standalone `##` as a control outside those literal contexts.** This is the deliberate exception to “all text after the project.” Remove only recognized controls and their separator gaps. A raw `##` in free prose or a space-delimited argument remains ambiguous. Document the reservation and show literal examples such as `\##`. Do not try to recognize SASE argument grammar in Bob. If preserving arbitrary prose has higher priority, a narrower alternative would recognize typed markers only next to the route, on their own line or at the end. That would rule out mid-sentence markers.
- **Keep machine routing and conflict checks.** Allow a contiguous `#@machine` immediately before or after the project, across gaps and launch markers, or a machine label. With a typed project, keep `apart` for a detached typed machine with no matching adjacent control. Reject distinct unquoted project names with `two_projects`, including label conflicts. Check `two_machines` only on armed notes. An unarmed note keeps machine text literal. A later token cannot silently retarget the task. Adjacent repeats coalesce, and the first typed project fixes the boundary even if its label is present. Keep a repeated same-project mention after recipe prose as data. These safety exceptions preserve the existing machine shorthand and prevent dispatch to an unintended host.
- **Only authored recipe text supplies macro invocations.** Treat `grill`, `plan`, `#plan` and arbitrary other non-control labels as metadata. A label can be renamed, can mirror a word before the boundary and carries no argument or source position. Resolving names against the current catalog would make old notes start behaving differently when someone installs a macro. If Bryan wants chip-only macros as well, that would need an explicit opt-in syntax and ordering rules. Neither screenshot requires it. Document that a planning macro must be typed after the project or the request may run in direct mode.
- **Retire the old spelling for new handoffs.** Stop arming from `#sase`, `sase` labels and `#sase` labels. They can remain ordinary text or metadata, subject to the usual downstream rules inside an explicitly authored block. Keep `#+sase` as a valid project selector. A permanent compatibility alias would leave the old trigger active on notes about SASE.

## Where the change belongs

**The production change fits the existing Bob parser and its user-facing copy.** The protocol, recipe compiler, launch mechanism and receipt format can stay as they are.

1. In `src/native/gkeep/tags.rs:170–209,417–466`, recognize the trigger independently in words and labels. Use exact matches for the two label spellings. Stripping every leading hash would collapse them to the empty string. Retain `is_route_token` for project and machine names. Scan the original joined fields before task escaping, track byte spans, and keep each span's field and role.
2. In `read`, separate the launch flag from positional routing. Give a typed project priority over any matching label. Validate names before removing anything. A straightforward implementation removes the trigger spans from a **derived** `KeepContent`, then rebuilds `Joined` and locates the project and its immediately adjacent routing controls there. Rebuilding avoids stale offsets, especially with Unicode and several removed markers. Track protected spans as the text changes so removing a marker never exposes a quoted route. Never let a typed trigger or a machine alone select the recipe start. Reuse the non-agent project path when unarmed. A failed route keeps the source text for diagnosis.
3. Use `Joined::before/after` and `recipe_name` (`tags.rs:485–700`). Strip marker-only checklist items before synthesizing `- [ ]` lines. Keep internal spacing, blank lines, new-line indentation, check states, repeated intentional macros, arguments, directives, templates and nested fences. Only remove a local separator at a cut. Tokenizing and rejoining the payload with spaces would corrupt multiline calls. Today's `after` trims edge gaps and converts later checklist entries to Markdown, so specify fidelity relative to that behavior.
4. Keep `route.rs:67–78,197–239` in charge of destination, machine and optional `+alias`. A stem match needs no injected override. Preserve an explicit leading `+other` and avoid adding an alias already covered by `sase_project`. Keep the existing dynamic fence writer in `src/native/task_block_layout/sase.rs:51–128`. The same parsed result must reach `link_note`, `Routes`, `Stages`, list, pull, sync, status and doctor. Update the independent `not_tagged` explanations in `sync.rs:557–561`, CLI copy and tests.
5. Leave the handoff intact. `sync.rs:759–800` arms the rendered task and passes the original note and minted block ID into the write batch. `pull.rs:759–790` writes an inert draft when appropriate. `stage.rs:136–162` checks existing handoffs before tags. `batch.rs:595–608` fingerprints the source content. Preserve those distinctions even when two different raw forms render identically. `model.rs:25–77` keeps labels outside the content fingerprint. Adding a label to a previously imported note must never create a new launch. An edit of the text after handoff can become an unarmed revision. A label-only edit need not create a revision.

### Why leave the other repositories alone

- **bob-cli** exports a single direct fence in Zone 4. The task snapshot stays separate. See `src/native/note_tasks/sase_blocks.rs:149–165` and `src/native/agents/requests.rs:203–251,2022–2025`. Keep the schema 3 machine record and exact revision.
- **sase-bob** resolves an explicit project or the parent route, analyzes against that project's catalog, checks composition and derives planning, output stores and command-substitution gating. See `src/bob_sase/scan.py:218–264`, `sase_block.py:310–505` and `draft.py:1083–1091,1143–1144`. Changing the recipe in this layer would break the agreement between the task, reservation and bead. Preserve exposure checks, plan prerequisites and manual gates.
- **sase** delegates static semantics to Rust in `src/sase/macro/sase_block.py:42–80`. `src/sase/bead/work_sase_block.py:76–274` verifies project agreement and local trust, renders and checks the block, and selects the worker or swarm. `src/sase/macro/processor.py:28–160` owns expansion. A second Keep-specific expander would need to reproduce project scope, aliases, quoting, literal regions and recursive calls. Keeping the ordered text intact gives SASE the same input as a manually authored block.

## Safe rollout and proof of completion

This changes the rule in `decisions:keep-notes-launch-one-agent` that all typed tags must sit together. That decision explicitly anticipated two failures, accidental launches from explanatory prose and a trailing trigger leaking into a recipe. The new syntax needs the guards and negative examples above. Keep the two-minute quiet window and `agents.writer` as the sole sync host. Check eligibility even for an explicitly selected note. Preserve its one-handoff, receipt, archive and revision rules, plus `decisions:machine-owns-agent-request`, `decisions:task-owned-sase-blocks` as amended by `decisions:questions-file-before-done`, and SASE's `decisions:rust-core-required`. The planner should account for partial supersession of the Keep rule under the memory decision process. Treat dropping the documented trigger as a breaking user contract under `decisions:bob-cli-releases-ride-a-daily-train`. Mark the implementation commit with `!` and leave release files to the train.

**The main rollout risk is an old client pulling a newly armed note as a normal task.** The receipt then correctly prevents a later launch. The reverse also applies to an unprocessed `#sase` note on a new client. Review unclaimed old-format notes before switching. Coordinate the writer and every pull host, including the Mac, before relying on the new marker. Review existing `#` and `##` labels alongside project tags with the new read-only list and writer dry run before unattended use. Existing queued or launched notes continue by receipt. Keep recognizing old warning-title shapes in `marks.rs`.

Update `docs/gkeep.md`, `docs/guides/launch-an-agent-from-your-phone.md`, the drain guide, `docs/agents.md`, configuration and JSON references, and `src/native/gkeep/cli.rs` with regenerated CLI reference. The phone guide should explicitly say **pin a draft to hold it, remove both the typed marker and the trigger chip to cancel before handoff, and stop or redo from Obsidian afterward**. Removing the text alone leaves image 2. Keep the public-destination warning for note text and pictures. The adapter prefers `userEdited` over `updated`. Whether every client advances it on a label-only edit remains unverified. Verify the observed timestamps on a pinned private sample before promising two minutes from a chip edit. The client maps `userEdited` and `updated` separately in `node.py:690–698`.

| Verification layer | Required evidence |
| --- | --- |
| Adapter and parser | Reproduce both images with exact labels, raw `##`, no labels, trigger alone as a label, macro labels absent or reordered, and a project chip duplicated in text. Assert exact recipe, task, children and machine. Add a raw label round trip to the existing offline adapter fixture. |
| Preservation and negatives | Exercise headings and fenced examples, an escaped marker, Unicode, multiple markers, title/body splits, checklists, aliases, adjacent and detached machines, existing hints and problem kinds, no project, label-only project, image-only task, and old triggers. Adapt `tags.rs:1118–1180` so the property test accounts for several removed spans instead of one contiguous gap. Assert that changing only ordinary labels never changes the block. |
| Commands and recovery | Extend `tests/gkeep_list.rs`, `tests/gkeep_pull_routes.rs`, `tests/gkeep_sync.rs`, `tests/cli/gkeep_queue.rs` and `tests/cli/gkeep_drill.rs` using `NoteBuilder::label`. Check equal list and dry-run recipes, sync-on pull deferral, explicit or sync-off inert pull, writer-only arming, shared/pinned/archived/recent skips, prepared-receipt recovery, old receipt plus changed labels, no second request, and correct later archive or revision. Keep the signed-agent refusal. |
| Consumer contract | Feed the generated fixture through `bob agents requests`. Assert the exact text and revision, one `#agent`, correct owner and no recipe in the quoted snapshot. Pair with the existing sase-bob `tests/e2e/real_sase_blocks.py` dry compiler pattern. Verify planning once and literal snapshot text with a controlled macro catalog. A mode-only assertion would miss the leaked suffix. |

These are acceptance tests for the implementation, to be run through the project's `sase tool run check` workflow. The experiments above involved no live Keep account, agent launch or changes to Bryan's vault.

## Recommended solution

Make `##` a note-wide switch with exact `#` and `##` label support. Use the first typed `#+project` as the task/recipe boundary, consume the switch and adjacent routing controls, and pass the remaining text to the existing SASE block writer. Keep ordinary labels inert. Ship when both screenshots produce the same `#grill #plan` block and revision, a pasted heading cannot arm an ordinary project note, and changing the marker after handoff cannot start a second request.
