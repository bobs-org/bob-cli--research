# Require a destination for URL capture: enforce a deliberate choice, preserve an inbox escape

Independent research by **cdx**, 2026-12-09, for `bob.md#^require-target-file-for-url-capture`.

**Recommendation:** improve the existing File under interaction so a new reference captured in the Mac panel cannot silently use its default parent. Require an explicit destination choice, accept existing equivalent routing forms, and retain a clearly labelled **Inbox — file later** choice. Implement the enforcement in Bob's capture planner/commit boundary, activated by the panel through a capability-gated internal argument. Keep Google Keep and ordinary command-line defaults unchanged. This is a qualified endorsement of the task's goal, with a deliberate relaxation of its implied ban on inbox filing.

The task retrieved read-only through `bob query` says:

> #task Start requiring `@foo` token with URL captures from the capture panel!

Its child explains that Google Keep URLs may continue using `gkeep_inbox`, while panel URLs that create reference notes should specify their area/project. That is the complete requirement relevant to this investigation; no separate implementation plan was supplied. I did not consult the other swarm researchers' reports, chats, or findings.

The investigation inspected bob-cli at `e26c249b36cc40999c35a16d48a8cf69ffcd7b96` and bob-mac-capture at `80f97e5868fc743affc96f00fedd7f56b5a09b81`, read the relevant SASE decisions through audited memory reads, and ran 14 isolated offline capture probes using the installed `bob 0.8.0`. The probe binary's version does not prove that it was built from the inspected commit, so source inspection and observed behavior are reported as separate evidence. No production vault writes, reference downloads, app deployment, or source changes were performed.

**The present behavior is already close to the desired experience.** A qualifying bare URL is a reference intent. Capture stages a durable job, and its worker creates the reference; failed clipping falls back to a URL task in the selected parent. `URL @route`, `@route URL`, a plain draft-wide `@@route`, and CLI `-r route` already select the parent. Aliases resolve to canonical routes. With no selection, Bob assigns `mac_inbox`. The planner preserves the distinction as `ref.parent.source = explicit | global | default`. The relevant code is [plan_ref_item](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/src/native/capture/plan.rs#L2722), with the user contract in [Saving links to your reading queue](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/docs/capture.md#L1772).

The Mac app already auto-opens **File under** for a single reference that would queue using the default parent. Its current list includes inboxes, areas, and projects; it puts the last-used parent first, then `mac_inbox`. Accepting a row appends the canonical ` @route` to the draft. Escape dismisses the list, preserves the bare URL/default inbox, and suppresses reopening for that URL. Batches do not auto-open this picker, and existing-library hits do not need it. These are explicit behaviors, not guesses from the UI: see [CaptureRefFileUnder](https://github.com/bobs-org/bob-mac-capture/blob/80f97e5868fc743affc96f00fedd7f56b5a09b81/Sources/CaptureCore/CaptureRefFileUnder.swift#L1), [the panel implementation](https://github.com/bobs-org/bob-mac-capture/blob/80f97e5868fc743affc96f00fedd7f56b5a09b81/Sources/BobMacCapture/CapturePanelModel.swift#L28039), and [the Escape/acceptance tests](https://github.com/bobs-org/bob-mac-capture/blob/80f97e5868fc743affc96f00fedd7f56b5a09b81/Tests/BobMacCaptureTests/CaptureFileUnderPanelTests.swift#L8).

Consequently, another optional picker or a stronger placeholder would largely reproduce existing functionality. The substantive change is that dismissing a suggestion must no longer count as permission to file implicitly, and batches must obey the same requirement.

**The task addresses a workflow preference, not a broken reference invariant.** An inbox is already a supported parent. A modern reference's reading task lives in its parent note, while the reference contains a managed embed; moving that task must also update the reference's parent and embed. The governing rule is `decisions:reference-parent-is-projected-eagerly`. Thus routing at capture can reduce later filing work, but automatic inbox filing is not inherently data corruption, nor does a required destination guarantee that the destination is meaningful. A user can mechanically select the same broad project every time.

The plausible benefit is making the relationship between a reference and current work explicit while the reason for saving it is fresh. It may also prevent an absent-minded Return from creating material Bryan did not intend to leave in the inbox. Those benefits are plausible design judgments, not measured results. I did not measure Bryan's capture abandonment, inbox aging, reference reading rate, or accuracy of early categorization.

The main cost is requiring organization while the user is trying to capture. GTD's own description separates collecting material from clarifying it and organizing it. That supports retaining a legitimate deferred-filing path; it does not prove that every individual should use an inbox for every link. [David Allen Company, What is GTD](https://gettingthingsdone.com/what-is-gtd/). Usability heuristics likewise support preventing unintended actions while preserving clear exits and recognizable choices. They support a visible destination picker more directly than memorizing a mandatory token. These are general design principles, not a controlled study of Bob. [Nielsen Norman Group, 10 Usability Heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/).

If the real concern is excessive acquisition of unread references, requiring a project is only a weak proxy. It can relocate the backlog without reducing it. I would not expand this task into quotas, automatic priority changes, required justifications, or new review machinery. First make the destination decision intentional and observe whether it helps.

| Approach | Benefit | Principal cost | Assessment |
| --- | --- | --- | --- |
| Keep the present optional picker | Minimal friction; already implemented | Escape and batch capture retain silent default filing | Reasonable if inbox filing is intentional; does not satisfy the requested change |
| Require a literal local `@foo` and prohibit inboxes | Strongest interpretation of the task | Rejects equivalent routing, interrupts uncertain captures, can encourage arbitrary filing | Too rigid as the default recommendation |
| Require a deliberate parent, including explicit inbox | Eliminates implicit filing while preserving capture when categorization is uncertain | Does not guarantee every reference is filed outside an inbox | Recommended compromise |
| Infer the parent from URL/domain or last-used destination | Fewer keystrokes | Wrong destinations can appear plausible; a domain is not a project | Suggestions may help; inferred acceptance should not satisfy the requirement |
| Make the user fix every reference after capture | Keeps collection fast | Repeats the current deferred work | An alternative if the new friction proves worse than the backlog |

**The recommended requirements differ from the task in specific ways.** These should be accepted as product choices rather than hidden in implementation details.

| Requirement adjustment | Recommended rule | Reason |
| --- | --- | --- |
| Replace literal-token enforcement | Require a valid chosen parent; accept leading/trailing `@route`, plain `@@route`, aliases, and CLI `-r` when the same validation is invoked | Existing syntax already expresses the same intention |
| Relax the implied prohibition on inboxes | Permit a deliberately chosen `@mac_inbox`, labelled **Inbox — file later**; retain other currently valid explicitly named inbox parents | Avoid turning uncertain categorization into lost or arbitrarily filed captures |
| Define the trigger narrowly | Require the choice only for reference items that would create a new job | This matches “URLs which create ref notes” and avoids asking users to categorize no-ops |
| Preserve the named surface boundary | Panel requests enforcement from Bob; ordinary CLI defaults remain compatible | The task names the panel and explicitly exempts Keep; a global CLI break is extra scope |
| Preserve existing non-reference meanings | Ordinary URL-containing tasks, excluded URLs, `-R`, notebook notes, record fields, and disabled URL routing keep their existing behavior | Detect semantic reference creation, not strings containing `http` |
| Apply the rule to the complete draft | Every new reference job in a batch needs a choice; one missing choice prevents every mutation in that submission | The existing capture contract is all-or-nothing |
| Make Escape unambiguous | Dismiss/back out without choosing; keep the draft and leave the choice unresolved | Escape must not silently select the inbox |
| Avoid retroactive enforcement | Existing jobs and existing references remain readable and processable | This is a new-capture rule, not a migration |

Allowing explicit inbox capture is the largest departure. If Bryan's actual goal is **zero new panel references in any inbox**, that alternative must reject dynamically recognized inbox parents, including their aliases, and remove them from this picker. Merely rejecting the string `mac_inbox` would be insufficient. I do not recommend that stricter rule without evidence that the explicit-inbox compromise fails; it sacrifices fast deferred capture and treats a valid existing parent as forbidden on one surface.

**Offline probes confirmed the relevant boundaries.** Each invocation used `capture --dry-run --no-clip`, a temporary fixture vault, isolated state/cache locations, and a missing config file to select documented defaults. All fixture notes remained byte-for-byte unchanged and no pending job files were created. These are observations of existing behavior, not acceptance tests for a feature that has already been implemented.

| Probe | Observed result |
| --- | --- |
| Bare `https://example.com/post` | Reference, would queue, parent `mac_inbox`, source `default` |
| URL with trailing `@sase` | Reference, parent `sase`, source `explicit` |
| Leading `@bob-cli URL` with a project alias | Reference, canonical parent `bob`, alias `bob-cli` |
| Plain `@@sase` followed by a URL | Reference, source `global` |
| CLI `-r sase URL` | Reference, source `explicit` |
| Explicit `URL @mac_inbox` | Reference, source `explicit`, kind `inbox` |
| Bare `URL %l` | Reference requesting listen, still default parent |
| `-R URL`, or a default-excluded GitHub URL | Ordinary task |
| `URL @missing` | Usage failure, exit 2, with resolver guidance |
| URL routed to a notebook fixture | `notebook_note`; no reference job |
| Ordinary task plus an unrouted URL | Mixed task/reference batch; reference uses default inbox |
| Bare URL first, same URL later with `@sase` | First item would queue in inbox; second is an unchanged duplicate |
| Routed URL first, same URL later bare | First item would queue in `sase`; second is an unchanged duplicate |

The duplicate ordering matters. A route on a later duplicate does **not** repair the earlier job-producing item. The proposed validation must identify the item that actually queues. It should reject the first version of that two-item example and allow the second. Do not silently adopt a later duplicate's route or change deduplication as part of this task. The planner assigns library/spool/draft verdicts once per batch in [assign_ref_verdicts](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/src/native/capture/plan.rs#L2282).

The notebook case is another reason not to implement a URL regular expression in Swift. Bob intentionally lets notebook routing claim its own meaning before reference creation. A missing-parent rule should run after semantic classification, while `parent_notes::resolve_parent` remains the authority on eligible reference parents and alias ambiguity. [Parent resolver](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/src/native/parent_notes.rs#L1).

**Implementation should reuse the existing planner and picker.** The core predicate is small:

```text
needs_parent_choice(item) =
    item is a reference
    AND its final offline verdict would queue a job
    AND its parent source is default
```

Today the queueable verdicts are `not_found`, `legacy`, and `unknown`. Existing-library, intake, pending/clipping, and same-draft duplicate hits queue nothing and should not ask for a new parent. An unavailable library check (`unknown`) still requires a choice because it may create a job. A URL that is already known should remain unchanged even if the draft supplies a different parent; changing an existing reference's parent belongs to the existing reparent operation.

Compute a structured list of unresolved reference items from the planner's actual classifications, expanded templates, and verdicts. Include item identity/location and a usable message, and distinguish a missing choice from an invalid explicit destination. The live preview can return the proposed capture alongside this additive obligation report, with copy such as **Choose where this reference belongs**. It should not advertise a ready-to-submit implicit inbox result in the enforced panel flow. The lexical `capture-parse` response can continue exposing parent provenance; it should not acquire a vault/library scan merely to decide whether a duplicate needs filing.

Add a hidden internal guard argument, provisionally `--require-ref-parent-choice`, to the real capture call. When requested, Bob recomputes the report for the submitted draft and refuses with a stable typed code, for example `ref_parent_choice_required`, if any item is unresolved. The refusal must occur before clipboard saves, job enqueue, note writes, or worker launch. The existing `--require-inbox-route-choice` and structured error reporting provide a close precedent: see [the guard boundary](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/src/native/capture/mod.rs#L445) and [the typed choice error](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/src/native/capture/output.rs#L8681). Keep naming and wire details provisional until implementation review; a new generic policy framework is unnecessary.

This arrangement preserves the requested panel-only policy without making Swift an independent parser. The app renders Bob's obligation, lets the user choose from cached Bob targets, inserts the existing route syntax, and submits one aggregate draft. The final guard remains authoritative when Return beats the preview, the draft changes, or a library hit disappears between preview and submission. No stale preview should authorize an unguarded write.

For the single-URL picker, reuse its current canonical-route insertion and alias-aware filtering. Make **Inbox — file later** a clear secondary choice rather than the automatic selected fallback. Selecting a row edits the draft and refreshes the preview; it should not also launch capture in the same gesture. Existing explicit routes need no extra confirmation dialog. Escape dismisses the list and returns to the draft; attempting to submit with the obligation unresolved brings back the actionable choice instead of clearing or losing the draft.

For batches, show all missing destinations and offer to fix the first unresolved item with the same picker. Insert at the item location Bob reports, not blindly at the end of the whole draft. A later enhancement may support selecting one parent for several reference items, but correctness for mixed batches is required immediately. Users can already type `@@route` for a shared destination. Do not automatically insert it into a mixed task/reference draft: its scope includes other eligible items and could unexpectedly reroute ordinary tasks. Templates require Bob-provided source mapping or an actionable reference to the expanded row; the app must not invent a second template parser.

**Compatibility requires explicit attention.** Bob and the app ship independently. The current process client warns that older Bob executables may treat unknown flags as task text. Therefore do not optimistically send the new argument or retry without it after a guarded failure. Advertise positive support through an additive protocol field, cache it by executable identity, and ensure support is known before any enforced submission. If the executable is too old, explain that this feature requires an updated Bob and keep the draft; do not silently weaken the promise. The existing client demonstrates capability gating, but its fallback policies should not automatically be copied for this stricter guarantee. [BobProcessClient capability and guard handling](https://github.com/bobs-org/bob-mac-capture/blob/80f97e5868fc743affc96f00fedd7f56b5a09b81/Sources/CaptureCore/BobProcessClient.swift#L2240).

Deploy the additive backend support first, then the app that requires it. No universal URL-routing configuration switch, new public subcommand, or grammar fork is needed. The hidden argument fits `cli_rules.md`'s exception for internal subprocess arguments. If implementation instead changes existing CLI/JSON behavior incompatibly, follow the project's breaking-change marking and release-train policy; do not hand-edit Cargo versions or the changelog.

Keep Google Keep's existing independent parent selection: note-level route, `-P`, eligible TTY prompt, then `gkeep_inbox`. Its import need not invoke the panel's guard. [select_keep_parents](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/src/native/gkeep/pull.rs#L1242). Keep the legacy spool reader's source-based parent fallback as well; removing it would strand old jobs for no benefit to future panel validation. [Job effective_parent](https://github.com/bobs-org/bob-cli/blob/e26c249b36cc40999c35a16d48a8cf69ffcd7b96/src/native/ref_jobs/spool.rs#L114).

The governing decisions constrain this design directly: `decisions:mac-capture-is-a-thin-client` leaves semantics and writes in Bob; `decisions:capture-sigils-say-where-what-how` favors existing `@` routing; `decisions:reference-parent-is-projected-eagerly` preserves reading-task residence; `decisions:references-are-ingested-at-birth` leaves ingestion with the existing worker/locks; and `decisions:capture-keystrokes-have-latency-budgets` rules out new per-keystroke vault walks. The added predicate is linear in the already parsed items and reuses existing verdict work and target caches. That is a design cost estimate, not a performance measurement: implementation still needs the required before/after lane benchmarks, including Mac acceptance.

**Verification should target real failure modes.** Backend coverage should exercise every accepted route form and alias, `%l`, missing versus invalid parents, queueable versus unchanged verdicts, duplicate ordering, expanded templates, and mixed batches. A failed guarded batch must leave notes, clip assets, and job queues unchanged and must not start a worker. Tests should also prove that the unguarded CLI and Keep retain their defaults, legacy pending jobs still drain, and notebook/record/task classification remains intact.

Mac coverage should exercise Escape followed by submit, Return before analysis completes, a changed draft while a picker is open, missing/stale target caches, both single and multiple URLs, and insertion next to `%l` without altering URL bytes. Capability tests must cover fresh startup, old Bob, executable replacement, and refusal without an unguarded retry. Refresh the existing File-under fixtures/tests rather than leaving their old Escape-default assertions in place. App changes need compiled macOS targets and the required exact-SHA CI verification; this research did not run the Mac UI or compile a proposed implementation.

Update the capture and Mac-facing documentation together. There is already a relevant documentation inconsistency: `docs/ref.md`'s URL-routing section still broadly says global destinations and forced flags retain task behavior, while the capture guide, current code, and probes allow plain `@@route` and `-r` for references. Resolve that wording while documenting the new policy so the rejection message teaches the actual accepted forms. This is an implementation-related correction, not evidence that the probed routing paths are broken.

The uncertainty is primarily behavioral: will the additional choice save more filing effort than it costs in interrupted captures? A short personal trial should look at how often explicit inbox is chosen, whether useful links are abandoned, and whether early filing is later corrected. Those observations can be manual; this task does not justify building telemetry. Frequent explicit inbox use is evidence about the workflow, not automatically a reason to remove the escape.

**Recommended solution:** require an intentional parent for each *new reference job* submitted from the Mac capture panel, using the existing File under picker and Bob-owned validation. Accept current routing syntax, preserve explicit **Inbox — file later**, exempt no-op references, and enforce the rule on the complete batch immediately before mutation. Keep Google Keep, ordinary CLI defaults, ingestion, deduplication, and old jobs compatible. This addresses accidental unfiled references with a small extension of an existing interaction, while avoiding an unconditional categorization barrier at the moment of capture.
