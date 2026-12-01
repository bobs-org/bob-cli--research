# `%c` wherever notes belong: clipboard capture with explicit ownership

Independent research by **cdx**, 2026-12-01. No peer swarm reports or findings were consulted. This is a design recommendation, not an implementation or an accepted policy change.

**Recommendation in brief.** Expand `%c` to individual note-bearing rows: tasks, requirements, notes, and named containers. A suffix attaches clipboard content beneath that row; a standalone `- %c` inserts notes at that position. Keep clipboard content as imported data, preserve one shared clipboard snapshot per invocation, and show the actual destination and nesting in the preview. Ship this as an explicit grammar change, together with parser/completion agreement and a preview-to-submit content guard. Do not make `%c` an unrestricted text substitution operator.

**1. What the screenshot establishes**

The input is:

```text
@bob+gap-time
- [ ] Fix issue %c
```

The intended structural reading is straightforward: add the requirement “Fix issue” to the existing task, and put the copied evidence beneath that requirement. In Bob vocabulary, this checkbox is a **requirement**, not a separately scheduled task. Requirements may already have child notes, so the requested placement fits the existing data model.

The screenshot instead shows an enabled “Clip — Paste clipboard content” completion and the same long refusal twice. Its teaching rewrite moves text onto the route line, which loses the requirement placement the user actually requested. Retry cannot repair a structural disagreement. The issue is therefore broader than a missing allowed context: the editor promises one thing, the planner refuses it, and the recovery text suggests a different operation.

Desired result, omitting unrelated existing fields:

```markdown
- [ ] #task Gap time ^gap-time
  - [ ] Fix issue
    - Copied error message
```

The requirement remains `[ ]`; `%c` neither completes it nor creates a new task. Its child note belongs to the requirement, not to the owning task's Notes drawer. Root-task notes still obey Bob's normal Notes-drawer rule when the task owns requirements. Governing records: `decisions:task-reqs-are-met-with-their-task`, `decisions:capture-bullets-mirror-the-task-block`.

**2. Evidence and reproducible observations**

I inspected bob-cli at `125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66` and the linked bob-mac-capture checkout at `bab65923995723fef84e9f259819a0e56226fb79`. The installed `bob --version` reports `0.6.0`; its `capture-parse` reports grammar **40**, matching the source constant. I did not establish that this installed executable was built from the exact inspected SHA.

I ran parser and dry-run probes against a temporary fixture vault inside the workspace. Clipboard-disabled probes used `--dry-run --no-clip`; content probes supplied `BOB_CLIPBOARD_CMD` pointing to a temporary script that printed `COPIED EVIDENCE`. These probes did not read the user's clipboard or write the real vault. The temporary fixture was removed afterward. This research did not compile Rust or Swift or run the full test suites.

| Draft shape | Observed behavior in these probes |
| --- | --- |
| Screenshot input | `capture-parse`: no diagnostics; dry-run: `multi_note_marker` refusal |
| `Fix issue @bob %c` | Accepted; root clipboard request |
| `Fix issue @bob` followed by `- Evidence %c` | Accepted, but clipboard is a sibling of “Evidence,” attached to the task |
| `Fix issue @bob` followed by `- [ ] Reproduce %c` | Accepted, but clipboard becomes a root-task note; requirement summary reports a note filed under NOTES |
| `@bob+gap-time` followed by `- Evidence %c` | Parser has no diagnostics; dry-run refuses `multi_note_marker` |
| `@bob+gap-time` followed only by `- %c` | Accepted as the existing clipboard-only note capture; this does **not** establish positional splice semantics |
| The same standalone `- %c` between “Before” and “After” siblings | Refused as `multi_note_marker` |
| Two child rows each ending in `%c` | `duplicate_capture_marker`: one directive per item |
| `@bob+gap-time %c` alone | Accepted; clipboard notes directly beneath the target |
| `@bob+gap-time %c` with authored children | Refused as `multi_note_marker` |
| `%c` on a note within `- **Evidence**` under an existing task | Refused as `multi_note_marker` |
| Non-close `@bob:gap-time` with a `%c` child | Refused: Pomodoro link capture cannot combine with `%c` |
| A new project with `%c` on one of its task bullets | Refused: project-note capture cannot combine with `%c` |

For the accepted child-note probe, Bob returned both `sub_bullets: ["\t- Evidence"]` and `clip.lines: ["\t- COPIED EVIDENCE"]`. Equal indentation is direct evidence that the clip belongs to the parent, not the child. For the screenshot, the parser/planner disagreement is directly reproduced, not inferred from appearance.

The implementation explains these results:

- `ParsedCaptureText.clip` is one `Option<ClipRequest>` per item. `AuthoredSubBullet` has depth, requirement, drawer, and move information but no clipboard ownership field. Directive resolution and `AggregateMarkers` merge requests at item scope. [S1–S3]
- `resolve_sub_bullet_kind` and `plan_multi_note_sub_bullet_item` refuse item-wide clips on multi-note shapes. Project, link, operation, template, and record paths contain additional explicit restrictions. [S3–S5]
- Completion's `%c` branch disables it for templates, but otherwise returns no disabled reason; unlike several other directives it does not use the general refusal probe. This accounts for the screenshot's tempting menu entry. [S6]
- `assemble_capture_block` appends authored children and then clip lines. Merely deleting the refusal would not place a clip under the requested child. [S4]
- The Mac live-preview failure path sets both `previewState = .failed(...)` and `errorMessage`; the view renders the error block and the preview pane. This is consistent with the duplicate display in the screenshot. [S10]

Existing work worth preserving: `ClipSnapshot` already shares one live read and one largest-count history read across the invocation. `%c1` means current clipboard; `%cN` means current plus recent history, newest first, not the Nth history entry. The clipboard planner handles text, flattened short lists, snippet files, and file attachments. File reservations, source checks, attachment provenance, guarded note writes, and rollback already exist. This feature needs to extend those mechanisms to multiple placements, not replace them. [S4, S7–S9]

**3. Is expansion a good idea?**

Yes. The screenshot asks for a composition that Bob already represents on disk: a requirement with a note. Requiring a different route spelling or an extra capture for that composition adds friction without protecting a meaningful invariant. Consistent row ownership also makes drawers, notebook notes, project task bullets, and link-with-notes capture easier to learn.

However, “allow `%c` everywhere” is the wrong specification. Some positions describe actions or identifiers rather than places for content. A clock adjustment, a task close, a record property value, and a template placeholder do not have the same natural clipboard destination. Treating them alike creates hidden side effects or guesses that only a large manual can explain.

| Approach | Assessment |
| --- | --- |
| Remove the existing refusals | Too small: aggregation and rendering still attach to the parent, and multiple clips remain ambiguous |
| Add exceptions independently for requirements, drawers, projects, etc. | Useful short-term relief, but duplicates ownership rules and increases parser/preview drift |
| Expand `%c` to raw text before parsing | Flexible, but copied routes, directives, checkboxes, and template syntax can change the operation; also conflicts with attachment handling |
| Introduce a different sigil for every placement | More vocabulary for a problem indentation already expresses |
| Resolve each `%c` to a structural owner, then materialize imported content | Best fit: a small teaching rule, shared semantics, and explicit placement |

Org mode is a useful comparator: its capture templates have clipboard/kill-ring insertion escapes and indentation-aware initial content insertion. That demonstrates the value of placing an insertion where it should appear, but Bob has a different contract: routes, task semantics, attachments, and transactional writes. Borrow locality, not arbitrary macro expansion. [Org manual](https://orgmode.org/manual/Template-expansion.html)

**4. Proposed language contract**

Teach this sentence:

> Put `%c` on the row you want to annotate. Put `- %c` where you want the copied notes to go.

This is a design proposal. Exact destination ownership comes from Bob's semantic parser, not from Swift inferring indentation.

**Named row.** `%c` or `%cN` at either permitted edge attaches imported notes beneath the semantic row on that physical line. If the row has authored children, append the clip after those children, before the next sibling. Preserve the current edge rule and `\%c` escape; do not enable mid-sentence interpolation. A task line, ordinary note, requirement, or recognized drawer/container can own notes.

```text
@bob+gap-time
- [ ] Reproduce the issue %c
- Evidence %c2
- **Diagnostics**
  - %c
```

The first request annotates the requirement. The second annotates the note “Evidence.” The third inserts notes into Diagnostics. All three use the same captured value sequence, with `%c2` taking its first two entries. Repeated directives do not consume successive clipboard-history slots.

**Standalone row.** In a note position, `- %c` inserts the materialized note rows at that exact slot, at the slot's depth; it creates no empty wrapper bullet. Preserve the order of surrounding siblings. It has no children of its own: authored children under a standalone slot should produce a targeted diagnostic directing the user to give the row a title.

```text
@bob+gap-time
- Before
- %c2
- After
```

means “Before, the two clips, After.” Existing notebook/task layout normalization still applies where required; the preview must expose any such placement. A standalone slot in a **task-title position** is different: do not silently turn clipboard text into a new task title or a list of tasks. Under a task-list header, add a task title or place the clip under an explicit note container.

**Route-only container.** Preserve `@bob+gap-time %c`. When it has authored children, allow the request to append clipboard notes once to the selected existing task or drawer after those children. It never distributes the clip over every child. A user who wants an exact middle position uses `- %c`; a user who wants several annotations writes several directives.

**Repeated requests.** Allow one directive per owner row and any number of distinct explicit owner rows within the ordinary resource limits. Reject two on the same row with “Use one clip directive on this row; use `%c2` for two clips.” Multi-target capture may place the same material at each explicitly selected target, using existing fan-out semantics and shared file reservations. The preview should state the number of destinations.

**Nested depth.** Apply semantic note nesting, not a fixed prefix of spaces. A clip under a deep requirement must stay beneath that requirement. For notes at the current authored-depth boundary, allow the single generated note layer required by this rule; do not flatten it or introduce arbitrary new authored nesting. This is an intentional relaxation for generated content and needs round-trip/render tests. Requirement-depth limits remain unchanged.

**Imported content.** Clipboard values never re-enter the capture parser. A copied `%c`, `@route`, `[ ]`, `#task`, block ID, or whole-bold title must not create another operation, task, requirement, identity, or drawer. Preserve existing useful Markdown and attachment representations while neutralizing structural hazards at the rendered note-body boundary. Reuse the existing task-text escaping helpers selectively; do not indiscriminately escape links and all formatting. The current clip renderer visibly defuses drawer lookalikes, but that alone does not prove every new nesting context is safe. Test the other structural hazards explicitly. [S7, S8]

**5. Scope I would ship, and deliberate exclusions**

| Context | Recommended treatment |
| --- | --- |
| Current root task, section note, same-line existing-task note, and current clipboard-only forms | Preserve, with the shared owner representation underneath |
| Authored requirements and ordinary child notes under new/existing tasks | Support, including the screenshot verbatim |
| Explicit drawers and note slots inside them | Support; the clip can make an otherwise empty named drawer nonempty |
| Multiple authored notes/requirements with separate `%c` requests | Support; explicit placement, shared snapshot |
| Notebook note bodies and section note positions | Support as notes only, respecting notebook rules |
| New-project task bullets and explicit note sections | Support the row's notes; do not let the old item-wide project guard reject child sites |
| Existing non-close task link with authored note/requirement children | Support child sites; link and note writes stay in the same transaction |
| Existing non-close task link with a header `%c` | Support as one note insertion on the selected existing task, consistent with link-with-notes |
| Root project-creation header and notebook-creation summary | Defer root `%c`: distinguish project task notes, document description, and frontmatter summary explicitly before choosing one |
| Record property values; bare URL/reference queueing | Keep existing restrictions/classification; no implicit field assignment or URL ingestion from clipboard bytes |
| Record note-body insertion | A sensible later adapter, using the same owner model; outside the first delivery |
| Close, toggle, move-only, relationship-only, and clock-only commands | Keep refused where there is no explicit note owner; do not invent Work Log ownership |
| `%t` expansion templates | Keep refused initially; repeating clips across generated rows deserves a separate deliberate contract |
| Free-standing `%c` with no title and no note destination | Do not invent a task title or destination |

The distinction is “can this row own notes?”, not a whitelist of arbitrary capture modes. Yet the initial adapter set remains bounded: core task/note owners, notebooks, project child rows, and non-close links. This already covers substantially more contexts than the screenshot.

Saved draft/template storage should remain separate from `%t` execution semantics. Storing a draft must not read or freeze clipboard content. Restoring a draft with `%c` requests the live clipboard under normal preview rules; changing the `%t` refusal is not necessary for this feature.

**Requirements adjusted explicitly:**

1. Replace “more contexts” with “every implemented note-bearing owner has the same rule,” plus the exclusions above.
2. Add positional `- %c` semantics and per-row multiplicity; these remove ambiguity rather than adding new sigils.
3. Treat relocation of already-accepted child `%c` as a breaking grammar change, not merely a newly valid syntax.
4. Require parser/completion/planner agreement and a stable clipboard identity between reviewed preview and submit.
5. Include a focused presentation change: nested clip placement and one diagnostic, without redesigning the entire capture panel.
6. Keep `%t`, record property substitution, and action-only destinations out of the first delivery. Do not expand the project into a general clipboard-history browser or rich-text editor.

**6. Reliability: separate source content from its placements**

A useful internal representation is an ordered collection of `ClipSite` values containing the directive source range, count, owner identity, placement kind (`append_children` or `splice_notes`), and source order. Owner identity should be a semantic node within the parsed item, not a byte offset guessed after rendering. Byte ranges remain useful for diagnostics and editor highlighting.

It is not necessary to rewrite every capture node into a new general-purpose AST. Extend the existing authored-node representation or add stable node indices and a clip-site side table. Resolve owner capabilities in one pure routine shared by execution parsing, editor parsing, and completion. Keep vault-dependent target resolution in the planner. The current requirement resolver is a useful local precedent for shared execution/editor semantics. [S2, S3]

A reliable sequence is:

1. Parse and resolve all clip sites, including children, without accessing the clipboard.
2. Validate structural ownership and all destinations; compute the largest requested history count across **all sites**, not just `ParsedCaptureText.clip`.
3. Lazily obtain the existing invocation-wide snapshot once. `%c` sites use the same live value; `%cN` sites use prefixes of one agreed newest-first sequence.
4. Classify each distinct value once where practical, reserve attachment/snippet destinations once, and render separate note placements at their resolved depths.
5. Assemble the final ordered task/note blocks, applying existing requirement/Notes-drawer and project-section rules.
6. Validate any preview expectation and existing read/source guards, then commit the aggregate batch with rollback of newly created files on failure.

`--dry-run --no-clip` must still resolve and display every site's ownership with an unread placeholder, make zero clipboard/history calls, and create no files. `capture-parse` and completion remain content-blind. Ordinary dry runs may read because the explicit `%c` requests it, but must not persist attachment/snippet files.

Keep `--clip` as the equivalent of an item-root request, never “apply to every descendant.” Preserve its current top-level batching and duplicate behavior unless a separate change is explicitly chosen. A new ownerless root must get a targeted error rather than silently selecting a child.

Retain existing attachment limits, content checks, deduplication, provenance, and cleanup. Add a bounded total rendered-output/placement budget if repeated sites can multiply output unreasonably; never silently truncate clipboard values. A failed provider or unreadable attachment aborts the capture and preserves the draft. Intentionally repeated note placements are not deduplicated away just because the underlying file bytes are shared.

An empty or whitespace-only clipboard should produce a recoverable “Clipboard is empty” refusal, with no empty note, drawer, or partial capture. Insufficient history must retain an explicit count/provider failure instead of quietly capturing fewer entries. Treat both as previewable failures at the affected sites, and keep the whole draft atomic.

**Preview-to-submit identity.** The Mac already polls pasteboard changes, only while appropriate, and re-previews authorized clip drafts. Preserve this. Apple's `changeCount` describes pasteboard ownership changes; it is a useful refresh signal, not a content-identity guarantee for file bytes or history-provider changes. [S10; Apple documentation](https://developer.apple.com/documentation/appkit/nspasteboard/changeCount)

For the Mac's reviewed preview, have Bob return an opaque clipboard expectation derived from the ordered selected values, requested counts, and attachment content identities. Submit passes that expectation back. Bob re-reads once, compares before mutation, and commits that verified in-memory snapshot. A mismatch writes nothing, retains the draft, and refreshes the preview with “Clipboard changed. Review the updated preview.” Require a fresh deliberate Capture action after a mismatch. Do not automatically retry the write with new content.

Bind client-side evidence to the exact draft, grammar, and Bob process identity. Exclude volatile display metadata such as history age, read timestamps, and generated snippet filenames from the clipboard identity. The expectation guards clipboard material, not every possible vault-state change; existing vault read guards remain necessary. Direct CLI use without a reviewed preview can retain “read once at invocation” semantics.

This hash-guard design avoids a new persistent clipboard cache. Bob's meeting-notes flow already passes a SHA-256 expectation and handles `notes_changed`, so the interaction has a local precedent, though general `%c` must also cover histories and attachment bytes. [S11]

**7. The presentation should make ownership visible**

A conceptual preview of the screenshot should look like this; the copied text is illustrative:

```text
bob  ›  Gap time

  ◇ Fix issue
      Clipboard · 1 clip
      Cannot calculate gap after the paused session…

                                      Capture
```

The requirement uses the existing mark and ink. Clipboard material sits under its owner, with a small clipboard icon and secondary caption. A thumbnail belongs at that same indentation. Several clips expand in place in newest-first order. Long text can fold to a few lines with a count and disclosure; “View Markdown” remains the exact-byte view. No new full-width warning card is needed for a normal annotation.

Use the existing Clip card's attachment summaries, previews, and history provenance. Change its hosting from “one card per item” to “one presentation per site.” Do not identify clip rows by text equality: two notes can legitimately have identical content at different depths. Bob should report site identity and destination/row association so each surface can render a clip exactly once. [S9, S10]

Completion copy should identify the effect before execution:

- On a requirement: “Clip — Add clipboard notes under ‘Fix issue’.”
- At a standalone slot: “Clip — Insert clipboard notes here.”
- On a named drawer: “Clip — Add clipboard notes to Diagnostics.”
- For a count: “Current clipboard + 2 recent clips,” retaining the actual count meaning.

These are proposed strings; Bob owns them. A candidate must be valid after insertion or carry a specific disabled explanation. Dynamic destination or provider errors can still occur later, but there should be no deterministic syntax refusal that completion could already have known.

Replace the duplicate screenshot error with one short, range-linked diagnostic. Keep one source of failure presentation; expose Copy Diagnostic as a secondary detail action. A provider failure can offer “Refresh preview.” A syntax failure should offer a meaningful edit, not a Retry that simply resubmits the same invalid draft. A parse-invalid draft must not write; keyboard Capture and the button must agree. Keep still-valid preview items visible only if visibly marked as noncommittable while the aggregate draft is invalid.

Apple recommends feedback near the affected content, accessible signals beyond color, and concise errors that explain recovery. The specific nested design above is my inference from that guidance and Bob's existing visual vocabulary. VoiceOver should announce the owner and clip count; dynamic preview updates should not repeatedly steal focus. [Feedback](https://developer.apple.com/design/human-interface-guidelines/feedback), [Writing](https://developer.apple.com/design/human-interface-guidelines/writing)

**8. Integration and compatibility**

The core work belongs in bob-cli. `decisions:mac-capture-is-a-thin-client` rules out a Swift grammar patch. Extend the execution/editor shared resolver first, then planning, then Bob-authored JSON and completion, then Mac presentation.

Key change surfaces:

| Surface | Required change |
| --- | --- |
| `capture_language/directive.rs`, `model.rs`, `line.rs`, `item.rs`, `editor_parse.rs` | Retain directive sites and assign ownership; stop aggregating child clips into the item root |
| Requirement/drawer/project/notebook resolvers | Admit note-bearing owners and standalone note slots; retain existing semantic distinctions |
| `capture/plan.rs` and specialized planners | Collect all sites, broaden only the applicable guards, place content at the owner |
| `capture_clip/*`, `capture/commit.rs`, `capture/attachments.rs` | Reuse one snapshot and reservations; handle multiple placements without duplicate file writes or provenance |
| `capture_parse.rs`, `capture_complete/directives.rs`, capture output types | Report source/owner information; share refusal rules; expose the expectation capability |
| Mac CaptureCore models/presentation and panel | Decode optional site collections, render at owner locations, guard submit, deduplicate diagnostics |

An additive JSON collection such as `clips` can expose ordered site outputs while the legacy `clip` field remains truthful for an existing root-only request. Do not stuff multiple unrelated sites into legacy `clip.entries`: that field already represents clipboard history. New clients should prefer the new collection and fall back to `clip`. Older clients must not interpret child placements as root clips; capability-gate the new semantic behavior and provide a clear update message when necessary. Keep output `schema_version` stable only if decoding remains compatible; increment the grammar revision for changed meaning and follow existing capability checks.

The most important compatibility case is currently successful `Task\n- Evidence %c`: it will change from a sibling root note to a child of Evidence. Advertise that change explicitly and show the old-behavior spelling `Task %c\n- Evidence`. There must not be one rule for previously accepted children and another for formerly rejected children; that would preserve the very inconsistency this feature should remove.

The proposal extends the item-wide prohibition in `decisions:capture-bullets-mirror-the-task-block`; it preserves that decision's rejection of implicit spreading over every note. It also extends the note-bearing contexts of `decisions:existing-task-links-carry-notes`. It respects `decisions:drawers-keep-their-names`, `decisions:notebook-routes-write-notes`, and requirement ownership. `%s/%z/%p` line ownership in `decisions:capture-task-directives-are-line-owned` is a useful precedent, not evidence that `%c` is already line-owned.

Ship through the normal release train, mark the behavioral break with `!`, and do not hand-edit Cargo versions or CHANGELOG. A release number or calendar date is not a substitute for capability negotiation. Mac changes must compile and pass the repository's portable and macOS checks; the exact pushed macOS SHA must go green. No Swift changes were made in this research.

**9. Evidence needed before calling the implementation done**

| Test family | Acceptance evidence |
| --- | --- |
| Screenshot | Parser, completion, dry run, and commit agree; requirement child receives the content in the intended safe representation |
| Ownership | Named notes, root tasks, requirements, deep requirements, drawers, notebook notes, project child tasks, and non-close links all place correctly |
| Ordering | Explicit siblings before/after a standalone slot stay ordered; suffix content follows authored children; layout normalization is visible |
| Multiplicity | Same row duplicates refuse; distinct rows work; counts 1/2/3 share one live read and one maximum history read |
| No clipboard access | Parse, completion, and `--no-clip` make zero provider calls even with many sites |
| Empty or short source | Empty/whitespace content and insufficient history refuse clearly without empty nodes or partial writes |
| Data stays data | Clipboard values containing `%c`, routes, checkboxes, `#task`, bold drawer titles, IDs, code fences, and Unicode do not create capture semantics |
| Attachment integrity | Two sites can reuse one saved file; file changes/disappearance, missing history, and later-item failures do not leave partially captured notes or orphaned new files |
| Preview guard | Change live text, history values, or attachment bytes after preview; submit refuses without writes; metadata age alone does not invalidate |
| Compatibility | Old root forms keep meaning; old child-hoisting behavior changes intentionally; escaped and mid-line literals stay literal |
| Client lifecycle | Stale async responses, hide/reopen, focus loss, clipboard changes, and double Capture preserve correct evidence and one-write behavior |
| Presentation | One diagnostic per failure; every clip has an owner; no duplicate content; light/dark, narrow width, long titles, and VoiceOver remain usable |
| Exclusions | Templates and action-only commands retain clear targeted refusals; clipboard text never fills a missing task title |

Use fixture vaults and deterministic providers for these tests, including at least one injected write failure. A handful of parser unit tests is insufficient because the observed bug crosses the parser/planner boundary. Conversely, no production-vault trial or broad grammar rewrite is needed to demonstrate correctness.

The main uncertainty is effort, not the user-facing rule. The item parser and planner have many specialized paths, and Mac presentation currently assumes one clip per item. A complete estimate needs an implementation spike across one requirement, one drawer, and one project child plus the protocol model. Root project descriptions, record bodies, and `%t` should not be used to delay the coherent initial scope.

**Source index**

These repository links pin the locally inspected revisions; no peer reports were read. External sources are primary documentation, accessed 2026-12-01.

- **S1:** [Directive collection/resolution](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/capture_language/directive.rs) and [item-wide aggregation](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/capture_language/line.rs#L193).
- **S2:** [Parsed item and authored-child models](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/capture_language/model.rs#L838), [shared requirement resolver](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/capture_language/req_bullets.rs).
- **S3:** [Execution item resolution](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/capture_language/item.rs#L3940), [editor resolution](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/capture_language/editor_parse.rs#L3135).
- **S4:** [Capture planner, snapshot, assembly, and multi-note guard](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/capture/plan.rs), especially `ClipSnapshot`, `assemble_capture_block`, and `plan_multi_note_sub_bullet_item`.
- **S5:** [Project-note clip refusal](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/capture/project_note.rs#L19), [existing multi-note refusal test](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/tests/cli/capture/note_bullets.rs#L355).
- **S6:** [Directive completion policy](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/capture_complete/directives.rs#L250).
- **S7:** [Clipboard classification and limits](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/capture_clip/plan.rs), [clip rendering](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/capture_clip/render.rs).
- **S8:** [Structural text escaping helpers](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/task_text_escape.rs), [guarded commit and file rollback](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/capture/commit.rs), [attachment provenance](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/capture/attachments.rs).
- **S9:** [Clip JSON compatibility constraints](https://github.com/bobs-org/bob-cli/blob/125ba7fce9e8f9f6eae184b8a85ab3939c7d1b66/src/native/capture_clip/model.rs), [Clip card](https://github.com/bobs-org/bob-mac-capture/blob/bab65923995723fef84e9f259819a0e56226fb79/Sources/BobMacCapture/ClipCardView.swift).
- **S10:** [Mac preview lifecycle and polling](https://github.com/bobs-org/bob-mac-capture/blob/bab65923995723fef84e9f259819a0e56226fb79/Sources/BobMacCapture/CapturePanelModel.swift), [error and preview rendering](https://github.com/bobs-org/bob-mac-capture/blob/bab65923995723fef84e9f259819a0e56226fb79/Sources/BobMacCapture/CapturePanelView.swift#L1293), [clip authorization from Bob spans](https://github.com/bobs-org/bob-mac-capture/blob/bab65923995723fef84e9f259819a0e56226fb79/Sources/CaptureCore/CaptureModels.swift#L455).
- **S11:** [Meeting-notes expected SHA request](https://github.com/bobs-org/bob-mac-capture/blob/bab65923995723fef84e9f259819a0e56226fb79/Sources/CaptureCore/MeetingNotesModels.swift#L31), [changed-content handling](https://github.com/bobs-org/bob-mac-capture/blob/bab65923995723fef84e9f259819a0e56226fb79/Sources/CaptureCore/MeetingNotesSession.swift#L524).

**Recommended solution**

Implement **structural, row-owned clipboard capture**: `%c` annotates its row, `- %c` inserts notes at an explicit position, and route-only existing-task requests append once to that container. Use one shared owner resolver, one invocation-wide clipboard snapshot, and the existing transactional attachment/write machinery. Extend the note-bearing contexts together; keep templates, scalar properties, ambiguous creation headers, and action-only commands outside the initial scope.

Make the grammar change explicit, make the preview show the real nesting, and guard reviewed clipboard identity at submit. This answers the screenshot without a workaround, repairs a misleading existing behavior, and makes the feature feel consistent and calm as it grows.
