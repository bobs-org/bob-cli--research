# Fresh capture and a coherent percent-directive family

Independent research by **cdx**, 2026-11-29.

**Recommendation:** adopt `%f`, `%f0`, `%s[N]`, `%z<when>`, and `%p[N]`. Make `%f` an explicit “reviewed now, commit to Next” gesture and `%f0` its Ready/P0 alternative. Keep the existing freshness evaluator, scheduling rules, snooze engine, and configured priority ladder. Put parsing, validation, descriptions, and completion in bob-cli; let Mac Capture render the results. Use a bounded compatibility migration and explicit conflict rules rather than changing several task semantics along with their spelling.

This is a research and design recommendation, not an implementation or an approved SASE implementation plan. No product files or live vault data were changed. I did not consult the other swarm researchers, their reports, or their transcripts.

## Evidence and scope

I inspected bob-cli at `0b5ea0fd569620aab3cb6f300092a311732d76bf`, capture grammar revision **34**, and bob-mac-capture at `b897b88d4b4df5de7ce2bf6f61ad392cc8deae72`. I read the decisions roster and the governing records through audited SASE memory reads. Sources below link to the inspected revisions, so later implementation changes do not silently alter this report's evidence.

I also ran 14 small probes against the installed `bob 0.6.0`, which reported grammar 34: seven `capture-parse` calls, three `capture-complete` calls, and four `capture --dry-run` calls. They used a disposable vault and configuration under the current workspace, an injected UTC clock, a fixed priority-roll seed, and no clipboard reads. The installed binary's exact build SHA was not established; these observations corroborate, rather than replace, the checked-out source. I did not compile Rust or Swift, run the full test suites, inspect Bryan's live priority settings, or test the Mac UI interactively.

The governing constraints are:

| Decision | Consequence for this feature |
| --- | --- |
| `decisions:capture-sigils-say-where-what-how` | `%` is already the “how” family; adding these modifiers strengthens an existing grammar rather than adding another sigil. |
| `decisions:mac-capture-is-a-thin-client` | Bob owns syntax, completion, previews, and writes. No Swift parser or client-side date arithmetic. |
| `decisions:task-lanes-are-sticky` | Next need not have a Today link. Blocked overrides lanes; do not invent a hidden remembered Next state. |
| `decisions:ready-is-freshness-gated` | Review membership remains computed. Write the existing confirmation date, not a stored “skip review” flag. |
| `decisions:task-decay-is-one-ladder` | Creation confirmation is not a counted keep and must not manufacture a Rotten Log event or keep streak. |
| `decisions:recurring-occurrences-walk-when-due` | Recurring tasks are not freshness-stamped; PRE/POST checklist review cannot be suppressed by a stamp. |
| `decisions:unblocked-tasks-resurface-as-ticklers` | Blocking and later recovery can bring a confirmed task back for review. Freshness is not a promise of permanent invisibility. |
| `decisions:bob-cli-releases-ride-a-daily-train` | Ship through the normal train; mark contract breaks with `!`; do not manually change package versions or CHANGELOG. |

## What exists today, and why it matters

**Freshness is confirmation, not creation time.** `[fresh:: YYYY-MM-DD]` records the local calendar day a person last confirmed a task. Ordinary new captures deliberately omit it. A regression test pins that behavior. Next and Pending normally use their lane cadence, default one day; ordinary Ready uses task `refresh`, then resident-note `task_refresh`, then the configured interval, default seven days. A task stamped today is outside those due-review groups today, but returns when its applicable cadence expires. “Not right away” therefore means a calendar-day rule, not a 24-hour timer. A task captured shortly before midnight can return shortly afterward. [Freshness contract](https://github.com/bobs-org/bob-cli/blob/0b5ea0fd569620aab3cb6f300092a311732d76bf/docs/freshness.md), [creation regression](https://github.com/bobs-org/bob-cli/blob/0b5ea0fd569620aab3cb6f300092a311732d76bf/tests/cli/capture/freshness_stamps.rs#L268).

The phrase “creation never stamps” needs a deliberate new exception: **ordinary capture remains unconfirmed; explicitly choosing `%f` confirms at creation**. This is a human gesture, not automatic confirmation. There is already a practical precedent: a new snoozed capture is raised to Next and gets a fresh stamp. My dry-run of `Fix sink z:19` produced a new `[*]` task with `[fresh:: 2026-11-29]` and a Snoozed row. Do not turn `%f` into a reason to stamp every new task. [Snooze mutation contract](https://github.com/bobs-org/bob-cli/blob/0b5ea0fd569620aab3cb6f300092a311732d76bf/docs/snooze.md#mutations).

**Next, Ready, priority, and Today are different dimensions.** Next is `[*]`, Ready is `[ ]`, and P0 is the absence of an explicit configured priority field. “Ready (P0)” is useful user-facing shorthand for the requested result, but P0 is not an additional checkbox status. Next can also have no priority property. Creating Next must not imply adding a Pomodoro link, starting a session, or claiming Today. Blocking still takes precedence. [Capture formatters](https://github.com/bobs-org/bob-cli/blob/0b5ea0fd569620aab3cb6f300092a311732d76bf/src/native/capture/plan.rs#L6059), [priority contract](https://github.com/bobs-org/bob-cli/blob/0b5ea0fd569620aab3cb6f300092a311732d76bf/docs/capture.md#scheduling-and-priority).

**The old markers carry more behavior than their names suggest.** `s:N` is a nonnegative calendar-day offset. Even `s:0` initially creates a checkbox task as Blocked. `$N` chooses the Nth configured level, writes its stored priority value, and rolls a scheduled date in that level's configured window; an explicit `s:N` wins the date and suppresses the roll/log. Bare `$` means level 1. There are no built-in priority levels and `$0` is invalid. Snooze is a future time today, with existing DST and midnight rules, and supports both new tasks and eligible existing tasks. Preserve that scope when renaming it. [Scheduling and priority](https://github.com/bobs-org/bob-cli/blob/0b5ea0fd569620aab3cb6f300092a311732d76bf/docs/capture.md#scheduling-and-priority), [snooze](https://github.com/bobs-org/bob-cli/blob/0b5ea0fd569620aab3cb6f300092a311732d76bf/docs/snooze.md#time-grammar).

**There is already a suitable lexical seam.** `capture_language/directive.rs` recognizes edge `%` tokens with byte-preserving masks and protected ranges. It distinguishes complete, incomplete, unknown, invalid, and escaped occurrences, and permits distinct directive kinds to compose. Schedule, priority, and snooze currently live in the older terminal-marker path. Extending the directive model is preferable to replacing strings in the draft before parsing: textual replacement would obscure original spans, escapes, literal examples, and diagnostic locations. [Directive lexer](https://github.com/bobs-org/bob-cli/blob/0b5ea0fd569620aab3cb6f300092a311732d76bf/src/native/capture_language/directive.rs), [terminal markers](https://github.com/bobs-org/bob-cli/blob/0b5ea0fd569620aab3cb6f300092a311732d76bf/src/native/capture_language/markers.rs).

**Completion has most of the presentation machinery already.** Directive candidates contain `token`, `name`, `summary`, optional `detail`, `disabled_reason`, `replacement`, and `cursor_after`. Bare `%` opens without a selected row. Snooze already suggests upcoming event ends, then relative times, then times used today, validates through the shared clock parser, and deduplicates by minute. Mac Capture already decodes and renders these fields. This is an extension of the current interaction, not a new wizard. [Directive candidates](https://github.com/bobs-org/bob-cli/blob/0b5ea0fd569620aab3cb6f300092a311732d76bf/src/native/capture_complete/directives.rs), [snooze candidates](https://github.com/bobs-org/bob-cli/blob/0b5ea0fd569620aab3cb6f300092a311732d76bf/src/native/capture_complete/snooze.rs), [Mac candidate model](https://github.com/bobs-org/bob-mac-capture/blob/b897b88d4b4df5de7ce2bf6f61ad392cc8deae72/Sources/CaptureCore/CaptureModels.swift#L11123).

## Critique: good consolidation, with two conceptual traps

The consolidation is a good idea. Four mnemonic letters under the existing `%` picker are easier to discover than three unrelated punctuation families. `%p2` also avoids the shell expansion hazard of `$2`, though capture text should still be quoted as usual. A person who remembers only `%` can discover the supported actions and their consequences.

The first trap is coupling “fresh” to “Next.” Confirmation and commitment are conceptually independent. A stamp-only `%f` plus a separate status selector would be cleaner in isolation. I nevertheless recommend the requested default because it is an explicit shortcut for a coherent frequent action: “I already processed this; it is next.” Label it **Fresh → Next**, always expose **Fresh → Ready** beside it, and show the resulting lane in preview. Do not describe it merely as “skip review”: that hides the commitment and encourages Next growth. With default cadence, `%f` may provide only today's relief, whereas `%f0` normally gets a longer interval.

The second trap is calling `%p` “priority” without revealing its date roll. Users may reasonably expect only a ranking label. Retaining existing behavior is the right migration choice, but the menu must say **set priority and roll a scheduled date**, and must show configured windows. Do not silently redefine it into urgency-only priority as part of this work.

“Beautiful” should mean a legible draft, a compact menu, precise previews, and calm errors. It does not require new chips, a modal for every directive, or long-form syntax aliases. The Command Line Interface Guidelines recommend discovery through examples and suggested corrections; that supports a small self-explaining picker and actionable diagnostics here. [CLI Guidelines: discovery](https://clig.dev/#ease-of-discovery).

## Proposed user contract

Use these canonical forms:

| Form | Recommended meaning | Default / validity |
| --- | --- | --- |
| `%f` | Confirm the new task today; choose Next as its ordinary starting lane. | No duration argument. |
| `%f0` | Confirm the new task today; choose Ready with implicit P0. | `0` is the explicit Ready/P0 alternative, not “zero days fresh.” |
| `%s` / `%sN` | Schedule N local calendar days ahead. | `%s` equals `%s1`; retain `%s0` with existing schedule semantics. |
| `%z<when>` | Snooze until a future time today. | Bare `%z` is incomplete and opens time completion; never guess a wake time. |
| `%p` / `%pN` | Select configured priority level N and roll its schedule unless `%s` supplies one. | Preserve bare-marker default: `%p` equals `%p1`; N is 1 through configured count. |

Do not add `%f1`, `%f7`, `%p0`, `%fresh`, or `%schedule` in this change. `%f7` would invite confusion between confirmation and a review interval. `%p0` would introduce a new reset operation into what is supposed to be a spelling migration. Errors can teach `%f0` for a new confirmed Ready task and omission of `%p` for implicit P0.

For new numeric suffixes, require ASCII decimal, reject negatives and overflow, and reject padded forms such as `%s01` and `%p02` with a correction. `%s0` and `%f0` are intentionally valid exact forms. Numeric validation must distinguish an invalid number from an out-of-range configured priority. A known malformed directive must fail, not leak into captured prose. Escaped tokens and code/literal-protected text stay literal.

Canonical examples, using a fixed local date of 2026-11-29:

```text
Fix the capture preview @bob %f
Read the architecture note @dev %f0
Follow up with Maya @job %s
Call the plumber @home %z1530
Explore a replacement keyboard @home %p2
Review the proposal @job %p2 %s7
```

The first two ordinary, unblocked task lines should look like:

```markdown
- [*] #task Fix the capture preview [fresh:: 2026-11-29] [created::2026-11-29]
- [ ] #task Read the architecture note [fresh:: 2026-11-29] [created::2026-11-29]
```

Do not append `fresh` at the very end of the line. Existing task parsers scan a recognized trailing field run; misplaced `fresh` can hide dates, priority, dependencies, or IDs from those parsers. Use `freshness::stamp_fresh`, which already places it before the Tasks suffix and handles duplicate fields and keep/unblocked cleanup. [Canonical placement helper](https://github.com/bobs-org/bob-cli/blob/0b5ea0fd569620aab3cb6f300092a311732d76bf/src/native/freshness/placement.rs#L1).

### Scope and composition

Determine eligibility from the **resolved operation**, not from the mere presence of task text or an `@` token. `%f` is for creation of an ordinary non-recurring task: bare/routed tasks, explicit block-ID tasks, new linked tasks where compatible, task-list rows, and template expansions that resolve to those operations. A reference import may internally create tasks but is not an ordinary task capture for this purpose. Neither are notes, record writes, section bullets, drawers, requirements, navigation, existing-task links, updates, transfers, or session-only actions. Project-note construction should remain excluded in the first implementation: it creates several entities, so “the new task” needs a separate contract before stamping its tracker or children.

Retain the current `%` lexical boundary/protection rules. Document that a directive belongs to its enclosing capture item, not automatically to a child note or requirement. Keep ordinary child prose literal according to the existing protected/ownership rules; specifically test every newly recognized child-edge `%` occurrence. An author must not believe `%f` on a requirement independently confirms that requirement. If a context cannot identify one eligible created task, refuse with a teaching diagnostic. Do not broaden the old aliases' accepted positions during migration.

The following is my recommended first-release conflict policy. It deliberately keeps the surface smaller than every theoretically possible composition:

| Combination | Recommended result |
| --- | --- |
| `%f` plus ordinary route, explicit ID, type, clipboard, requirements, or relations | Allow when the enclosing operation creates one eligible task; only that task is confirmed. |
| `%f0` with a normal route or `@route^id` | Ready/P0 plus today's stamp. |
| `%f` with a new `@route:id` linked task | Allow; the existing link operation owns Today/session effects. Stamp once. |
| `%f0` with a new linked task or session-start suffix | Refuse: choosing Ready conflicts with committing/linking it. Suggest `@route^id` or `%f`. |
| `%f` with `%z<when>` on a new task | Allow as harmless explicit confirmation; snooze already makes the new task Next and fresh. |
| `%f0` with `%z<when>` | Refuse; snooze requires commitment to Next or Pending. |
| Either fresh form with `%s` or `%p` | Refuse in this release; explain the competing creation modes and suggest removing one. |
| `%pN %sM`, in either order | Preserve existing behavior: priority N, explicit schedule M, no random roll or roll log. |
| `%z` with `%s` or `%p` | Preserve the existing refusal. |
| `%f` and `%f0`, or two of any one directive family | Duplicate error, never “last wins,” even if values match. |
| `%f` on any existing-task operation | Refuse, even where that operation already stamps as part of its own behavior. |

**Requirement adjustment:** rejecting fresh-plus-schedule/priority is a recommendation, not an existing rule or something explicitly requested. Confirmation and future deferral can coexist in the data model. But allowing `%f %s7` immediately raises an unresolved question: should it recover to Next, or use the existing Ready recovery? Existing lanes do not survive Blocked, and preserving hidden Next intent would be a much larger change. A “freshness is independent; scheduling wins” alternative is defensible, but then completion must clearly say that `%f` will not create Next and will not restore Next later. I recommend postponing that combination rather than silently choosing those semantics during a spelling migration. This does not prevent ordinary scheduled capture, and snoozed creation already covers the later-today case.

Derived blockers are different from contradictory typed modifiers. `%f` must never bypass an open prerequisite or a blocked project. Preserve the existing dependency/project planner, allow its effective Blocked result, and expose **Blocked · confirmed today** in preview with the reason. The same precedence applies to `%f0`; implicit P0 does not override blocking. Confirmed blocked tasks can later return through existing unblocked/TICKLER behavior. No new “restore the captured lane” field. Dependencies or other genuine operations may have existing promotion side effects; the new directive does not suppress them.

Recurring tasks and PRE/POST checklist tasks should reject fresh capture with an explanation: their review is resolved by completion or occurrence scheduling, not freshness. Merely writing a stamp that has no promised effect is worse than a targeted refusal. Defaults, imports, template expansion, and inline metadata need the same checks after resolution, not only at the initial lexical pass.

## Completion and preview design

Keep the current `%` menu and keyboard behavior. Add compact family rows; show the two fresh outcomes adjacent, rather than hiding `%f0` behind memorized syntax. A useful task-context menu has these new entries among the existing ones:

| Token | Name | One-line summary | Detail when selected |
| --- | --- | --- | --- |
| `%f` | Fresh → Next | Confirm now and put this task in Next | Review returns on the effective Next cadence; no Today link is added by freshness. |
| `%f0` | Fresh → Ready | Confirm now and keep this task Ready | P0: no explicit priority. Show the effective Ready review date when known. |
| `%s` | Schedule | Defer until tomorrow | `%s3` means three days ahead; show the local target date. |
| `%z` | Snooze | Plan for later today | Choose a time; the task becomes Next and waits outside today's Pomodoros. |
| `%p` | Priority | Set P1 and roll its scheduled date | Use the configured label/value and day window; say that `%s` overrides the date. |

The example label P1 is not a hardcoded catalog. If configuration uses different labels or more levels, Bob supplies those actual labels and valid choices. Invalid/missing priority configuration yields a disabled explanation for `%p`, without breaking unrelated directive suggestions.

Typed `%f` shows `%f` and `%f0`; `%f0` selects only the exact valid variant. Typed `%s` offers a restrained set such as tomorrow, two days, and one week, with absolute local dates, while allowing any valid explicit offset. `%s0` remains available but should honestly describe today's scheduled/initially Blocked behavior, not pretend it is `%f0`. Typed `%p` enumerates every configured level with its window. `%p2 %s7` describes the explicit date rather than a random window. Search can match the directive name as well as its letter, but completion must insert only canonical syntax; `%fresh` need not become executable grammar.

Preserve the existing snooze candidate engine. `%z` should move directly into its time field; `%z+` should filter relative suggestions, `%z15` should filter clock times, and meeting-end descriptions should keep their source labels. Candidate insertion may retain the existing normalization to concrete HHMM; relative suggestions therefore bind to the displayed time when accepted. Manually typed `%z+1h` remains relative to the execution clock. This existing distinction should be visible in the preview.

There are three implementation details that determine whether completion feels polished:

1. **Give the value field precedence.** The current generic `%` completion check runs before snooze completion. Without changing ownership, `%z1530` will be treated as a directive-name query and lose its time suggestions. On `%z` at/after the `z`, expose `context: snooze` and a replacement range covering only the value, just as `z:` does today. `%s` and `%p` can keep the existing `directive` context with full-token replacements, avoiding unnecessary new client context types.
2. **Do not insert a space into an unfinished value.** Existing directive completion appends a space in some leading positions and shell rows currently use `nospace: false`. `%z` needs the cursor immediately after the `z`, no inserted separator, a time-menu refresh, and corresponding shell `nospace` behavior. Completed `%f`, `%f0`, and numeric selections can use ordinary spacing.
3. **Use spans and supplied cursor positions exactly.** Replace the entire numeric token when editing `%s12` or `%p2` in the middle. Snooze owns its whole value, including any suffix after the cursor. UTF-8 byte offsets must survive accented text and emoji, with the Mac's existing byte-to-text-coordinate conversion. Never rebuild the surrounding draft from split words.

[Completion dispatch and value ranges](https://github.com/bobs-org/bob-cli/blob/0b5ea0fd569620aab3cb6f300092a311732d76bf/src/native/capture_language/completion.rs#L2268), [shell presentation](https://github.com/bobs-org/bob-cli/blob/0b5ea0fd569620aab3cb6f300092a311732d76bf/src/native/capture_complete/shell.rs#L909).

Bare `%` and bare `%z` should retain `initial_selection: none`: Return submits exactly what was typed, so an incomplete directive gets an honest diagnostic; it must not silently take the first action or snooze time. Tab explicitly accepts a candidate, and Escape dismisses suggestions without changing the draft. Existing disabled rows stay visible with a short reason, cannot insert, and cannot accidentally submit. Retain stable ordering and the existing first-row contract unless a separate usability decision changes it. The W3C combobox pattern supports exploring suggestions without committing them and dismissing with Escape; this is an interaction analogy for the native UI, not a requirement to add web ARIA attributes to Swift. [W3C combobox pattern](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/), [Mac menu behavior](https://github.com/bobs-org/bob-mac-capture/blob/b897b88d4b4df5de7ce2bf6f61ad392cc8deae72/Sources/CaptureCore/CaptureCompletionMenu.swift).

Preview should answer the operational question in one short line: **Next · confirmed today · review tomorrow**, **Ready · confirmed today · review Dec 6**, **Blocked · scheduled Dec 2**, or **Next · snoozed until 15:30**. Those dates are examples, not fixed defaults: use Bob's evaluator and actual settings, show “lane review disabled” where appropriate, and respect special project/blocking scope. Existing fields/task-block output may suffice for much of this; add optional Bob-authored metadata only where a client otherwise would have to recompute semantics.

Priority previews need particular honesty. Today, dry-run and execution independently roll unless a seed is supplied. Do not present a completion row's exact random date as a promise. Show the window and label any dry-run roll as a preview. Binding a preview roll to commit would require a stable request seed or verified plan token; that can be a separate enhancement and should not silently change today's randomization contract. [Current roll behavior](https://github.com/bobs-org/bob-cli/blob/0b5ea0fd569620aab3cb6f300092a311732d76bf/docs/capture.md#scheduling-and-priority).

## Implementation seams and reliability work

This is a contained language extension, but it is not four replacements in a regex.

| Area | Change to investigate/implement |
| --- | --- |
| `capture_language/directive.rs` | Add typed Fresh, Schedule, Snooze, and Priority occurrences; distinguish partial values from invalid values; preserve original spans. |
| `capture_language/model.rs`, `item.rs`, `editor_parse.rs` | Carry an optional fresh intent and route canonical/legacy spellings into the same schedule/priority/snooze fields. Share applicability, duplicate, and conflict diagnostics between strict execution and editor parsing. |
| `capture_language/markers.rs`, `dependencies.rs`, `target_runs.rs` | Retain legacy recognition only under its old boundary rules; keep directives transparent to routes, relations, dependency scans, and list framing. |
| `capture/plan.rs`, task creation adapters | Choose the requested initial lane, run existing blockers, stamp the actual newly created task with the shared placement helper, and include it in the staged transaction. Audit early-return paths and project/record/ref adapters for refusal rather than silent ignore. |
| `capture_complete/directives.rs`, `snooze.rs`, `shell.rs` | Add family/value descriptions, contextual eligibility, no-space handling, and value ownership. Reuse configuration and time resolvers. |
| `capture_parse.rs`, `capture/output.rs` | Expose enough optional semantic metadata for honest previews without changing existing field meanings. |
| Mac `CaptureModels`, `CaptureCompletionMenu`, `CompletionRowContent`, panel integration | Decode any additive fields, display descriptions, preserve keyboard behavior, refresh the snooze value picker after insertion, and exercise actual cursor/rendering behavior. |

Use a small typed directive catalog for names, family identities, descriptions, and completion metadata where that reduces duplication. Keep semantic parsing and stateful eligibility explicit; do not build a generalized plugin framework or stringify a domain model into one generic map.

One existing resolver rule needs attention as part of this feature. `directive::resolve` currently treats any multiple-marker item containing an incomplete/unknown/invalid `%` occurrence as a duplicate. My probe `Fix sink %c %z` reported a duplicate `%c`-style error rather than an unknown or unfinished snooze. With a larger family, `Fix sink %f %z` while typing becomes a normal state. Track known families even when their arguments are partial: `%f %z` should need a time; `%f %f0` should be a real duplicate; `%f %bogus` should name the unknown directive. Completion applicability checks should not disable valid combinations merely because the cursor's placeholder is incomplete. [Resolver](https://github.com/bobs-org/bob-cli/blob/0b5ea0fd569620aab3cb6f300092a311732d76bf/src/native/capture_language/directive.rs#L460).

Freshness must be planned before commit, not added by a follow-up edit after capture. A failed item in a batch must leave every task, daily note, and generated relation unchanged. Use one resolved local date/time per run; all expanded rows get the same date. Run applicability after template expansion as well, so a template cannot smuggle `%f` onto a non-task operation. Keep no-directive captures byte-compatible.

The most valuable implementation checks are behavioral:

| Test group | Necessary evidence |
| --- | --- |
| New creation | `%f` creates Next with canonical fresh date; `%f0` creates Ready without priority/schedule; ordinary capture still omits fresh. No extra Today link. |
| Review lifecycle | Absent from the walk on capture day; Next returns at its configured lane interval; Ready uses configured task/note precedence; midnight boundary and lane-disabled settings behave honestly. |
| Scope | Existing owners, references, notes, records, section/drawer bullets, requirements, recurring/checklist tasks, and project construction refuse consistently and write nothing. |
| Blocking | Local prerequisites and blocked project inheritance override lane; `%f` does not drop dependencies; recovery retains existing TICKLER/Ready rules. |
| Composition | Every row of the conflict matrix, both token orders, duplicates across lines, aliases mixed with canonical forms, list rows, and templates. |
| Migration parity | Fixed-clock/seed old-versus-new captures produce equivalent postimages, scheduled dates, schedule logs, snooze rows, and errors apart from migration diagnostics. |
| Completion | `%`, `%f`, `%f0`, `%s`, `%s12`, `%p`, `%p2`, `%z`, `%z+`, `%z15`; cursor at start/middle/end; Unicode; disabled rows; invalid config; missing Pomodoros; near-midnight and DST snooze values. |
| Transaction | An invalid later item aborts earlier valid items; dry-run writes nothing; stale preimages are refused through existing commit guards. |
| Mac and shell | Candidate decoding, UTF-8/UTF-16 range conversion, no-space `%z`, Return/Tab/Escape, no accidental acceptance, and shell descriptions. |

The existing Rust freshness evaluator should not need a new classification rule: this feature supplies existing inputs. If implementation proposes a second “fresh capture” exclusion branch in the review walk, that is a sign the model has drifted. No Bob plugin storage/schema migration should be necessary for ordinary `fresh` and checkbox writes; that expectation is based on the published parity contract, not a fresh audit of bob-plugins source.

## Migration and delivery

**Requirement adjustment:** treat “migrate” as a compatibility transition, not an immediate silent reinterpretation of old tokens. Existing scripts, saved templates, snippets, and draft history may contain the old forms. I recommend:

1. Make new spellings canonical in completion, help, examples, errors, and any generated capture text. Accept old spellings temporarily through the same semantic intents, with a structured deprecation diagnostic and a concise human replacement hint. Preserve `$` → `%p`, `s:N` → `%sN`, and `z:WHEN` → `%zWHEN`; do not add formerly unsupported bare `s:` behavior.
2. Audit saved template/snippet consumers and update product-owned examples. Provide an opt-in, span-aware rewrite if bulk migration proves worthwhile; do not run a blind global replacement across vault prose, money amounts, URLs, or code. This research did not inspect or change the user's saved templates.
3. Retire aliases only after the supported hosts and consumers have migrated. A reasonable proposed minimum is two published release trains and fourteen days, whichever is later, plus successful compatibility smoke checks. That interval is a design suggestion, not a repository policy. Removal is a separate contract-breaking change, not an automatic wall-clock switch.
4. After retirement, old marker-shaped tokens in their formerly active positions should teach the replacement and how to escape literal text. Do not silently start storing `s:7` or `$2` as task prose. This intentionally keeps legacy trailing-dollar ambiguity during the teaching period; do not claim the migration instantly makes every old amount literal.

Canonical and legacy spellings of the same family count as duplicates during the overlap. `%s3 s:4` must not choose one by order. Escaped old tokens retain their literal meaning. Existing `p:N` retirement guidance should teach the new `%pN` destination directly instead of making users take two migrations.

Increment the capture **grammar revision** from the then-current value; it is 34 in this checkout. Keep JSON `schema_version: 1` if fields remain additive and existing shapes retain meaning. Schedule/priority/snooze semantic spans can preserve their current kinds; fresh can add a directive identity. Do not rename old JSON fields merely because token spelling changed. Mac's current general grammar gate only requires revision 15, so it is not proof that an installed Bob supports these directives. An older Bob should produce its ordinary unknown-directive error; any new client-only affordance needs appropriate capability/version handling rather than a hardcoded assumption. [Grammar revision](https://github.com/bobs-org/bob-cli/blob/0b5ea0fd569620aab3cb6f300092a311732d76bf/src/native/capture_language/mod.rs#L82), [Mac gate](https://github.com/bobs-org/bob-mac-capture/blob/b897b88d4b4df5de7ce2bf6f61ad392cc8deae72/Sources/CaptureCore/CaptureGrammarGate.swift).

Update the behavior contracts (`docs/capture.md`, `docs/freshness.md`, relevant snooze wording), token reference, completion references, and CLI help together. The token index is tested against literal documentation search queries, so new tokens need corresponding search-smoke entries. Keep published old anchors useful as migration links. Run the documented docs gate and appropriate Rust checks. Any changed Swift must compile and follow bob-mac-capture's portable/macOS checks and exact-SHA CI requirements; Linux-only validation is not sufficient for AppKit paths. [Token coverage gate](https://github.com/bobs-org/bob-cli/blob/0b5ea0fd569620aab3cb6f300092a311732d76bf/tools/docs/tests/test_capture_token_coverage.py), [Mac contribution gates](https://github.com/bobs-org/bob-mac-capture/blob/b897b88d4b4df5de7ce2bf6f61ad392cc8deae72/AGENTS.md).

## Recommended solution

Implement the requested `%` family through the existing shared directive lexer and staged capture planner. Preserve ordinary unconfirmed capture. Make `%f` and `%f0` explicit confirmation gestures with visible Next and Ready outcomes, use the existing canonical fresh-stamp helper, and preserve all blocking and review-cadence rules. Keep scheduling, snoozing, and priority semantics stable while changing their syntax; retain bare `%p` as P1 and make bare `%z` an incomplete time picker.

Adopt the conflict matrix above, including the explicitly proposed first-release refusal of fresh-plus-schedule/priority, rather than inventing hidden lane restoration. Deliver excellent completion as part of the feature: both fresh choices, actual priority windows, local dates, the existing event-aware snooze suggestions, correct cursor ownership, and specific partial-input diagnostics. Roll out canonical syntax with a bounded compatibility transition. This gives the user the desired fast path while keeping the task model understandable and the migration reviewable.
